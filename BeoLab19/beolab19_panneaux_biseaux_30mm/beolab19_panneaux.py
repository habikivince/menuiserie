# -*- coding: utf-8 -*-
# ===========================================================================
# beolab19_panneaux.py
#
# Reconstruction des 12 panneaux (épaisseur nominale 30 mm, biseaux intérieurs)
# du polyèdre de référence Beolab 19 (12 faces pentagonales, sans congés).
#
# Méthode (tout est calculé à partir des coordonnées exactes du STEP) :
#   1. lecture du STEP de référence : 12 faces planes, normales SORTANTES
#      (contrôlées par sondage dans le solide), sommets ordonnés, 30 arêtes
#      communes, angles dièdres ;
#   2. pour chaque face i : plan extérieur n_i.x = h_i ; plan intérieur
#      n_i.x = h_i - EP (matière vers l'intérieur) ;
#   3. pour chaque arête commune (i, j) : plan de biseau = plan qui contient
#      l'arête et coupe le dièdre en deux (normale n_i - n_j). Les deux
#      panneaux voisins reçoivent donc exactement le même plan ;
#   4. sommets du panneau : sommets extérieurs = sommets du STEP ; sommets
#      intérieurs = intersection exacte (3 plans) du plan intérieur et des deux
#      plans de biseau voisins ; construction de 7 faces planes, coque, solide ;
#   5. export STEP + FCStd (12 objets), puis vérifications numériques sur le
#      modèle en mémoire, sur le STEP réimporté et sur le FCStd rouvert ;
#   6. écriture du rapport (rapport_verification.md) et des résultats JSON.
#
# Usage :   freecadcmd beolab19_panneaux.py
#   (ou dans FreeCAD : exec(open("beolab19_panneaux.py").read()) )
# Variables d'environnement facultatives :
#   BEOLAB_STEP_REF   chemin du STEP de référence (polyèdre sans congés)
#   BEOLAB_OUT        dossier de sortie
#   BEOLAB_EPAISSEUR  épaisseur en mm (30 par défaut)
#   BEOLAB_NO_AUTORUN si défini : ne lance pas main() à l'import
# ===========================================================================
import os, sys, math, json, time, itertools, datetime
import FreeCAD, Part, Import
from FreeCAD import Vector

HOME = os.path.expanduser("~")
STEP_REF = os.environ.get("BEOLAB_STEP_REF", os.path.join(HOME, "Téléchargements", "beolab_19_sans_conges.step"))
OUT_DIR = os.environ.get("BEOLAB_OUT", os.path.join(HOME, "Documents", "beolab19_panneaux_biseaux_30mm"))
EP = float(os.environ.get("BEOLAB_EPAISSEUR", "30"))
NOM = "beolab19_12_panneaux_biseautes_30mm"


def log(*a):
    print(*a, flush=True)


def deg(r):
    return math.degrees(r)


def angle(u, v):
    # angle non orienté entre deux vecteurs, précis aussi pour des vecteurs quasi parallèles
    return math.atan2(u.cross(v).Length, u.dot(v))


# ---------------------------------------------------------------------------
# 1. Référence
# ---------------------------------------------------------------------------
def charger_reference(chemin):
    forme = Part.read(chemin)
    if len(forme.Solids) != 1:
        raise RuntimeError("le STEP de référence doit contenir 1 solide, trouvé %d" % len(forme.Solids))
    return forme.Solids[0]


def normale_sortante(sol, face):
    u0, u1, v0, v1 = face.ParameterRange
    n = face.normalAt((u0 + u1) / 2.0, (v0 + v1) / 2.0)
    n.normalize()
    c = face.CenterOfMass
    if sol.isInside(c + n * 0.01, 1e-7, True):
        n = n * -1.0
    return n, c


def sommets_ordonnes(face):
    # P[s] = sommet commun aux côtés s-1 et s ; le côté s va de P[s] à P[s+1]
    aretes = face.OuterWire.OrderedEdges
    k = len(aretes)
    P = []
    for s in range(k):
        a, b = aretes[s - 1], aretes[s]
        meilleur = None
        for va in a.Vertexes:
            for vb in b.Vertexes:
                d = va.Point.distanceToPoint(vb.Point)
                if meilleur is None or d < meilleur[0]:
                    meilleur = (d, va.Point)
        P.append(meilleur[1])
    for s in range(k):
        if abs(P[s].distanceToPoint(P[(s + 1) % k]) - aretes[s].Length) > 1e-7:
            raise RuntimeError("ordre des sommets incohérent")
    return aretes, P


def analyser_reference(ref):
    faces = ref.Faces
    if len(faces) != 12:
        raise RuntimeError("12 faces attendues, trouvé %d" % len(faces))
    F = []
    for i, f in enumerate(faces):
        if f.Surface.__class__.__name__ != "Plane":
            raise RuntimeError("la face %d n'est pas plane" % i)
        n, c = normale_sortante(ref, f)
        if ref.isInside(c + n * 0.01, 1e-7, True) or not ref.isInside(c - n * 0.01, 1e-7, True):
            raise RuntimeError("orientation de la face %d non résolue" % i)
        aretes, P = sommets_ordonnes(f)
        h = sum(n.dot(p) for p in P) / len(P)
        cotes = [a.Length for a in aretes]
        F.append({"i": i, "face": f, "n": n, "h": h, "c": c, "P": P, "aretes": aretes, "cotes": cotes,
                  "aire": f.Area, "regulier": (max(cotes) - min(cotes) < 1e-6)})
    edges = ref.Edges
    ef = {}
    for i, f in enumerate(faces):
        for e in f.Edges:
            for j, e2 in enumerate(edges):
                if e.isSame(e2):
                    ef.setdefault(j, []).append(i)
                    break
    A = []
    for j, e in enumerate(edges):
        fl = ef.get(j, [])
        if len(fl) != 2:
            raise RuntimeError("l'arête %d n'est pas partagée par exactement 2 faces" % j)
        a, b = fl
        dih = 180.0 - deg(angle(F[a]["n"], F[b]["n"]))
        A.append({"j": j, "a": a, "b": b, "E0": e.Vertexes[0].Point, "E1": e.Vertexes[1].Point,
                  "L": e.Length, "dih": dih})
    for fi in F:
        fi["nb"] = []
        for a in fi["aretes"]:
            nb = None
            for j, e2 in enumerate(edges):
                if a.isSame(e2):
                    fl = ef[j]
                    nb = fl[0] if fl[1] == fi["i"] else fl[1]
                    break
            if nb is None:
                raise RuntimeError("voisin introuvable")
            fi["nb"].append(nb)
    return F, A


# ---------------------------------------------------------------------------
# 2. Construction
# ---------------------------------------------------------------------------
def poly(pts):
    pts = list(pts)
    return Part.Face(Part.makePolygon(pts + [pts[0]]))


def inter3(a, da, b, db, c, dc):
    # point unique tel que a.x = da, b.x = db, c.x = dc
    bc = b.cross(c)
    ca = c.cross(a)
    ab = a.cross(b)
    det = a.dot(bc)
    if abs(det) < 1e-9:
        raise RuntimeError("plans quasi parallèles")
    return (bc * da + ca * db + ab * dc) * (1.0 / det)


def construire_panneau(F, i, ep):
    fi = F[i]
    n = fi["n"]
    P = fi["P"]
    k = len(P)
    M, D = [], []
    for s in range(k):
        j = fi["nb"][s]
        m = n - F[j]["n"]
        m.normalize()
        d0 = m.dot(P[s])
        d1 = m.dot(P[(s + 1) % k])
        if abs(d0 - d1) > 1e-8:
            raise RuntimeError("le plan de biseau ne contient pas l'arête (face %d, côté %d)" % (i, s))
        if m.dot(fi["c"]) - d0 <= 0:
            raise RuntimeError("biseau orienté du mauvais côté (face %d, côté %d)" % (i, s))
        M.append(m)
        D.append(0.5 * (d0 + d1))
    dint = fi["h"] - ep
    Q = [inter3(M[s - 1], D[s - 1], M[s], D[s], n, dint) for s in range(k)]
    for s in range(k):
        for t in range(k):
            if M[t].dot(Q[s]) - D[t] < -1e-8:
                raise RuntimeError("pentagone intérieur dégénéré (face %d)" % i)
    faces = [poly(P), poly(Q)] + [poly([P[s], P[(s + 1) % k], Q[(s + 1) % k], Q[s]]) for s in range(k)]
    coque = Part.Shell(faces)
    sol = Part.Solid(coque)
    if sol.Volume < 0:
        sol.reverse()
    if not sol.Volume > 0:
        raise RuntimeError("volume nul pour la face %d" % i)
    cotes_int = [Q[s].distanceToPoint(Q[(s + 1) % k]) for s in range(k)]
    return sol, {"P": P, "Q": Q, "cotes_int": cotes_int}


# ---------------------------------------------------------------------------
# 3. Vérifications
# ---------------------------------------------------------------------------
def faces_sortantes(sol):
    res = []
    for f in sol.Faces:
        n, c = normale_sortante(sol, f)
        res.append((f, n, c))
    return res


def face_biseau(fs, n_i, E0, E1, tol=1e-6):
    for (pf, n, c) in fs:
        if angle(n, n_i) < 1e-3 or angle(n, n_i * -1.0) < 1e-3:
            continue
        pts = [v.Point for v in pf.Vertexes]
        if min(p.distanceToPoint(E0) for p in pts) < tol and min(p.distanceToPoint(E1) for p in pts) < tol:
            return (pf, n, c)
    return None


def bb_sommets(formes):
    pts = []
    for s in formes:
        pts += [v.Point for v in s.Vertexes]
    return (min(p.x for p in pts), max(p.x for p in pts), min(p.y for p in pts), max(p.y for p in pts),
            min(p.z for p in pts), max(p.z for p in pts))


def verifier(pans, ref, F, A, ep, cav, etiquette):
    R = {"etiquette": etiquette, "controles": [], "details": {}}

    def chk(nom, val, seuil, desc, mode="<="):
        ok = (val == seuil) if mode == "==" else (val <= seuil)
        R["controles"].append({"nom": nom, "val": val, "seuil": seuil, "mode": mode, "ok": bool(ok), "desc": desc})

    log("  Vérification :", etiquette)
    npan = len(pans)
    chk("Nombre de solides", npan, 12, "12 panneaux distincts", "==")
    if npan != 12:
        return R
    chk("Solides valides (isValid)", sum(1 for p in pans if p.isValid()), 12, "tous valides", "==")
    chk("Coques fermées", sum(1 for p in pans if len(p.Shells) == 1 and p.Shells[0].isClosed()), 12,
        "1 coque fermée par solide", "==")
    chk("Topologie 7 faces / 15 arêtes / 10 sommets",
        sum(1 for p in pans if (len(p.Faces), len(p.Edges), len(p.Vertexes)) == (7, 15, 10)), 12,
        "pentagone ext. + pentagone int. + 5 biseaux", "==")
    chk("Faces toutes planes (aucun congé)",
        sum(1 for p in pans if all(f.Surface.__class__.__name__ == "Plane" for f in p.Faces)), 12,
        "aucune surface courbe", "==")
    chk("Volumes strictement positifs", sum(1 for p in pans if p.Volume > 0), 12, "solides bien orientés", "==")
    vols = [p.Volume for p in pans]

    PS = [faces_sortantes(p) for p in pans]
    appar = {}
    for pi, fs in enumerate(PS):
        for fi in F:
            ext = [t for t in fs if angle(t[1], fi["n"]) < 1e-7 and abs(fi["n"].dot(t[2]) - fi["h"]) < 1e-5
                   and abs(t[0].Area - fi["aire"]) < 1e-3]
            if ext:
                inte = [t for t in fs if angle(t[1], fi["n"] * -1.0) < 1e-7]
                appar.setdefault(fi["i"], []).append((pi, ext[0], inte[0] if inte else None))
    chk("Panneaux appariés à une face de référence (bijection)", sum(1 for v in appar.values() if len(v) == 1), 12,
        "chaque face de référence a exactement un panneau", "==")
    if sum(1 for v in appar.values() if len(v) == 1) != 12:
        return R
    appar = {i: v[0] for i, v in appar.items()}
    chk("Face intérieure parallèle trouvée", sum(1 for v in appar.values() if v[2] is not None), 12,
        "une face intérieure par panneau", "==")
    if any(v[2] is None for v in appar.values()):
        return R

    # --- faces extérieures
    e_plan = e_cont = e_aire = 0.0
    for i, (pi, ext, inte) in appar.items():
        fi = F[i]
        pf = ext[0]
        e_plan = max(e_plan, max(abs(fi["n"].dot(v.Point) - fi["h"]) for v in pf.Vertexes))
        e_cont = max(e_cont, max(min(v.Point.distanceToPoint(q) for q in fi["P"]) for v in pf.Vertexes))
        e_aire = max(e_aire, abs(pf.Area - fi["face"].Area))
    chk("Face extérieure : écart au plan de référence (mm)", e_plan, 1e-6, "sommets sur le plan exact")
    chk("Face extérieure : écart des sommets au contour d'origine (mm)", e_cont, 1e-6, "contour identique")
    chk("Face extérieure : écart d'aire (mm²)", e_aire, 1e-4, "aire identique")

    # --- épaisseur
    ep_min, ep_max, dist_min = 1e9, -1e9, 1e9
    for i, (pi, ext, inte) in appar.items():
        fi = F[i]
        ds = [fi["h"] - fi["n"].dot(v.Point) for v in inte[0].Vertexes]
        ep_min = min(ep_min, min(ds))
        ep_max = max(ep_max, max(ds))
        dist_min = min(dist_min, ext[0].distToShape(inte[0])[0])
    chk("Épaisseur : écart min à %g mm (mm)" % ep, abs(ep_min - ep), 1e-6, "sommets intérieurs à ep du plan extérieur")
    chk("Épaisseur : écart max à %g mm (mm)" % ep, abs(ep_max - ep), 1e-6, "idem")
    chk("Distance min face extérieure - face intérieure : écart à ep (mm)", abs(dist_min - ep), 1e-6,
        "distance 3D entre les deux faces")

    # --- matière du côté intérieur
    profs, ok_sondes, incl = [], 0, 0.0
    for i, (pi, ext, inte) in appar.items():
        fi = F[i]
        p = pans[pi]
        profs.append(fi["h"] - fi["n"].dot(p.CenterOfMass))
        c = ext[2]
        dedans = p.isInside(c - fi["n"] * (ep / 2.0), 1e-7, True)
        dehors = not p.isInside(c + fi["n"] * 1.0, 1e-7, True)
        if dedans and dehors:
            ok_sondes += 1
        incl = max(incl, abs(p.common(ref).Volume - p.Volume))
    chk("Matière côté intérieur : sondes (ep/2 dedans, 1 mm dehors)", ok_sondes, 12, "12 panneaux OK", "==")
    chk("Centre de masse entre 0 et ep sous le plan extérieur", sum(1 for x in profs if 0 < x < ep), 12,
        "profondeur du centre de masse", "==")
    chk("Panneau inclus dans le polyèdre : |V(panneau ∩ réf) - V(panneau)| max (mm³)", incl, 1e-3,
        "aucune matière hors du polyèdre")

    # --- jonctions (30 arêtes)
    det = []
    mx = {"coinc": 0.0, "norm": 0.0, "aire": 0.0, "ang": 0.0, "sym": 0.0, "bis": 0.0}
    nj = 0
    for e in A:
        a, b = e["a"], e["b"]
        fa = face_biseau(PS[appar[a][0]], F[a]["n"], e["E0"], e["E1"])
        fb = face_biseau(PS[appar[b][0]], F[b]["n"], e["E0"], e["E1"])
        if fa is None or fb is None:
            continue
        nj += 1
        VA = [v.Point for v in fa[0].Vertexes]
        VB = [v.Point for v in fb[0].Vertexes]
        coinc = max(max(min(x.distanceToPoint(y) for y in VB) for x in VA),
                    max(min(x.distanceToPoint(y) for y in VA) for x in VB))
        dn = deg(angle(fa[1], fb[1] * -1.0))
        da = abs(fa[0].Area - fb[0].Area)
        th_a = 180.0 - deg(angle(F[a]["n"], fa[1]))
        th_b = 180.0 - deg(angle(F[b]["n"], fb[1]))
        ang = max(abs(th_a - e["dih"] / 2.0), abs(th_b - e["dih"] / 2.0))
        bis_a = F[b]["n"] - F[a]["n"]
        bis_a.normalize()
        bis = max(deg(angle(fa[1], bis_a)), deg(angle(fb[1], bis_a * -1.0)))
        larg = max(x.distanceToLine(e["E0"], e["E1"] - e["E0"]) for x in VA)
        mx["coinc"] = max(mx["coinc"], coinc)
        mx["norm"] = max(mx["norm"], dn)
        mx["aire"] = max(mx["aire"], da)
        mx["ang"] = max(mx["ang"], ang)
        mx["sym"] = max(mx["sym"], abs(th_a - th_b))
        mx["bis"] = max(mx["bis"], bis)
        det.append({"j": e["j"], "a": a, "b": b, "L": e["L"], "dih": e["dih"], "th_a": th_a, "th_b": th_b,
                    "droite": 90.0 - th_a, "larg": larg, "coinc": coinc})
    R["details"]["jonctions"] = det
    chk("Jonctions identifiées (arêtes communes)", nj, 30, "30 arêtes communes, 2 panneaux chacune", "==")
    chk("Jonctions : coïncidence des faces de biseau (mm)", mx["coinc"], 1e-6, "mêmes 4 sommets des deux côtés")
    chk("Jonctions : normales opposées, écart (°)", mx["norm"], 1e-5, "faces de biseau face à face")
    chk("Jonctions : écart d'aire des faces de biseau (mm²)", mx["aire"], 1e-4, "biseaux identiques")
    chk("Biseau : angle panneau (face ext./biseau) - demi-dièdre de référence (°)", mx["ang"], 1e-5,
        "angle dans la matière = dièdre/2")
    chk("Biseau : symétrie entre les deux panneaux (°)", mx["sym"], 1e-5, "angles égaux de part et d'autre")
    chk("Biseau : écart à la bissectrice théorique (°)", mx["bis"], 1e-5, "plan de biseau = plan bissecteur")

    # --- sommets du polyèdre : 3 panneaux, sommets intérieurs confondus
    refV = [v.Point for v in ref.Vertexes]
    Qs = {}
    for i, (pi, ext, inte) in appar.items():
        p = pans[pi]
        fi = F[i]
        for v in ext[0].Vertexes:
            pt = v.Point
            r = min(range(len(refV)), key=lambda q: refV[q].distanceToPoint(pt))
            if refV[r].distanceToPoint(pt) > 1e-6:
                continue
            for e in p.Edges:
                a_, b_ = e.Vertexes[0].Point, e.Vertexes[1].Point
                for (x, y) in ((a_, b_), (b_, a_)):
                    if x.distanceToPoint(pt) < 1e-6 and abs(fi["h"] - fi["n"].dot(y) - ep) < 1e-6:
                        Qs.setdefault(r, []).append(y)
    chk("Sommets du polyèdre retrouvés", len(Qs), len(refV), "20 sommets", "==")
    chk("Sommets avec exactement 3 panneaux", sum(1 for v in Qs.values() if len(v) == 3), len(refV),
        "3 panneaux concourent à chaque sommet", "==")
    disp = 0.0
    for v in Qs.values():
        for x, y in itertools.combinations(v, 2):
            disp = max(disp, x.distanceToPoint(y))
    cavV = [v.Point for v in cav.Vertexes]
    vs_cav = max([min(q.distanceToPoint(c) for c in cavV) for v in Qs.values() for q in v] or [1e9])
    chk("Sommets intérieurs : dispersion entre les 3 panneaux (mm)", disp, 1e-6, "pas de jour aux sommets")
    chk("Sommets intérieurs : écart au polyèdre décalé de -ep (mm)", vs_cav, 1e-6,
        "contrôle indépendant (makeOffsetShape)")

    # --- assemblage
    log("    intersections 2 à 2 ...")
    inter_max = 0.0
    for a, b in itertools.combinations(range(12), 2):
        inter_max = max(inter_max, abs(pans[a].common(pans[b]).Volume))
    chk("Intersection volumique maximale entre 2 panneaux (mm³), 66 paires", inter_max, 1e-3,
        "aucune intersection non voulue")
    log("    fusion et bilan de volume ...")
    somme = sum(vols)
    fu = pans[0].multiFuse(pans[1:])
    vfu = sum(s.Volume for s in fu.Solids)
    vcav = sum(s.Volume for s in cav.Solids)
    chk("|V(fusion) - ΣV(panneaux)| (mm³)", abs(vfu - somme), 1e-2, "pas de recouvrement")
    chk("|V(réf) - ΣV(panneaux) - V(cavité décalée)| (mm³)", abs(ref.Volume - somme - vcav), 1e-2,
        "pas de jour : les panneaux remplissent exactement la coque de %g mm" % ep)
    chk("Volume commun cavité ∩ panneaux (mm³)", abs(cav.common(fu).Volume), 1e-3, "panneaux hors de la cavité")
    cut = ref.cut(fu)
    chk("|V(réf - panneaux) - V(cavité)| (mm³)", abs(sum(s.Volume for s in cut.Solids) - vcav), 1e-2,
        "contrôle par soustraction booléenne")
    bb_r = bb_sommets([ref])
    bb_a = bb_sommets(pans)
    dbb = max(abs(x - y) for x, y in zip(bb_r, bb_a))
    chk("Encombrement : écart maximal des 6 bornes (mm)", dbb, 1e-6, "même encombrement que la référence")
    R["details"]["bb_ref"] = [bb_r[1] - bb_r[0], bb_r[3] - bb_r[2], bb_r[5] - bb_r[4]]
    R["details"]["bb_assemblage"] = [bb_a[1] - bb_a[0], bb_a[3] - bb_a[2], bb_a[5] - bb_a[4]]
    R["details"]["somme_volumes"] = somme
    R["details"]["volume_cavite"] = vcav
    R["details"]["volume_fusion"] = vfu
    R["details"]["volume_ref"] = ref.Volume
    R["details"]["volumes"] = vols
    return R


# ---------------------------------------------------------------------------
# 4. Rapport
# ---------------------------------------------------------------------------
def fmtv(v):
    if isinstance(v, bool):
        return "oui" if v else "non"
    if isinstance(v, int):
        return str(v)
    if v != v:
        return "NaN"
    if v == 0:
        return "0"
    if abs(v) < 1e-2:
        return ("%.2e" % v).replace(".", ",")
    return ("%.6f" % v).rstrip("0").rstrip(".").replace(".", ",")


def fr(x, nd=3):
    return (("%." + str(nd) + "f") % x).replace(".", ",")


def ecrire_rapport(chemin, ctx):
    ref, F, A, ep = ctx["ref"], ctx["F"], ctx["A"], ctx["ep"]
    RES = ctx["RES"]
    L = []
    w = L.append
    ver = FreeCAD.Version()
    w("# Rapport de vérification — Beolab 19, 12 panneaux de %s mm à biseaux intérieurs" % fr(ep, 0))
    w("")
    w("Généré le %s par `beolab19_panneaux.py` (FreeCAD %s.%s.%s, OpenCASCADE via Part)." % (
        datetime.datetime.now().strftime("%d/%m/%Y à %H:%M"), ver[0], ver[1], ver[2]))
    w("")
    w("Référence : `%s`" % ctx["step_ref"])
    w("")
    w("## 1. Référence mesurée (STEP sans congés)")
    w("")
    bb = ctx["bb_ref"]
    w("- Solide unique, valide, fermé : %d faces, %d arêtes, %d sommets." % (len(ref.Faces), len(ref.Edges), len(ref.Vertexes)))
    w("- Volume : %s mm³ ; centre de masse : (%s ; %s ; %s) mm." % (
        fr(ref.Volume, 2), fr(ref.CenterOfMass.x, 4), fr(ref.CenterOfMass.y, 4), fr(ref.CenterOfMass.z, 4)))
    w("- Encombrement (coordonnées des sommets) : %s × %s × %s mm (X × Y × Z)." % (fr(bb[0], 4), fr(bb[1], 4), fr(bb[2], 4)))
    w("- Faces : %d pentagones réguliers (côté %s mm), %d pentagones irréguliers identiques (côtés %s mm)." % (
        sum(1 for f in F if f["regulier"]), fr([f for f in F if f["regulier"]][0]["cotes"][0]),
        sum(1 for f in F if not f["regulier"]),
        " ; ".join(fr(x) for x in [f for f in F if not f["regulier"]][0]["cotes"])))
    plan_max = max(abs(f["n"].dot(q) - f["h"]) for f in F for q in f["P"])
    w("- Toutes les faces sont des plans ; écart maximal des sommets à leur plan : %s mm. Normales sortantes vérifiées par sondage dans le solide." % fmtv(plan_max))
    w("")
    w("Familles d'arêtes (chaque arête est partagée par exactement 2 faces) :")
    w("")
    w("| Longueur (mm) | Nombre | Dièdre intérieur (°) |")
    w("|---|---|---|")
    fam = {}
    for e in A:
        fam.setdefault(round(e["L"], 2), []).append(e)
    for k in sorted(fam, reverse=True):
        ds = [e["dih"] for e in fam[k]]
        w("| %s | %d | %s (min %s / max %s) |" % (fr(sum(e["L"] for e in fam[k]) / len(fam[k])), len(fam[k]),
                                                  fr(sum(ds) / len(ds), 5), fr(min(ds), 5), fr(max(ds), 5)))
    w("")
    w("| Face | Type | Aire (mm²) | Normale sortante | Plan n·x = h (mm) |")
    w("|---|---|---|---|---|")
    for f in F:
        w("| F%02d | %s | %s | (%s ; %s ; %s) | %s |" % (f["i"], "régulier" if f["regulier"] else "irrégulier", fr(f["aire"], 2),
                                                      fr(f["n"].x, 6), fr(f["n"].y, 6), fr(f["n"].z, 6), fr(f["h"], 4)))
    w("")
    w("## 2. Méthode")
    w("")
    w("Tout est calculé à partir des sommets et des plans exacts du STEP, sans reconstruction approchée :")
    w("")
    w("1. Plan extérieur de chaque panneau : plan exact de la face de référence ; la matière est du côté de la normale rentrante.")
    w("2. Plan intérieur : plan extérieur décalé de %s mm vers l'intérieur." % fr(ep, 0))
    w("3. Plan de biseau de chaque arête commune (i, j) : plan contenant l'arête et dont la normale est n_i − n_j, c'est-à-dire le plan bissecteur du dièdre. Les deux panneaux voisins reçoivent donc le même plan, avec des orientations opposées.")
    w("4. Sommets extérieurs = sommets du STEP ; sommets intérieurs = intersection exacte (système 3×3) du plan intérieur et des deux plans de biseau voisins. Chaque panneau est un solide fermé à 7 faces planes (2 pentagones + 5 quadrilatères de biseau).")
    w("5. Aux 20 sommets du polyèdre, les trois plans de biseau se coupent suivant la droite équidistante des trois faces : les trois panneaux se rejoignent sans jour et la cavité est le polyèdre décalé de %s mm." % fr(ep, 0))
    w("")
    w("## 3. Angles de biseau et conventions")
    w("")
    det = RES["step"]["details"].get("jonctions", [])
    w("Conventions :")
    w("")
    w("- **Angle depuis la face** : angle, mesuré dans la matière, entre la face extérieure du panneau et sa face de biseau. Il vaut la moitié du dièdre intérieur. C'est l'angle aigu côté face extérieure ; côté face intérieure l'angle du panneau est 180° − cette valeur.")
    w("- **Angle depuis la coupe droite** : angle entre le plan de biseau et le plan perpendiculaire à la face du panneau (coupe droite à 0°). Il vaut 90° − (angle depuis la face). C'est l'inclinaison de la lame par rapport à la verticale quand le panneau est posé à plat sur la table de la machine, sous réserve que la machine suive cette convention.")
    w("- La coupe retire de la matière côté face intérieure : la face extérieure reste la plus grande, avec l'arête vive aiguë.")
    w("")
    w("| Arêtes (mm) | Nombre | Dièdre intérieur (°) | Angle depuis la face (°) | Angle depuis la coupe droite (°) | Largeur de la face de biseau (mm) |")
    w("|---|---|---|---|---|---|")
    for k in sorted(fam, reverse=True):
        js = [d for d in det if round(d["L"], 2) == k]
        if js:
            d0 = js[0]
            w("| %s | %d | %s | %s | %s | %s |" % (fr(d0["L"]), len(js), fr(d0["dih"], 4), fr(d0["th_a"], 4),
                                                   fr(d0["droite"], 4), fr(d0["larg"], 3)))
    w("")
    w("La largeur de la face de biseau (mesurée dans le plan de biseau, perpendiculairement à l'arête) vaut ép / sin(angle depuis la face).")
    w("")
    w("## 4. Les 12 panneaux")
    w("")
    w("Numérotation : Panneau_01 et Panneau_02 sont les deux pentagones réguliers, Panneau_03 à Panneau_12 les pentagones irréguliers (ordre des faces de référence).")
    w("")
    w("| Objet | Face de référence | Type | Volume (mm³) | Côtés extérieurs (mm) | Côtés intérieurs (mm) | Angles depuis la coupe droite par côté (°) | Voisins |")
    w("|---|---|---|---|---|---|---|---|")
    dih = {}
    for e in A:
        dih[(e["a"], e["b"])] = e["dih"]
        dih[(e["b"], e["a"])] = e["dih"]
    for p in ctx["panneaux"]:
        fi = F[p["i"]]
        coupe = [90.0 - dih[(p["i"], j)] / 2.0 for j in fi["nb"]]
        w("| %s | F%02d | %s | %s | %s | %s | %s | %s |" % (
            p["nom"], p["i"], "régulier" if fi["regulier"] else "irrégulier", fr(p["sol"].Volume, 1),
            " ; ".join(fr(x, 2) for x in fi["cotes"]), " ; ".join(fr(x, 2) for x in p["meta"]["cotes_int"]),
            " ; ".join(fr(x, 3) for x in coupe), " ; ".join("%02d" % ctx["num_de"][j] for j in fi["nb"])))
    w("")
    w("Les côtés sont listés dans l'ordre du contour de la face de référence ; le voisin et l'angle de la même position se correspondent.")
    w("")
    w("## 5. Contrôles numériques")
    w("")
    w("Chaque contrôle est exécuté sur trois états du même résultat : le modèle en mémoire avant export, le STEP exporté puis réimporté, le FCStd enregistré puis rouvert.")
    w("")
    w("| Contrôle | Seuil | Mémoire | STEP réimporté | FCStd rouvert | Résultat |")
    w("|---|---|---|---|---|---|")
    noms = []
    for cle in ("memoire", "step", "fcstd"):
        for c in RES[cle]["controles"]:
            if c["nom"] not in noms:
                noms.append(c["nom"])
    tout_ok = True
    for nom in noms:
        cells, oks, seuil = [], [], ""
        for cle in ("memoire", "step", "fcstd"):
            c = [x for x in RES[cle]["controles"] if x["nom"] == nom]
            if c:
                c = c[0]
                cells.append(fmtv(c["val"]))
                oks.append(c["ok"])
                seuil = ("= " if c["mode"] == "==" else "≤ ") + fmtv(c["seuil"])
            else:
                cells.append("—")
                oks.append(False)
        ok = all(oks)
        tout_ok = tout_ok and ok
        w("| %s | %s | %s | %s |" % (nom, seuil, " | ".join(cells), "OK" if ok else "**ÉCHEC**"))
    w("")
    d = RES["step"]["details"]
    if "somme_volumes" in d:
        w("Bilan de volume (STEP réimporté) : V(réf) = %s mm³ ; ΣV(panneaux) = %s mm³ ; V(cavité décalée de %s mm) = %s mm³." % (
            fr(d["volume_ref"], 3), fr(d["somme_volumes"], 3), fr(ep, 0), fr(d["volume_cavite"], 3)))
        w("")
        w("Encombrement : référence %s × %s × %s mm ; assemblage %s × %s × %s mm." % (
            fr(d["bb_ref"][0], 4), fr(d["bb_ref"][1], 4), fr(d["bb_ref"][2], 4),
            fr(d["bb_assemblage"][0], 4), fr(d["bb_assemblage"][1], 4), fr(d["bb_assemblage"][2], 4)))
        w("")
    w("**Verdict global : %s**" % ("tous les contrôles sont satisfaits" if tout_ok else "AU MOINS UN CONTRÔLE EST EN ÉCHEC"))
    w("")
    w("## 6. Les 30 jonctions (STEP réimporté)")
    w("")
    w("| Arête de réf. | Panneaux | Longueur (mm) | Dièdre (°) | Angle depuis la face A / B (°) | Angle depuis la coupe droite (°) | Largeur du biseau (mm) | Coïncidence (mm) |")
    w("|---|---|---|---|---|---|---|---|")
    for dj in det:
        w("| E%02d | %02d / %02d | %s | %s | %s / %s | %s | %s | %s |" % (
            dj["j"], ctx["num_de"][dj["a"]], ctx["num_de"][dj["b"]], fr(dj["L"], 3), fr(dj["dih"], 4),
            fr(dj["th_a"], 4), fr(dj["th_b"], 4), fr(dj["droite"], 4), fr(dj["larg"], 3), fmtv(dj["coinc"])))
    w("")
    w("## 7. Noms des objets")
    w("")
    w("- FCStd : %s" % ", ".join(ctx["labels_fc"]))
    w("- STEP réimporté : %s" % ", ".join(ctx["labels_step"]))
    w("")
    w("## 8. Limites")
    w("")
    w("- Les 30 mm sont une épaisseur nominale : aucune tolérance, aucun jeu de collage, aucun assemblage mécanique (tenons, lamelles, rainures) n'est modélisé.")
    w("- Les angles de biseau sont calculés sur la géométrie exacte ; l'affichage d'une machine peut utiliser une autre référence (voir les conventions du §3). Il faut contrôler la convention de la machine avec une chute avant de couper.")
    w("- Les contrôles volumiques reposent sur les opérations booléennes d'OpenCASCADE ; leurs seuils (§5) sont de l'ordre du bruit numérique de ces opérations, pas une tolérance de fabrication.")
    w("- Ce script ne vérifie pas visuellement le modèle ; l'ouverture dans l'interface graphique de FreeCAD est un contrôle distinct.")
    w("- Les anciens fichiers `beolab19_*panneaux*` du dossier Téléchargements n'ont pas été utilisés ni modifiés.")
    w("")
    with open(chemin, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L))
    return tout_ok


# ---------------------------------------------------------------------------
# 5. Programme principal
# ---------------------------------------------------------------------------
def main():
    t0 = time.time()
    os.makedirs(OUT_DIR, exist_ok=True)
    log("Référence :", STEP_REF)
    ref = charger_reference(STEP_REF)
    F, A = analyser_reference(ref)
    log("Référence : %d faces, %d arêtes, volume %.3f mm3" % (len(F), len(A), ref.Volume))
    cav = ref.makeOffsetShape(-EP, 1e-7, False, False, 0, 2)

    reg = [i for i in range(12) if F[i]["regulier"]]
    ordre = reg + [i for i in range(12) if i not in reg]
    panneaux = []
    num_de = {}
    for num, i in enumerate(ordre, 1):
        sol, meta = construire_panneau(F, i, EP)
        num_de[i] = num
        typ = "regulier" if F[i]["regulier"] else "irregulier"
        panneaux.append({"num": num, "i": i, "sol": sol, "meta": meta, "nom": "Panneau_%02d" % num,
                         "label": "Panneau_%02d_%s_F%02d" % (num, typ, i)})
    log("12 panneaux construits")

    fcstd = os.path.join(OUT_DIR, NOM + ".FCStd")
    step = os.path.join(OUT_DIR, NOM + ".step")
    doc = FreeCAD.newDocument("Beolab19_Panneaux")
    docname = doc.Name
    objs = []
    for p in panneaux:
        o = doc.addObject("Part::Feature", p["nom"])
        o.Label = p["label"]
        o.Shape = p["sol"]
        fi = F[p["i"]]
        coupe = [90.0 - [e["dih"] for e in A if {e["a"], e["b"]} == {p["i"], j}][0] / 2.0 for j in fi["nb"]]
        o.addProperty("App::PropertyString", "FaceReference", "Beolab19", "Face du polyèdre de référence")
        o.FaceReference = "F%02d" % p["i"]
        o.addProperty("App::PropertyString", "BiseauxCoupeDroite", "Beolab19",
                      "Angles de biseau depuis la coupe droite (deg), dans l'ordre du contour de la face")
        o.BiseauxCoupeDroite = " ; ".join("%.4f" % x for x in coupe)
        o.addProperty("App::PropertyLength", "Epaisseur", "Beolab19", "Épaisseur nominale")
        o.Epaisseur = EP
        objs.append(o)
    doc.recompute()
    doc.saveAs(fcstd)
    Import.export(objs, step)
    FreeCAD.closeDocument(docname)
    log("Exporté :", fcstd, "/", step)

    RES = {}
    RES["memoire"] = verifier([p["sol"] for p in panneaux], ref, F, A, EP, cav, "modèle en mémoire")
    shapes_step = Part.read(step).Solids
    RES["step"] = verifier(list(shapes_step), ref, F, A, EP, cav, "STEP réimporté")
    dd = FreeCAD.newDocument("tmp_reimport_step")
    Import.insert(step, dd.Name)
    labels_step = sorted(o.Label for o in dd.Objects if hasattr(o, "Shape") and o.Shape.ShapeType == "Solid")
    FreeCAD.closeDocument(dd.Name)
    d2 = FreeCAD.openDocument(fcstd)
    objs2 = [o for o in d2.Objects if hasattr(o, "Shape") and o.Shape.Solids]
    shapes_fc = [o.Shape.Solids[0] for o in objs2]
    labels_fc = sorted(o.Label for o in objs2)
    RES["fcstd"] = verifier(shapes_fc, ref, F, A, EP, cav, "FCStd rouvert")
    FreeCAD.closeDocument(d2.Name)

    bbr = bb_sommets([ref])
    ctx = {"ref": ref, "F": F, "A": A, "ep": EP, "RES": RES, "panneaux": panneaux, "num_de": num_de,
           "labels_fc": labels_fc, "labels_step": labels_step, "step_ref": STEP_REF,
           "bb_ref": [bbr[1] - bbr[0], bbr[3] - bbr[2], bbr[5] - bbr[4]]}
    rapport = os.path.join(OUT_DIR, "rapport_verification.md")
    tout_ok = ecrire_rapport(rapport, ctx)
    brut = {k: {"controles": v["controles"], "details": v["details"]} for k, v in RES.items()}
    with open(os.path.join(OUT_DIR, "resultats_verification.json"), "w", encoding="utf-8") as fh:
        json.dump(brut, fh, indent=1, ensure_ascii=False, default=str)

    log("")
    for k, v in RES.items():
        ko = [c for c in v["controles"] if not c["ok"]]
        log("[%s] %d contrôles, %d en échec" % (k, len(v["controles"]), len(ko)))
        for c in ko:
            log("   ECHEC :", c["nom"], "=", c["val"], "(seuil", c["seuil"], ")")
    log("Rapport :", rapport)
    log("VERDICT GLOBAL :", "OK" if tout_ok else "ECHEC", "en %.1f s" % (time.time() - t0))
    return tout_ok


if not os.environ.get("BEOLAB_NO_AUTORUN"):
    main()
