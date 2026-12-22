# -*- coding: utf-8 -*-
"""Oloide en tole de cuivre - modele FreeCAD regenerable.
Source : https://www.youtube.com/watch?v=GpLX3EP1UzI
Geometrie : deux cercles de rayon R, plans perpendiculaires, chacun passant par
le centre de l'autre (Dirnboeck & Stachel, "The Development of the Oloid", 1997).
Usage : modifier rayon / epaisseur / surcote dans la feuille Params, puis relancer ce script
dans FreeCAD, le document Oloide_Cuivre etant ouvert."""
import os
import numpy as np
import FreeCAD as App, Part
V = App.Vector
DOSSIER = globals().get("DOSSIER") or os.path.dirname(os.path.abspath(__file__))
NOM = "Oloide_Cuivre"
DEF = [("rayon", 35.0, "Rayon des deux cercles (mm) [MESURE sur la video : 35,1 +- 0,4 au reglet, 6:06]"),
       ("epaisseur", 0.8, "Epaisseur de la tole (mm) [LU a l'ecran a 1:14]"),
       ("surcote", 0.3, "Surcote de decoupe (mm) [DIT a 2:14 : environ 0,3 mm a l'exterieur du trait]")]
T = 2*np.pi/3

def quart(u):
    """Generatrices du quart x>=0, z>=0 ; u de 0 a pi/2, t = T sin u."""
    t = T*np.sin(u); c = np.cos(t); o = 0*t
    A = np.stack([np.sin(t), -.5-c, o], 1)
    B = np.stack([o, .5-c/(1+c), np.sqrt(np.clip(1+2*c, 0, None))/(1+c)], 1)
    A[np.abs(A) < 1e-7] = 0; B[np.abs(B) < 1e-7] = 0   # sommets exactement confondus
    # normale sortante du plan tangent : contient AB et la tangente au cercle A
    tg = np.stack([c, np.sin(t), o], 1)
    n = np.cross(tg, B-A); n /= np.linalg.norm(n, axis=1)[:, None]
    n *= np.sign(np.sum(n*A, 1))[:, None]
    return A, B, n

def quart_interieur(u, d):
    """Generatrices decalees de d vers l'interieur, coupees par z=0 et x=0."""
    h = 1e-4
    uu = np.clip(u, h, np.pi/2-h)
    A, B, n = quart(uu); P = A-d*n; D = B-A
    Ai = P-D*(P[:, 2]/D[:, 2])[:, None]
    Bi = P-D*(P[:, 0]/D[:, 0])[:, None]
    Ai[:, 2] = 0; Bi[:, 0] = 0
    Ai[0, 0] = 0; Bi[-1, 2] = 0
    return Ai, Bi

def spl(P, par=None):
    c = Part.BSplineCurve(); pts = [V(*map(float, p)) for p in P]
    if par is None: c.interpolate(Points=pts)
    else: c.interpolate(Points=pts, Parameters=[float(x) for x in par])
    return c

def solide(A, B, u):
    faces = []
    for sx in (1, -1):
        for sz in (1, -1):
            k = np.array([sx, 1, sz])
            faces.append(Part.makeRuledSurface(spl(A*k, u).toShape(), spl(B*k, u).toShape()))
    sh = Part.makeShell(faces); sh.sewShape(1e-4)
    sh = sh.Shells[0] if sh.Shells else sh
    s = Part.Solid(sh)
    if s.Volume < 0: s.reverse()
    assert s.isValid() and s.isClosed(), 'solide non ferme'
    return s

def developpe(n=2401):
    """Deroulement numerique (rayon 1). Rend les bords a (cercle A) et b (cercle B)."""
    u = np.linspace(-np.pi/2, np.pi/2, n)
    t = T*np.sin(u); c = np.cos(t)
    A = np.stack([np.sin(t), -.5-c, 0*t], 1)
    B = np.stack([0*t, .5-c/(1+c), np.sqrt(np.clip(1+2*c, 0, None))/(1+c)], 1)
    a = [np.zeros(2)]; b = [np.array([0, np.linalg.norm(B[0]-A[0])])]
    N = lambda x: float(np.sqrt(x@x))
    def place(p, q, dp, dq):
        d = N(q-p); x = (dp*dp-dq*dq+d*d)/(2*d); h = max(dp*dp-x*x, 0)**.5; e = (q-p)/d
        return p+x*e-h*np.array([-e[1], e[0]])
    for i in range(n-1):
        a1 = place(a[-1], b[-1], N(A[i+1]-A[i]), N(A[i+1]-B[i]))
        b.append(place(a1, b[-1], N(B[i+1]-A[i+1]), N(B[i+1]-B[i]))); a.append(a1)
    a, b = np.array(a), np.array(b); L = a[-1, 0]
    m = lambda P: np.vstack([P, (P[:-1]*[-1, 1]+[2*L, 0])[::-1]])   # 2e moitie par symetrie
    return m(a), m(b), L, n

def contour_surcote(a, b, L, n, R, d):
    """Contour decale de d vers l'exterieur ; les fentes sont fermees sur leur axe."""
    def dec(P, s):
        t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]+1e-30
        return P+s*d*np.stack([-t[:, 1], t[:, 0]], 1)
    k = (n-1)//2
    a1 = dec(a[:n]*R, -1); a1 = a1[(a1[:, 0] <= L*R)]
    b1 = dec(b[:k+1]*R, 1); b1 = b1[b1[:, 0] <= b[k, 0]*R]
    b1 = np.vstack([[-d, b[0, 1]*R+d], b1])
    ax = b[k, 0]*R
    b2 = (b1*[-1, 1]+[2*ax, 0])[::-1]; b2 = b2[b2[:, 0] <= L*R]
    bas = np.vstack([a1, (a1*[-1, 1]+[2*L*R, 0])[::-1]])
    haut = np.vstack([b1, b2]); haut = np.vstack([haut, (haut*[-1, 1]+[2*L*R, 0])[::-1]])
    return np.vstack([bas, haut[::-1]])

def ecrire_dxf(f, couches):
    o = ["0", "SECTION", "2", "HEADER", "9", "$INSUNITS", "70", "4", "0", "ENDSEC", "0", "SECTION", "2", "ENTITIES"]
    for nom, P, ferme in couches:
        o += ["0", "POLYLINE", "8", nom, "66", "1", "70", "1" if ferme else "0", "10", "0", "20", "0", "30", "0"]
        for x, y in P: o += ["0", "VERTEX", "8", nom, "10", "%.5f" % x, "20", "%.5f" % y, "30", "0"]
        o += ["0", "SEQEND"]
    open(f, "w").write("\n".join(o+["0", "ENDSEC", "0", "EOF", ""]))

def ecrire_pdf(f, exact, coupe, lignes, R, e, d):
    mm = 72/25.4; W, H = 297, 210
    lo = coupe.min(0); hi = coupe.max(0); off = np.array([(W-hi[0]-lo[0])/2, (H-hi[1]-lo[1])/2+4])
    def ch(P, ferme): 
        q = (P+off)*mm
        return " ".join(["%.3f %.3f %s" % (x, y, "l" if i else "m") for i, (x, y) in enumerate(q)])+(" h S" if ferme else " S")
    s = ["0.2 w 1 0 0 RG", ch(coupe, True), "0 0 0 RG", ch(exact, True), "0.2 0.3 0.9 RG [4 3] 0 d"]
    s += [ch(np.array(l), False) for l in lignes]+["[] 0 d 0 0 0 RG 0.4 w"]
    s += ["%.3f %.3f m %.3f %.3f l S" % tuple(np.array(z)*mm) for z in ((20, 15, 120, 15), (20, 13, 20, 17), (120, 13, 120, 17))]
    def tx(x, y, t, c=9): s.append("BT /F1 %d Tf %.2f %.2f Td (%s) Tj ET" % (c, x*mm, y*mm, t.replace("(", "\\(").replace(")", "\\)")))
    tx(125, 14, "100 mm : a verifier au reglet (imprimer a 100 %, sans ajustement a la page)")
    tx(20, 196, "Oloide R = %g mm - gabarit de decoupe 1:1 - tole de cuivre %g mm" % (R, e), 13)
    tx(20, 189, "Noir : contour exact. Rouge : trait de scie, surcote %g mm a limer. Bleu pointille : generatrices reliant les fonds de fente." % d)
    st = "\n".join(s).encode("latin-1")
    obj = [b"<</Type/Catalog/Pages 2 0 R>>", b"<</Type/Pages/Kids[3 0 R]/Count 1>>",
           ("<</Type/Page/Parent 2 0 R/MediaBox[0 0 %.3f %.3f]/Contents 4 0 R/Resources<</Font<</F1 5 0 R>>>>>>" % (W*mm, H*mm)).encode(),
           b"<</Length %d>>stream\n" % len(st)+st+b"\nendstream", b"<</Type/Font/Subtype/Type1/BaseFont/Helvetica>>"]
    out = b"%PDF-1.4\n"; pos = []
    for i, x in enumerate(obj): pos.append(len(out)); out += b"%d 0 obj\n" % (i+1)+x+b"\nendobj\n"
    xr = len(out); out += b"xref\n0 6\n0000000000 65535 f \n"+b"".join(b"%010d 00000 n \n" % p for p in pos)
    open(f, "wb").write(out+b"trailer<</Size 6/Root 1 0 R>>\nstartxref\n%d\n%%%%EOF" % xr)

def construire():
    doc = App.listDocuments().get(NOM) or App.newDocument(NOM)
    sp = doc.getObject("Params")
    if sp is None:
        sp = doc.addObject("Spreadsheet::Sheet", "Params")
        for j, h in enumerate(("Parametre", "Valeur", "Origine")): sp.set("ABC"[j]+"1", h)
        for i, (nom, v, txt) in enumerate(DEF, 2):
            sp.set("A%d" % i, nom); sp.set("B%d" % i, str(v)); sp.set("C%d" % i, txt); sp.setAlias("B%d" % i, nom)
        doc.recompute()
    R, e, d = (float(sp.get(k)) for k in ("rayon", "epaisseur", "surcote"))
    u = np.linspace(0, np.pi/2, 41)
    A, B, _ = quart(u); ext = solide(A*R, B*R, u)
    Ai, Bi = quart_interieur(u, e/R); inte = solide(Ai*R, Bi*R, u)
    coque = ext.cut(inte)
    a, b, L, n = developpe(); k = (n-1)//2; a, b = a*R, b*R
    x = b[k, 0]
    pas = 30
    def bord(P): 
        idx = list(range(0, len(P), pas)); idx += [len(P)-1] if idx[-1] != len(P)-1 else []
        return spl([(p[0], p[1], 0) for p in P[idx]])
    m = 2*(n-1)
    cr = [bord(a[:n]), bord(a[n-1:]), bord(b[:k+1]), bord(b[k:n]), bord(b[n-1:n+k]), bord(b[n-1+k:])]
    ar = [c.toShape() for c in cr]
    ar += [Part.makeLine(V(*a[0], 0), V(*b[0], 0)), Part.makeLine(V(*a[m], 0), V(*b[m], 0))]
    fil = Part.Wire(Part.__sortEdges__(ar)); flan = Part.Face(fil).extrude(V(0, 0, e))
    ig = [k, n-1, n-1+k]
    lignes = [((a[i][0], a[i][1]), (b[i][0], b[i][1])) for i in ig]
    exact = np.vstack([a[::8], b[::-1][::8]])
    coupe = contour_surcote(a/R, b/R, L, n, R, d)
    traits = Part.makeCompound([Part.makeLine(V(*p, e), V(*q, e)) for p, q in lignes])
    trait_coupe = Part.makePolygon([V(*p, 0) for p in coupe[::6]]+[V(*coupe[0], 0)])
    dep = App.Placement(V(-L*R, -4.6*R, 0), App.Rotation())
    c1 = Part.Wire(Part.makeCircle(R, V(0, -R/2, 0))); c2 = Part.Wire(Part.makeCircle(R, V(0, R/2, 0), V(1, 0, 0)))
    ob = {}
    for nom, lab, s, pl in (("Coque", "Coque cuivre (creuse)", coque, None), ("Plein", "Oloide plein", ext, App.Placement(V(3.2*R, 0, 0), App.Rotation())),
                        ("Cercles", "Cercles generateurs", Part.makeCompound([c1, c2]), None),
                        ("Flan", "Tole a plat", flan, dep), ("Generatrices", "Generatrices reperes", traits, dep), ("TraitScie", "Trait de scie (surcote)", trait_coupe, dep)):
        o = doc.getObject(nom) or doc.addObject("Part::Feature", nom)
        o.Label = lab; o.Shape = s
        if pl: o.Placement = pl
        ob[nom] = o
    doc.recompute()
    if App.GuiUp:
        for nom in ("Coque", "Plein", "Flan"):
            v = ob[nom].ViewObject; v.ShapeColor = (.78, .43, .28); v.LineColor = (.3, .13, .08); v.LineWidth = 1.5; v.Deviation = .05
        ob["Generatrices"].ViewObject.LineColor = (.1, .2, .8); ob["TraitScie"].ViewObject.LineColor = (.9, .0, .0)
        ob["Cercles"].ViewObject.LineColor = (.1, .2, .8); ob["Cercles"].ViewObject.Visibility = False
    ecrire_dxf(os.path.join(DOSSIER, "Oloide_developpe.dxf"), [("CONTOUR_EXACT", exact, True), ("TRAIT_DE_SCIE", coupe, True)]+[("GENERATRICES", np.array(l), False) for l in lignes])
    ecrire_pdf(os.path.join(DOSSIER, "Oloide_gabarit_1-1_A4.pdf"), exact, coupe, lignes, R, e, d)
    ext.exportStep(os.path.join(DOSSIER, "Oloide_plein.step")); coque.exportStep(os.path.join(DOSSIER, "Oloide_coque_0.8.step"))
    import MeshPart
    MeshPart.meshFromShape(Shape=ext, LinearDeflection=.02, AngularDeflection=.1).write(os.path.join(DOSSIER, "Oloide_plein.stl"))
    doc.saveAs(os.path.join(DOSSIER, NOM+".FCStd"))
    # controles
    print("valides", ext.isValid(), inte.isValid(), coque.isValid(), flan.isValid(), "solides coque", len(coque.Solids), "coquilles", len(coque.Shells))
    print("volume/R3 %.6f (theorie 3.052418)  aire/R2 %.6f (theorie 12.566371)" % (ext.Volume/R**3, ext.Area/R**2))
    bb = ext.BoundBox; print("encombrement", bb.XLength, bb.YLength, bb.ZLength, "tole", flan.BoundBox.XLength, flan.BoundBox.YLength, "aire tole", flan.Volume/e, "aire oloide", ext.Area)
    print("masse coque g", coque.Volume*8.96e-3, "ferme", ext.isClosed())
    # epaisseur mesuree en des points de la face interieure
    mini, maxi = 9, 0
    for f in inte.Faces:
        p = f.ParameterRange
        for i in (.1, .3, .5, .7, .9):
            for j in (.2, .5, .8):
                q = f.valueAt(p[0]+i*(p[1]-p[0]), p[2]+j*(p[3]-p[2])); z = min(g.distToShape(Part.Vertex(q))[0] for g in ext.Faces); mini = min(mini, z); maxi = max(maxi, z)
    print("epaisseur min/max", mini, maxi)

construire()
