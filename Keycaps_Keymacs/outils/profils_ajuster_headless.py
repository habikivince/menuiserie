# -*- coding: utf-8 -*-
"""Cherche, pour le profil XDA puis DSA, les deux hauteurs de sections intermédiaires qui collent le mieux au galbe mesuré
sur les modèles de référence (largeur extérieure en fonction de la hauteur). Résultat dans _analyse/profils_ajustement.json."""
import json, itertools, time
import FreeCAD as App
from FreeCAD import Vector
BASE = '/home/vincent/Menuiserie/Keycaps_Keymacs'
src = open(BASE + '/outils/generer_keycaps.py', encoding='utf-8').read()
# largeurs extérieures EXACTES : coupes horizontales du maillage de référence (STL) à chaque hauteur (30/10/2026)
REF = {
 'XDA': dict(z=[0.5, 1, 1.5, 2, 3, 4, 5, 6, 7, 7.5, 8, 8.5, 9, 9.4], w=[18.38, 18.434, 18.461, 18.46, 18.373, 18.176, 17.853, 17.399, 16.803, 16.447, 16.055, 15.621, 15.139, 14.72]),
 'DSA': dict(z=[0.5, 1, 1.5, 2, 3, 4, 5, 6, 7, 7.5, 7.7], w=[18.2, 18.2, 18.153, 18.033, 17.627, 17.023, 16.221, 15.192, 13.885, 13.097, 12.661]),
}
import numpy as np
out = {}
for prof in ('XDA', 'DSA'):
    g = {'ONLY_KEYS': [3], 'NO_SAVE': True, 'PROFIL': prof, 'CSV_IN_OVERRIDE': BASE + '/entrees/touches_courantes.csv'}
    import io, contextlib
    with contextlib.redirect_stdout(io.StringIO()):
        exec(src, g)
    P = g['P']; ref = REF[prof]
    TW0 = P['top_w']
    zr, wr = np.array(ref['z']), np.array(ref['w'])
    h = P['h_R2']
    cands = [z for z in ref['z'] if 1.5 <= z <= h - 1.2]
    best = []
    for z1, z2 in itertools.combinations(cands, 2):
        if z2 - z1 < 1.0:
            continue
        for top_w in [TW0 + d for d in (-0.8, -0.6, -0.4, -0.2, 0.0, 0.2)]:
            P['top_w'] = top_w; P['top_d'] = top_w
            P['mid1_z'] = z1 / h; P['mid1_w'] = P['mid1_d'] = float(np.interp(z1, zr, wr))
            P['mid2_z'] = z2 / h; P['mid2_w'] = P['mid2_d'] = float(np.interp(z2, zr, wr))
            try:
                corps, env = g['_construire'](h, 0.0)
            except Exception as e:
                continue
            dev = []
            for z, w in zip(zr, wr):
                ws = env.slice(Vector(0, 0, 1), float(z))
                if not ws:
                    continue
                bb = ws[0].BoundBox
                for q in ws[1:]:
                    bb.add(q.BoundBox)
                dev.append(bb.XLength - w)
            dev = np.array(dev)
            best.append((float(np.abs(dev).max()), z1, z2, top_w, [round(float(x), 3) for x in dev]))
    best.sort(key=lambda t: t[0])
    out[prof] = best[:5]
    print(prof, 'h=%.2f' % h, 'meilleurs :', [(round(b[0], 3), b[1], b[2], round(b[3], 2)) for b in best[:5]])
json.dump(out, open(BASE + '/_analyse/profils_ajustement.json', 'w'))
