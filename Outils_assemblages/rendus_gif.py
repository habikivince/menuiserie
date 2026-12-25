# -*- coding: utf-8 -*-
"""Animations du montage (GIF) : les images intermédiaires viennent du curseur « Eclatement » du modèle."""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import rendus_scenes as RS
from rendus_scenes import *
L, H = 640, 420; TMP = os.environ.get('IMAGES', os.path.join(ICI, 'rendu', 'gif'))
def suite(nom, quoi, k, base, direction, pos=(0,), pas=4, focale=75, marge=1.04):
    """une image tous les « pas » du curseur ; la scène est montée une seule fois, seules les pièces bougent"""
    os.makedirs(TMP, exist_ok=True); s = neuf(L, H, 8); tout = [x for p in pos for e in (0, 100) for x in groupe(s, quoi, k, e, p, base)]
    c = cadrer(s, tout, direction, focale, marge); lieu, angle = c.location.copy(), c.rotation_euler.copy(); a, b = boite(tout)      # cadre fixe, valable du début à la fin
    s = neuf(L, H, int(os.environ.get('ECH', '8'))); c = camera(s, (0, 0, 9), (0, 0, 0), focale); c.location, c.rotation_euler = lieu, angle; c.location.z -= a.z
    r = (b - a).length; kk = r * r; d = (a + b) / 2 - Vector((0, 0, a.z)); lampe(s, d + Vector((-1.3, -1.1, 1.9)) * r, d, 1.3 * r, 62 * kk, (1, .965, .91)); lampe(s, d + Vector((1.7, -1.2, 1.0)) * r, d, 1.6 * r, 15 * kk, (.90, .95, 1)); lampe(s, d + Vector((.3, 1.6, 1.7)) * r, d, 1.2 * r, 22 * kk)
    J = donnees(quoi)[str(k)]['places']; o = assemblage(s, quoi, k, 100, pos[0], base); sol = Matrix.Translation((0, 0, -a.z)); s.render.image_settings.file_format = 'PNG'; n = 0
    for p in pos:
        for e in range(100, -1, -pas):
            for q, x in o.items(): W = base @ Matrix(J['%d_%d' % (p, e)][q]); W.translation *= E; x.matrix_world = sol @ W
            s.render.filepath = os.path.join(TMP, '%s_%d_%03d.png' % (nom, p, 100 - e)); bpy.ops.render.render(write_still=True); n += 1
    print(nom, n, 'images', flush=True)


SUITES = {'kawai': lambda: suite('kawai', 'kawai', 1, Z(24), (-.10, -1, .55), (0, 1, 2), 4), 'kanawa': lambda: suite('kanawa', 'kanawa', 3, Z(24), (-.12, -1, .85), (0,), 2),
          'nejire': lambda: suite('nejire', 'nejire', 0, Z(45), (.06, -1, .42), (0,), 4), 'sunrise': lambda: suite('sunrise', 'sunrise', 4, Z(45), (.06, -1, .46), (0,), 4)}
if __name__ == '__main__':
    for n in (sys.argv[1:] or SUITES): SUITES[n]()
