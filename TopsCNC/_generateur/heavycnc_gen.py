# -*- coding: utf-8 -*-
"""
HeavyCNC (TopsCNC / createforcuriosity) - generateur FreeCAD du modele parametrique.

Execute dans FreeCAD (freecadcmd ou GUI) :
    import sys; sys.path.insert(0, "<dossier de ce fichier>")
    import heavycnc_gen as G; G.main()

Construit :
  - une feuille 'Params' (alias, formules, unite, statut, description) ;
  - une App::Part par composant (placement pilote par des expressions sur Params) ;
  - profiles aluminium type I fente 6 (sections reelles Motedis / item, extrusion pilotee par Params) ;
  - rails / patins (canal decoupe) / vis / ecrous / moteurs / broche ;
  - pieces imprimees = solides issus des STL de l'auteur (maillage -> solide) ;
  - rangee d'exposition des STL non places ;
  - controles : validite, volumes, boites englobantes monde (JSON).
Specification pure Python : heavycnc_spec.py (meme dossier).
"""
import os, sys, re, json, time, math
import FreeCAD as App
import Part, Mesh

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import heavycnc_spec as S

BASE = os.path.abspath(os.path.join(HERE, ".."))          # .../TopsCNC
STL_DIR = os.path.join(BASE, S.STL_DIR)
ANA_DIR = os.path.join(BASE, "_analyse")

NUMRE = re.compile(r"^[-+]?\d+(\.\d+)?$")
V = App.Vector

STATUT_FR = {
    "SOURCE": "SOURCE (liste de composants)", "STL": "MESURÉ (STL de l'auteur)", "CATALOGUE": "DONNÉE (catalogue)",
    "ESTIME": "ESTIMÉ", "INTERPRETE": "INTERPRÉTÉ", "HYPOTHESE": "HYPOTHÈSE", "CALCULE": "CALCULÉ",
    "PARAMETRE": "PARAMÈTRE", "VIDEO": "VIDÉO",
}
MAT_FR = {
    "aluminium": "Aluminium (profilé)", "rail": "Acier (rail HIWIN HGR20)", "patin": "Acier (patin HIWIN HGH20CA)",
    "vis": "Acier (vis à billes)", "ecrou": "Acier (écrou)", "moteur": "Moteur pas à pas", "imprime": "Plastique imprimé 3D",
    "broche": "Broche", "collier": "Aluminium (collier)", "roulette": "Roulette", "MDF": "MDF", "acier": "Acier",
}


def isconst(e):
    return isinstance(e, (int, float)) or bool(NUMRE.match(str(e).strip()))


# ---------------------------------------------------------------- profiles : section a fentes (simplifiee)
def _poly(pts):
    p = [V(x, y, 0) for x, y in pts]
    return Part.Face(Part.makePolygon(p + [p[0]]))


SECTION_DIR = os.path.join(BASE, "_profils", "sections")
SECTION_USED = {}   # cle -> "reelle" / "simplifiee" (rempli a la construction)


def section_face(key):
    """Section reelle du profile (fichier _profils/sections/section_<key>.brep, extraite des STEP fabricants :
    plan XY, centree sur l'origine, largeur w sur X, hauteur h sur Y). Repli : section simplifiee."""
    f = os.path.join(SECTION_DIR, "section_%s.brep" % key)
    if os.path.isfile(f):
        sh = Part.Shape()
        sh.read(f)
        face = sh.Faces[0]
        w, h = S.SECTIONS[key]
        bb = face.BoundBox
        if (len(sh.Faces) != 1 or not face.isValid() or abs(bb.XLength - w) > 0.05 or abs(bb.YLength - h) > 0.05
                or abs(bb.Center.x) > 0.05 or abs(bb.Center.y) > 0.05 or abs(bb.ZLength) > 1e-6):
            raise RuntimeError("section %s : fichier %s non conforme (bbox %.3f x %.3f)" % (key, f, bb.XLength, bb.YLength))
        SECTION_USED[key] = "reelle"
        return face
    SECTION_USED[key] = "simplifiee"
    return section_face_simplifiee(key)


def section_face_simplifiee(key, slot_open=6.2, lip=2.0, cav_w=13.0, cav_d=7.0, bore=5.0):
    """Section simplifiee d'un profile a fente 6 (3030 / 3060 / 6060 / 30120) : ame pleine, fentes en T, alesages centraux.
    Utilisee seulement si la section reelle est absente."""
    w, h = S.SECTIONS[key]
    hw, hh = w / 2.0, h / 2.0
    nx, ny = int(round(w / 30.0)), int(round(h / 30.0))
    face = _poly([(-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh)])
    o, c = slot_open / 2.0, cav_w / 2.0
    prof = [(-o, -0.5), (o, -0.5), (o, lip), (c, lip), (c, cav_d), (-c, cav_d), (-c, lip), (-o, lip)]   # (u, profondeur)
    cuts = []

    def slot(side, cen):
        pts = []
        for u, d in prof:
            if side == "top":
                pts.append((cen + u, hh - d))
            elif side == "bottom":
                pts.append((cen + u, -hh + d))
            elif side == "right":
                pts.append((hw - d, cen + u))
            else:
                pts.append((-hw + d, cen + u))
        cuts.append(_poly(pts))

    for k in range(nx):
        cen = (k - (nx - 1) / 2.0) * 30.0
        slot("top", cen); slot("bottom", cen)
    for k in range(ny):
        cen = (k - (ny - 1) / 2.0) * 30.0
        slot("right", cen); slot("left", cen)
    for i in range(nx):
        for j in range(ny):
            cx, cy = (i - (nx - 1) / 2.0) * 30.0, (j - (ny - 1) / 2.0) * 30.0
            cuts.append(Part.Face(Part.Wire(Part.makeCircle(bore / 2.0, V(cx, cy, 0)))))
    sh = face
    for cut in cuts:
        sh = sh.cut(cut)
    sh = sh.removeSplitter()
    faces = sh.Faces
    if len(faces) != 1:
        raise RuntimeError("section %s : %d faces" % (key, len(faces)))
    return faces[0]


# ---------------------------------------------------------------- STL -> solide
_stl_cache = {}


def stl_solid(name):
    if name in _stl_cache:
        return _stl_cache[name]
    t0 = time.time()
    m = Mesh.Mesh(os.path.join(STL_DIR, name + ".stl"))
    sh = Part.Shape()
    sh.makeShapeFromMesh(m.Topology, 0.05)
    kind, err = "solide", ""
    try:
        sol = Part.Solid(Part.Shell(sh.Faces)).removeSplitter()
        if sol.ShapeType != "Solid":
            sol = sol.Solids[0]
        if sol.Volume < 0:
            sol.reverse()
        if not sol.isValid():
            kind, err = "solide NON VALIDE", ""
    except Exception as e:
        sol, kind, err = sh, "coque (echec solide)", str(e)
    res = dict(shape=sol, vol_mesh=m.Volume, kind=kind, err=err, dt=time.time() - t0, nfaces=len(sol.Faces))
    _stl_cache[name] = res
    return res


# ---------------------------------------------------------------- aides objets
def setp(obj, prop, expr, P):
    """Valeur numerique + expression Params si non constante."""
    setattr(obj, prop, S.ev(expr, P))
    if not isconst(expr):
        obj.setExpression(prop, S.to_fc(expr))


def set_place(obj, base_exprs, P, rot=None):
    vals = [S.ev(e, P) for e in base_exprs]
    obj.Placement = App.Placement(V(*vals), rot if rot is not None else App.Rotation())
    for ax, e in zip("xyz", base_exprs):
        if not isconst(e):
            obj.setExpression("Placement.Base." + ax, S.to_fc(e))


def rot_of(R):
    m = App.Matrix(R[0][0], R[0][1], R[0][2], 0, R[1][0], R[1][1], R[1][2], 0, R[2][0], R[2][1], R[2][2], 0, 0, 0, 0, 1)
    return App.Placement(m).Rotation


def add_props(part, c):
    vals = [("Repere", c["id"]), ("Groupe", c["grp"]), ("Matiere", MAT_FR.get(c["mat"], c["mat"])),
            ("Statut", STATUT_FR.get(c["status"], c["status"])), ("Reference", c.get("ref", "")), ("Note", c.get("note", ""))]
    for k, v in vals:
        part.addProperty("App::PropertyString", k, "HeavyCNC")
        setattr(part, k, v)


# ---------------------------------------------------------------- patins HGH20CA : geometrie locale parametrique
CW = "20.4"


def carriage_exprs(axis, flip):
    L, W, H, H1, RH = "Pat_L", "Pat_W", "Pat_H", "Pat_H1", "Rail_H"
    hh = "%s - %s" % (H, H1)
    if axis == "x":
        bd = (L, W, hh)
        bb = ("-%s/2" % L, "-%s/2" % W, ("-" + H) if flip else H1)
        cd = ("%s + 2" % L, CW, "%s + 0.2 - %s" % (RH, H1))
        cb = ("-%s/2 - 1" % L, "-%s/2" % CW, ("-%s - 0.2" % RH) if flip else "%s - 0.01" % H1)
    elif axis == "y":
        bd = (W, L, hh)
        bb = ("-%s/2" % W, "-%s/2" % L, ("-" + H) if flip else H1)
        cd = (CW, "%s + 2" % L, "%s + 0.2 - %s" % (RH, H1))
        cb = ("-%s/2" % CW, "-%s/2 - 1" % L, ("-%s - 0.2" % RH) if flip else "%s - 0.01" % H1)
    else:   # z : rail sur une face de normale -y
        bd = (W, hh, L)
        bb = ("-%s/2" % W, "-" + H, "-%s/2" % L)
        cd = (CW, "%s + 0.2 - %s" % (RH, H1), "%s + 2" % L)
        cb = ("-%s/2" % CW, "-%s - 0.2" % RH, "-%s/2 - 1" % L)
    return bd, bb, cd, cb


# ---------------------------------------------------------------- construction d'un composant
def build_component(doc, part, c, P, section_cache):
    """Cree les objets enfants dans 'part'. Retourne l'objet principal (forme finale du composant)."""
    k, cid = c["kind"], c["id"]

    def new(typ, name):
        o = doc.addObject(typ, name)
        part.addObject(o)
        return o

    if k == "prof":
        sec = new("Part::Feature", "S_" + cid)
        sec.Label = "Section " + c["sect"]
        if c["sect"] not in section_cache:
            section_cache[c["sect"]] = section_face(c["sect"])
        sec.Shape = section_cache[c["sect"]].copy()
        ext = new("Part::Extrusion", "M_" + cid)
        ext.Label = "Profilé " + c["sect"]
        ext.addProperty("App::PropertyString", "SourceSection", "HeavyCNC", "Origine de la section")
        ext.SourceSection = S.SECTION_REF.get(c["sect"], "") if SECTION_USED.get(c["sect"]) == "reelle" else "section simplifiee (ame pleine)"
        ext.Base = sec
        ext.DirMode = "Custom"
        ext.Dir = V(0, 0, 1)
        ext.Solid = True
        setp(ext, "LengthFwd", c["L"], P)
        return ext
    if k == "box":
        b = new("Part::Box", "M_" + cid)
        b.Label = c["label"]
        for prop, e in zip(("Length", "Width", "Height"), c["dims"]):
            setp(b, prop, e, P)
        return b
    if k == "cyl":
        outer = new("Part::Cylinder", ("B_" if c.get("Di") else "M_") + cid)
        outer.Label = c["label"] if not c.get("Di") else "Ø ext"
        outer.Radius = S.ev(c["D"], P) / 2.0
        if not isconst(c["D"]):
            outer.setExpression("Radius", "(%s)/2" % S.to_fc(c["D"]))
        setp(outer, "Height", c["L"], P)
        if not c.get("Di"):
            return outer
        inner = new("Part::Cylinder", "T_" + cid)
        inner.Label = "Ø int"
        inner.Radius = S.ev(c["Di"], P) / 2.0
        if not isconst(c["Di"]):
            inner.setExpression("Radius", "(%s)/2" % S.to_fc(c["Di"]))
        inner.Height = S.ev(c["L"], P) + 2.0
        inner.setExpression("Height", "%s + 2" % S.to_fc(c["L"])) if not isconst(c["L"]) else None
        inner.Placement = App.Placement(V(0, 0, -1), App.Rotation())
        cut = new("Part::Cut", "M_" + cid)
        cut.Label = c["label"]
        cut.Base, cut.Tool = outer, inner
        return cut
    if k == "hbox":
        body = new("Part::Box", "B_" + cid)
        body.Label = "Corps"
        for prop, e in zip(("Length", "Width", "Height"), c["dims"]):
            setp(body, prop, e, P)
        a, b = c["hole_c"]
        t = c["t"]
        hole = new("Part::Cylinder", "T_" + cid)
        hole.Label = "Alésage"
        hole.Radius = S.ev(c["hole_D"], P) / 2.0
        hole.setExpression("Radius", "(%s)/2" % S.to_fc(c["hole_D"])) if not isconst(c["hole_D"]) else None
        if c["hole_axis"] == "y":
            # axe du cylindre = +y ; centre (x=a, z=b) en absolu -> local
            ex, ez = "(%s) - (%s)" % (a, t[0]), "(%s) - (%s)" % (b, t[2])
            hole.Height = S.ev(c["dims"][1], P) + 2.0
            hole.setExpression("Height", "%s + 2" % S.to_fc(c["dims"][1])) if not isconst(c["dims"][1]) else None
            set_place(hole, (ex, "-1", ez), P, App.Rotation(V(1, 0, 0), -90))
        else:
            ex, ey = "(%s) - (%s)" % (a, t[0]), "(%s) - (%s)" % (b, t[1])
            hole.Height = S.ev(c["dims"][2], P) + 2.0
            hole.setExpression("Height", "%s + 2" % S.to_fc(c["dims"][2])) if not isconst(c["dims"][2]) else None
            set_place(hole, (ex, ey, "-1"), P)
        cut = new("Part::Cut", "M_" + cid)
        cut.Label = c["label"]
        cut.Base, cut.Tool = body, hole
        return cut
    if k == "carriage":
        bd, bb, cd, cb = carriage_exprs(c["axis"], c.get("flip", False))
        body = new("Part::Box", "B_" + cid)
        body.Label = "Corps patin"
        for prop, e in zip(("Length", "Width", "Height"), bd):
            setp(body, prop, e, P)
        set_place(body, bb, P)
        ch = new("Part::Box", "T_" + cid)
        ch.Label = "Canal de rail"
        for prop, e in zip(("Length", "Width", "Height"), cd):
            setp(ch, prop, e, P)
        set_place(ch, cb, P)
        cut = new("Part::Cut", "M_" + cid)
        cut.Label = c["label"]
        cut.Base, cut.Tool = body, ch
        return cut
    if k == "stl":
        info = stl_solid(c["stl"])
        f = new("Part::Feature", "M_" + cid)
        f.Label = c["label"]
        f.Shape = info["shape"].copy()
        return f
    raise ValueError(k)


# ---------------------------------------------------------------- feuille Params
def make_params(doc):
    sh = doc.addObject("Spreadsheet::Sheet", "Params")
    sh.Label = "Params"
    for col, t in zip("ABCDE", ("Alias", "Valeur / formule", "Unité", "Statut", "Description")):
        sh.set(col + "1", "'" + t)
    for i, (a, v, u, s, d) in enumerate(S.PARAMS, start=2):
        sh.set("A%d" % i, "'" + a)
        sh.set("B%d" % i, v if NUMRE.match(v.strip()) else "=" + v)
        sh.setAlias("B%d" % i, a)
        sh.set("C%d" % i, "'" + u)
        sh.set("D%d" % i, "'" + STATUT_FR.get(s, s))
        sh.set("E%d" % i, "'" + d)
    try:
        sh.setColumnWidth("A", 110); sh.setColumnWidth("B", 110); sh.setColumnWidth("C", 50)
        sh.setColumnWidth("D", 150); sh.setColumnWidth("E", 700)
    except Exception:
        pass
    return sh


# ---------------------------------------------------------------- principal
def next_free(path):
    base, ext = os.path.splitext(path)
    if not os.path.exists(path):
        return path
    n = 2
    while os.path.exists("%s_v%d%s" % (base, n, ext)):
        n += 1
    return "%s_v%d%s" % (base, n, ext)


def world_shape(obj):
    s = obj.Shape.copy()
    s.Placement = obj.getGlobalPlacement()
    return s


def main(out_name="HeavyCNC_TopsCNC.FCStd", out_dir=None, save=True, row=True, overwrite=False):
    t0 = time.time()
    out_dir = out_dir or BASE
    P = S.eval_params()
    C = S.build()
    doc = App.newDocument("HeavyCNC")
    doc.Label = "HeavyCNC (TopsCNC) - modèle paramétrique"
    doc.Comment = ("Reconstruction depuis la vidéo / la liste de composants createforcuriosity / les STL de l'auteur. "
                   "Paramètres : feuille Params. Générateur : _generateur/heavycnc_gen.py")
    make_params(doc)
    groups, section_cache, main_objs, parts = {}, {}, {}, {}
    for c in C:
        g = groups.get(c["grp"])
        if g is None:
            g = doc.addObject("App::DocumentObjectGroup", re.sub(r"\W+", "_", c["grp"]))
            g.Label = c["grp"]
            groups[c["grp"]] = g
        part = doc.addObject("App::Part", "P_" + c["id"])
        part.Label = c["label"]
        add_props(part, c)
        set_place(part, c["t"], P, rot_of(c["R"]))
        g.addObject(part)
        main_objs[c["id"]] = build_component(doc, part, c, P, section_cache)
        parts[c["id"]] = part
    print("composants construits : %d (%.1fs)" % (len(C), time.time() - t0))

    # rangee d'exposition des STL non places
    row_info = []
    if row:
        gr = doc.addObject("App::DocumentObjectGroup", "STL_non_places")
        gr.Label = "STL non placés (rangée d'exposition)"
        x0, y0, pitch, cols = 0.0, -450.0, 260.0, 8
        for i, (name, lab, note) in enumerate(S.STL_NONPLACEES):
            info = stl_solid(name)
            bb = info["shape"].BoundBox
            gx, gy = x0 + pitch * (i % cols), y0 - pitch * (i // cols)
            part = doc.addObject("App::Part", "P_ROW_" + name)
            part.Label = "[exposé] " + lab
            for k2, v2 in (("Repere", "ROW_" + name), ("Groupe", "STL non placés"), ("Matiere", MAT_FR["imprime"]),
                           ("Statut", "NON PLACÉ"), ("Reference", "Impression 3D (STL de l'auteur) : " + name), ("Note", note)):
                part.addProperty("App::PropertyString", k2, "HeavyCNC"); setattr(part, k2, v2)
            part.Placement = App.Placement(V(gx - bb.XMin, gy - bb.YMin, -bb.ZMin), App.Rotation())
            gr.addObject(part)
            f = doc.addObject("Part::Feature", "M_ROW_" + name)
            part.addObject(f)
            f.Label = name
            f.Shape = info["shape"].copy()
            main_objs["ROW_" + name] = f
            parts["ROW_" + name] = part
            row_info.append(("ROW_" + name, name))
    print("STL convertis : %d (%.1fs)" % (len(_stl_cache), time.time() - t0))

    doc.recompute()
    print("recompute OK (%.1fs)" % (time.time() - t0))

    # controles
    bad = [(o.Name, o.State) for o in doc.Objects if ("Invalid" in o.State or "Error" in str(o.State))]
    rep = dict(n_objets=len(doc.Objects), n_composants=len(C), invalides=bad, composants={}, stl={})
    for cid, o in main_objs.items():
        try:
            s = world_shape(o)
            bb = s.BoundBox
            rep["composants"][cid] = dict(bbox=[round(v, 3) for v in (bb.XMin, bb.YMin, bb.ZMin, bb.XMax, bb.YMax, bb.ZMax)],
                                          vol=round(s.Volume, 1), valid=bool(s.isValid()), type=s.ShapeType,
                                          nsolids=len(s.Solids))
        except Exception as e:
            rep["composants"][cid] = dict(erreur=str(e))
    for n, info in _stl_cache.items():
        rep["stl"][n] = dict(vol_fc=round(info["shape"].Volume, 1), vol_mesh=round(info["vol_mesh"], 1),
                             rapport=round(info["shape"].Volume / info["vol_mesh"], 5) if info["vol_mesh"] else None,
                             type=info["kind"], faces=info["nfaces"], s=round(info["dt"], 1), err=info["err"])
    os.makedirs(ANA_DIR, exist_ok=True)
    with open(os.path.join(ANA_DIR, "controle_bbox_heavycnc.json"), "w", encoding="utf-8") as fh:
        json.dump(rep, fh, ensure_ascii=False, indent=1)
    if save:
        path = os.path.join(out_dir, out_name)
        if not overwrite:
            path = next_free(path)
        doc.saveAs(path)
        rep["fichier"] = path
        print("enregistre :", path)
    print("objets invalides :", bad)
    print("duree totale %.1fs" % (time.time() - t0))
    return doc, rep
