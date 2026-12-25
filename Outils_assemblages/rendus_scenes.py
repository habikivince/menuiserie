# -*- coding: utf-8 -*-
"""Scènes des aperçus.  python rendus_scenes.py [scène ...]   (ECH = échantillons par pixel, TAILLE = échelle de l'image)"""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from rendus_blender import *
ECH = int(os.environ.get('ECH', '24')); K = float(os.environ.get('TAILLE', '1')); S = os.environ.get('SORTIE', os.path.join(ICI, '..'))
T = lambda x=0, y=0, z=0: Matrix.Translation((x, y, z)); Z = lambda a: Matrix.Rotation(math.radians(a), 4, 'Z'); X = lambda a: Matrix.Rotation(math.radians(a), 4, 'X'); Y = lambda a: Matrix.Rotation(math.radians(a), 4, 'Y')
def dest(d, n): os.makedirs(os.path.join(S, d, 'apercus'), exist_ok=True); return os.path.join(S, d, 'apercus', n)
def scene(L, H): return neuf(int(L * K), int(H * K), ECH)


def groupe(s, quoi, k, ecl=0, pos=0, base=Matrix(), pieces=None): r = list(assemblage(s, quoi, k, ecl, pos, base, pieces).values()); return r


def ranger(s, groupes, axe=0, ecart=.35):
    """aligne des groupes d'objets sur le sol, l'un après l'autre"""
    x = 0
    for g in groupes:
        poser_au_sol(g); a, b = boite(g); d = Vector((0, 0, 0)); d[axe] = x - a[axe]; d[1 - axe] = -(a[1 - axe] + b[1 - axe]) / 2
        for o in g: w = o.matrix_world.copy(); w.translation += d; o.matrix_world = w
        x += (b[axe] - a[axe]) + ecart
    bpy.context.view_layer.update(); return [o for g in groupes for o in g]


# ---------------------------------------------------------------- kawai
def kawai_1():
    s = scene(1600, 860); g = [groupe(s, 'kawai', 1, 0, p, Z(a)) for p, a in ((0, 28), (1, 118), (2, 28))]; o = ranger(s, g, 0, .30); eclairer(s, o); cadrer(s, o, (-.18, -1, .62), 70, 1.08); rendre(s, dest('Kawai_Tsugite', '1_trois_positions.jpg'))
def kawai_2():
    s = scene(1600, 860); g = [groupe(s, 'kawai', 1, 100, 0, Z(24)), groupe(s, 'kawai', 1, 0, 0, Z(24))]
    for q in g: poser_au_sol(q)
    o = ranger(s, g, 0, .35); eclairer(s, o); cadrer(s, o, (-.10, -1, .50), 75, 1.08); rendre(s, dest('Kawai_Tsugite', '2_vue_eclatee.jpg'))
def kawai_3():
    s = scene(1600, 860); g = [groupe(s, 'kawai', 1, 0, 0, Z(-48) @ Y(-0), ['A']), groupe(s, 'kawai', 1, 0, 0, Z(-35) @ Y(-90), ['A']), groupe(s, 'kawai', 0, 0, 0, Z(-58) @ X(180), ['A'])]
    o = ranger(s, g, 0, .32); eclairer(s, o); cadrer(s, o, (.12, -1, .60), 80, 1.08); rendre(s, dest('Kawai_Tsugite', '3_la_piece.jpg'))


# ---------------------------------------------------------------- kanawa
def kanawa_1():
    s = scene(1600, 900); o = groupe(s, 'kanawa', 0, 76, 0, Z(24)); poser_au_sol(o); eclairer(s, o); cadrer(s, o, (-.12, -1, .70), 75, 1.05); rendre(s, dest('Kanawa_Tsugi', '1_enture_ouverte.jpg'))
def kanawa_2():
    # quatre temps du montage, même caméra ; réunis et numérotés par rendus_montage.py
    cam = None
    for i, e in enumerate((100, 50, 34, 0)):
        s = scene(800, 540); s.render.resolution_x, s.render.resolution_y = int(800 * K), int(540 * K); o = groupe(s, 'kanawa', 3, e, 0, Z(24)); poser_au_sol(o); eclairer(s, o if i == 0 else o)
        if cam is None: c = cadrer(s, o, (-.12, -1, .85), 75, 1.05); cam = (c.location.copy(), c.rotation_euler.copy())
        else: c = camera(s, (0, 0, 9), (0, 0, 0), 75); c.location, c.rotation_euler = cam
        rendre(s, dest('Kanawa_Tsugi', '_temps_%d.jpg' % (i + 1)), 95)
def kanawa_3():
    s = scene(1600, 1000); L = [1, 0, 2, 6, 5, 3, 4]; y = 0; o = []
    for k in L:
        q = groupe(s, 'kanawa', k, 0); poser_au_sol(q); a, b = boite(q); d = y - b.y
        for x in q: w = x.matrix_world.copy(); w.translation.y += d; x.matrix_world = w
        y = d + a.y - .55; o += q
    eclairer(s, o); cadrer(s, o, (-.75, -.8, .85), 70, 1.04); rendre(s, dest('Kanawa_Tsugi', '3_les_sept_modeles.jpg'))
def kanawa_4():
    s = scene(1600, 860); g = [groupe(s, 'kanawa', 2, 0, 0, Z(-58), ['A']), groupe(s, 'kanawa', 2, 0, 0, Z(118), ['A'])]
    o = ranger(s, g, 0, -1.2); eclairer(s, o); cadrer(s, o, (0, -1, .62), 75, .78, (0, .1)); rendre(s, dest('Kanawa_Tsugi', '4_languettes_et_mortaises.jpg'))


# ---------------------------------------------------------------- queues diagonales
def coin(s, quoi, k, ecl, a=45): return groupe(s, quoi, k, ecl, 0, Z(a))
def nejire_1():
    s = scene(1600, 900); o = ranger(s, [coin(s, 'nejire', 0, 0), coin(s, 'nejire', 0, 100)], 0, .35); eclairer(s, o); cadrer(s, o, (.06, -1, .34), 75, 1.07); rendre(s, dest('Nejire_Kumi_Tsugi', '1_nejire_kumi_tsugi.jpg'))
def nejire_2():
    s = scene(1600, 1000); o = []
    for k, y in ((1, 0), (2, -2.6)):
        q = ranger(s, [coin(s, 'nejire', k, 0), coin(s, 'nejire', k, 100)], 0, .35)
        for x in q: w = x.matrix_world.copy(); w.translation.y += y; w.translation.x += .25 if k == 2 else 0; x.matrix_world = w
        o += q
    eclairer(s, o); cadrer(s, o, (.10, -1, .62), 75, 1.05); rendre(s, dest('Nejire_Kumi_Tsugi', '2_septieme_et_onglet.jpg'))
def nejire_3():
    s = scene(1600, 900); g = [groupe(s, 'nejire', 0, 0, 0, Z(-62) @ X(-90), ['A']), groupe(s, 'nejire', 0, 0, 0, Z(28) @ Y(90) @ X(0), ['B'])]; o = ranger(s, g, 0, .4); eclairer(s, o); cadrer(s, o, (.0, -1, .8), 80, 1.05); rendre(s, dest('Nejire_Kumi_Tsugi', '3_les_deux_planches.jpg'))
def sunrise_1():
    s = scene(1600, 900); o = ranger(s, [coin(s, 'sunrise', 0, 0), coin(s, 'sunrise', 0, 100)], 0, .35); eclairer(s, o); cadrer(s, o, (.06, -1, .42), 75, 1.07); rendre(s, dest('Sunrise_Dovetail', '1_quatre_queues.jpg'))
def sunrise_2():
    s = scene(1600, 900); o = ranger(s, [coin(s, 'sunrise', k, 0) for k in (1, 2, 0, 4, 3)], 0, .22); eclairer(s, o); cadrer(s, o, (.0, -1, .36), 85, 1.05); rendre(s, dest('Sunrise_Dovetail', '2_les_cinq_traces.jpg'))
def sunrise_3():
    s = scene(1600, 900); o = ranger(s, [coin(s, 'sunrise', 4, 0), coin(s, 'sunrise', 4, 100)], 0, .35); eclairer(s, o, 1.15); cadrer(s, o, (.06, -1, .46), 75, 1.07); rendre(s, dest('Sunrise_Dovetail', '3_soleil_inverse.jpg'))


if __name__ == '__main__':
    for n in (sys.argv[1:] or ['kawai_1', 'kawai_2', 'kawai_3', 'kanawa_1', 'kanawa_2', 'kanawa_3', 'kanawa_4', 'nejire_1', 'nejire_2', 'nejire_3', 'sunrise_1', 'sunrise_2', 'sunrise_3']): globals()[n]()
