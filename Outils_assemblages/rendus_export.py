# -*- coding: utf-8 -*-
"""Prépare les rendus : maillages, images de bois plus fines et places des pièces le long du montage (lus par rendus_blender.py)."""
import json, math, os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import numpy as np
import habillage as Hb, construire_kawai as KW, construire_kanawa as KN, construire_queues as Q
SORTIE = os.environ.get('RENDU', os.path.join(ICI, 'rendu')); os.makedirs(SORTIE, exist_ok=True); QUOI = os.environ.get('QUOI', 'kawai,kanawa,nejire,sunrise').split(','); PTS = float(os.environ.get('POINTS', '6e6'))
LOT = {'kawai': (KW.construire, KW.MODELES), 'kanawa': (KN.construire, KN.MODELES), 'nejire': (Q.nejire, Q.NEJIRE), 'sunrise': (Q.sunrise, Q.SUNRISE)}
def mat(p): m = p.toMatrix(); return [[m.A[4 * i + j] for j in range(4)] for i in range(4)]


for quoi in QUOI:
    f, modeles = LOT[quoi]; d = f(); J = {}
    for k, mo in enumerate(modeles):
        d.Reglages.Modele = k; d.recompute(); J[k] = dict(nom=mo['nom'], places={}, cotes={p: float(getattr(d.Cotes, p)) for p in ('cote', 'longueur', 'largeur', 'hauteur', 'enture', 'epaisseur', 'long_a') if hasattr(d.Cotes, p)})
        if quoi == 'kanawa': P = [('A', d.Piece, 0, d.Piece_A), ('B', d.Piece, 0, d.Piece_B), ('C', d.Cle_solide, 2, d.Cle)]
        elif quoi == 'kawai': P = [('A', d.Piece, 0, d.Piece_A), ('B', d.Piece, 0, d.Piece_B)]
        else: P = [('A', d.Planche_A, 0, d.Piece_A), ('B', d.Planche_B, 1, d.Piece_B)]
        for i, (c, o, fil, part) in enumerate(P):
            s = o.Shape; coeur = mo['coeurs'][i] if i < 2 else (0., -45.); px = min(14., math.sqrt(PTS / s.Area)); im, F, A = Hb.atlas(s, mo['bois'][i], coeur, 10 * k + i + 1, fil, px, 4096)
            base = os.path.join(SORTIE, '%s_%d_%s' % (quoi, k, c)); Hb.enregistre(im, base + '.jpg', 95); pts, tri, uv, nor = [], [], [], []
            for p, t, u, n in F: b = sum(map(len, pts)); pts.append(p); uv.append(u); nor.append(np.repeat(n[None], len(p), 0)); tri += [[a + b for a in q] for q in t]
            np.savez(base + '.npz', p=np.concatenate(pts), t=np.array(tri), uv=np.concatenate(uv), n=np.concatenate(nor))
        for pos in range(3 if quoi == 'kawai' else 1):
            if quoi == 'kawai': d.Affichage.Position = pos
            for e in range(0, 101, 2): d.Affichage.Eclatement = e; d.recompute(); J[k]['places']['%d_%d' % (pos, e)] = {c: mat(part.Placement) for c, o, fil, part in P}      # les points portent déjà la place du solide dans la pièce
        d.Affichage.Eclatement = 0
        if quoi == 'kawai': d.Affichage.Position = 0
        print(quoi, k, 'ok', flush=True)
    json.dump(J, open(os.path.join(SORTIE, quoi + '.json'), 'w'), ensure_ascii=False)
