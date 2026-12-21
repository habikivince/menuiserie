# -*- coding: utf-8 -*-
"""Lecture du CSV de disposition (export configurateur de keycaps) et vérification en plan 2D.
Convention constatée en comparant avec la capture du configurateur : plan x (vers la droite) / z (vers le bas de l'image),
y = 0 ; y_rotation > 0 = rotation HORAIRE vue de dessus (écran x droite, z bas)."""
import csv, math, sys, os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon

COUL = {'black': '#2b2b2f', 'red': '#e8604c', 'yellow': '#f1dc6e'}
CAP = 18.4  # largeur de base 1U citée sur Deskthority (lispnick, juin 2022) : À VÉRIFIER dans les vidéos

def lire(chemin):
    out = []
    for i, r in enumerate(csv.DictReader(open(chemin, encoding='utf-8'))):
        leg = [r['legend%d_text' % k] for k in range(1, 5)]
        out.append(dict(i=i, x=float(r['x']), z=float(r['z']), rot=float(r['y_rotation']), row=r['row'],
                        size=r['size'], color=r['color'], leg=leg))
    return out

def plan(touches, sortie, cap=CAP):
    fig, ax = plt.subplots(figsize=(16, 7.2), dpi=130)
    for t in touches:
        a = math.radians(t['rot'])
        c, s = math.cos(a), math.sin(a)
        pts = []
        for dx, dz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            px, pz = dx * cap / 2, dz * cap / 2
            pts.append((t['x'] + px * c - pz * s, t['z'] + px * s + pz * c))
        ax.add_patch(Polygon(pts, closed=True, fc=COUL[t['color']], ec='k', lw=0.6))
        txt = ' / '.join(l for l in t['leg'] if l and not any(ord(ch) > 0x2000 for ch in l))
        ax.text(t['x'], t['z'], '%d\n%s' % (t['i'], txt), ha='center', va='center', fontsize=6.5,
                color='w' if t['color'] == 'black' else 'k', rotation=-t['rot'])
    ax.set_aspect('equal'); ax.invert_yaxis(); ax.grid(alpha=0.25)
    ax.set_xlabel('x (mm)'); ax.set_ylabel('z (mm, vers le bas)')
    ax.set_title('Kyria ergo-L — disposition lue dans le CSV (48 touches, 1U, pas 19,05 mm)')
    ax.autoscale_view()
    fig.tight_layout(); fig.savefig(sortie); plt.close(fig)

if __name__ == '__main__':
    T = lire(sys.argv[1]); plan(T, sys.argv[2])
    import collections
    print(len(T), collections.Counter(t['color'] for t in T), collections.Counter(t['row'] for t in T))
    xs = [t['x'] for t in T]; zs = [t['z'] for t in T]
    print('x %.2f..%.2f  z %.2f..%.2f' % (min(xs), max(xs), min(zs), max(zs)))
