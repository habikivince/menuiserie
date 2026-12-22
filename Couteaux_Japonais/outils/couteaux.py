# -*- coding: utf-8 -*-
"""Lame de santoku (sans manche) - a executer dans FreeCAD.
X = longueur (pointe vers +X), Y = epaisseur, Z = hauteur (dos en haut). mm.
Modifier les parametres ci-dessous puis relancer le script."""
import math
import FreeCAD as App, Part, Sketcher
from FreeCAD import Vector as V

ANGLE = 15.0        # biseau de coupe, par face (degres)
DERRIERE_FIL = 0.30 # epaisseur totale juste au-dessus du biseau
# Epaisseur au niveau du dos droit : (position X relative 0=talon 1=pointe, epaisseur)
EPAISSEUR = [(0.0, 3.0), (0.5, 2.2), (1.0, 1.6)]

def arc(a, m, b):
    return Part.ArcOfCircle(V(a[0],0,a[1]), V(m[0],0,m[1]), V(b[0],0,b[1]))
def seg(a, b):
    return Part.LineSegment(V(a[0],0,a[1]), V(b[0],0,b[1]))
def cercle(p):          # cercle par 3 points -> (cx, cz, r)
    c = arc(*p); return c.Center.x, c.Center.z, c.Radius

def santoku():
    """Cotes lues dans SANTOKU.3dm (points des arcs Rhino)."""
    H = 45.69026
    dos = [arc((169.98814,19.69515),(161.52813,28.26919),(151.8558,35.44778)),
           arc((151.8558,35.44778),(143.13699,40.12522),(133.76176,43.2877)),
           arc((133.76176,43.2877),(123.07133,45.03633),(112.25858,H))]
    f1 = ((9.38178,0.01341),(66.3017,2.7679),(123.00345,8.45777))
    f2 = ((123.00345,8.45777),(146.78476,12.86829),(169.98814,19.69515))
    c1, c2 = cercle(f1), cercle(f2)
    def fil(x):
        c = c1 if x <= 123.00345 else c2
        return c[1] - math.sqrt(c[2]**2 - (x-c[0])**2)
    return dict(nom="Santoku", H=H, talon=(9.38178,0.01341), pointe=(169.98814,19.69515),
                dos=dos, dos_droit=112.25858, fil=fil, arcs_fil=[arc(*f1), arc(*f2)])

def cote_manche(L):
    """Soie + mentonniere : du bout du dos jusqu'au sommet du talon."""
    H = L["H"]; d = H-45.69026; t = L["talon"]
    q = lambda x, z: (x, z+d)
    A, B, C = q(0.29092,31.92253), q(6.12128,29.35013), q(9.39443,23.97201)
    D = q(10.00121,20.97667)
    return [seg((L["dos_droit"],H),(-54.0,H)), seg((-54.0,H),q(-54.0,31.92253)),
            seg(q(-54.0,31.92253),A), arc(A,q(3.41169,31.10229),B),
            arc(B,q(8.05476,26.84177),C), arc(C,q(9.8646,22.50812),D), seg(D,t)]

def enveloppe(L):
    """Volume borne par le fil, les biseaux et les deux emoutures planes."""
    H, fil = L["H"], L["fil"]; xa, xb = L["talon"][0], L["pointe"][0]
    h = (DERRIERE_FIL/2)/math.tan(math.radians(ANGLE)); haut = H+3.0
    (_, e0), (_, e1), (_, e2) = EPAISSEUR
    def ep(x):          # parabole par les 3 valeurs, constante sur la soie
        u = max(0.0, (x-xa)/(xb-xa))
        return e0 + (4*e1-3*e0-e2)*u + (2*e0+2*e2-4*e1)*u*u
    n = 60; X = [-60.0 + i*(xb+4+60.0)/n for i in range(n+1)]
    par = [x+60.0 for x in X]
    def courbe(f):
        c = Part.BSplineCurve(); c.interpolate(Points=[f(x) for x in X], Parameters=par)
        return c.toShape()
    def flanc(s):
        def sommet(x):  # droite epaule->dos prolongee jusqu'a 'haut'
            ze = fil(x)+h; y = DERRIERE_FIL/2+(ep(x)/2-DERRIERE_FIL/2)*(haut-ze)/(H-ze)
            return V(x, s*y, haut)
        return courbe(lambda x: V(x, s*DERRIERE_FIL/2, fil(x)+h)), courbe(sommet)
    f = courbe(lambda x: V(x, 0, fil(x)))
    (eg, tg), (ed, td) = flanc(1), flanc(-1)
    F = [Part.makeRuledSurface(a, b) for a, b in ((f,eg),(eg,tg),(f,ed),(ed,td),(tg,td))]
    for k in (0, 1):
        P = [c.Vertexes[k].Point for c in (f, eg, tg, td, ed)]
        F.append(Part.Face(Part.makePolygon(P+[P[0]])))
    sh = Part.Shell(F); sh.sewShape()
    s = Part.Solid(sh)
    if s.Volume < 0: s.reverse()
    return s

def lame(L):
    # Le contour deborde sous le fil : c'est l'enveloppe qui definit le tranchant.
    a, b = L["talon"], L["pointe"]
    g = [c.toShape() for c in L["dos"]] + [c.toShape() for c in cote_manche(L)]
    dernier = cote_manche(L)[-1]; u = dernier.EndPoint-dernier.StartPoint; u.normalize()
    ta = V(a[0],0,a[1]); tb = ta + u*8
    arc0 = L["dos"][0]; t = arc0.tangent(arc0.FirstParameter)[0]   # tangente du dos a la pointe
    if t.x < 0: t = t*-1
    pb = V(b[0],0,b[1]); pc = pb + t*3
    bas = V(pc.x,0,-9)
    g += [Part.makeLine(ta,tb), Part.makeLine(tb,V(tb.x,0,-9)), Part.makeLine(V(tb.x,0,-9),bas),
          Part.makeLine(bas,pc), Part.makeLine(pc,pb)]
    w = Part.Wire(Part.__sortEdges__(g))
    face = Part.Face(w); vol = face.extrude(V(0,20,0)); vol.translate(V(0,-10,0))
    r = vol.common(enveloppe(L)).removeSplitter()
    return r.Solids[0] if len(r.Solids) == 1 else r

def esquisse(doc, L):
    sk = doc.addObject("Sketcher::SketchObject", "Profil_"+L["nom"])
    sk.Placement = App.Placement(V(0,0,0), App.Rotation(V(1,0,0), 90))   # plan XZ
    geo = cote_manche(L)+L["arcs_fil"]+L["dos"]
    pl = lambda v: V(v.x, v.z, 0)
    out = []
    for c in geo:
        if isinstance(c, Part.LineSegment):
            out.append(Part.LineSegment(pl(c.StartPoint), pl(c.EndPoint)))
        else:
            m = c.value((c.FirstParameter+c.LastParameter)/2)
            out.append(Part.ArcOfCircle(pl(c.StartPoint), pl(m), pl(c.EndPoint)))
    sk.addGeometry(out, False)
    k = [Sketcher.Constraint("Block", i) for i in range(len(out))]
    sk.addConstraint(k); return sk

def construire():
    lots = [(L, lame(L)) for L in (santoku(),)]
    doc = App.newDocument("Lame_Santoku")
    objs = []
    for i, (L, s) in enumerate(lots):
        dz = i*75.0
        o = doc.addObject("Part::Feature", "Lame_"+L["nom"]); o.Shape = s
        o.Placement.Base = V(0,0,dz)
        o.addProperty("App::PropertyString","Notes","Lame")
        o.Notes = "talon-pointe %.1f mm ; hauteur talon %.1f mm ; dos %.1f/%.1f/%.1f mm ; biseau %g deg par face" % (
            math.dist(L["talon"],L["pointe"]), L["H"]-L["talon"][1], *[e for _, e in EPAISSEUR], ANGLE)
        sk = esquisse(doc, L); sk.Placement.Base = V(0,0,dz)
        if App.GuiUp:
            o.ViewObject.ShapeColor = (0.72,0.74,0.77); o.ViewObject.DisplayMode = "Flat Lines"
            sk.ViewObject.Visibility = False
        objs.append((L, o))
    doc.recompute()
    return doc, objs

if __name__ == "__main__":
    construire()
