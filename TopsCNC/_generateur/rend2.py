# -*- coding: utf-8 -*-
"""Rendu orthographique a l'echelle (z-buffer numpy) avec aretes : sert aux plans A3 (image + cotes vectorielles)."""
import math
import numpy as np
from PIL import Image


def basis(n, up):
    n = np.array(n, float); n /= np.linalg.norm(n)
    u = np.cross(up, n); u /= np.linalg.norm(u)
    v = np.cross(n, u)
    return u, v, n


def render_view(objs, n, up, ext, px_per_mm, ss=2, edge=True, bg=(1, 1, 1), edge_col=(0.12, 0.12, 0.14), depth_tol=3.0,
                light=(0.5, 0.7)):
    """objs : liste (V, F, rgb) ; ext = (u0, v0, u1, v1) fenetre en mm MONDE (u droite, v haut).
    px_per_mm : pixels de l'image finale par mm monde. Retourne (image PIL, (u,v,n))."""
    u, v, nn = basis(n, np.array(up, float))
    L = nn + light[0] * u + light[1] * v; L /= np.linalg.norm(L)
    u0, v0, u1, v1 = ext
    W = max(2, int(round((u1 - u0) * px_per_mm))); H = max(2, int(round((v1 - v0) * px_per_mm)))
    w2, h2 = W * ss, H * ss
    sc = w2 / (u1 - u0)
    img = np.ones((h2, w2, 3)) * np.array(bg)[None, None, :]
    zb = np.full((h2, w2), -1e18)
    ib = np.full((h2, w2), -1, dtype=np.int32)
    for k, (Vv, Fv, rgb) in enumerate(objs):
        A, B, C = Vv[Fv[:, 0]], Vv[Fv[:, 1]], Vv[Fv[:, 2]]
        nf = np.cross(B - A, C - A); ln = np.linalg.norm(nf, axis=1); ok = ln > 1e-12
        nf[ok] /= ln[ok, None]
        facing = nf.dot(nn)
        nf *= np.where(facing < 0, -1, 1)[:, None]
        sh = 0.55 + 0.45 * np.clip(nf.dot(L), 0, 1)
        col = np.clip(np.array(rgb)[None, :] * sh[:, None], 0, 1)
        xy = np.stack([np.stack([X.dot(u), X.dot(v)], 1) for X in (A, B, C)], 1)
        dp = np.stack([X.dot(nn) for X in (A, B, C)], 1)
        px = (xy[:, :, 0] - u0) * sc; py = h2 - (xy[:, :, 1] - v0) * sc
        for i in np.nonzero(ok)[0]:
            x0, x1, x2 = px[i]; y0, y1, y2 = py[i]
            xmin = max(int(math.floor(min(x0, x1, x2))), 0); xmax = min(int(math.ceil(max(x0, x1, x2))), w2 - 1)
            ymin = max(int(math.floor(min(y0, y1, y2))), 0); ymax = min(int(math.ceil(max(y0, y1, y2))), h2 - 1)
            if xmin > xmax or ymin > ymax:
                continue
            den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
            if abs(den) < 1e-12:
                continue
            gx, gy = np.meshgrid(np.arange(xmin, xmax + 1) + 0.5, np.arange(ymin, ymax + 1) + 0.5)
            a = ((y1 - y2) * (gx - x2) + (x2 - x1) * (gy - y2)) / den
            b = ((y2 - y0) * (gx - x2) + (x0 - x2) * (gy - y2)) / den
            c = 1 - a - b
            m = (a >= -1e-6) & (b >= -1e-6) & (c >= -1e-6)
            if not m.any():
                continue
            z = a * dp[i, 0] + b * dp[i, 1] + c * dp[i, 2]
            sub = zb[ymin:ymax + 1, xmin:xmax + 1]
            upd = m & (z > sub)
            sub[upd] = z[upd]
            img[ymin:ymax + 1, xmin:xmax + 1][upd] = col[i]
            ib[ymin:ymax + 1, xmin:xmax + 1][upd] = k
    if edge:
        e = np.zeros((h2, w2), bool)
        for dy, dx in ((0, 1), (1, 0)):
            a_i = ib[:h2 - dy, :w2 - dx]; b_i = ib[dy:, dx:]
            a_z = zb[:h2 - dy, :w2 - dx]; b_z = zb[dy:, dx:]
            diff = (a_i != b_i) | ((np.abs(a_z - b_z) > depth_tol) & (a_i >= 0) & (b_i >= 0))
            e[:h2 - dy, :w2 - dx] |= diff
        img[e] = np.array(edge_col)
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
    if ss > 1:
        im = im.resize((W, H), Image.LANCZOS)
    return im, (u, v, nn)
