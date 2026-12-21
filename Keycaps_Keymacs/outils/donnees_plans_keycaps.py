# -*- coding: utf-8 -*-
"""Exporte pour le tracé des plans (plans_keycaps.py) : sections XZ et YZ des 4 touches maîtresses (lues dans les STEP),
et contour du dessus. Sortie : Keycaps_Keymacs/_analyse/donnees_plans.json
Exécution (sans interface) : exec(open('/home/vincent/Menuiserie/Keycaps_Keymacs/outils/donnees_plans_keycaps.py', encoding='utf-8').read())"""
import json, os
import Part
from FreeCAD import Vector

BASE = '/home/vincent/Menuiserie/Keycaps_Keymacs'
out = {}


def polylines(wires, plan):
    """Une polyligne fermée par fil : les arêtes sont chaînées par extrémités communes (tolérance 1e-3 mm)."""
    res = []
    for w in wires:
        segs = []
        for e in w.Edges:
            d = e.discretize(Deflection=0.02)
            segs.append(list(d))
        chaine = list(segs.pop(0))
        if segs:
            autres = [q for sg in segs for q in (sg[0], sg[-1])]
            if min((chaine[0] - q).Length for q in autres) < min((chaine[-1] - q).Length for q in autres):
                chaine.reverse()
        while segs:
            fin = chaine[-1]
            k, rev, best = None, False, 1e9
            for j, sg in enumerate(segs):
                for r_, ext in ((False, sg[0]), (True, sg[-1])):
                    dd = (ext - fin).Length
                    if dd < best:
                        best, k, rev = dd, j, r_
            sg = segs.pop(k)
            if rev:
                sg = list(reversed(sg))
            chaine += sg[1:] if best < 1e-3 else sg
        if plan == 'YZ':
            res.append([[round(p.y, 4), round(p.z, 4)] for p in chaine])
        else:
            res.append([[round(p.x, 4), round(p.z, 4)] for p in chaine])
    return res


for sc in ('R2', 'R3', 'R4', 'Pouce'):
    s = Part.read(BASE + '/STEP/Keycap_%s_sans_legende.step' % sc)
    bb = s.BoundBox
    out[sc] = dict(
        YZ=polylines(s.slice(Vector(1, 0, 0), 0.0), 'YZ'),
        XZ=polylines(s.slice(Vector(0, 1, 0), 0.0), 'XZ'),
        bbox=[bb.XMin, bb.XMax, bb.YMin, bb.YMax, bb.ZMin, bb.ZMax],
        volume=s.Volume)
os.makedirs(BASE + '/_analyse', exist_ok=True)
json.dump(out, open(BASE + '/_analyse/donnees_plans.json', 'w'), ensure_ascii=False)
print({k: (len(v['YZ']), len(v['XZ']), [round(x, 2) for x in v['bbox']]) for k, v in out.items()})
