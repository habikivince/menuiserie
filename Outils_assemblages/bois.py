# -*- coding: utf-8 -*-
"""Bois calculé en volume : la couleur est une fonction du point (x, y, z), en millimètres, x étant le sens du fil.
Les cernes, les vaisseaux et les rayons se poursuivent donc d'une face à l'autre, jusque dans le bois de bout.
numpy seul, aucune photo."""
import numpy as np

_R = np.random.default_rng(20261225)
_N = 128
_T = _R.random((_N ** 3,), dtype=np.float32) * 2 - 1
F = np.float32


def bruit(x, y, z):
    """bruit de valeur 3D, lissé, d'écart-type voisin de 1 ; ne se répète qu'au bout de 128^2 mailles"""
    fx, fy, fz = np.floor(x), np.floor(y), np.floor(z); i, j, k = fx.astype(np.int32), fy.astype(np.int32), fz.astype(np.int32)
    x, y, z = x - fx, y - fy, z - fz; x, y, z = (t * t * t * (t * (t * 6 - 15) + 10) for t in (x, y, z)); r = 0
    for dj in (0, 1):
        jj = j + dj; wy = y if dj else 1 - y
        for dk in (0, 1):
            kk = k + dk; w = wy * (z if dk else 1 - z)
            ii = i + 37 * (jj >> 7) + 59 * (kk >> 7); b = ((jj & 127) << 7) | (kk & 127)
            a0 = _T[((ii & 127) << 14) | b]; a1 = _T[(((ii + 1) & 127) << 14) | b]
            r = r + w * (a0 + (a1 - a0) * x)
    return r * F(2.6)


def _alea(i, j, s):
    """tirage 0..1 attaché à la maille (i, j)"""
    h = (i.astype(np.int64) * 73856093) ^ (j.astype(np.int64) * 19349663) ^ (s * 83492791); h = (h ^ (h >> 13)) * 1274126177; h = h ^ (h >> 16)
    return ((h & 0xffff).astype(np.float32)) / F(65536)


def lisse(a, b, v): t = np.clip((v - a) / (b - a), 0, 1); r = t * t * (3 - 2 * t); return r.astype(F) if hasattr(r, 'astype') else F(r)


def _mix(a, b, k): return a + (b - a) * k[:, None]


# essence : pas des cernes (mm), couleurs bois initial / final / aubier, rayon du duramen, contraste, ondulation, vaisseaux (diam., densité), rayons, veines
C = lambda *c: np.array(c, F)
ESSENCES = {
    'sugi':     dict(nom='sugi (cèdre du Japon)', pas=3.4, ini=C(224, 176, 134), fin=C(158, 94, 60), aub=C(237, 213, 172), aubf=C(203, 158, 106), duramen=78, dur=.95, serre=.30, onde=1.0, fibre=.75),
    'hinoki':   dict(nom='hinoki (cyprès du Japon)', pas=1.9, ini=C(239, 213, 168), fin=C(206, 158, 104), duramen=1e9, dur=.72, onde=.7, fibre=.45),
    'erable':   dict(nom='érable', pas=2.6, ini=C(238, 217, 184), fin=C(196, 156, 112), duramen=1e9, dur=.50, mince=True, onde=1.0, fibre=.42, rayon=(.50, C(206, 168, 124), .34), pore=(.045, .20, C(196, 160, 118), .45), ecl=.12),
    'bouleau':  dict(nom='bouleau', pas=2.4, ini=C(231, 202, 160), fin=C(203, 162, 114), duramen=1e9, dur=.38, mince=True, onde=1.3, fibre=.45, pore=(.055, .16, C(178, 136, 92), .5)),
    'noyer':    dict(nom='noyer', pas=4.2, ini=C(136, 98, 70), fin=C(84, 55, 38), duramen=1e9, dur=.55, onde=1.15, fibre=.60, pore=(.066, .42, C(58, 38, 27), .62), veine=.65),
    'sapelli':  dict(nom='bois rouge (type sapelli)', pas=2.2, ini=C(158, 104, 76), fin=C(124, 74, 52), duramen=1e9, dur=.45, onde=1.0, fibre=.60, pore=(.080, .34, C(88, 50, 34), .65), ruban=.5),
    'bubinga':  dict(nom='bois orangé (type bubinga)', pas=3.0, ini=C(186, 94, 52), fin=C(138, 60, 34), duramen=1e9, dur=.50, onde=1.4, fibre=.55, pore=(.085, .30, C(92, 34, 18), .70), veine=.35),
    'morta':    dict(nom='chêne noir (morta)', pas=2.4, ini=C(47, 42, 41), fin=C(33, 30, 31), duramen=1e9, dur=.45, onde=.9, fibre=.50, zone=(.12, .85, C(84, 77, 72), .60), rayon=(1.9, C(70, 64, 60), .55)),
    'kashi':    dict(nom='chêne blanc du Japon (shirakashi)', pas=2.8, ini=C(214, 180, 134), fin=C(186, 146, 100), duramen=1e9, dur=.35, onde=.8, fibre=.50, pore=(.085, .20, C(150, 112, 74), .6), rayon=(1.5, C(236, 212, 172), .55)),
}


def couleur(essence, P, bout, coeur=(0., -140.), graine=0, r_px=.08):
    """P : points (n, 3) en mm, x = fil ; bout : 0 sur une face de fil, 1 sur du bois de bout ; coeur : place du coeur de l'arbre dans la section
    r_px : demi-pixel en mm, pour ne pas faire scintiller les détails plus fins que l'image ; renvoie (n, 3) en 0..255"""
    e = ESSENCES[essence]; g = F(graine * 17.31); x = P[:, 0].astype(F) + g * 3; y0 = P[:, 1].astype(F) - F(coeur[0]); z0 = P[:, 2].astype(F) - F(coeur[1]); bout = np.asarray(bout, F)
    o = e['onde']; pas = e['pas']
    # le tronc n'est ni droit ni rond : ondulation lente le long du fil, puis déformation des cernes
    y = y0 + o * (F(3.0) * bruit(x / 420, F(1.3) + g * 0 + 0 * x, F(.4) + 0 * x + g) + F(.55) * bruit(x / 95, y0 / 70, z0 / 70 + g))
    z = z0 + o * (F(3.0) * bruit(x / 390, F(7.7) + 0 * x, F(2.4) + 0 * x + g) + F(.55) * bruit(x / 88, y0 / 70 + 9, z0 / 70 + g))
    rho = np.hypot(y, z); a = np.arctan2(z, y); cy, cz = y / (rho + F(1e-3)), z / (rho + F(1e-3))      # direction autour du coeur, sans saut à +/- 180°
    u = rho + o * (F(.055) * rho * bruit(cy * F(1.3) + 3, cz * F(1.3) + g + F(.3), x / 900) + F(.42) * bruit(x / 60, y / 16, z / 16 + g) + F(.10) * bruit(x / 22, y / 3.2, z / 3.2 + g))
    q = u / pas + F(.75) * bruit(u / (pas * 7), 0 * x + F(.5) + g, 0 * x + F(3.5)) + F(.22) * bruit(u / (pas * 2.1), 0 * x + F(5.5) + g, 0 * x + F(8.5))      # cernes larges et serrés
    c = np.floor(q); f = q - c; ci = c.astype(np.int32); t1 = _alea(ci, ci * 0 + graine, 5); t2 = _alea(ci, ci * 0 + graine, 6)
    if e.get('mince'): tard = lisse(.80, .97, f) * lisse(1.0, .985, f) + F(.25) * lisse(.0, 1., f)      # simple filet foncé en fin de cerne
    else: tard = lisse(.18 + .22 * t2 + e.get('serre', 0), .95, f) ** F(1.7) * lisse(1.0, 1 - np.minimum(.35, .05 + r_px / pas), f)
    tard = tard * (F(.70) + F(.55) * t1)
    # fibres : traits longs et fins ; les plus fins que l'image s'effacent
    fib = F(.40) * bruit(x / 95, y / .9, z / .9) + F(.55) * bruit(x / 60, y / .34, z / .34) + F(.70) * bruit(x / 34, y / .15, z / .15) * lisse(.22, .07, r_px) + F(.60) * bruit(x / 16, y / .065, z / .065) * lisse(.10, .03, r_px)
    fib = fib * (1 - F(.35) * bout)
    k = np.clip(e['dur'] * tard + F(.10) * e['fibre'] * fib + F(.10) * bruit(x / 260, y / 22, z / 22 + g), 0, 1.15)
    if 'veine' in e: k = np.clip(k + e['veine'] * (lisse(.1, 1.5, bruit(u / 9, x / 700 + cy * F(1.4), cz * F(1.4) + g)) - F(.25)), 0, 1.2)
    if 'ruban' in e: k = np.clip(k + F(.16) * e['ruban'] * bruit(rho / 3.2, x / 240, 0 * x + g), 0, 1.2)
    ini = np.broadcast_to(e['ini'], (len(x), 3)); fin = np.broadcast_to(e['fin'], (len(x), 3))
    if e['duramen'] < 1e8:
        d = lisse(e['duramen'] + 5, e['duramen'] - 5, u + F(3.) * bruit(x / 200, cy * F(1.6), cz * F(1.6) + g)); ini = _mix(e['aub'], ini, d); fin = _mix(e['aubf'], fin, d)
    o3 = _mix(ini, fin, k)
    if 'zone' in e:                                                   # chêne : gros vaisseaux rangés au début du cerne
        dia, dens, cp, op = e['zone']; o3 = _vaisseaux(o3, x, a * rho, f * pas, ci, dia, dens * lisse(.85, .45, f * pas), cp, op, bout, r_px, graine)
    if 'pore' in e:                                                   # bois à pores diffus
        dia, dens, cp, op = e['pore']; v = a * rho; m = dia * 5.2; o3 = _vaisseaux(o3, x, v, u - np.floor(u / m) * m, np.floor(u / m).astype(np.int32), dia, dens, cp, op, bout, r_px, graine)
    if 'rayon' in e:                                                  # rayons ligneux : feuilles minces rayonnant du coeur, hautes de quelques mm dans le fil
        h, cr, op = e['rayon']; maille = h * 1.15; v = a * rho; w = v / maille + F(.18) * bruit(x / 9, v / 2, u / 7); i = np.floor(w).astype(np.int32); ec = np.abs(w - i - F(.5)) * maille
        s = x / (h * 6) + 11 * _alea(i, i * 0, 41) + F(.6) * bruit(u / 6, i * F(1.37), 0 * x); n = np.floor(s).astype(np.int32); pres = (_alea(i, n, 43) < .55) | (bout > .5)
        ep = .035 + .06 * h * _alea(i, n * 0, 44); o3 = _mix(o3, cr, op * pres * lisse(ep + r_px, ep * F(.3), ec) * np.minimum(1, ep / r_px) * (F(.45) + F(.55) * bout))
    ecl = e.get('ecl', 0)
    if ecl: o3 = o3 * (1 + F(.035) * ecl * bruit(x / 7, y / 2.2, z / 2.2))[:, None]
    o3 = o3 * (1 + F(.055) * e['fibre'] * fib)[:, None] * (1 - F(.16) * bout)[:, None]      # le bois de bout boit la lumière
    return np.clip(o3, 0, 255)


def _vaisseaux(o3, x, v, s, ci, dia, dens, cp, op, bout, r_px, graine):
    """vaisseaux : tubes le long du fil, un tirage par maille ; traits sur le fil, points en bout"""
    m = F(dia * 5.2); v = v + F(.35) * bruit(x / 26, v / 3., 0 * x + ci % 97); i0 = np.floor(v / m).astype(np.int32); r = F(dia / 2 * 1.5); val = np.zeros_like(x); R = max(r, r_px)
    for d in (-1, 0, 1):
        i = i0 + d; h1 = _alea(i, ci, 101 + graine)
        for n in (0, 1):
            hx = x / (18 + 40 * _alea(i, ci, 131 + n)) + 9 * _alea(i, ci, 137 + n); nx = np.floor(hx).astype(np.int32)
            on = _alea(i * 3 + n, ci * 5 + nx * 7, 151 + graine) < dens * F(1.1)
            pv = (i + F(.2) + F(.6) * _alea(i, ci * 3 + n, 103)) * m; ps = m * (F(.15) + F(.7) * _alea(i, ci * 3 + n, 107)); dd = np.hypot(v - pv, s - ps)
            val = np.maximum(val, on * lisse(R + r_px * .8, R * F(.35), dd) * (r / R) ** F(1.2))
    return _mix(o3, cp, op * val)
