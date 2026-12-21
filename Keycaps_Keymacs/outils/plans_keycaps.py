# -*- coding: utf-8 -*-
"""
Plans A3 (PDF) des keycaps Keymacs sur Kyria ergo-L : 6 pages.
  1 disposition 1:1   2 touche R3 cotée 5:1 (dessus, dessous, coupes, pied)   3 comparaison des 4 sculptures
  4 nomenclature des 48 touches   5 paramètres avec statuts   6 contrôles, avertissements et limites
Lit (dans <base>) : entrees/kyria_ergol_v10.csv, Keycaps_parametres.csv, Keycaps_nomenclature.csv, controles_keycaps.json,
_analyse/donnees_plans.json (sections exportées par donnees_plans_keycaps.py).
Usage : python3 plans_keycaps.py <base> <dossier_sortie>
Chaque cote porte son statut : DONNÉE (CSV de Vincent), SOURCE (page web citée), HYPOTHÈSE, CALCULÉ.
"""
import sys, os, csv, json, math, textwrap
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Circle, Rectangle
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib import font_manager, ft2font

BASE = sys.argv[1] if len(sys.argv) > 1 else '/home/vincent/Menuiserie/Keycaps_Keymacs'
OUT = sys.argv[2] if len(sys.argv) > 2 else BASE + '/Plans'
os.makedirs(OUT, exist_ok=True)
DATE = '30/10/2026'
NPAGES = 7
plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['pdf.fonttype'] = 42
_CMAP = ft2font.FT2Font(font_manager.findfont('DejaVu Sans')).get_charmap()

COL_CORPS = {'black': '#2b2b2f', 'red': '#e8604c', 'yellow': '#f1dc6e'}
COL_STATUT = {'MESURÉ': '#7a3d9a', 'DONNÉE': '#1b7f3b', 'SOURCE': '#1f5fa8', 'HYPOTHÈSE': '#c25e00', 'CALCULÉ': '#555555', 'ESTIMÉ': '#c25e00'}
INK = '#1c1c1c'
GRIS = '#8a8a8a'
SCULPT_COL = {'R2': '#0072B2', 'R3': '#009E73', 'R4': '#D55E00', 'Pouce': '#CC79A7'}


def f2(x, n=2):
    return ('%.*f' % (n, x)).replace('.', ',').rstrip('0').rstrip(',') if n else '%d' % round(x)


def fnum(x, n=2):
    s = ('%.*f' % (n, x)).replace('.', ',')
    return s


# ------------------------------------------------------------------ données
KC = {}
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'keycaps_couleurs.py'), encoding='utf-8').read(), KC)
_csv_rows = BASE + '/entrees/touches_courantes.csv'
if not os.path.exists(_csv_rows):
    _csv_rows = BASE + '/entrees/kyria_ergol_v10.csv'
rows = list(csv.DictReader(open(_csv_rows, encoding='utf-8-sig')))
for _r in rows:
    _r['color'] = KC['hexcol'](_r['color'])
    for _k in range(1, 5):
        _r['legend%d_font_color' % _k] = KC['hexcol'](_r['legend%d_font_color' % _k])
NOM_COUL = {'#2B2B30': 'noir', '#E8604C': 'rouge', '#F1DC6E': 'jaune'}


def sombre(h):
    r_, g_, b_ = KC['rgb'](h)
    return 0.299 * r_ + 0.587 * g_ + 0.114 * b_ < 0.45
P, STAT, DESC = {}, {}, {}
for r in csv.reader(open(BASE + '/Keycaps_parametres.csv', encoding='utf-8-sig'), delimiter=';'):
    if r and r[0] != 'Alias (feuille Params)':
        P[r[0]] = float(r[1].replace(',', '.'))
        STAT[r[0]] = r[2]
        DESC[r[0]] = r[3]
nomen = list(csv.DictReader(open(BASE + '/Keycaps_nomenclature.csv', encoding='utf-8-sig'), delimiter=';'))
ctrl = json.load(open(BASE + '/controles_keycaps.json', encoding='utf-8'))
plans = json.load(open(BASE + '/_analyse/donnees_plans.json', encoding='utf-8'))
try:
    _cx = json.load(open(BASE + '/controles_keycaps_XDA.json', encoding='utf-8'))['resume']
    _cd = json.load(open(BASE + '/controles_keycaps_DSA.json', encoding='utf-8'))['resume']
    ctrl_x = fnum(_cx['distance_min_voisines_mm']['min'], 3)
    ctrl_d = fnum(_cd['distance_min_voisines_mm']['min'], 3)
    ctrl_xl = fnum(_cx['maitres']['R2']['xlen'], 2)
    ctrl_xi = ('aucune interférence' if not _cx['interferences_corps'] else 'interférence ' + ', '.join('K%02d/K%02d (%s mm³)' % (i['a'], i['b'], str(i['volume_mm3']).replace('.', ',')) for i in _cx['interferences_corps']))
    ctrl_di = ('aucune interférence' if not _cd['interferences_corps'] else 'interférence ' + ', '.join('K%02d/K%02d' % (i['a'], i['b']) for i in _cd['interferences_corps']))
except Exception:
    ctrl_x, ctrl_d, ctrl_xl, ctrl_xi, ctrl_di = '?', '?', '?', '?', '?'
SC_ROW = {'R2': 'R2', 'R3': 'R3', 'R4': 'R4', 'Thumb': 'Pouce'}


def hexcol(h):
    return KC['hexcol'](h).lower()


def san(t):
    return t.replace('⏯', 'lecture/pause').replace('🎮', 'manette')


def glyph_ok(txt):
    return all(ord(c) in _CMAP for c in txt)


# ------------------------------------------------------------------ primitives de dessin (papier : mm, y vers le haut)
def new_page(titre, sous_titre, num, echelle):
    fig = plt.figure(figsize=(420 / 25.4, 297 / 25.4), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 420)
    ax.set_ylim(0, 297)
    ax.axis('off')
    ax.add_patch(Rectangle((10, 10), 400, 277, fill=False, ec=INK, lw=1.2))
    ax.text(15, 279, titre, fontsize=15, fontweight='bold', va='center', color=INK)
    ax.text(15, 272, sous_titre, fontsize=8.5, va='center', color='#444')
    # cartouche
    ax.add_patch(Rectangle((250, 10), 160, 22, fill=False, ec=INK, lw=0.9))
    ax.plot([250, 410], [21, 21], color=INK, lw=0.5)
    ax.plot([330, 330], [10, 21], color=INK, lw=0.5)
    ax.plot([380, 380], [10, 21], color=INK, lw=0.5)
    ax.text(252, 27, 'Keycaps Keymacs (double injection PU), Kyria ergo-L v10, 48 touches 1U', fontsize=7.4, va='center', color=INK, fontweight='bold')
    ax.text(252, 24, "Reconstruction FreeCAD d'après 4 vidéos Keymacs et le CSV du configurateur ; cotes non lues dans les vidéos = HYPOTHÈSE", fontsize=5.4, va='center', color='#444')
    ax.text(252, 17, 'Plan %d / %d' % (num, NPAGES), fontsize=8, va='center', color=INK)
    ax.text(252, 13, 'Établi le %s' % DATE, fontsize=6.2, va='center', color='#444')
    ax.text(332, 17, 'Échelle', fontsize=6, va='center', color='#444')
    ax.text(332, 13, echelle, fontsize=8, va='center', color=INK)
    ax.text(382, 17, 'Unités', fontsize=6, va='center', color='#444')
    ax.text(382, 13, 'mm', fontsize=8, va='center', color=INK)
    return fig, ax


def legende_statuts(ax, x, y):
    ax.text(x, y, 'Statut des cotes :', fontsize=6.6, color=INK, va='center')
    xx = x + 28
    for k, d in (('DONNÉE', 'CSV de Vincent'), ('SOURCE', 'page web citée'), ('MESURÉ', 'coupe d\'un modèle de référence'), ('HYPOTHÈSE', 'valeur supposée'), ('CALCULÉ', 'déduit du modèle')):
        ax.add_patch(Rectangle((xx, y - 1.3), 4, 2.6, fc=COL_STATUT[k], ec='none'))
        ax.text(xx + 5.5, y, '%s (%s)' % (k, d), fontsize=6.2, color=COL_STATUT[k], va='center')
        xx += 46 if k != 'MESURÉ' else 62


def rrect_pts(w, d, r, n=10):
    hw, hd = w / 2.0, d / 2.0
    r = max(0.01, min(r, hw - 0.01, hd - 0.01))
    pts = []
    for cx, cy, a0 in ((hw - r, hd - r, 0), (-(hw - r), hd - r, 90), (-(hw - r), -(hd - r), 180), (hw - r, -(hd - r), 270)):
        for k in range(n + 1):
            a = math.radians(a0 + 90.0 * k / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


class Vue:
    """Repère d'une vue : (u, v) modèle -> papier ; origine papier (ox, oy), échelle s ; v vers le haut."""
    def __init__(self, ox, oy, s):
        self.ox, self.oy, self.s = ox, oy, s

    def __call__(self, u, v):
        return (self.ox + u * self.s, self.oy + v * self.s)

    def pts(self, lst):
        return [self(u, v) for u, v in lst]


def cote(ax, p1, p2, off, txt, statut=None, side=1, fs=6.6, ext_gap=1.0, tpos=0.5, rot_text=True):
    """Cote alignée entre p1 et p2 (papier), ligne de cote décalée de off (mm papier) du côté 'side' (+1 = à gauche du sens p1->p2)."""
    (x1, y1), (x2, y2) = p1, p2
    dx, dy = x2 - x1, y2 - y1
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    nx, ny = -uy * side, ux * side
    q1 = (x1 + nx * off, y1 + ny * off)
    q2 = (x2 + nx * off, y2 + ny * off)
    sgn = 1 if off >= 0 else -1
    for p, q in ((p1, q1), (p2, q2)):
        ax.plot([p[0] + nx * ext_gap * sgn, q[0] + nx * 1.6 * sgn], [p[1] + ny * ext_gap * sgn, q[1] + ny * 1.6 * sgn], color=INK, lw=0.3)
    ax.annotate('', xy=q1, xytext=q2, arrowprops=dict(arrowstyle='<|-|>,head_length=0.35,head_width=0.12', color=INK, lw=0.45, shrinkA=0, shrinkB=0))
    col = COL_STATUT.get(statut, INK) if statut else INK
    mx, my = q1[0] + (q2[0] - q1[0]) * tpos, q1[1] + (q2[1] - q1[1]) * tpos
    ang = math.degrees(math.atan2(dy, dx))
    if ang > 90:
        ang -= 180
    if ang < -90:
        ang += 180
    if not rot_text:
        ang = 0
    ax.text(mx + nx * 1.2 * sgn, my + ny * 1.2 * sgn, txt, fontsize=fs, color=col, ha='center', va='center', rotation=ang, rotation_mode='anchor',
            bbox=dict(fc='white', ec='none', pad=0.3, alpha=0.85))


def repere(ax, pt, txt, dx, dy, statut=None, fs=6.4, ha='left'):
    col = COL_STATUT.get(statut, INK) if statut else INK
    ax.annotate(txt, xy=pt, xytext=(pt[0] + dx, pt[1] + dy), fontsize=fs, color=col, ha=ha, va='center',
                arrowprops=dict(arrowstyle='-', color=col, lw=0.4, shrinkA=0, shrinkB=0),
                bbox=dict(fc='white', ec='none', pad=0.4, alpha=0.9))


def axes_centres(ax, c, L=6, dash=True):
    ax.plot([c[0] - L, c[0] + L], [c[1], c[1]], color='#c0392b', lw=0.4, ls=(0, (6, 2, 1, 2)))
    ax.plot([c[0], c[0]], [c[1] - L, c[1] + L], color='#c0392b', lw=0.4, ls=(0, (6, 2, 1, 2)))


def hatch_polygon(ax, pts, ang=45, step=1.6, color='#666', lw=0.25):
    """Hachures d'une section (polygone simple) par découpage de droites à l'aide de shapely si disponible, sinon remplissage clair."""
    try:
        from shapely.geometry import Polygon as SPoly, LineString
        poly = SPoly(pts).buffer(0)
        minx, miny, maxx, maxy = poly.bounds
        diag = math.hypot(maxx - minx, maxy - miny)
        cx, cy = (minx + maxx) / 2, (miny + maxy) / 2
        a = math.radians(ang)
        ux, uy = math.cos(a), math.sin(a)
        nx, ny = -uy, ux
        k = -int(diag / step) - 1
        while k * step < diag:
            ox, oy = cx + nx * k * step, cy + ny * k * step
            ln = LineString([(ox - ux * diag, oy - uy * diag), (ox + ux * diag, oy + uy * diag)]).intersection(poly)
            geoms = getattr(ln, 'geoms', [ln])
            for g in geoms:
                if g.is_empty or g.geom_type != 'LineString':
                    continue
                xs, ys = g.xy
                ax.plot(xs, ys, color=color, lw=lw, solid_capstyle='butt')
            k += 1
    except Exception:
        ax.add_patch(Polygon(pts, closed=True, fc='#dcdcdc', ec='none', zorder=0))


# ------------------------------------------------------------------ PAGE 1 : disposition 1:1
def page1():
    fig, ax = new_page('Plan 1 : disposition des 48 touches (vue de dessus)',
                       "Positions et rotations lues dans le CSV de Vincent (x vers la droite, z vers le bas de l'écran) ; touche 1U, base %s mm ; légendes telles que dans le CSV (police DejaVu Sans)." % fnum(P['base_w'], 1),
                       1, '1:1 (impression A3 à 100 %)')
    ox, ytop = 44.0, 262.0
    X = lambda x: ox + x
    Y = lambda z: ytop - z
    bw, bd, tw, td = P['base_w'], P['base_d'], P['top_w'], P['top_d']
    for i, r in enumerate(rows):
        x, z, rot = float(r['x']), float(r['z']), float(r['y_rotation'])
        a = math.radians(rot)
        c, s = math.cos(a), math.sin(a)
        # repère local de la touche : u vers la droite, v vers l'arrière (= vers le haut du plan) ; rotation horaire
        def loc(u, v):
            # point de la touche (u, v) -> papier ; horaire visuelle de rot degrés
            dxp = u * c + v * s
            dyp = -u * s + v * c
            return (X(x) + dxp, Y(z) + dyp)
        base = [loc(u, v) for u, v in rrect_pts(bw, bd, P['r_base'])]
        ax.add_patch(Polygon(base, closed=True, fc=hexcol(r['color']), ec=INK, lw=0.7))
        sc = SC_ROW[r['row']]
        tdp = td * math.cos(math.radians(P['tilt_' + sc]))
        top = [loc(u, v) for u, v in rrect_pts(tw, tdp, P['r_top'])]
        ax.add_patch(Polygon(top, closed=True, fc='none', ec='#ffffff' if sombre(r['color']) else '#333333', lw=0.3, ls=(0, (3, 2)), alpha=0.7))
        for k in range(1, 5):
            t = r['legend%d_text' % k]
            if not t:
                continue
            fs_mm = float(r['legend%d_font_size' % k] or 0)
            if fs_mm < 1.0:
                continue
            if not glyph_ok(t):
                t = {'⏯': '▶ ‖', '🎮': 'manette'}.get(t, '?')
                if not glyph_ok(t):
                    t = '?'
            ou, ov = float(r['legend%d_offset_x' % k] or 0), float(r['legend%d_offset_y' % k] or 0)
            px, py = loc(ou, ov)
            al = r['legend%d_align' % k].strip().lower()
            ha = {'right': 'right', 'left': 'left'}.get(al, 'center')
            ax.text(px, py, t, fontsize=fs_mm * 72 / 25.4 * (0.66 if len(t) > 3 else 0.9), color=hexcol(r['legend%d_font_color' % k]), ha=ha, va='center',
                    rotation=-rot, rotation_mode='anchor', fontweight='bold' if r['legend%d_font_bold' % k].upper() == 'TRUE' else 'normal', zorder=5)
        idc = '#ffffff' if sombre(r['color']) else '#222222'
        px, py = loc(-bw / 2 + 2.2, -bd / 2 + 2.0)
        ax.text(px, py, 'K%02d' % i, fontsize=4.4, color=idc, ha='left', va='center', rotation=-rot, rotation_mode='anchor', alpha=0.9, zorder=6)
        if abs(rot) > 0.5:
            px, py = loc(0, -bd / 2 - 3.2)
            ax.text(px, py, '%s°' % f2(rot, 0).replace('-', '−'), fontsize=5.6, color=COL_STATUT['DONNÉE'], ha='center', va='center', zorder=6)
    # cotes : pas entre touches (DONNÉE), base (SOURCE), étendue (CALCULÉ)
    def croix(px, py):
        ax.plot([px - 1.2, px + 1.2], [py, py], color='#c0392b', lw=0.4, zorder=7)
        ax.plot([px, px], [py - 1.2, py + 1.2], color='#c0392b', lw=0.4, zorder=7)
    for (xx, zz) in ((15.24, 32.38), (15.24, 51.44), (34.29, 32.38), (53.34, 20.48)):
        croix(X(xx), Y(zz))
    cote(ax, (X(15.24), Y(32.38)), (X(15.24), Y(51.44)), 15.0, '19,05', 'DONNÉE', side=-1, ext_gap=0.0)
    cote(ax, (X(34.29), Y(32.38)), (X(53.34), Y(32.38)), 0.0001, '', None) if False else None
    # pas horizontal : au-dessus du bloc gauche, extensions depuis les centres de K03 et K04
    ycote = Y(2.0)
    for xx, zz in ((34.29, 32.38), (53.34, 20.48)):
        ax.plot([X(xx), X(xx)], [Y(zz) + 0.8, ycote + 1.6], color=INK, lw=0.3, zorder=7)
    ax.annotate('', xy=(X(34.29), ycote), xytext=(X(53.34), ycote), arrowprops=dict(arrowstyle='<|-|>,head_length=0.35,head_width=0.12', color=INK, lw=0.45, shrinkA=0, shrinkB=0))
    ax.text(X(43.8), ycote + 2.4, '19,05', fontsize=6.6, color=COL_STATUT['DONNÉE'], ha='center', va='center')
    # largeur de base, au-dessus de K00
    cote(ax, (X(15.24) - bw / 2, Y(32.38 - bd / 2)), (X(15.24) + bw / 2, Y(32.38 - bd / 2)), 5.0, 'base %s' % fnum(bw, 1), 'SOURCE', side=1, ext_gap=0.5)
    # étendue entre centres extrêmes (CALCULÉ)
    xmin, xmax = min(float(r['x']) for r in rows), max(float(r['x']) for r in rows)
    zmin, zmax = min(float(r['z']) for r in rows), max(float(r['z']) for r in rows)
    yE = Y(zmax) - 17
    ax.annotate('', xy=(X(xmin), yE), xytext=(X(xmax), yE), arrowprops=dict(arrowstyle='<|-|>,head_length=0.35,head_width=0.12', color=INK, lw=0.45, shrinkA=0, shrinkB=0))
    for xx in (xmin, xmax):
        ax.plot([X(xx), X(xx)], [Y(zmax) - 12.5, yE - 2.0], color=INK, lw=0.3)
    ax.text(X((xmin + xmax) / 2), yE + 2.6, 'entre centres extrêmes (K00 et K39) : %s' % fnum(xmax - xmin, 2), fontsize=6.6, color=COL_STATUT['CALCULÉ'], ha='center', va='center',
            bbox=dict(fc='white', ec='none', pad=0.3))
    # échelle graphique 50 mm
    sx0, sy0 = X(0) + 4, 166
    ax.plot([sx0, sx0 + 50], [sy0, sy0], color=INK, lw=1.4)
    for k in range(0, 51, 10):
        ax.plot([sx0 + k, sx0 + k], [sy0 - 1.2, sy0 + 1.2], color=INK, lw=0.6)
    ax.text(sx0 + 25, sy0 + 3.0, 'échelle 1:1 : 50 mm', fontsize=6.4, ha='center', va='center')
    # notes
    notes = [
        "Lecture de la disposition",
        "• Chaque touche porte son numéro Kxx (ordre du CSV : main gauche K00 à K23, main droite K24 à K47).",
        "• Rotation indiquée en degrés (vert = DONNÉE du CSV), sens horaire vu de dessus, autour de l'axe vertical de la touche.",
        "• Trait pointillé clair : contour du dessus de la touche (%s × %s mm, HYPOTHÈSE)." % (fnum(tw, 1), fnum(td, 1)),
        "• Légendes : couleurs du CSV ; la touche K20 « espace » (corps 0,5 dans le CSV) n'a pas de légende 1 tracée ;",
        "   les pictogrammes lecture/pause et manette sont absents de la police : remplacés ici par « ▶ ‖ » et « manette » ; pictogrammes simplifiés dans le modèle FreeCAD.",
        "• Nombre de touches par couleur de corps : noir %d, rouge %d, jaune %d (couleurs modifiables touche par touche dans la feuille Touches du fichier FreeCAD)." % tuple(sum(1 for r in rows if r['color'] == KC['hexcol'](c)) for c in ('black', 'red', 'yellow')),
        "• Repère de la scène FreeCAD : x = x du CSV ; y = −z du CSV ; la rotation du CSV est appliquée autour de Z (sens horaire).",
    ]
    for k, t in enumerate(notes):
        ax.text(15, 128 - k * 5.6, t, fontsize=7.2 if k else 8.6, fontweight='bold' if k == 0 else 'normal', va='center', color=INK)
    legende_statuts(ax, 15, 80)
    # pastilles de couleur
    for k, (c, nom) in enumerate((('black', 'noir'), ('red', 'rouge'), ('yellow', 'jaune'))):
        ax.add_patch(Rectangle((15 + k * 38, 66), 6, 6, fc=hexcol(c), ec=INK, lw=0.5))
        ax.text(23 + k * 38, 69, 'corps %s' % nom, fontsize=6.8, va='center')
    return fig


# ------------------------------------------------------------------ PAGE 2 : touche R3 cotée
def section_poly(nom, plan):
    return [tuple(p) for p in plans[nom][plan][0]]


def page2(sc='R3'):
    fig, ax = new_page('Plan 2 : touche 1U, sculpture %s, sans légende (vues et coupes cotées)' % sc,
                       "Repère local : origine au centre de la base, au bas de la jupe ; X vers la droite, Y vers l'arrière (côté opposé à l'utilisateur), Z vers le haut. Sculpture %s : rangée %s du CSV." % (sc, {'R2': 'R2 (haut)', 'R3': 'R3 (milieu)', 'R4': 'R4 (bas)', 'Pouce': 'pouce'}[sc]),
                       2, '5:1 (pied 10:1)')
    S = 5.0
    bw, bd, tw, td = P['base_w'], P['base_d'], P['top_w'], P['top_d']
    tilt = P['tilt_' + sc]
    hmax = P['h_' + sc]
    yz, xz = section_poly(sc, 'YZ'), section_poly(sc, 'XZ')
    # ---- vue de dessus
    V1 = Vue(95, 200, S)
    ax.add_patch(Polygon(V1.pts(rrect_pts(bw, bd, P['r_base'])), closed=True, fc='#f2f2f2', ec=INK, lw=1.0))
    tdp = td * math.cos(math.radians(tilt))
    ax.add_patch(Polygon(V1.pts(rrect_pts(tw, tdp, P['r_top'])), closed=True, fc='#e2e2e2', ec=INK, lw=0.9))
    ax.add_patch(Polygon(V1.pts(rrect_pts(bw - 2 * P['paroi'], bd - 2 * P['paroi'], max(P['r_base'] - P['paroi'], 0.3))), closed=True, fc='none', ec=INK, lw=0.5, ls=(0, (4, 2))))
    ax.add_patch(Polygon(V1.pts(rrect_pts(tw - 2 * P['paroi'], tdp - 2 * P['paroi'], max(P['r_top'] - P['paroi'], 0.3))), closed=True, fc='none', ec=INK, lw=0.5, ls=(0, (4, 2))))
    zl = V1.pts(rrect_pts(tw - 2 * P['leg_marge'], tdp - 2 * P['leg_marge'], 0.5))
    ax.add_patch(Polygon(zl, closed=True, fc='none', ec=COL_STATUT['HYPOTHÈSE'], lw=0.5, ls=(0, (1, 2))))
    ax.add_patch(Circle(V1(0, 0), P['pied_d'] / 2 * S, fc='none', ec=INK, lw=0.5, ls=(0, (4, 2))))
    axes_centres(ax, V1(0, 0), 5 * S / 2 + 4)
    ax.text(V1(0, 0)[0], V1(0, bd / 2)[1] + 5, 'Vue de dessus', fontsize=8.5, fontweight='bold', ha='center', color=INK)
    cote(ax, V1(-bw / 2, -bd / 2), V1(bw / 2, -bd / 2), 6.5, '%s' % fnum(bw, 1), 'SOURCE', side=1)
    cote(ax, V1(-bw / 2, -bd / 2), V1(-bw / 2, bd / 2), 8.0, '%s' % fnum(bd, 1), 'SOURCE', side=-1)
    cote(ax, V1(-tw / 2, tdp / 2), V1(tw / 2, tdp / 2), 6.0, '%s' % fnum(tw, 1), 'HYPOTHÈSE', side=1)
    cote(ax, V1(tw / 2, -tdp / 2), V1(tw / 2, tdp / 2), 14.0, '%s (×cos %s°)' % (fnum(td, 1), f2(abs(tilt), 0)), 'HYPOTHÈSE', side=-1)
    repere(ax, V1(-bw / 2 + 0.35, bd / 2 - 0.35), 'R base %s' % fnum(P['r_base'], 1), -14, 7, 'HYPOTHÈSE', ha='right')
    repere(ax, V1(-tw / 2 + 0.6, tdp / 2 - 0.6), 'R dessus %s' % fnum(P['r_top'], 1), -20, 4, 'HYPOTHÈSE', ha='right')
    repere(ax, V1(tw / 2 - P['leg_marge'], tdp / 2 - P['leg_marge'] - 0.6), 'zone de légende %s × %s (marge %s)' % (fnum(tw - 2 * P['leg_marge'], 1), fnum(tdp - 2 * P['leg_marge'], 1), fnum(P['leg_marge'], 1)), 22, 19, 'HYPOTHÈSE', ha='left')
    # ---- coupe B-B (plan y = 0, vue de face) : XZ
    V2 = Vue(95, 78, S)
    ax.text(V2(0, 0)[0], V2(0, 0)[1] - 17, 'Coupe B-B (plan y = 0), vue de face', fontsize=8.5, fontweight='bold', ha='center', color=INK)
    sp = V2.pts(xz)
    hatch_polygon(ax, sp, 45)
    ax.add_patch(Polygon(sp, closed=True, fc='none', ec=INK, lw=1.0))
    ax.plot([V2(-11, 0)[0], V2(11, 0)[0]], [V2(0, 0)[1]] * 2, color=GRIS, lw=0.5)
    cote(ax, V2(-bw / 2, 0), V2(bw / 2, 0), -5.0, '%s' % fnum(bw, 1), 'SOURCE', side=1)
    zt = max(p[1] for p in xz)
    cote(ax, V2(bw / 2, 0), V2(bw / 2, zt), 6.0, '%s' % fnum(zt, 2), 'CALCULÉ', side=-1)
    zdish = max(p[1] for p in xz if abs(p[0]) < tw / 2 - 0.5)
    xi = [p for p in xz if p[1] > 6.0 and abs(p[0]) < 6 and p[1] < zdish - 0.2]
    zceil = max(p[1] for p in xi) if xi else None
    if zceil:
        repere(ax, V2(-4.4, zceil), 'plafond de la cavité z = %s' % fnum(zceil, 2), -10, -14, 'CALCULÉ', ha='right')
    repere(ax, V2(-6.3, 3.0), 'paroi %s ⊥ (parois inclinées)' % fnum(P['paroi'], 1), -12, 6, 'HYPOTHÈSE', ha='right')
    repere(ax, V2(0, zdish), 'cuvette cylindrique d\'axe X : le fond est plat dans cette coupe', 0, 9, 'HYPOTHÈSE', ha='center')
    repere(ax, V2(-2.4, 2.2), 'croix : fente de %s × %s' % (fnum(P['croix_L'], 2), fnum(P['croix_e'], 2)), 14, -9, 'SOURCE', ha='left')
    # ---- coupe A-A (plan x = 0, vue de droite) : YZ
    V3 = Vue(215, 78, S)
    ax.text(V3(0, 0)[0], V3(0, 0)[1] - 17, 'Coupe A-A (plan x = 0), vue de droite (arrière à droite)', fontsize=8.5, fontweight='bold', ha='center', color=INK)
    sp3 = V3.pts(yz)
    hatch_polygon(ax, sp3, 45)
    ax.add_patch(Polygon(sp3, closed=True, fc='none', ec=INK, lw=1.0))
    ax.plot([V3(-11, 0)[0], V3(11, 0)[0]], [V3(0, 0)[1]] * 2, color=GRIS, lw=0.5)
    cote(ax, V3(-bd / 2, 0), V3(bd / 2, 0), -5.0, '%s' % fnum(bd, 1), 'SOURCE', side=1)
    arc = [p for p in yz if p[1] >= 0.85 * max(q[1] for q in yz) and abs(p[0]) < bd / 2 - 2.0]
    pf = min(arc, key=lambda p: p[0])
    pb = max(arc, key=lambda p: p[0])
    pm = min(arc, key=lambda p: p[1])
    ax.plot([V3(pf[0], pf[1])[0], V3(pb[0], pb[1])[0]], [V3(pf[0], pf[1])[1], V3(pb[0], pb[1])[1]], color=COL_STATUT['HYPOTHÈSE'], lw=0.5, ls=(0, (6, 2, 1, 2)))
    ang = math.degrees(math.atan2(pb[1] - pf[1], pb[0] - pf[0]))
    cote(ax, V3(bd / 2, 0), V3(bd / 2, pb[1]), 6.0, 'H arrière %s' % fnum(pb[1], 2), 'HYPOTHÈSE' if abs(pb[1] - hmax) < 0.02 else 'CALCULÉ', side=-1)
    cote(ax, V3(-bd / 2, 0), V3(-bd / 2, pf[1]), 6.0, 'H avant %s' % fnum(pf[1], 2), 'CALCULÉ', side=1)
    ax.text(V3(0, pb[1])[0], V3(0, pb[1])[1] + 14, 'dessus incliné de %s° (modèle : %s°)' % (f2(abs(ang), 1), fnum(tilt, 0).replace('-', '−')), fontsize=6.8,
            color=COL_STATUT['HYPOTHÈSE'], ha='center', va='center')
    repere(ax, V3(pm[0], pm[1]), 'cuvette R %s, flèche %s' % (fnum(P['dish_R'], 0), fnum(P['dish_prof'], 1)), -4, 9, 'HYPOTHÈSE', ha='right')
    repere(ax, V3(-2.75, 3.0), 'pied Ø %s' % fnum(P['pied_d'], 1), -12, -6, 'HYPOTHÈSE', ha='right')
    # ---- vue de dessous
    V4 = Vue(250, 200, S)
    ax.add_patch(Polygon(V4.pts(rrect_pts(bw, bd, P['r_base'])), closed=True, fc='#f2f2f2', ec=INK, lw=1.0))
    ax.add_patch(Polygon(V4.pts(rrect_pts(bw - 2 * P['paroi'], bd - 2 * P['paroi'], max(P['r_base'] - P['paroi'], 0.3))), closed=True, fc='#fafafa', ec=INK, lw=0.7))
    ax.add_patch(Circle(V4(0, 0), P['pied_d'] / 2 * S, fc='#d9d9d9', ec=INK, lw=0.8))
    L, t = P['croix_L'], P['croix_e']
    for (w_, d_) in ((L, t), (t, L)):
        ax.add_patch(Rectangle(V4(-w_ / 2, -d_ / 2), w_ * S, d_ * S, fc='white', ec=INK, lw=0.6))
    axes_centres(ax, V4(0, 0), 14)
    ax.text(V4(0, 0)[0], V4(0, bd / 2)[1] + 5, 'Vue de dessous (touche retournée autour de X)', fontsize=8.5, fontweight='bold', ha='center', color=INK)
    cote(ax, V4(-(bw / 2 - P['paroi']), -bd / 2), V4(bw / 2 - P['paroi'], -bd / 2), 6.5, '%s cavité (calculé)' % fnum(bw - 2 * P['paroi'], 1), 'CALCULÉ', side=1)
    ax.text(V4(0, 0)[0], V4(0, -bd / 2)[1] - 3.0, 'arrière', fontsize=6.2, color='#444', ha='center', va='center')
    # ---- détail du pied 10:1
    S2 = 10.0
    V5 = Vue(350, 216, S2)
    ax.add_patch(Circle(V5(0, 0), P['pied_d'] / 2 * S2, fc='#d9d9d9', ec=INK, lw=0.9))
    for (w_, d_) in ((L, t), (t, L)):
        ax.add_patch(Rectangle(V5(-w_ / 2, -d_ / 2), w_ * S2, d_ * S2, fc='white', ec=INK, lw=0.7))
    axes_centres(ax, V5(0, 0), P['pied_d'] / 2 * S2 + 6)
    ax.text(V5(0, 0)[0], V5(0, 0)[1] + P['pied_d'] / 2 * S2 + 17, 'Détail du pied (type MX, 10:1)', fontsize=8.5, fontweight='bold', ha='center')
    cote(ax, V5(-L / 2, -t / 2), V5(L / 2, -t / 2), 2.0 + 0 * (P['pied_d'] / 2 * S2), 'croix %s' % fnum(L, 2), 'SOURCE', side=1, ext_gap=0.0) if False else None
    cote(ax, V5(-L / 2, P['pied_d'] / 2), V5(L / 2, P['pied_d'] / 2), 6.0, 'croix %s' % fnum(L, 2), 'SOURCE', side=-1, ext_gap=0.0)
    cote(ax, V5(-t / 2, L / 2), V5(t / 2, L / 2), 0.01, '', None) if False else None
    cote(ax, V5(-t / 2, -P['pied_d'] / 2), V5(t / 2, -P['pied_d'] / 2), 5.0, 'e = %s' % fnum(t, 2), 'SOURCE', side=1, ext_gap=0.0, rot_text=False)
    cote(ax, V5(-P['pied_d'] / 2, 0), V5(P['pied_d'] / 2, 0), -0.01, '', None) if False else None
    cote(ax, V5(P['pied_d'] / 2, -P['pied_d'] / 2), V5(P['pied_d'] / 2, P['pied_d'] / 2), 6.0, 'Ø %s' % fnum(P['pied_d'], 1), 'HYPOTHÈSE', side=-1, ext_gap=0.0)
    ax.text(V5(0, 0)[0], V5(0, -P['pied_d'] / 2)[1] - 13, "profondeur de la croix %s (HYPOTHÈSE) ; le pied des vidéos est de type Alps :\nle pied MX est une adaptation (voir le rapport)" % fnum(P['croix_prof'], 1),
            fontsize=5.8, ha='center', va='top', color='#444')
    # ---- tableau des cotes
    tx, ty = 292, 150
    ax.text(tx, ty, 'Paramètres de cette sculpture', fontsize=8.5, fontweight='bold', va='center')
    lignes = [('Hauteur totale h_%s' % sc, fnum(hmax, 2), STAT['h_' + sc]),
              ('Inclinaison du dessus', f2(tilt, 1).replace('-', '−') + ' °', STAT['tilt_' + sc]),
              ('Base (X × Y)', '%s × %s' % (fnum(bw, 1), fnum(bd, 1)), STAT['base_w']),
              ('Dessus (X × Y, dans son plan)', '%s × %s' % (fnum(tw, 1), fnum(td, 1)), STAT['top_w']),
              ('Rayons base / dessus', '%s / %s' % (fnum(P['r_base'], 1), fnum(P['r_top'], 1)), STAT['r_base']),
              ('Paroi / plafond sous le dessus', '%s / %s' % (fnum(P['paroi'], 1), fnum(P['ep_dessus'], 1)), STAT['paroi']),
              ('Cuvette : rayon / flèche', '%s / %s' % (fnum(P['dish_R'], 0), fnum(P['dish_prof'], 1)), STAT['dish_R']),
              ('Pied : Ø / bas du pied', '%s / %s' % (fnum(P['pied_d'], 1), fnum(P['pied_bas'], 1)), STAT['pied_d']),
              ('Croix : longueur / épaisseur', '%s / %s' % (fnum(P['croix_L'], 2), fnum(P['croix_e'], 2)), STAT['croix_L']),
              ('Profondeur de la croix', fnum(P['croix_prof'], 1), STAT['croix_prof']),
              ('Pas entre touches', fnum(P['pas'], 2), STAT['pas']),
              ('Volume du corps (modèle)', '%s mm³' % fnum(plans[sc]['volume'], 0), 'CALCULÉ')]
    for k, (a, b, s_) in enumerate(lignes):
        y = ty - 8 - k * 7.4
        ax.plot([tx, 408], [y - 3.7, y - 3.7], color='#cccccc', lw=0.4)
        ax.text(tx, y, a, fontsize=6.9, va='center', color=INK)
        ax.text(372, y, b, fontsize=6.9, va='center', ha='right', color=INK, fontweight='bold')
        ax.text(375, y, s_, fontsize=6.0, va='center', color=COL_STATUT.get(s_, INK))
    legende_statuts(ax, 15, 40)
    ax.text(15, 33, "Coupes tracées d'après le STEP « Keycap_%s_sans_legende.step » (aucune cote mesurée sur les vidéos : elles n'en donnent pas). Hachures = matière." % sc, fontsize=6.4, color='#444', va='center')
    ax.text(15, 28, "H arrière = hauteur maximale de la touche (bas de jupe = 0). La cuvette creuse le dessus : son fond est le point le plus bas du dessus.", fontsize=6.4, color='#444', va='center')
    return fig


# ------------------------------------------------------------------ PAGE 3 : les 4 sculptures
def page3():
    fig, ax = new_page('Plan 3 : les quatre sculptures (coupe A-A, x = 0)',
                       "Même échelle pour les quatre : R2, R3, R4 (rangées du CSV) et pouce. Hauteurs et inclinaisons = HYPOTHÈSE (plage de profils type Cherry d'après keycapspecs.com), les vidéos n'en donnent aucune.",
                       3, '4:1 et 8:1')
    S = 4.0
    cent = {'R2': 70, 'R3': 160, 'R4': 250, 'Pouce': 340}
    nrow = {sc: sum(1 for r in rows if SC_ROW[r['row']] == sc) for sc in cent}
    for sc, cx in cent.items():
        V = Vue(cx + 8, 190, S)
        yz = section_poly(sc, 'YZ')
        sp = V.pts(yz)
        hatch_polygon(ax, sp, 45, step=1.3)
        ax.add_patch(Polygon(sp, closed=True, fc='none', ec=SCULPT_COL[sc], lw=1.3))
        ax.plot([V(-11, 0)[0], V(11, 0)[0]], [V(0, 0)[1]] * 2, color=GRIS, lw=0.5)
        hm = max(p[1] for p in yz)
        cote(ax, V(P['base_d'] / 2, 0), V(P['base_d'] / 2, hm), 6.0, '%s' % fnum(hm, 2), 'HYPOTHÈSE', side=-1)
        cote(ax, V(-P['base_d'] / 2, 0), V(P['base_d'] / 2, 0), -5.0, '%s' % fnum(P['base_d'], 1), 'SOURCE', side=1)
        ax.text(V(0, 0)[0], V(0, 0)[1] + 56, 'Sculpture %s' % sc, fontsize=10, fontweight='bold', ha='center', color=SCULPT_COL[sc])
        ax.text(V(0, 0)[0], V(0, 0)[1] + 51.5, 'inclinaison %s°' % fnum(P['tilt_' + sc], 0).replace('-', '−'), fontsize=7, ha='center', color=COL_STATUT['HYPOTHÈSE'])
        ax.text(V(0, 0)[0], V(0, 0)[1] - 13, '%d touches' % nrow[sc], fontsize=7, ha='center', color=INK)
    # superposition 8:1
    S2 = 8.0
    V = Vue(120, 62, S2)
    ax.text(V(0, 0)[0], V(0, 0)[1] + 100, 'Superposition des profils (8:1)', fontsize=9, fontweight='bold', ha='center')
    for sc in cent:
        yz = section_poly(sc, 'YZ')
        pts = V.pts(yz)
        ax.add_patch(Polygon(pts, closed=True, fc='none', ec=SCULPT_COL[sc], lw=1.4))
    ax.plot([V(-10, 0)[0], V(10, 0)[0]], [V(0, 0)[1]] * 2, color=GRIS, lw=0.5)
    for k, sc in enumerate(cent):
        ax.plot([V(-9.2, 0)[0] + k * 28, V(-9.2, 0)[0] + k * 28 + 8], [V(0, 0)[1] - 8] * 2, color=SCULPT_COL[sc], lw=1.6)
        ax.text(V(-9.2, 0)[0] + k * 28 + 10, V(0, 0)[1] - 8, sc, fontsize=7, va='center', color=SCULPT_COL[sc])
    # tableau
    tx, ty = 215, 108
    ax.text(tx, ty + 7, 'Tableau des sculptures', fontsize=9, fontweight='bold', va='center')
    en = ['Sculpture', 'Touches', 'H max', 'H plan (centre)', 'Incl.', 'Volume corps (mm³)']
    cx_ = [tx, tx + 28, tx + 52, tx + 76, tx + 112, tx + 134]
    for c_, t_ in zip(cx_, en):
        ax.text(c_, ty, t_, fontsize=6.6, fontweight='bold', va='center')
    ax.plot([tx, 410 - 3], [ty - 3, ty - 3], color=INK, lw=0.5)
    for k, sc in enumerate(cent):
        y = ty - 9 - k * 7.4
        m = ctrl['resume']['maitres'][sc]
        vals = [sc, str(nrow[sc]), fnum(m['hauteur_max'], 2), fnum(m['h_plan_centre'], 2), fnum(P['tilt_' + sc], 0).replace('-', '−') + '°', fnum(m['volume'], 1)]
        for c_, v_ in zip(cx_, vals):
            ax.text(c_, y, v_, fontsize=6.9, va='center', color=SCULPT_COL[sc] if c_ == tx else INK, fontweight='bold' if c_ == tx else 'normal')
        ax.plot([tx, 407], [y - 3.7, y - 3.7], color='#cccccc', lw=0.4)
    ax.text(tx, ty - 44, "H max : point le plus haut de la touche, bas de jupe = 0.", fontsize=6.4, color='#444', va='center')
    ax.text(tx, ty - 49, "H plan (centre) : hauteur du plan du dessus au centre, avant creusement de la cuvette (calculée pour obtenir H max).", fontsize=6.4, color='#444', va='center')
    ax.text(tx, ty - 54, "Rangées du CSV : R2 → sculpture R2, R3 → R3, R4 → R4, Thumb → Pouce (toutes les touches des pouces ont la même sculpture).", fontsize=6.4, color='#444', va='center')
    ax.text(tx, ty - 59, "Le modèle utilise donc 4 sculptures pour 48 touches : la forme ne dépend pas de la légende, seule la découpe de légende change.", fontsize=6.4, color='#444', va='center')
    legende_statuts(ax, 15, 40)
    return fig


# ------------------------------------------------------------------ PAGE 4 : nomenclature
def page4():
    fig, ax = new_page('Plan 4 : nomenclature des 48 touches',
                       "Tableau issu de Keycaps_nomenclature.csv (généré avec le modèle). Chaque touche = 1 pièce « corps » + 1 pièce « insert » par légende tracée ; couleurs lues dans la feuille Touches du fichier FreeCAD (modifiables touche par touche et caractère par caractère).",
                       4, 'sans objet')
    cols = [('Id', 0, 'left'), ('Rangée', 9, 'left'), ('Sculpt.', 22, 'left'), ('Corps', 35, 'left'), ('Légendes', 55, 'left'), ('Coul. légendes', 92, 'left'),
            ('x', 128, 'right'), ('z', 141, 'right'), ('Rot. °', 153, 'right'), ('Inserts', 157, 'left')]
    for blk, x0 in enumerate((15, 214)):
        y0 = 258
        for name, dx, al in cols:
            ax.text(x0 + dx, y0, name, fontsize=6.6, fontweight='bold', va='center', ha=al, color=INK)
        ax.plot([x0, x0 + 190], [y0 - 3.2, y0 - 3.2], color=INK, lw=0.6)
        for k in range(24):
            n = nomen[blk * 24 + k]
            y = y0 - 8.4 - k * 8.6
            if k % 2 == 0:
                ax.add_patch(Rectangle((x0, y - 4.2), 190, 8.6, fc='#f4f4f4', ec='none', zorder=0))
            ax.text(x0 + 0, y, 'K%02d' % int(n['Id']), fontsize=6.8, va='center', fontweight='bold')
            ax.text(x0 + 9, y, n['Rangée'], fontsize=6.8, va='center')
            ax.text(x0 + 22, y, n['Sculpture'], fontsize=6.8, va='center', color=SCULPT_COL[n['Sculpture']], fontweight='bold')
            hc = KC['hexcol'](n['Couleur du corps'])
            ax.add_patch(Rectangle((x0 + 35, y - 2.1), 4.2, 4.2, fc=hc, ec=INK, lw=0.4))
            ax.text(x0 + 40.5, y, NOM_COUL.get(hc, hc.lower()), fontsize=6.5, va='center')
            leg = n['Légendes'] or '(vierge)'
            if not glyph_ok(leg):
                leg = leg.replace('⏯', 'lecture/pause').replace('🎮', 'manette')
                leg = ''.join(ch if ord(ch) in _CMAP else '?' for ch in leg)
            ax.text(x0 + 55, y, leg, fontsize=6.8, va='center', color=INK)
            coul = [c for c in n['Couleurs des légendes'].split(',') if c.strip()]
            for j, c in enumerate(coul):
                ax.add_patch(Rectangle((x0 + 92 + j * 5.6, y - 2.1), 4.2, 4.2, fc=KC['hexcol'](c), ec=INK, lw=0.4))
            if not coul:
                ax.text(x0 + 92, y, 'aucune', fontsize=6.2, va='center', color=GRIS)
            ax.text(x0 + 128, y, fnum(float(n['x (mm)'].replace(',', '.')), 2), fontsize=6.6, va='center', ha='right')
            ax.text(x0 + 141, y, fnum(float(n['z (mm)'].replace(',', '.')), 2), fontsize=6.6, va='center', ha='right')
            ax.text(x0 + 153, y, n['Rotation (°, sens horaire)'].replace('-', '−'), fontsize=6.6, va='center', ha='right')
            ins = [t.strip() for t in n['Inserts'].split(',') if t.strip()]
            if ins:
                ax.text(x0 + 157, y, 'K%02d : ' % int(n['Id']) + '+'.join(t.split('_')[-1] for t in ins), fontsize=6.0, va='center', color='#444')
            else:
                ax.text(x0 + 157, y, 'aucun', fontsize=6.2, va='center', color=GRIS)
    ax.text(15, 40, "x et z : coordonnées du CSV (DONNÉE), au centre de la touche. Rot. : rotation autour de l'axe vertical, sens horaire vu de dessus (DONNÉE).", fontsize=6.4, color='#444', va='center')
    ax.text(15, 35, "Pastilles de « Coul. légendes » : une par insert (leg1, leg2, …), dans l'ordre des légendes du CSV ; K20 : seule la légende 2 (« Nav ») est tracée. Couleurs affichées = celles de la feuille Touches.", fontsize=6.4, color='#444', va='center')
    return fig


# ------------------------------------------------------------------ PAGE 5 : paramètres
def page5():
    fig, ax = new_page('Plan 5 : paramètres du modèle et statut de chaque valeur',
                       "Feuille « Params » du fichier FreeCAD ; valeurs modifiables dans la feuille Params puis macro « Keycaps_mettre_a_jour » (régénération complète, ≈ 30 s).",
                       5, 'sans objet')
    y = 260
    ax.text(15, y, 'Alias', fontsize=7, fontweight='bold', va='center')
    ax.text(58, y, 'Valeur', fontsize=7, fontweight='bold', va='center', ha='right')
    ax.text(62, y, 'Statut', fontsize=7, fontweight='bold', va='center')
    ax.text(90, y, 'Description et source', fontsize=7, fontweight='bold', va='center')
    ax.plot([15, 408], [y - 3, y - 3], color=INK, lw=0.6)
    y -= 4.0
    for k, (a, v) in enumerate(P.items()):
        desc = DESC[a]
        lines = textwrap.wrap(desc, 150)
        h = 3.9 * len(lines) + 2.2
        if k % 2 == 0:
            ax.add_patch(Rectangle((15, y - h), 393, h, fc='#f4f4f4', ec='none', zorder=0))
        ym = y - h / 2
        ax.text(16, ym, a, fontsize=6.8, va='center', fontweight='bold', family='DejaVu Sans Mono')
        ax.text(58, ym, (fnum(v, 2).rstrip('0').rstrip(',') if v != int(v) else str(int(v))).replace('-', '−'), fontsize=6.8, va='center', ha='right')
        ax.text(62, ym, STAT[a], fontsize=6.6, va='center', color=COL_STATUT.get(STAT[a], INK), fontweight='bold')
        for j, ln in enumerate(lines):
            ax.text(90, y - 1.1 - 3.9 * (j + 0.5), ln, fontsize=6.2, va='center', color=INK)
        y -= h
    legende_statuts(ax, 15, 36)
    ax.text(15, 29, "Rappel : une valeur « SOURCE » vient d'une page web consultée (non d'une mesure), « DONNÉE » du CSV de Vincent, « HYPOTHÈSE » n'a aucune source précise.", fontsize=6.4, color='#444', va='center')
    return fig


# ------------------------------------------------------------------ PAGE 6 : contrôles et limites
def page6():
    fig, ax = new_page('Plan 6 : contrôles géométriques, avertissements et limites',
                       "Résultats de controles_keycaps.json (calcul exact FreeCAD/OpenCascade) et limites connues de la reconstruction.",
                       6, 'sans objet')
    R = ctrl['resume']
    y = 258
    ax.text(15, y, 'Contrôles du modèle', fontsize=9.5, fontweight='bold', va='center')
    lg = [('Touches générées', '%d' % R['n_touches'], None),
          ('Corps : solides valides, uniques, volume > 0', 'oui' if R['toutes_valides'] else 'NON', 'ok' if R['toutes_valides'] else 'ko'),
          ('Inserts de légende valides, sans recouvrement du corps', 'oui' if R['inserts_valides'] else 'NON', 'ok' if R['inserts_valides'] else 'ko'),
          ('Interférences entre corps de touches voisines', '%d' % len(R['interferences_corps']), 'ok' if not R['interferences_corps'] else 'ko'),
          ('Distance minimale entre touches voisines', '%s mm' % fnum(R['distance_min_voisines_mm']['min'], 2), None),
          ('Résultat global', 'VRAI' if R['GLOBAL'] else 'FAUX', 'ok' if R['GLOBAL'] else 'ko')]
    for k, (a, b, s) in enumerate(lg):
        yy = y - 8 - k * 7
        ax.text(16, yy, a, fontsize=7.2, va='center')
        ax.text(170, yy, b, fontsize=7.4, va='center', ha='right', fontweight='bold', color={'ok': '#1b7f3b', 'ko': '#b00020', None: INK}[s])
        ax.plot([15, 172], [yy - 3.5, yy - 3.5], color='#cccccc', lw=0.4)
    ax.text(15, y - 54, "Les corps sont des solides OpenCascade uniques ; le contrôle d'interférence compare tous les couples dont les boîtes englobantes se recoupent.", fontsize=6.2, color='#444', va='center')
    dpt = R['distance_min_voisines_mm']['par_touche']
    paires = sorted(k for k, v in dpt.items() if v is not None and abs(v - R['distance_min_voisines_mm']['min']) < 1e-6)
    ax.text(15, y - 59, "Distance minimale %s mm : touches %s (écart de 18,58 mm entre centres, base %s mm ; CSV de Vincent)." % (fnum(R['distance_min_voisines_mm']['min'], 2), ', '.join('K%02d' % int(k) for k in paires), fnum(P['base_w'], 1)), fontsize=6.2, color='#444', va='center')
    ax.text(15, y - 64, "Si la base réelle d'une touche dépassait 18,58 mm, ces voisines se toucheraient : la base 18,4 mm est une SOURCE à vérifier sur une touche réelle.", fontsize=6.2, color='#444', va='center')
    # avertissements
    ax.text(215, y, 'Avertissements du générateur (légendes)', fontsize=9.5, fontweight='bold', va='center')
    yy = y - 8
    nw = 0
    for n in nomen:
        if n['Avertissements']:
            nw += 1
            ax.text(216, yy, 'K%02d' % int(n['Id']), fontsize=6.8, fontweight='bold', va='center')
            for j, ln in enumerate(textwrap.wrap(san(n['Avertissements']), 92)):
                ax.text(230, yy - j * 3.8, ln, fontsize=6.2, va='center')
            yy -= 3.8 * max(1, len(textwrap.wrap(san(n['Avertissements']), 92))) + 3.2
    if nw == 0:
        ax.text(216, yy, 'aucun', fontsize=7, va='center')
    # limites
    yl = 150
    ax.text(15, yl, 'Limites connues de la reconstruction', fontsize=9.5, fontweight='bold', va='center')
    lim = [
        "1. Les quatre vidéos Keymacs montrent le procédé (maître en aluminium, copie PU, usinage de la base de légende, moules en silicone, coulée de l'insert puis surmoulage). Elles ne donnent aucune cote ni profil de touche.",
        "2. Les cotes sont donc : DONNÉE (positions du CSV de Vincent), SOURCE (base 18,4 mm d'après le fil Deskthority ; croix du pied d'après keycapspecs.com) ou HYPOTHÈSE (hauteurs, dessus, parois, cuvette).",
        "3. Le pied des vidéos est de type Alps ; celui du modèle est un pied MX (cotes usuelles) pour correspondre à un Kyria avec interrupteurs MX. À vérifier avant toute fabrication.",
        "4. Profil réel de Keymacs inconnu : le dessus (14 × 11), les hauteurs et les inclinaisons sont une estimation de profil bas type Cherry, pas une mesure.",
        "5. Chaque légende est un solide affleurant (un insert par légende, couleur propre) : version simplifiée du procédé réel en deux coulées (insert blanc puis surmoulage noir).",
        "6. Police : DejaVu Sans (le CSV demande Arial/Helvetica, absentes de l'environnement de calcul) ; lecture/pause et manette sont des pictogrammes simplifiés ; la légende 1 de K20 (corps 0,5) est ignorée.",
        "7. Les légendes trop larges pour le dessus sont réduites (voir avertissements) ; l'échelle de réduction est une décision du générateur, pas une donnée du CSV.",
        "8. Paramétrage : les couleurs (corps, chaque légende) sont dans la feuille Touches et s'appliquent par la macro Keycaps_couleurs (instantané). Les formes (feuilles Params et Touches : textes, tailles, positions, hauteurs, inclinaisons) se régénèrent par la macro Keycaps_mettre_a_jour (≈ 31 s pour 48 touches et %d inserts). Ce ne sont pas des expressions liées en direct : modifier une cellule sans lancer la macro ne change pas la géométrie." % R['n_inserts'],
    ]
    for k, t in enumerate(lim):
        for j, ln in enumerate(textwrap.wrap(t, 205)):
            ax.text(15, yl - 8 - k * 9.2 - j * 3.9, ln, fontsize=6.9, va='center', color=INK)
    legende_statuts(ax, 15, 40)
    return fig


# ------------------------------------------------------------------ PAGE 7 : profils de référence XDA / DSA
def _statut_cle(st):
    return 'MESURÉ' if st.startswith('MESURÉ') else st


def page7():
    from matplotlib.collections import LineCollection
    PM = json.load(open(BASE + '/_analyse/profils_modele.json', encoding='utf-8'))
    PR = json.load(open(BASE + '/_analyse/profils_reference.json', encoding='utf-8'))
    pdir = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'profils')
    ST = {}
    for nom in ('XDA', 'DSA'):
        ST[nom] = {r[0]: (r[1], r[2]) for r in csv.reader(open(os.path.join(pdir, 'Keycaps_parametres_%s.csv' % nom), encoding='utf-8-sig'), delimiter=';') if r and r[0] != 'Alias (feuille Params)'}
    fig, ax = new_page('Plan 7 : profils de référence XDA et DSA (mesures sur les modèles fournis) et écart au modèle',
                       "Coupe médiane (plan y = 0) du modèle FreeCAD sur la coupe de la touche de référence : fichiers profils/Keycaps_parametres_XDA.csv et _DSA.csv ; le profil d'origine reste le profil par défaut.",
                       7, 'coupes 5,8:1')
    s_ = 5.8
    y0 = 200.0
    panels = [('XDA', 70.0, 'XDA : modèle XDA freek2005 (gris) et modèle FreeCAD (orange)', '#d55e00'),
              ('DSA', 205.0, 'DSA : modèle DSA Anh Thang (gris) et modèle FreeCAD (vert)', '#009e73')]
    for k, cx, titre, col in panels:
        ax.text(cx, y0 + 9.6 * s_ + 12, titre, fontsize=7.4, fontweight='bold', ha='center', va='center')
        seg = np.array(PR[k]['segments'], float)
        seg[:, :, 0] = cx + seg[:, :, 0] * s_
        seg[:, :, 1] = y0 + seg[:, :, 1] * s_
        ax.add_collection(LineCollection(seg, colors='#9a9a9a', linewidths=2.6, zorder=2))
        for poly in PM[k]['coupe_corps']:
            q = np.array(poly, float)
            ax.plot(cx + q[:, 0] * s_, y0 + q[:, 1] * s_, color=col, lw=0.8, zorder=3)
        ax.plot([cx - 10 * s_, cx + 10 * s_], [y0, y0], color=INK, lw=0.4, zorder=1)
        ax.text(cx, y0 - 5, 'hauteur de référence %s mm ; hauteur du modèle %s mm' % (fnum(PR[k]['H'], 2), fnum(PM[k]['zmax_env'], 2)), fontsize=6.2, ha='center', va='center', color='#444')
    cx = 340.0
    ax.text(cx, y0 + 9.6 * s_ + 12, 'Les trois profils superposés (modèle FreeCAD)', fontsize=7.4, fontweight='bold', ha='center', va='center')
    for k, col, lab in (('defaut', '#444444', "profil d'origine (R2, HYPOTHÈSE)"), ('XDA', '#d55e00', 'XDA'), ('DSA', '#009e73', 'DSA')):
        for poly in PM[k]['coupe_env']:
            q = np.array(poly, float)
            ax.plot(cx + q[:, 0] * s_, y0 + q[:, 1] * s_, color=col, lw=1.1, zorder=3)
    ax.plot([cx - 10 * s_, cx + 10 * s_], [y0, y0], color=INK, lw=0.4, zorder=1)
    for j, (col, lab) in enumerate((('#444444', "origine (hauteur 9,8 pour R2, inclinée de 5°)"), ('#d55e00', 'XDA (9,6)'), ('#009e73', 'DSA (7,91)'))):
        ax.plot([cx - 55, cx - 49], [y0 - 5 - 4.0 * j, y0 - 5 - 4.0 * j], color=col, lw=1.6)
        ax.text(cx - 47, y0 - 5 - 4.0 * j, lab, fontsize=6.2, va='center')

    # --- tableau des paramètres
    ty = 170.0
    ax.text(15, ty + 8, 'Paramètres de chaque profil (couleur du texte = statut)', fontsize=9.5, fontweight='bold', va='center')
    cols = [('Paramètre', 15), ("Profil d'origine (défaut)", 62), ('XDA (freek2005)', 128), ('DSA (Anh Thang)', 190)]
    for t, x in cols:
        ax.text(x, ty, t, fontsize=6.9, fontweight='bold', va='center')
    ax.plot([15, 255], [ty - 3, ty - 3], color=INK, lw=0.6)
    D = {k: PM[k]['params'] for k in ('defaut', 'XDA', 'DSA')}

    def g(k, a):
        return D[k][a]

    def v(x, n=2):
        return fnum(x, n).rstrip('0').rstrip(',') if '.' in ('%.*f' % (n, x)) else fnum(x, n)

    def stt(k, a):
        if k == 'defaut':
            return 'SOURCE' if a in ('base_w', 'base_d', 'croix_L', 'croix_e') else 'HYPOTHÈSE'
        return _statut_cle(ST[k][a][1]) if a in ST[k] else 'HYPOTHÈSE'
    rows_t = [
        ('Base (largeur × profondeur)', lambda k: '%s × %s' % (v(g(k, 'base_w'), 2), v(g(k, 'base_d'), 2)), 'base_w'),
        ('Dessus (plan à la hauteur H)', lambda k: '%s × %s' % (v(g(k, 'top_w'), 2), v(g(k, 'top_d'), 2)), 'top_w'),
        ('Hauteur max (R2 / R3 / R4 / Pouce)', lambda k: ' / '.join(v(g(k, 'h_' + sc), 2) for sc in ('R2', 'R3', 'R4', 'Pouce')) if k == 'defaut' else v(g(k, 'h_R2'), 2) + ' (toutes)', 'h_R2'),
        ('Inclinaison du dessus (°)', lambda k: ' / '.join(v(g(k, 'tilt_' + sc), 0) for sc in ('R2', 'R3', 'R4', 'Pouce')) if k == 'defaut' else '0 (profil uniforme)', 'tilt_R2'),
        ('Flancs', lambda k: 'droits' if g(k, 'mid1_w') == 0 else 'galbés : sections à z = %s et %s mm' % (v(g(k, 'mid1_z') * g(k, 'h_R2'), 1), v(g(k, 'mid2_z') * g(k, 'h_R2'), 1)), 'mid1_w'),
        ('Cuvette (forme, rayon, profondeur)', lambda k: '%s R %s, prof. %s' % ('sphère' if g(k, 'dish_sph') > 0.5 else 'cylindre', v(g(k, 'dish_R'), 0), v(g(k, 'dish_prof'), 2)), 'dish_R'),
        ('Paroi / plafond sous le plan du dessus', lambda k: '%s / %s' % (v(g(k, 'paroi'), 1), v(g(k, 'ep_dessus'), 1)), 'paroi'),
        ("Rayon d'angle base / dessus", lambda k: '%s / %s' % (v(g(k, 'r_base'), 1), v(g(k, 'r_top'), 1)), 'r_top'),
        ('Pied MX : Ø, croix, profondeur, bas', lambda k: 'Ø %s ; %s × %s ; %s ; %s' % (v(g(k, 'pied_d'), 1), v(g(k, 'croix_L'), 2), v(g(k, 'croix_e'), 2), v(g(k, 'croix_prof'), 1), v(g(k, 'pied_bas'), 1)), 'pied_d'),
        ('Épaisseur de l\'insert de légende', lambda k: v(g(k, 'leg_prof'), 1), 'leg_prof'),
    ]
    for j, (nom, f, alias) in enumerate(rows_t):
        y = ty - 8 - j * 6.0
        if j % 2 == 0:
            ax.add_patch(Rectangle((14, y - 3.0), 242, 6.0, fc='#f4f4f4', ec='none', zorder=0))
        ax.text(15, y, nom, fontsize=6.6, va='center')
        for (t, x), k in zip(cols[1:], ('defaut', 'XDA', 'DSA')):
            ax.text(x, y, f(k), fontsize=6.6, va='center', color=COL_STATUT.get(stt(k, alias), INK), fontweight='bold')

    # --- écarts modèle - référence
    ex = 270.0
    ax.text(ex, ty + 8, 'Écart modèle − référence (mm)', fontsize=9.5, fontweight='bold', va='center')
    ax.text(ex, ty, 'Largeur extérieure à la hauteur z', fontsize=6.9, fontweight='bold', va='center')
    ax.plot([ex, 408], [ty - 3, ty - 3], color=INK, lw=0.6)
    zs = ['0.5', '2.0', '4.0', '5.0', '6.0', '7.0', '7.5']
    ax.text(ex, ty - 8, 'z (mm)', fontsize=6.4, va='center', fontweight='bold')
    for i_, z in enumerate(zs):
        ax.text(ex + 28 + i_ * 17, ty - 8, z.rstrip('0').rstrip('.') if '.' in z else z, fontsize=6.4, va='center', ha='center', fontweight='bold')
    maxdev = {}
    for r_, k in enumerate(('XDA', 'DSA')):
        seg = np.array(PR[k]['segments'], float)
        y = ty - 15 - r_ * 14
        ax.text(ex, y, k + ' référence', fontsize=6.4, va='center')
        ax.text(ex, y - 5.5, k + ' écart', fontsize=6.4, va='center', fontweight='bold')
        devs = []
        for i_, z in enumerate(zs):
            zz = float(z)
            za, zb = seg[:, 0, 1], seg[:, 1, 1]
            m = ((za <= zz) & (zb >= zz) | (zb <= zz) & (za >= zz)) & (za != zb)
            if m.sum() == 0:
                continue
            t_ = (zz - za[m]) / (zb[m] - za[m])
            xs_ = seg[m][:, 0, 0] + t_ * (seg[m][:, 1, 0] - seg[m][:, 0, 0])
            wref = xs_.max() - xs_.min()
            wmod = PM[k]['largeurs_env'].get(z, [None])[0]
            ax.text(ex + 28 + i_ * 17, y, fnum(wref, 2), fontsize=6.2, va='center', ha='center')
            if wmod is not None:
                d_ = wmod - wref
                devs.append(abs(d_))
                ax.text(ex + 28 + i_ * 17, y - 5.5, ('%+.2f' % d_).replace('.', ',').replace('-', '−'), fontsize=6.2, va='center', ha='center', fontweight='bold', color='#7a3d9a')
        maxdev[k] = max(devs) if devs else 0
    ax.text(ex, ty - 46, "Écart maximal sur ces hauteurs : XDA %s mm, DSA %s mm" % (fnum(maxdev['XDA'], 2), fnum(maxdev['DSA'], 2)), fontsize=6.0, color='#444', va='center')
    ax.text(ex, ty - 50, "(flancs ajustés sur les largeurs exactes des coupes horizontales).", fontsize=6.0, color='#444', va='center')
    ax.text(ex, ty - 54, "La cuvette et la hauteur coïncident avec la coupe (traits orange et vert sur le gris) ;", fontsize=6.0, color='#444', va='center')
    ax.text(ex, ty - 58, "la cavité du DSA de référence se rétrécit vers le plafond, pas celle du modèle.", fontsize=6.0, color='#444', va='center')

    # --- constats et sources
    yl = 100.0
    ax.text(15, yl, 'Ce que les mesures permettent de dire, et ce qu\'elles ne permettent pas', fontsize=9.5, fontweight='bold', va='center')
    txt = [
        "1. Aucun des 8 fichiers n'est un modèle Keymacs : ce sont des profils uniformes tiers (XDA, DSA). Le fil Deskthority ne nomme jamais le profil de Keymacs ; le profil Cherry n'y est évoqué que comme option future.",
        "2. La base de 18,4 mm donnée par lispnick (23/06/2022) est compatible avec le XDA mesuré (18,3 à 18,47 mm) et pas avec le DSA (18,20 mm ; 18,32 mm sur le modèle WiRa). C'est un indice, pas une preuve.",
        "3. Les noms de sculptures du configurateur (R2, R3, R4, Pouce) suggèrent des hauteurs différentes selon la rangée, ce que XDA et DSA n'ont pas : le profil d'origine est donc conservé par défaut.",
        "4. Pied MX mesuré sur le DSA de Anh Thang : tube Ø 5,6 mm, croix 4,10 × 1,16 mm, profondeur 4,7 mm, tube au ras de la jupe. Il confirme la croix de keycapspecs.com (4,1 × 1,17) ; sa profondeur n'est connue que pour ce modèle.",
        "5. Fichiers non exploités : .f3d (Fusion), .123dx, .SLDPRT (SolidWorks, d'ailleurs nommé « SA profile »), maillage XDA « np-style » (retourné, 18 mm de base : non retenu). Unités du modèle spooknik (pouces) déduites de la base : 0,717 po = 18,21 mm.",
        "6. Contrôles des 48 touches : XDA %s, distance minimale %s mm (K17 / K19, base mesurée jusqu'à %s mm vers z = 2 mm) ; DSA %s, distance minimale %s mm. Sur le XDA, l'insert de légende est limité à 0,5 mm : le toit n'a que 0,72 mm sous le fond de la cuvette." % (ctrl_xi, ctrl_x, ctrl_xl, ctrl_di, ctrl_d),
        "Licences : XDA freek2005 CC-BY (Thingiverse 4846244) ; DSA Anh Thang et XDA spooknik MIT ; DSA WiRa (Thingiverse, STEP). Les profils sont reconstruits par ce script d'après les coupes, aucune géométrie tierce n'est copiée dans les STEP.",
    ]
    yy = yl - 8
    for t in txt:
        ls = textwrap.wrap(t, 215)
        for j, ln in enumerate(ls):
            ax.text(15, yy - j * 3.5, ln, fontsize=6.2, va='center', color=INK)
        yy -= 3.5 * len(ls) + 1.6
    legende_statuts(ax, 15, 36)
    return fig



def main():
    pages = [page1, page2, page3, page4, page5, page6, page7]
    with PdfPages(OUT + '/Keycaps_Keymacs_plans.pdf') as pdf:
        for k, f in enumerate(pages, 1):
            fig = f()
            pdf.savefig(fig)
            fig.savefig('%s/Keycaps_plan_%d.png' % (OUT, k), dpi=70)
            plt.close(fig)
            print('page', k, 'ok')
    print('->', OUT + '/Keycaps_Keymacs_plans.pdf')


if __name__ == '__main__':
    main()
