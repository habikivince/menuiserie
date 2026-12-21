# -*- coding: utf-8 -*-
"""Rendu ombré (tampon de profondeur logiciel, numpy + PIL) du banc : aperçus 3D, avec découpe (clip) et éclaté.
Les couleurs viennent de COLORS (repère -> RVB) du générateur ; `tex` permet d'appliquer une texture 2D (PNG) à une
pièce par projection planaire (coordonnées globales / période en mm) : AFFICHAGE SEULEMENT."""
import os, math
import numpy as np
from PIL import Image, ImageDraw


def basis(n, up):
    n = np.array(n, float); n /= np.linalg.norm(n)
    u = np.cross(up, n); u /= np.linalg.norm(u)
    v = np.cross(n, u)
    return u, v, n


def render(shapes, colors, n, up, path, W=1000, H=700, ss=2, margin=1.08, defl=0.1, clip=None, offsets=None,
           title=None, bg=(1, 1, 1), light_bias=(0.5, 0.7), edge_color=None):
    """shapes : {rep: Part.Shape} ; colors : {rep: (r,g,b)} ; clip : Part.Shape (on garde l'intersection) ;
    offsets : {rep: (dx,dy,dz)} décalage d'éclaté."""
    u, v, nn = basis(n, np.array(up, float))
    L = np.array(n, float) + light_bias[0] * u + light_bias[1] * v
    L /= np.linalg.norm(L)
    T, D, C = [], [], []
    allp = []
    for rep, s in shapes.items():
        s = s.copy()
        if clip is not None:
            s = s.common(clip)
        if offsets and rep in offsets:
            import FreeCAD as App
            s.translate(App.Vector(*offsets[rep]))
        base = np.array(colors[rep])
        pts, tris = s.tessellate(defl)
        if not pts:
            continue
        P = np.array([(q.x, q.y, q.z) for q in pts])
        tr = np.array(tris)
        allp.append(P)
        A, B, Cc = P[tr[:, 0]], P[tr[:, 1]], P[tr[:, 2]]
        nf = np.cross(B - A, Cc - A)
        ln = np.linalg.norm(nf, axis=1)
        ok = ln > 1e-12
        nf[ok] /= ln[ok, None]
        sgn = np.where(nf.dot(nn) < 0, -1.0, 1.0)
        nf *= sgn[:, None]
        sh = 0.30 + 0.70 * np.clip(nf.dot(L), 0, 1)
        col = np.clip(base[None, :] * sh[:, None], 0, 1)
        xy = np.stack([np.stack([X.dot(u), X.dot(v)], axis=1) for X in (A, B, Cc)], axis=1)
        dp = np.stack([X.dot(nn) for X in (A, B, Cc)], axis=1)
        T.append(xy[ok]); D.append(dp[ok]); C.append(col[ok])
    T = np.concatenate(T); D = np.concatenate(D); C = np.concatenate(C)
    Z = np.vstack(allp)
    xs, ys = Z.dot(u), Z.dot(v)
    cx, cy = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2
    w, h = (xs.max() - xs.min()) * margin, (ys.max() - ys.min()) * margin
    r = W / H
    if w / h < r:
        w = h * r
    else:
        h = w / r
    w2, h2 = W * ss, H * ss
    px = (T[:, :, 0] - (cx - w / 2)) / w * w2
    py = h2 - (T[:, :, 1] - (cy - h / 2)) / h * h2
    img = np.ones((h2, w2, 3)) * np.array(bg)[None, None, :]
    zb = np.full((h2, w2), -1e18)
    for i in range(len(T)):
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
        z = a * D[i, 0] + b * D[i, 1] + c * D[i, 2]
        sub = zb[ymin:ymax + 1, xmin:xmax + 1]
        upd = m & (z > sub)
        sub[upd] = z[upd]
        img[ymin:ymax + 1, xmin:xmax + 1][upd] = C[i]
    im = Image.fromarray((img * 255).astype(np.uint8)).resize((W, H), Image.LANCZOS)
    if title:
        ImageDraw.Draw(im).text((10, 8), title, fill=(0, 0, 0))
    im.save(path)
