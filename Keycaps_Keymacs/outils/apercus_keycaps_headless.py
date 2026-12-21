# -*- coding: utf-8 -*-
"""
Aperçus PNG des keycaps SANS interface graphique (freecadcmd / execute_code_headless) : rendu orthographique maison
(triangles de la tessellation, z-buffer, éclairage de Lambert, arêtes visibles en option, sur-échantillonnage x2).
Lit Keycaps_Keymacs_Kyria_ergoL.FCStd. Écrit Keycaps_Keymacs/apercus/Keycaps_apercu_*.png (sorties de CE script).
Couleurs = celles de la feuille « Touches » du fichier FreeCAD (corps : colonne color ; légendes : legendK_font_color) : rendu indicatif.
Exécution :  exec(open('/home/vincent/Menuiserie/Keycaps_Keymacs/outils/apercus_keycaps_headless.py', encoding='utf-8').read())
Variables facultatives avant exécution : VUES = ['dessus', 'oblique', 'detail', 'coupes'] (sous-ensemble) ;
FCSTD_TAG = '_XDA' ou '_DSA' : rendre le fichier du profil de référence correspondant (images suffixées, le modèle principal n'est pas touché).
"""
import os, math, time, csv
import numpy as np
from PIL import Image
import FreeCAD as App
import Part
from FreeCAD import Vector

BASE = '/home/vincent/Menuiserie/Keycaps_Keymacs'
OUTD = BASE + '/apercus'
TAGV = globals().get('FCSTD_TAG') or ''
os.makedirs(OUTD, exist_ok=True)
SS = 2
T0 = time.time()
VUES = globals().get('VUES') or ['dessus', 'oblique', 'detail', 'coupes']
FOND = np.array((229, 225, 219), np.uint8)
KC = {}
exec(open(BASE + '/outils/keycaps_couleurs.py', encoding='utf-8').read(), KC)
doc = App.openDocument(BASE + '/Keycaps_Keymacs_Kyria_ergoL' + TAGV + '.FCStd')
_entetes, rows = KC['lire_touches'](doc)


def rgbc(v):
    return np.array(KC['rgb'](v), float)


class Piece:
    def __init__(self, col, shape, tol=0.12, edges=False):
        v, f = shape.tessellate(tol)
        self.V = np.array([[p.x, p.y, p.z] for p in v], float).reshape(-1, 3)
        self.F = np.array(f, int).reshape(-1, 3)
        self.col = np.array(col, float)
        self.E = []
        if edges:
            for e in shape.Edges:
                try:
                    P = e.discretize(Deflection=0.05)
                except Exception:
                    continue
                self.E.append(np.array([[p.x, p.y, p.z] for p in P], float))
        self.cut = None


def global_shape(obj, part):
    s = obj.Shape.copy()
    s.Placement = part.Placement.multiply(s.Placement)
    return s


def pieces_touches(ids=None, edges=False, tol=0.12):
    out = []
    for i, r in enumerate(rows):
        if ids is not None and i not in ids:
            continue
        part = doc.getObject('K%02d' % i)
        c = doc.getObject('K%02d_corps' % i)
        out.append(Piece(rgbc(r['color']), global_shape(c, part), tol, edges))
        for k in range(1, 5):
            leg = doc.getObject('K%02d_leg%d' % (i, k))
            if leg is not None:
                out.append(Piece(rgbc(r['legend%d_font_color' % k]), global_shape(leg, part), tol, edges))
    return out


def camera_basis(direction, up=(0, 0, 1)):
    d = np.array(direction, float)
    d /= np.linalg.norm(d)
    f = -d
    r = np.cross(f, np.array(up, float))
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    return f, r, u


def rendre(nom, items, direction, up=(0, 0, 1), W=1800, H=1000, zoom=1.0, centre=None, marge=0.92, fit_items=None):
    f, r, u = camera_basis(direction, up)
    WW, HH = W * SS, H * SS
    pts = np.vstack([p.V for p in (fit_items or items)])
    X, Y = pts @ r, pts @ u
    scale = marge * min(WW / (X.max() - X.min()), HH / (Y.max() - Y.min())) * zoom
    if centre is None:
        xc, yc = (X.max() + X.min()) / 2, (Y.max() + Y.min()) / 2
    else:
        c = np.array(centre, float)
        xc, yc = c @ r, c @ u
    Ld = -f * 0.55 + u * 0.70 - r * 0.45
    Ld /= np.linalg.norm(Ld)
    zb = np.full((HH, WW), np.inf, np.float32)
    img = np.empty((HH, WW, 3), np.uint8)
    img[:] = FOND
    ntri = 0
    for p in items:
        sx = (p.V @ r - xc) * scale + WW / 2
        sy = HH / 2 - (p.V @ u - yc) * scale
        dz = p.V @ f
        for tri in p.F:
            a, b, c3 = tri
            pa, pb, pc = p.V[a], p.V[b], p.V[c3]
            n = np.cross(pb - pa, pc - pa)
            nn = np.linalg.norm(n)
            if nn < 1e-12:
                continue
            n /= nn
            col = p.col
            if p.cut is not None:
                ax, val = p.cut
                if abs(n[ax]) > 0.999 and abs(pa[ax] - val) < 1e-3 and abs(pb[ax] - val) < 1e-3 and abs(pc[ax] - val) < 1e-3:
                    col = col * 0.5 + 0.5
                    shade = 0.95
                else:
                    shade = 0.36 + 0.64 * abs(float(n @ Ld))
            else:
                shade = 0.36 + 0.64 * abs(float(n @ Ld))
            rgb = (np.clip(col * shade, 0, 1) * 255).astype(np.uint8)
            x0, x1, x2 = sx[a], sx[b], sx[c3]
            y0, y1, y2 = sy[a], sy[b], sy[c3]
            bx0, bx1 = max(0, int(math.floor(min(x0, x1, x2)))), min(WW - 1, int(math.ceil(max(x0, x1, x2))))
            by0, by1 = max(0, int(math.floor(min(y0, y1, y2)))), min(HH - 1, int(math.ceil(max(y0, y1, y2))))
            if bx1 < bx0 or by1 < by0:
                continue
            den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
            if abs(den) < 1e-9:
                continue
            gx, gy = np.meshgrid(np.arange(bx0, bx1 + 1) + 0.5, np.arange(by0, by1 + 1) + 0.5)
            l0 = ((y1 - y2) * (gx - x2) + (x2 - x1) * (gy - y2)) / den
            l1 = ((y2 - y0) * (gx - x2) + (x0 - x2) * (gy - y2)) / den
            l2 = 1.0 - l0 - l1
            m = (l0 >= -1e-4) & (l1 >= -1e-4) & (l2 >= -1e-4)
            z = l0 * dz[a] + l1 * dz[b] + l2 * dz[c3]
            sub = zb[by0:by1 + 1, bx0:bx1 + 1]
            upd = m & (z < sub)
            if upd.any():
                sub[upd] = z[upd]
                img[by0:by1 + 1, bx0:bx1 + 1][upd] = rgb
            ntri += 1
    mask = np.zeros((HH, WW), bool)
    for p in items:
        for poly in p.E:
            ex = (poly @ r - xc) * scale + WW / 2
            ey = HH / 2 - (poly @ u - yc) * scale
            ed = poly @ f
            xs, ys, ds = [], [], []
            for i in range(len(poly) - 1):
                L = math.hypot(ex[i + 1] - ex[i], ey[i + 1] - ey[i])
                k = max(2, int(math.ceil(L / 0.7)) + 1)
                t = np.linspace(0.0, 1.0, k)
                xs.append(ex[i] + (ex[i + 1] - ex[i]) * t)
                ys.append(ey[i] + (ey[i + 1] - ey[i]) * t)
                ds.append(ed[i] + (ed[i + 1] - ed[i]) * t)
            if not xs:
                continue
            xs, ys, ds = np.concatenate(xs), np.concatenate(ys), np.concatenate(ds)
            ix, iy = np.floor(xs).astype(int), np.floor(ys).astype(int)
            ok = (ix >= 0) & (ix < WW) & (iy >= 0) & (iy < HH)
            ix, iy, ds = ix[ok], iy[ok], ds[ok]
            vis = ds <= zb[iy, ix] + 0.05 * scale / 10
            mask[iy[vis], ix[vis]] = True
    if mask.any():
        mask = mask | np.roll(mask, 1, 0) | np.roll(mask, 1, 1)
        img[mask] = (35, 30, 30)
    out = Image.fromarray(img).resize((W, H), Image.LANCZOS)
    chemin = '%s/%s%s.png' % (OUTD, nom, TAGV)
    out.save(chemin)
    print('%s  (%d triangles, %.0f s)' % (chemin, ntri, time.time() - T0))
    return chemin


FICH = []
if 'dessus' in VUES:
    T = pieces_touches()
    FICH.append(rendre('Keycaps_apercu_dessus', T, (0, 0, 1), up=(0, 1, 0), W=2200, H=1000))
if 'oblique' in VUES:
    T = pieces_touches() if 'dessus' not in VUES else T
    FICH.append(rendre('Keycaps_apercu_oblique', T, (0.0, -1.0, 1.05), up=(0, 0, 1), W=2200, H=1100))
if 'detail' in VUES or 'coupes' in VUES:
    # touche K08 (« A à { », sculpture R3) remise à l'origine, hors du placement (rotation nulle)
    i = 8
    part = doc.getObject('K%02d' % i)
    c = doc.getObject('K%02d_corps' % i)
    legs = [(k, doc.getObject('K%02d_leg%d' % (i, k))) for k in range(1, 5) if doc.getObject('K%02d_leg%d' % (i, k)) is not None]
    r = rows[i]
    col_c = rgbc(r['color'])
if 'detail' in VUES:
    sc = c.Shape.copy()
    P1 = [Piece(col_c, sc, 0.06, True)] + [Piece(rgbc(r['legend%d_font_color' % k]), o.Shape.copy(), 0.06, True) for k, o in legs]
    FICH.append(rendre('Keycaps_apercu_detail_touche', P1, (0.55, -1.0, 0.85), up=(0, 0, 1), W=1400, H=1100, marge=0.9))
    # éclaté : l'insert est soulevé de 14 mm ; corps retourné (vue du dessous) à droite
    sc2 = sc.copy()
    ex = [Piece(col_c, sc2, 0.06, True)]
    for k, o in legs:
        sk = o.Shape.copy(); sk.translate(Vector(0, 0, 14.0))
        ex.append(Piece(rgbc(r['legend%d_font_color' % k]), sk, 0.06, True))
    FICH.append(rendre('Keycaps_apercu_eclate', ex, (0.55, -1.0, 0.65), up=(0, 0, 1), W=1400, H=1200, marge=0.9))
    # vue du dessous (pied MX et cavité)
    FICH.append(rendre('Keycaps_apercu_dessous', [Piece(col_c, sc, 0.06, True)], (0.3, -0.5, -1.0), up=(0, 1, 0), W=1400, H=1100, marge=0.9))
if 'coupes' in VUES:
    big = 400.0
    def coupe(shape, axe, val=0.0):
        # supprime le demi-espace « axe > val »
        pos = [-big / 2] * 3
        pos[axe] = val
        taille = [big] * 3
        box = Part.makeBox(taille[0], taille[1], taille[2], Vector(*pos))
        return shape.cut(box)
    sc = c.Shape.copy()
    for nom, axe, direction, up in (('Keycaps_apercu_coupe_YZ', 0, (1.0, 0.0, 0.0), (0, 0, 1)),
                                    ('Keycaps_apercu_coupe_XZ', 1, (0.0, 1.0, 0.0), (0, 0, 1))):
        # touche du maître R3 sans légende pour que la coupe montre bien pied et cavité : on coupe à x = 0 ou y = 0
        pc = Piece(col_c, coupe(sc, axe), 0.05, True); pc.cut = (axe, 0.0)
        pls = []
        for k, o in legs:
            pi = Piece(rgbc(r['legend%d_font_color' % k]), coupe(o.Shape.copy(), axe), 0.05, True); pi.cut = (axe, 0.0)
            pls.append(pi)
        FICH.append(rendre(nom, [pc] + pls, direction, up=up, W=1400, H=1000, marge=0.9))
print('\n'.join(FICH))
App.closeDocument(doc.Name)
