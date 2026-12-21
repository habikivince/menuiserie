# -*- coding: utf-8 -*-
"""
Bibliothèque de mise en plan (FreeCAD headless + matplotlib) : vues orthogonales avec élimination
des arêtes cachées (TechDraw.projectEx), coupes hachurées, cotation, cartouche A3 paysage.
Les valeurs des cotes sont calculées à partir de la géométrie / des paramètres du modèle
(aucune cote n'est saisie à la main).
"""
import math, datetime
import numpy as np
import FreeCAD as App
import Part, TechDraw
from FreeCAD import Vector, Matrix
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.path import Path
from matplotlib.patches import PathPatch, Rectangle

PAGE_W, PAGE_H = 420.0, 297.0
plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['hatch.linewidth'] = 0.35
plt.rcParams['pdf.fonttype'] = 42


# ------------------------------------------------------------------ géométrie des vues
def _unit(v):
    v = Vector(*v)
    l = v.Length
    return Vector(v.x / l, v.y / l, v.z / l)


def view_matrix(u, v):
    """Rotation qui amène u -> X, v -> Y, n = u x v (vers l'observateur) -> Z."""
    u = _unit(u); v = _unit(v); n = u.cross(v)
    return Matrix(u.x, u.y, u.z, 0, v.x, v.y, v.z, 0, n.x, n.y, n.z, 0, 0, 0, 0, 1)


def to_view(shape, u, v):
    s = shape.copy()
    s.transformShape(view_matrix(u, v))
    return s


def _polys(sh, defl):
    out = []
    if sh is None or sh.isNull():
        return out
    for e in sh.Edges:
        try:
            pts = e.discretize(Deflection=defl)
        except Exception:
            continue
        out.append(np.array([(p.x, p.y) for p in pts]))
    return out


def hlr_view(sview, hidden=True, defl=0.04, smooth=False):
    res = TechDraw.projectEx(sview, Vector(0, 0, 1))
    vis, hid = [], []
    for i in (0, 3) + ((1, 2) if smooth else ()):
        vis += _polys(res[i], defl)
    if hidden:
        for i in (5, 8):
            hid += _polys(res[i], defl)
    return vis, hid


def hlr(shape, u, v, hidden=True, defl=0.04, smooth=False):
    return hlr_view(to_view(shape, u, v), hidden, defl, smooth)


def section(shape, u, v, depth=0.0, eps=1e-3):
    """Coupe par le plan z'=depth du repère de vue ; on garde z' <= depth.
    Retourne (forme coupée dans le repère de vue, liste de faces = liste d'anneaux orientés)."""
    s = to_view(shape, u, v)
    L = 4000.0
    keep = Part.makeBox(L, L, L, Vector(-L / 2, -L / 2, depth - L))
    cut = s.common(keep)
    faces = []
    for f in cut.Faces:
        bb = f.BoundBox
        if abs(bb.ZMin - depth) < eps and abs(bb.ZMax - depth) < eps:
            rings = []
            for w in f.Wires:
                pts = w.discretize(Deflection=0.04)
                rings.append(np.array([(p.x, p.y) for p in pts]))
            areas = [0.5 * np.sum(r[:-1, 0] * r[1:, 1] - r[1:, 0] * r[:-1, 1]) for r in rings]
            io = int(np.argmax(np.abs(areas)))
            fixed = []
            for i, r in enumerate(rings):
                a = areas[i]
                want_pos = (i == io)
                if (a > 0) != want_pos:
                    r = r[::-1]
                fixed.append(r)
            faces.append(fixed)
    return cut, faces


def extent(sview):
    bb = sview.BoundBox
    return bb.XMin, bb.XMax, bb.YMin, bb.YMax


# ------------------------------------------------------------------ dessin
class View:
    def __init__(self, ax, org, k):
        self.ax, self.org, self.k = ax, np.array(org, float), k

    def pt(self, u, v):
        return np.array([self.org[0] + self.k * u, self.org[1] + self.k * v])

    def draw(self, vis, hid=(), faces=(), lw=0.7, hid_lw=0.3, hatch='//////'):
        ax = self.ax
        for p in hid:
            ax.plot(self.org[0] + self.k * p[:, 0], self.org[1] + self.k * p[:, 1], color='#555555', lw=hid_lw,
                    ls=(0, (3, 1.6)), zorder=1.5)
        for rings in faces:
            verts, codes = [], []
            for r in rings:
                pts = np.column_stack([self.org[0] + self.k * r[:, 0], self.org[1] + self.k * r[:, 1]])
                verts += list(pts)
                codes += [Path.MOVETO] + [Path.LINETO] * (len(pts) - 2) + [Path.CLOSEPOLY]
            ax.add_patch(PathPatch(Path(verts, codes), facecolor='none', edgecolor='#333333', hatch=hatch, lw=0, zorder=1))
        for p in vis:
            ax.plot(self.org[0] + self.k * p[:, 0], self.org[1] + self.k * p[:, 1], color='k', lw=lw, solid_capstyle='round', zorder=2)

    def clip_to(self, rect, n_lines, n_patches, frame=True):
        """Découpe (clip) tout ce qui a été dessiné depuis (n_lines, n_patches) à la fenêtre rect=(u0,u1,v0,v1) du modèle."""
        ax = self.ax
        a = self.pt(rect[0], rect[2]); b = self.pt(rect[1], rect[3])
        clip = Rectangle((a[0], a[1]), b[0] - a[0], b[1] - a[1], transform=ax.transData, fill=False, lw=0.6 if frame else 0, ec='k', zorder=3)
        new = list(ax.lines)[n_lines:] + list(ax.patches)[n_patches:]
        ax.add_patch(clip)
        for art in new:
            art.set_clip_path(clip)

    def label(self, u, v, text, fs=8, bold=True, ha='left'):
        x, y = self.pt(u, v)
        self.ax.text(x, y, text, fontsize=fs, fontweight='bold' if bold else 'normal', ha=ha, va='bottom', zorder=5)

    def cl_h(self, v, u0, u1, ext=4):
        a = self.pt(u0, v); b = self.pt(u1, v)
        self.ax.plot([a[0] - ext, b[0] + ext], [a[1], b[1]], color='#b00000', lw=0.3, ls=(0, (9, 2, 1.5, 2)), zorder=1.8)

    def cl_v(self, u, v0, v1, ext=4):
        a = self.pt(u, v0); b = self.pt(u, v1)
        self.ax.plot([a[0], b[0]], [a[1] - ext, b[1] + ext], color='#b00000', lw=0.3, ls=(0, (9, 2, 1.5, 2)), zorder=1.8)


def fmt(x, nd=1):
    if abs(x - round(x)) < 0.05:
        s = '%d' % round(x)
    else:
        s = ('%.' + str(nd) + 'f') % x
    return s.replace('.', ',')


def dim(view, p1, p2, off=8.0, text=None, fs=6.5, prefix='', suffix=''):
    """Cote linéaire entre p1 et p2 (u,v en mm modèle). Ligne de cote décalée de `off` mm papier
    (positif = à gauche du sens p1->p2). Le texte est la distance réelle p1-p2 sauf si `text` est fourni."""
    ax = view.ax
    a = view.pt(*p1); b = view.pt(*p2)
    d = b - a; L = float(np.hypot(*d))
    if L < 1e-6:
        return
    t = d / L; n = np.array([-t[1], t[0]])
    s = 1.0 if off >= 0 else -1.0
    a2 = a + n * off; b2 = b + n * off
    for P, P2 in ((a, a2), (b, b2)):
        ax.plot([P[0] + n[0] * s * 1.2, P2[0] + n[0] * s * 1.6], [P[1] + n[1] * s * 1.2, P2[1] + n[1] * s * 1.6],
                color='k', lw=0.3, zorder=3)
    ax.annotate('', xy=b2, xytext=a2, zorder=3,
                arrowprops=dict(arrowstyle='<|-|>', color='k', lw=0.4, mutation_scale=4.5, shrinkA=0, shrinkB=0))
    real = math.hypot(p2[0] - p1[0], p2[1] - p1[1])
    txt = prefix + (text if text is not None else fmt(real)) + suffix
    m = (a2 + b2) / 2
    ang = math.degrees(math.atan2(t[1], t[0]))
    if ang > 90 or ang <= -90:
        ang += 180
    up = np.array([-math.sin(math.radians(ang)), math.cos(math.radians(ang))])
    ax.text(m[0] + up[0] * 0.7, m[1] + up[1] * 0.7, txt, fontsize=fs, ha='center', va='bottom', rotation=ang,
            rotation_mode='anchor', zorder=4, bbox=dict(boxstyle='square,pad=0.08', fc='white', ec='none', alpha=0.85))


def leader(view, target, dx, dy, text, fs=6.5):
    """Ligne de repère : flèche sur le point `target` (u,v), texte à (dx,dy) mm papier de la cible."""
    ax = view.ax
    a = view.pt(*target)
    b = a + np.array([dx, dy])
    ax.annotate('', xy=a, xytext=b, zorder=4,
                arrowprops=dict(arrowstyle='-|>', color='k', lw=0.4, mutation_scale=4.5, shrinkA=0, shrinkB=0))
    sh = 6.0 * (1 if dx >= 0 else -1)
    ax.plot([b[0], b[0] + sh], [b[1], b[1]], color='k', lw=0.4, zorder=4)
    ax.text(b[0] + sh + (0.8 if dx >= 0 else -0.8), b[1], text, fontsize=fs, ha='left' if dx >= 0 else 'right', va='center', zorder=4)


# ------------------------------------------------------------------ pages
def new_sheet(title, subtitle, num, total, repere='', matiere='', echelle='', source=None, remarque=None):
    fig = plt.figure(figsize=(PAGE_W / 25.4, PAGE_H / 25.4))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, PAGE_W); ax.set_ylim(0, PAGE_H); ax.set_aspect('equal'); ax.axis('off')
    ax.add_patch(Rectangle((10, 10), PAGE_W - 20, PAGE_H - 20, fill=False, lw=1.0))
    ax.add_patch(Rectangle((5, 5), PAGE_W - 10, PAGE_H - 10, fill=False, lw=0.3))
    w, h = 190.0, 46.0
    x0, y0 = PAGE_W - 10 - w, 10.0
    ax.add_patch(Rectangle((x0, y0), w, h, fill=False, lw=0.8))
    ax.plot([x0, x0 + w], [y0 + 26, y0 + 26], color='k', lw=0.5)
    ax.plot([x0, x0 + w], [y0 + 11, y0 + 11], color='k', lw=0.5)
    ax.plot([x0 + 120, x0 + 120], [y0, y0 + 26], color='k', lw=0.5)
    ax.plot([x0 + 155, x0 + 155], [y0, y0 + 11], color='k', lw=0.5)
    ax.text(x0 + 3, y0 + h - 5.5, title, fontsize=11 if len(title) < 52 else 8.5, fontweight='bold', va='center')
    import textwrap
    ax.text(x0 + 3, y0 + h - 14.5, textwrap.fill(subtitle, 112), fontsize=6.3, va='center', linespacing=1.25)
    ax.text(x0 + 3, y0 + 18.5, 'Repère : %s' % repere if repere else 'Ensemble', fontsize=7, va='center')
    ax.text(x0 + 3, y0 + 5.5, 'Matière : %s' % matiere, fontsize=6.5, va='center')
    ax.text(x0 + 123, y0 + 18.5, 'Échelle : %s' % echelle, fontsize=7, va='center')
    ax.text(x0 + 123, y0 + 5.5, 'A3 – mm', fontsize=7, va='center')
    ax.text(x0 + 158, y0 + 5.5, 'Feuille %d/%d' % (num, total), fontsize=7, va='center')
    ax.text(x0 + 160, y0 + 23, datetime.date.today().strftime('%d/%m/%Y'), fontsize=6.5, va='center', color='#444')
    note = source or ("Reconstruction d'après vidéo : cotes mesurées/estimées (±1 mm), voir le rapport. "
                      "Tolérances générales ±0,2 mm sauf mention.")
    ax.text(10 + 3, 10 + 3, note, fontsize=5.8, color='#333')
    if remarque:
        ax.text(10 + 3, 10 + 8, remarque, fontsize=5.8, color='#333')
    return fig, ax


def table(ax, x, y_top, widths, rows, header=None, row_h=6.0, fs=6.5, bold_header=True):
    """Tableau simple ; y_top = ordonnée du haut ; retourne l'ordonnée du bas."""
    y = y_top
    allrows = ([header] if header else []) + rows
    for ri, row in enumerate(allrows):
        xx = x
        for ci, cell in enumerate(row):
            ax.add_patch(Rectangle((xx, y - row_h), widths[ci], row_h, fill=(header is not None and ri == 0), facecolor='#e8e8e8', lw=0.4, edgecolor='k'))
            ax.text(xx + 1.2, y - row_h / 2, str(cell), fontsize=fs, va='center', ha='left',
                    fontweight='bold' if (header and ri == 0 and bold_header) else 'normal', clip_on=True)
            xx += widths[ci]
        y -= row_h
    return y


def save_page(pdf, fig, png=None):
    pdf.savefig(fig)
    if png:
        fig.savefig(png, dpi=90)
    plt.close(fig)
