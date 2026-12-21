# -*- coding: utf-8 -*-
"""Aperçus 3D ombrés du banc (PNG) -> Banc_Ishitani/apercus/ . Exécution : freecadcmd (ou execute_code_headless)."""
import os
BASE = '/home/vincent/Menuiserie/Banc_Ishitani'
exec(open(BASE + '/outils/generer_banc.py', encoding='utf-8').read())
exec(open(BASE + '/outils/rendu_banc.py', encoding='utf-8').read())
os.makedirs(BASE + '/apercus', exist_ok=True)
doc = build('apercus_banc')
sh = {k: s for k, (p, s) in part_shapes(doc).items()}
H = getp(doc, 'H_banc'); T = getp(doc, 'e_assise'); W = getp(doc, 'W_banc'); L = getp(doc, 'L_banc')
Tp = getp(doc, 'e_pied')
import FreeCAD as App, Part


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, App.Vector(x0, y0, z0))


render(sh, COLORS, (-0.55, -0.75, 0.45), (0, 0, 1), BASE + '/apercus/Banc_apercu_ensemble.png', W=1200, H=620, margin=1.04, defl=0.5)
render(sh, COLORS, (0.55, 0.65, 0.40), (0, 0, 1), BASE + '/apercus/Banc_apercu_arriere.png', W=1200, H=620, margin=1.04, defl=0.5)
render(sh, COLORS, (0.55, -0.55, -0.60), (0, 0, 1), BASE + '/apercus/Banc_apercu_dessous.png', W=1200, H=620, margin=1.04, defl=0.5)
# détail d'angle éclaté : on isole x in [0 ; 90] ; le pied G descend de 70 mm
clip = box(-1, 90, -1, W + 1, H - 160, H + 1)
render({k: sh[k] for k in ('B01', 'B02')}, COLORS, (-0.65, -0.55, 0.55), (0, 0, 1),
       BASE + '/apercus/Banc_apercu_angle_eclate.png', W=1200, H=800, margin=1.05, defl=0.05, clip=clip,
       offsets={'B02': (0, 0, -70)})
clip2 = box(-1, 90, -1, W + 1, H - 160, H + 1)
render({k: sh[k] for k in ('B01', 'B02')}, COLORS, (-0.65, -0.55, 0.55), (0, 0, 1),
       BASE + '/apercus/Banc_apercu_angle_assemble.png', W=1200, H=800, margin=1.05, defl=0.05, clip=clip2)
# vue de l'extérieur du pied (marques des broches) : regard le long de +X
render({k: sh[k] for k in ('B01', 'B02')}, COLORS, (-1.0, -0.12, 0.22), (0, 0, 1),
       BASE + '/apercus/Banc_apercu_face_exterieure_pied.png', W=1200, H=800, margin=1.05, defl=0.05,
       clip=box(-1, 90, -1, W + 1, H - 160, H + 1))
# onglet vu de la face avant (angle avant gauche) : la diagonale à 45° apparaît dans le plan de la face avant
render({k: sh[k] for k in ('B01', 'B02')}, COLORS, (-0.30, -1.0, 0.28), (0, 0, 1),
       BASE + '/apercus/Banc_apercu_angle_avant_onglet.png', W=1200, H=800, margin=1.05, defl=0.05,
       clip=box(-1, 90, -1, W + 1, H - 160, H + 1))
# variante sens_queues = -1 (marques larges en haut) : face extérieure du pied, pour comparer avec la vidéo
doc2 = build('apercus_banc_sensm1', overrides={'sens_queues': -1.0})
sh2 = {k: s_ for k, (p_, s_) in part_shapes(doc2).items()}
render({k: sh2[k] for k in ('B01', 'B02')}, COLORS, (-1.0, -0.12, 0.22), (0, 0, 1),
       BASE + '/apercus/Banc_apercu_face_exterieure_pied_sens-1.png', W=1200, H=800, margin=1.05, defl=0.05,
       clip=box(-1, 90, -1, W + 1, H - 160, H + 1))
print('apercus ok')
