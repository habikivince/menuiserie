# -*- coding: utf-8 -*-
"""Génère les textures « ultra haute définition » du manche : tagayasan (cassia du Siam, 鉄刀木) et chêne clair.

    python3 generer_textures.py [dossier de sortie] [échelle]          il faut gcc, numpy et OpenCV (python-opencv)

Images produites pour chaque essence (échelle 1), toutes tirées du même volume de bois :
    <essence>_fil.jpg       8192 x 8192   déroulé du manche : un tour en largeur, x de 15 à 115 mm en hauteur (bas = virole)
    <essence>_bout.jpg      4096 x 4096   coupe au talon (x = 115), carré de 28 x 28 mm
    <essence>_avant.jpg     2048 x 2048   coupe à l'épaulement (x = 21), carré de 28 x 28 mm
    <essence>_tenon.jpg     4096 x 2048   déroulé du tenon de virole, x de 0 à 25 mm
    <essence>_logement.jpg  2048 x 2048   parois du logement de la soie, x de 0 à 45 mm
    <essence>_*_leger.jpg   les mêmes, réduites au quart, pour une carte graphique modeste
Le chêne reprend les tirages aléatoires de « generer_chene_clair.py » (Manche_Chene_Octogonal) : mêmes cernes, mêmes rayons.
"""
import math, os, subprocess, sys, tempfile
import numpy as np, cv2

ICI = os.path.dirname(os.path.abspath(__file__))
COTE = 28.0                       # côté du carré couvert par les coupes, mm
X_FIL, X_TENON, X_LOG = (15.0, 115.0), (0.0, 25.0), (0.0, 45.0)
X_AVANT, X_BOUT = 21.0, 115.0
# manche de référence (ciseau de 24 mm), cotes du tableau de la feuille « Cotes »
REF = dict(long=115.0, virole=20.5, d_av=13.5, d_ar=18.0, epaul=20.5, ventre=21.0, talon=19.5, frette=10.0, pos=0.30, arc=1.5, ep=1.0, bord=0.1, depasse=2.0)
SOIE = dict(demi=3.7, droite=25.5, bout=29.2)      # demi-côté du carré, pied et pointe de la pyramide du logement de référence, mm


def rayon_fil(x, q=REF):
    """rayon du bois du manche de référence en x (deux arcs tangents au ventre), prolongé au-delà des extrémités"""
    xb = q['virole'] + q['arc']; xf = q['long'] - q['depasse'] - q['frette']; xm = xb + (xf - xb) * q['pos']; rm = q['ventre'] / 2
    def arc(xe, re):
        d, h = abs(xe - xm), rm - re; R = (d * d + h * h) / (2 * h); return lambda v: rm - R + np.sqrt(R * R - (v - xm) ** 2)
    x = np.asarray(x, float); return np.where(x < xm, arc(xb, q['epaul'] / 2)(np.maximum(x, xb)), arc(xf, q['talon'] / 2)(np.minimum(x, xf)))


def rayon_tenon(x, q=REF): return q['d_av'] / 2 - q['ep'] + (q['d_ar'] / 2 - q['bord'] - q['d_av'] / 2 + q['ep']) * np.minimum(x, q['virole']) / q['virole']


def demi_cote(x, s=SOIE): return np.where(x <= s['droite'], s['demi'], np.maximum(s['demi'] * (s['bout'] - x) / (s['bout'] - s['droite']), 0.02))


def tirages_chene(f):
    """mêmes nombres aléatoires que generer_chene_clair.py"""
    R = np.random.default_rng(7)
    def b1(sig, s):
        r = np.random.default_rng(s).standard_normal(1901); k = np.exp(-.5 * (np.arange(-600, 601) / (sig * 10)) ** 2)
        g = np.convolve(np.pad(r, 600, 'reflect'), k, 'valid'); return (g - g.mean()) / g.std()
    bords = np.cumsum(np.r_[-24, R.uniform(1.7, 3.1, 24)]); ry = np.cumsum(np.r_[-30, R.uniform(1.5, 3.0, 30)]); rw = R.uniform(.09, .19, 31); R2 = R.uniform(.55, 1.15, len(bords))
    P = [b1(22, 1), b1(16, 2), b1(5, 3), bords, R2, ry, rw] + [b1(4.5, 100 + i) for i in range(31)]
    np.concatenate([np.asarray(p, np.float32).ravel() for p in P]).astype(np.float32).tofile(f)


def generer(sortie=ICI, ech=1.0, essences=((1, 'tagayasan'), (2, 'chene_clair')), images=None, qualite=90, surech=2):
    t = tempfile.mkdtemp(); exe = os.path.join(t, 'bois_volume'); os.makedirs(sortie, exist_ok=True)
    subprocess.check_call(['gcc', '-O3', '-march=native', '-ffast-math', '-fopenmp', os.path.join(ICI, 'bois_volume.c'), '-lm', '-o', exe])
    def profil(nom, plage, fonction):
        x = np.linspace(plage[0], plage[1], 2001); f = os.path.join(t, nom); np.savetxt(f, np.c_[x, fonction(x)], '%.5f'); return f
    alea = os.path.join(t, 'chene.bin'); tirages_chene(alea)
    plan = [('fil', 'fil', profil('fil', X_FIL, rayon_fil), 8192, 8192), ('bout', 'coupe', '%g,%g' % (X_BOUT, COTE), 4096, 4096), ('avant', 'coupe', '%g,%g' % (X_AVANT, COTE), 2048, 2048),
            ('tenon', 'fil', profil('tenon', X_TENON, rayon_tenon), 4096, 2048), ('logement', 'carre', profil('logement', X_LOG, demi_cote), 2048, 2048)]
    for k, essence in essences:
        for nom, mode, param, L, H in plan:
            if images and nom not in images: continue
            L, H = int(L * ech), int(H * ech); ppm = os.path.join(t, 'im.ppm')
            subprocess.check_call([exe, str(k), alea, mode, param, str(L), str(H), ppm, str(surech)])
            im = cv2.imread(ppm); f = os.path.join(sortie, '%s_%s.jpg' % (essence, nom)); cv2.imwrite(f, im, [cv2.IMWRITE_JPEG_QUALITY, qualite])
            g = os.path.join(sortie, '%s_%s_leger.jpg' % (essence, nom)); cv2.imwrite(g, cv2.resize(im, (L // 4, H // 4), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 92])
            print('%-26s %5d x %-5d %5.1f Mo   moyenne RVB %s' % (os.path.basename(f), L, H, os.path.getsize(f) / 1e6, im.reshape(-1, 3).mean(0)[::-1].round().astype(int)), flush=True)


if __name__ == '__main__':
    generer(sys.argv[1] if len(sys.argv) > 1 else ICI, float(sys.argv[2]) if len(sys.argv) > 2 else 1.0)
