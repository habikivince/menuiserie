# -*- coding: utf-8 -*-
"""Aides pour les plans A3 : page, vues rendues a l'echelle, cotes, reperes, tableaux, cartouche."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
import rend2

PAGE_W, PAGE_H = 420.0, 297.0
FONT = "DejaVu Sans"
DPI_IMG = 200.0 / 25.4          # px par mm de page


def fmt(v, nd=1):
    v = float(v)
    if abs(v - round(v)) < 0.05:
        return "%d" % round(v)
    return (("%." + str(nd) + "f") % v).replace(".", ",")


def pastel(rgb):
    return tuple(0.30 + 0.70 * c for c in rgb)


def new_page(title, num, total, scale_txt, subtitle=""):
    fig = plt.figure(figsize=(PAGE_W / 25.4, PAGE_H / 25.4))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, PAGE_W); ax.set_ylim(0, PAGE_H); ax.axis("off")
    ax.add_patch(Rectangle((8, 8), PAGE_W - 16, PAGE_H - 16, fill=False, lw=0.9, ec="k"))
    # cartouche
    x0, y0, w, h = PAGE_W - 8 - 170, 8, 170, 30
    ax.add_patch(Rectangle((x0, y0), w, h, fill=True, fc="white", lw=0.9, ec="k", zorder=5))
    ax.plot([x0, x0 + w], [y0 + 13.5, y0 + 13.5], "k", lw=0.5, zorder=6)
    ax.plot([x0 + 120, x0 + 120], [y0, y0 + h], "k", lw=0.5, zorder=6)
    ax.text(x0 + 3, y0 + h - 5.5, "HeavyCNC (TopsCNC / createforcuriosity) — reconstruction paramétrique", fontsize=7.2, weight="bold", va="center", zorder=7)
    ax.text(x0 + 3, y0 + h - 12.5, title, fontsize=9, weight="bold", va="center", zorder=7, color="#0b3d91")
    ax.text(x0 + 3, y0 + 9.5, subtitle or "Cotes en mm. Statuts : SOURCE / MESURÉ (STL) / DONNÉE / CALCULÉ / INTERPRÉTÉ / ESTIMÉ / HYPOTHÈSE",
            fontsize=5.0, va="center", zorder=7)
    ax.text(x0 + 3, y0 + 4.2, "Modèle : HeavyCNC_TopsCNC.FCStd — généré par heavycnc_gen.py", fontsize=5.0, va="center", zorder=7)
    ax.text(x0 + 123, y0 + 9.5, "Échelle  " + scale_txt, fontsize=7, va="center", zorder=7, weight="bold")
    ax.text(x0 + 123, y0 + 4.2, "Feuille %d / %d" % (num, total), fontsize=7, va="center", zorder=7)
    ax.text(x0 + 123, y0 + h - 5.5, "01/12/2026", fontsize=6, va="center", zorder=7)
    return fig, ax


class View:
    """Vue orthographique rendue a l'echelle 1:k dans la page, coin bas-gauche de l'image en (px0, py0) mm page."""

    def __init__(self, ax, objs, n, up, scale, px0, py0, pad=6.0, ext=None, edge=True, ss=2, label=None, label_pos="tl"):
        self.ax, self.scale = ax, scale
        u, v, nn = rend2.basis(n, np.array(up, float))
        self.u, self.v = u, v
        if ext is None:
            allv = np.vstack([o[0] for o in objs])
            us, vs = allv.dot(u), allv.dot(v)
            ext = (us.min() - pad / scale, vs.min() - pad / scale, us.max() + pad / scale, vs.max() + pad / scale)
        self.ext = ext
        self.px0, self.py0 = px0, py0
        im, _ = rend2.render_view(objs, n, up, ext, DPI_IMG * scale, ss=ss, edge=edge)
        self.w, self.h = (ext[2] - ext[0]) * scale, (ext[3] - ext[1]) * scale
        ax.imshow(np.asarray(im), extent=[px0, px0 + self.w, py0, py0 + self.h], origin="upper", interpolation="lanczos",
                  zorder=2, aspect="auto")
        ax.set_xlim(0, PAGE_W); ax.set_ylim(0, PAGE_H)
        if label:
            lx = px0 + 1 if "l" in label_pos else px0 + self.w - 1
            ly = py0 + self.h - 1.5 if "t" in label_pos else py0 + 1.5
            ax.text(lx, ly, label, fontsize=7.5, weight="bold", va="top" if "t" in label_pos else "bottom",
                    ha="left" if "l" in label_pos else "right", zorder=9, bbox=dict(fc="white", ec="none", pad=0.8, alpha=0.85))

    # monde (u,v) -> page
    def P(self, u, v):
        return (self.px0 + (u - self.ext[0]) * self.scale, self.py0 + (v - self.ext[1]) * self.scale)

    def W(self, p3):
        """point monde 3D -> page"""
        p3 = np.array(p3, float)
        return self.P(p3.dot(self.u), p3.dot(self.v))

    # ---- cotes
    def dim_h(self, p1, p2, off, text=None, fs=6.0, side=None, ref=None):
        """Cote horizontale entre deux points MONDE 3D (projetes) ; off = decalage page (mm) de la ligne de cote
        par rapport a ref (point page y) ou par rapport au point le plus haut/bas."""
        x1, y1 = self.W(p1); x2, y2 = self.W(p2)
        base = ref if ref is not None else (max(y1, y2) if off > 0 else min(y1, y2))
        y = base + off
        self._dimline(x1, y1, x2, y2, x1, y, x2, y, text if text is not None else fmt(abs(np.array(p2) .dot(self.u) - np.array(p1).dot(self.u))), fs, True)

    def dim_v(self, p1, p2, off, text=None, fs=6.0, ref=None):
        x1, y1 = self.W(p1); x2, y2 = self.W(p2)
        base = ref if ref is not None else (max(x1, x2) if off > 0 else min(x1, x2))
        x = base + off
        self._dimline(x1, y1, x2, y2, x, y1, x, y2, text if text is not None else fmt(abs(np.array(p2).dot(self.v) - np.array(p1).dot(self.v))), fs, False)

    def _dimline(self, ex1, ey1, ex2, ey2, x1, y1, x2, y2, text, fs, horiz):
        ax = self.ax
        g = 1.0
        for (ex, ey, dx, dy) in ((ex1, ey1, x1, y1), (ex2, ey2, x2, y2)):
            sgn_x = np.sign(dx - ex) if not horiz else 0
            sgn_y = np.sign(dy - ey) if horiz else 0
            ax.plot([ex + sgn_x * g, dx + sgn_x * 1.5], [ey + sgn_y * g, dy + sgn_y * 1.5], color="#1a1a1a", lw=0.3, zorder=8)
        ax.annotate("", xy=(x1, y1), xytext=(x2, y2), zorder=9,
                    arrowprops=dict(arrowstyle="<|-|>", lw=0.45, color="#1a1a1a", shrinkA=0, shrinkB=0, mutation_scale=4))
        cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
        if horiz:
            ax.text(cx, cy + 0.7, text, fontsize=fs, ha="center", va="bottom", zorder=10, bbox=dict(fc="white", ec="none", pad=0.3, alpha=0.9))
        else:
            ax.text(cx - 0.7, cy, text, fontsize=fs, ha="right", va="center", rotation=90, zorder=10, bbox=dict(fc="white", ec="none", pad=0.3, alpha=0.9))

    def note(self, p3, dx, dy, text, fs=5.8, ha="left", arrow=True, num=None):
        x, y = self.W(p3)
        ax = self.ax
        if arrow:
            ax.annotate(text, xy=(x, y), xytext=(x + dx, y + dy), fontsize=fs, ha=ha, va="center", zorder=11,
                        arrowprops=dict(arrowstyle="-", lw=0.4, color="#333", shrinkA=0, shrinkB=0),
                        bbox=dict(fc="white", ec="#555", lw=0.3, pad=0.8))
        else:
            ax.text(x + dx, y + dy, text, fontsize=fs, ha=ha, va="center", zorder=11, bbox=dict(fc="white", ec="none", pad=0.5))

    def bubble(self, p3, dx, dy, num, r=2.6):
        x, y = self.W(p3)
        ax = self.ax
        ax.plot([x, x + dx], [y, y + dy], color="#b00020", lw=0.4, zorder=11)
        ax.add_patch(Circle((x + dx, y + dy), r, fc="white", ec="#b00020", lw=0.6, zorder=12))
        ax.text(x + dx, y + dy, str(num), fontsize=5.8, ha="center", va="center", zorder=13, color="#b00020", weight="bold")

    def rect(self, u1, v1, u2, v2, ec="#b00020", ls="--", lw=0.7):
        (x1, y1), (x2, y2) = self.P(u1, v1), self.P(u2, v2)
        self.ax.add_patch(Rectangle((x1, y1), x2 - x1, y2 - y1, fill=False, ec=ec, ls=ls, lw=lw, zorder=10))

    def line(self, a3, b3, ec="#b00020", ls="-.", lw=0.5):
        (x1, y1), (x2, y2) = self.W(a3), self.W(b3)
        self.ax.plot([x1, x2], [y1, y2], color=ec, ls=ls, lw=lw, zorder=10)


def table(ax, x, y, cols, rows, header=None, fs=5.5, rh=3.6, hfs=None, zorder=6, wrap=None, bold_first=False):
    """Tableau : (x,y) = coin haut-gauche ; cols = largeurs (mm) ; rows = liste de listes de textes."""
    W = sum(cols)
    n = len(rows) + (1 if header else 0)
    ax.add_patch(Rectangle((x, y - n * rh), W, n * rh, fc="white", ec="k", lw=0.5, zorder=zorder))
    yy = y
    if header:
        ax.add_patch(Rectangle((x, y - rh), W, rh, fc="#dde6f3", ec="k", lw=0.5, zorder=zorder))
        cx = x
        for c, t in zip(cols, header):
            ax.text(cx + 0.8, y - rh / 2, t, fontsize=hfs or fs, va="center", weight="bold", zorder=zorder + 1)
            cx += c
        yy = y - rh
    for r in rows:
        cx = x
        for k, (c, t) in enumerate(zip(cols, r)):
            ax.text(cx + 0.8, yy - rh / 2, str(t), fontsize=fs, va="center", zorder=zorder + 1, weight="bold" if (bold_first and k == 0) else "normal")
            cx += c
        yy -= rh
        ax.plot([x, x + W], [yy, yy], color="#bbb", lw=0.25, zorder=zorder)
    cx = x
    for c in cols[:-1]:
        cx += c
        ax.plot([cx, cx], [y, y - n * rh], color="#bbb", lw=0.25, zorder=zorder)
    return y - n * rh
