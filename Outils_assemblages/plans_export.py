# -*- coding: utf-8 -*-
"""Données des feuilles de traçage, prises sur les solides du modèle : contours des faces à tracer, cotes, statuts, perspective."""
import json, math, os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import FreeCAD as App, Part, TechDraw
from FreeCAD import Vector as V
import construire_kawai as KW, construire_kanawa as KN, construire_queues as Q
SORTIE = os.environ.get('RENDU', os.path.join(ICI, 'rendu')); os.makedirs(SORTIE, exist_ok=True)


def contour(w): return [[round(v.X, 5), round(v.Y, 5), round(v.Z, 5)] for v in w.OrderedVertexes]
def faces_du_plan(s, n, d, limite=None):
    """contours des faces de s portées par le plan n.p = d (normale sortante n)"""
    r = []
    for f in s.Faces:
        m = f.normalAt(*[sum(f.ParameterRange[2 * i:2 * i + 2]) / 2 for i in (0, 1)])
        if (m - V(*n)).Length < 1e-6 and abs(f.CenterOfMass.dot(V(*n)) - d) < 1e-6: r.append([contour(w) for w in f.Wires])
    return r


def perspective(formes, direction=(-1, -1.15, .8)):
    """arêtes vues (parties cachées ôtées) de plusieurs solides ; renvoie des segments 2D"""
    c = Part.Compound(formes); r = TechDraw.projectEx(c, V(*direction)); out = []
    z = max((q.Point for x in TechDraw.projectEx(Part.makeLine(V(0, 0, 0), V(0, 0, 100)), V(*direction)) if not x.isNull() for q in x.Vertexes), key=lambda q: q.Length)      # où tombe la verticale
    t = math.pi / 2 - math.atan2(z.y, z.x); ct, st = math.cos(t), math.sin(t); tourne = lambda q: (round(q.x * ct - q.y * st, 4), round(q.x * st + q.y * ct, 4))
    for i in (0, 1, 2, 3, 4):
        try: E = r[i].Edges
        except Exception: continue
        for e in E:
            if e.Length > 1e-6: a, b = e.Vertexes[0].Point, e.Vertexes[-1].Point; out.append([*tourne(a), *tourne(b)])
    return out


def cotes(d, params):
    s = d.Cotes; r = {}
    for al, lib, u, *_ in params:
        c = s.getCellFromAlias(al); q = c[1:]; r[al] = dict(lib=lib, val=float(s.get(c)), unite=u, statut=str(s.get('E' + q)))
    return r


def calculs(d, nom):
    s = d.getObject(nom); r = {}
    for l in range(1, 160):
        a = s.getAlias('B%d' % l)
        if a:
            try: r[a] = [float(s.get(a)), str(s.get('A%d' % l))]
            except Exception: pass
    return r


def place(f, m): g = f.copy(); g.Placement = m.multiply(g.Placement); return g


J = {}
d = KW.construire(); J['kawai'] = []
for k, mo in enumerate(KW.MODELES):
    d.Reglages.Modele = k; d.Affichage.Eclatement = 100; d.recompute(); a = d.Piece.Shape; c = float(d.Cotes.cote)
    J['kawai'].append(dict(nom=mo['nom'], source=mo['source'], video=mo['video'], cotes=cotes(d, KW.PARAMS), tracage=calculs(d, 'Tracage'), faces=dict(avant=faces_du_plan(a, (0, -1, 0), 0), dessus=faces_du_plan(a, (0, 0, 1), c), arriere=faces_du_plan(a, (0, 1, 0), c), dessous=faces_du_plan(a, (0, 0, -1), 0), bout=faces_du_plan(a, (1, 0, 0), c)),
        vue=perspective([place(a, d.Piece_A.Placement), place(a, d.Piece_B.Placement)], (1, -1.6, .9))))
d = KN.construire(); J['kanawa'] = []
for k, mo in enumerate(KN.MODELES):
    d.Reglages.Modele = k; d.Affichage.Eclatement = 80; d.recompute(); a, b, c = KN.formes(d); H, W = float(d.Cotes.hauteur), float(d.Cotes.largeur)
    J['kanawa'].append(dict(nom=mo['nom'], source=mo['source'], video=mo['video'], cotes=cotes(d, KN.PARAMS), calculs=calculs(d, 'Calculs'), tracage=calculs(d, 'Tracage'), option={p[0]: float(getattr(d.Option, p[0])) for p in KN.PARAMS2}, depasse=float(d.Cotes.depasse),
        faces=dict(dessus=faces_du_plan(a, (0, 0, 1), H), cote=faces_du_plan(a, (0, -1, 0), W / 2), dos=faces_du_plan(a, (0, 1, 0), W / 2)), vue=perspective([place(a, d.Piece_A.Placement), place(a, d.Piece_B.Placement), place(d.Cle_solide.Shape, d.Cle.Placement)], (-.8, -1.2, .95))))
for nom, f, modeles in (('nejire', Q.nejire, Q.NEJIRE), ('sunrise', Q.sunrise, Q.SUNRISE)):
    d = f(); J[nom] = []
    for k, mo in enumerate(modeles):
        d.Reglages.Modele = k; d.Affichage.Eclatement = 100; d.recompute(); a, b = Q.formes(d); T = float(d.Cotes.epaisseur)
        J[nom].append(dict(nom=mo['nom'], source=mo['source'], video=mo['video'], statut_q=mo['statut_q'], cotes=cotes(d, Q.PARAMS + Q.AUTRES), tracage=calculs(d, 'Tracage'), queues=mo['queues'],
            faces=dict(A_ext=faces_du_plan(a, (0, -1, 0), 0), A_bout=faces_du_plan(a, (-1, 0, 0), 0), A_int=faces_du_plan(a, (0, 1, 0), T), B_ext=faces_du_plan(b, (-1, 0, 0), 0), B_bout=faces_du_plan(b, (0, -1, 0), 0), B_int=faces_du_plan(b, (1, 0, 0), T)),
            vue=perspective([place(a, d.Piece_A.Placement), place(b, d.Piece_B.Placement)], (-1, -1, .55))))
json.dump(J, open(os.path.join(SORTIE, 'plans.json'), 'w'), ensure_ascii=False)
for q in J: print(q, [(len(m['vue']), {k: len(v) for k, v in m['faces'].items()}) for m in J[q]])
