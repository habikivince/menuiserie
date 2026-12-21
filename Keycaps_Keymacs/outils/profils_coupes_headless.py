# -*- coding: utf-8 -*-
"""Exporte, pour le profil d'origine, XDA et DSA, la coupe médiane (plan y = 0) de la touche maîtresse R2 et quelques volumes
-> _analyse/profils_modele.json. À lancer avec freecadcmd / execute_code_headless (ne touche à aucun document ouvert)."""
import json, time
import FreeCAD as App
from FreeCAD import Vector
BASE = '/home/vincent/Menuiserie/Keycaps_Keymacs'
src = open(BASE + '/outils/generer_keycaps.py', encoding='utf-8').read()
res = {}
for prof in (None, 'XDA', 'DSA'):
    t0 = time.time()
    g = {'ONLY_KEYS': [3], 'NO_SAVE': True, 'CSV_IN_OVERRIDE': BASE + '/entrees/touches_courantes.csv'}
    if prof:
        g['PROFIL'] = prof
    exec(src, g)
    corps, env, h = g['maitres']['R2']
    out = {'h_plan': h, 'volume_corps': corps.Volume, 'valide': bool(corps.isValid()), 'solides': len(corps.Solids),
           'zmax_env': env.BoundBox.ZMax, 'bbox_corps': [corps.BoundBox.XLength, corps.BoundBox.YLength, corps.BoundBox.ZLength],
           'params': {k: g['P'][k] for k in g['P']}}
    for nom, shp in (('corps', corps), ('env', env)):
        polys = []
        for w in shp.slice(Vector(0, 1, 0), 0.0):
            pts = w.discretize(Distance=0.04)
            polys.append([(round(p.x, 3), round(p.z, 3)) for p in pts])
        out['coupe_' + nom] = polys
    polys = []
    for w in env.slice(Vector(1, 0, 0), 0.0):   # coupe x = 0 (profil avant-arrière)
        polys.append([(round(p.y, 3), round(p.z, 3)) for p in w.discretize(Distance=0.04)])
    out['coupe_env_yz'] = polys
    # sections horizontales de l'enveloppe à quelques hauteurs
    hz = {}
    for z in (0.5, 2.0, 4.0, 5.0, 6.0, 7.0, 7.5):
        if z < h - 0.3:
            ws = env.slice(Vector(0, 0, 1), z)
            if ws:
                bb = ws[0].BoundBox
                for w in ws[1:]:
                    bb.add(w.BoundBox)
                hz[str(z)] = [round(bb.XLength, 3), round(bb.YLength, 3)]
    out['largeurs_env'] = hz
    res[prof or 'defaut'] = out
    print(prof or 'defaut', 'h_plan %.3f vol %.1f valide %s solides %d zmax %.3f %.1fs' % (h, corps.Volume, out['valide'], out['solides'], out['zmax_env'], time.time() - t0))
json.dump(res, open(BASE + '/_analyse/profils_modele.json', 'w'), ensure_ascii=False)
print('écrit _analyse/profils_modele.json')
