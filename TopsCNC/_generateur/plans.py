# -*- coding: utf-8 -*-
"""Plans A3 cotes de la HeavyCNC (PDF multi-pages) generes depuis le spec parametrique."""
import sys, os, json, glob
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import PathPatch, Rectangle
from matplotlib.path import Path
import trimesh
from shapely.geometry import box as sbox, Polygon, Point
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import asm_mesh as A, heavycnc_spec as S, plan_lib as PL, bom as B
from plan_lib import View, new_page, table, fmt

_REPP = [p for p in (os.path.join(HERE, "rep_fc.json"), os.path.join(HERE, "..", "_analyse", "controle_bbox_heavycnc.json")) if os.path.exists(p)]
REP = json.load(open(_REPP[0])) if _REPP else None
P, ITEMS = A.assembly(with_row=False, exclude=("MDF",))
COMPS = S.build()
CID = {c["id"]: c for c in COMPS}
TOTAL = 11


def clip(t, n):
    t = str(t)
    if len(t) <= n:
        return t
    cut = t[:n - 1]
    k = max(cut.rfind(" ; "), cut.rfind("; "), cut.rfind(" "))
    return (cut[:k] if k > n * 0.5 else cut).rstrip(" ;,") + "…"


def pick(grps=None, ids=None, excl_grps=()):
    out = []
    for i, mat, m, c in ITEMS:
        if grps is not None and c["grp"] not in grps:
            continue
        if ids is not None and i not in ids:
            continue
        if c["grp"] in excl_grps:
            continue
        out.append((i, mat, m, c))
    return out


def O(sel):
    return [(np.array(m.vertices, float), np.array(m.faces), PL.pastel(S.COLORS.get(mat, (0.7, 0.7, 0.7)))) for i, mat, m, c in sel]


def bounds(sel):
    b = np.array([m.bounds for i, mat, m, c in sel])
    return b[:, 0, :].min(0), b[:, 1, :].max(0)


F = (0, -1, 0)     # normale vue de face (observateur cote operateur, y petit)
UP = (0, 0, 1)


# ============================================================ page 1 : ensemble
def page1():
    fig, ax = new_page("Ensemble : vue d'ensemble et synthèse", 1, TOTAL, "hors échelle")
    obj = O(ITEMS)
    v = View(ax, obj, (-0.6, -0.7, 0.5), UP, 0.085, 16, 62, pad=3, ss=2)
    lo, hi = bounds(ITEMS)
    ax.text(16, 287 - 6, "HeavyCNC « Heavy Metal » (TopsCNC) — modèle FreeCAD paramétrique", fontsize=13, weight="bold", va="center", color="#0b3d91")
    ax.text(16, 287 - 12.5, "Reconstruction à partir de la vidéo, de la liste de composants createforcuriosity et des 30 STL de l'auteur", fontsize=7, va="center")
    x0 = 262
    ax.text(x0, 270, "Cotes principales (mm)", fontsize=8.5, weight="bold")
    rows = [
        ("Empattement (axe des pieds 6060)", "%s x %s" % (fmt(P["L_cadre"]), fmt(P["L_cadre"])), "CALCULÉ"),
        ("Encombrement hors tout (avec moteurs)", "%s x %s x %s" % (fmt(hi[0] - lo[0]), fmt(hi[1] - lo[1]), fmt(hi[2] - lo[2])), "CALCULÉ"),
        ("Hauteur du dessus des lattes", fmt(P["Z_table"]), "CALCULÉ (roulettes HYPOTHÈSE)"),
        ("Course X (axe de broche)", fmt(round(P["X_course"])), "CALCULÉ"),
        ("Course Y", fmt(P["Y_course"]), "CALCULÉ"),
        ("Course Z (théorique)", fmt(P["Z_course"]), "CALCULÉ"),
        ("Zone utile ≈", "%d x %d x %d" % (round(P["X_course"], -1), round(P["Y_course"], -1), round(P["Z_course"], -1)), "non indiquée par la source"),
        ("Guidage", "HIWIN HGR20 / HGH20CA", "SOURCE"),
        ("Entraînement", "vis à billes SFU1605", "SOURCE"),
        ("Moteurs", "NEMA23 4,2 A / 3 Nm", "SOURCE"),
        ("Broche", "2,2 kW refroidie par eau", "SOURCE"),
        ("Profilés", "6060 / 3060 / 3030 / 30120, fente 6", "SOURCE"),
        ("Pièces imprimées", "30 STL : 16 placés (25 pièces), 14 non placés", "MESURÉ"),
    ]
    table(ax, x0, 266, (62, 50, 32), [list(r) for r in rows], header=("Grandeur", "Valeur", "Statut"), fs=5.4, rh=4.2)
    y = 266 - 4.2 * (len(rows) + 1) - 6
    ax.text(x0, y, "Points ouverts (détail : rapport)", fontsize=8.5, weight="bold")
    pts = [
        "• L'article createforcuriosity n'a pas pu être lu (robots.txt) : seuls la page « composants », la vidéo et les STL sont exploités.",
        "• Courses X/Y/Z et zone utile : non fournies, déduites de la longueur des rails (hypothèse : butées = bout des patins).",
        "• Rails Z de 450 mm : ils heurtent le haut du support moteur Z sur ~50 mm (conflit réel de la source ou rails plus courts).",
        "• Moteur X, capots moteur et chaîne porte-câbles : STL fournis mais montage non établi (non placés, rangée d'exposition).",
        "• Hauteur de roulette (145), entraxe des poutres X (Gap_X = 30), longueurs moteur/broche : ESTIMÉS (paramètres modifiables).",
    ]
    yy = y - 5
    for t in pts:
        words, line, lines = t.split(), "", []
        for w in words:
            if len(line) + len(w) + 1 > 78:
                lines.append(line); line = "  " + w
            else:
                line = (line + " " + w).strip()
        lines.append(line)
        for l in lines:
            ax.text(x0, yy, l, fontsize=5.6, va="center"); yy -= 3.6
        yy -= 1.2
    # legende statuts
    ax.text(16, 56, "Légende des statuts", fontsize=7.5, weight="bold")
    leg = [("SOURCE", "donnée par la liste de composants / la page du projet"), ("MESURÉ (STL)", "déduit de la géométrie des STL fournis (trous, repères, encombrements)"),
           ("DONNÉE", "catalogue du fabricant (HIWIN HGR20 / HGH20CA)"), ("CALCULÉ", "formule de la feuille Params à partir d'autres paramètres"),
           ("INTERPRÉTÉ", "lu dans les images de la vidéo, cohérent avec les STL"), ("ESTIMÉ / HYPOTHÈSE", "valeur plausible non vérifiée : à confirmer (paramètre modifiable)")]
    yy = 51
    for a, b in leg:
        ax.text(16, yy, a, fontsize=5.8, weight="bold", va="center"); ax.text(52, yy, b, fontsize=5.8, va="center"); yy -= 4.0
    return fig


# ============================================================ page 2 : face
def page2():
    fig, ax = new_page("Vue de face (côté opérateur)", 2, TOTAL, "1:10")
    sel = ITEMS
    lo, hi = bounds(sel)
    v = View(ax, O(sel), F, UP, 0.1, 34, 50, pad=6, label="Vue de face")
    zt = hi[2]
    # verticaux a gauche
    for k, (z1, z2, t, off) in enumerate([(0, zt, "%s hors tout" % fmt(zt), -24), (0, P["Z_pout_h"], "%s" % fmt(P["Z_pout_h"]), -18),
                                          (0, P["Z_paire_h"], "%s" % fmt(P["Z_paire_h"]), -12), (0, P["Z_table"], "%s dessus lattes" % fmt(P["Z_table"]), -6)]):
        v.dim_v((lo[0], 0, z1), (lo[0], 0, z2), off, t)
    # interieur : cotes de pied
    xi = 140.0
    for z1, z2, t in ((0, P["H_roue"], "%s roulette (hyp.)" % fmt(P["H_roue"])), (P["H_roue"], P["Z_pied_bas"], ""), (P["Z_pied_bas"], P["Z_pied_haut"], "%s pied 6060" % fmt(P["H_pied"]))):
        if t:
            v.dim_v((xi, 0, z1), (xi, 0, z2), 0, t)
    v.dim_h((0, 0, 0), (P["L_cadre"], 0, 0), -10, "%s" % fmt(P["L_cadre"]))
    v.dim_h((lo[0], 0, 0), (hi[0], 0, 0), -17, "%s hors tout" % fmt(hi[0] - lo[0]))
    v.dim_h((P["X_cmin"], 0, zt), (P["X_cmax"], 0, zt), 4.5, "course X (axe de broche) %s" % fmt(round(P["X_course"])))
    v.note((P["Xc"], 0, P["Zc"] - 100), 28, -22, "axe Z / broche\nPos_X = %s" % fmt(P["Pos_X"]))
    v.note((P["Xc"] - 60, 0, P["Z_pout_h"] - 30), -48, 18, "poutres X 6060\nentraxe %s" % fmt(60 + P["Gap_X"]))
    # tableau a droite
    x0 = 232
    ax.text(x0, 282, "Repères de hauteur (mm, sol = 0)", fontsize=8, weight="bold")
    rows = [
        ("Dessous des roulettes / semelles", "0 / %s" % fmt(P["H_roue"]), "HYPOTHÈSE (STL WheelFoot)"),
        ("Dessous des pieds 6060", fmt(P["Z_pied_bas"]), "CALCULÉ"),
        ("Dessus des pieds 6060 (traverses hautes à plat)", fmt(P["Z_pied_haut"]), "CALCULÉ"),
        ("Dessus des lattes 3030 / plateau", fmt(P["Z_table"]), "CALCULÉ"),
        ("Dessus des paires Y 3060 debout", fmt(P["Z_paire_h"]), "CALCULÉ"),
        ("Dessus des rails Y", fmt(P["Z_paire_h"] + P["Rail_H"]), "DONNÉE (HGR20 17,5)"),
        ("Dessus de la plaque Y_kart", fmt(P["Z_plaque_h"]), "MESURÉ (STL)"),
        ("Pied / sommet des montants 3060x325", "%s / %s" % (fmt(P["Z_col_bas"]), fmt(P["Z_pout_h"])), "SOURCE + CALCULÉ"),
        ("Poutre X basse : dessous / dessus", "%s / %s" % (fmt(P["Z_pout_b"]), fmt(P["Z_pout_b"] + 60)), "INTERPRÉTÉ"),
        ("Profilé Z 30x120x450 : bas / haut", "%s / %s" % (fmt(P["Zp_bas"]), fmt(P["Zp_haut"])), "CALCULÉ"),
        ("Axe de la broche Z (centre du Z_kart)", fmt(P["Zc"]), "PARAMÈTRE (Pos_Z)"),
        ("Pointe de fraise (illustrative)", fmt(P["Zc"] - 58 - 115 - P["Out_L"]), "ESTIMÉ"),
        ("Dessus du moteur Z", fmt(hi[2]), "ESTIMÉ (112 mm)"),
    ]
    yb = table(ax, x0, 278, (66, 28, 46), [list(r) for r in rows], header=("Repère", "z", "Statut"), fs=5.2, rh=4.2)
    ax.text(x0, yb - 8, "Utilisation du modèle FreeCAD", fontsize=8, weight="bold")
    notes = ["• Toutes les cotes de ces plans proviennent de la feuille « Params » (alias) : le modèle se redimensionne en la modifiant.",
             "• Pos_X, Pos_Y, Pos_Z placent les axes dans leur course (0 = butée gauche / avant / basse) ; valeurs actuelles : mi-course.",
             "• L_cadre, H_pied, H_roue, H_trav_bas, Gap_X… pilotent le cadre et le portique ; chaque pièce est un « Part » avec son statut.",
             "• Sections de profilés réelles type I fente 6 (Motedis 30x30L / 30x60L / 60x60L, item 120x30 light) ; catalogue HIWIN HGR20 / HGH20CA.",
             "• Origine : coin avant-gauche de l'empattement au sol ; X vers la droite, Y vers l'arrière, Z vers le haut."]
    yy = yb - 14
    for t in notes:
        ax.text(x0, yy, t, fontsize=5.6, va="center"); yy -= 5
    return fig


# ============================================================ page 3 : cote + dessus
def page3():
    fig, ax = new_page("Vue de côté et vue de dessus", 3, TOTAL, "1:10")
    sel = ITEMS
    lo, hi = bounds(sel)
    s = View(ax, O(sel), (1, 0, 0), UP, 0.1, 30, 50, pad=6, label="Vue de côté (observateur à +X : avant à gauche)")
    zt = hi[2]
    for z1, z2, t, off in [(0, zt, "%s" % fmt(zt), -24), (0, P["Z_pout_h"], "%s" % fmt(P["Z_pout_h"]), -18), (0, P["Z_paire_h"], "%s" % fmt(P["Z_paire_h"]), -12),
                           (0, P["Z_table"], "%s" % fmt(P["Z_table"]), -6)]:
        s.dim_v((0, lo[1], z1), (0, lo[1], z2), off, t)
    s.dim_h((0, 0, 0), (0, P["L_cadre"], 0), -10, "%s" % fmt(P["L_cadre"]))
    s.dim_h((0, lo[1], 0), (0, hi[1], 0), -17, "%s hors tout" % fmt(hi[1] - lo[1]))
    s.dim_h((0, lo[1], 0), (0, 0, 0), -3.5, "%s" % fmt(-lo[1]))
    ysp0 = P["Yk"] - P["Pos_Y"] - 8 - 125
    s.dim_h((0, ysp0, zt), (0, ysp0 + P["Y_course"], zt), 4.5, "course Y (axe de broche) %s" % fmt(P["Y_course"]))
    s.note((0, lo[1] + 10, P["Z_axe_Y"] - 20), 8, -22, "moteur Y\n(surplomb %s, ESTIMÉ)" % fmt(-lo[1]))
    # dessus
    t = View(ax, O(sel), (0, 0, 1), (0, 1, 0), 0.1, 226, 50, pad=6, label="Vue de dessus")
    t.dim_h((0, 0, 0), (P["L_cadre"], 0, 0), -10, "%s" % fmt(P["L_cadre"]), ref=t.W((0, lo[1], 0))[1])
    t.dim_v((0, 0, 0), (0, P["L_cadre"], 0), -10, "%s" % fmt(P["L_cadre"]), ref=t.W((lo[0], 0, 0))[0])
    t.dim_v((hi[0], lo[1], 0), (hi[0], hi[1], 0), 8, "%s hors tout" % fmt(hi[1] - lo[1]), ref=t.W((hi[0], 0, 0))[0])
    t.dim_h((lo[0], hi[1], 0), (hi[0], hi[1], 0), 8, "%s hors tout" % fmt(hi[0] - lo[0]), ref=t.W((0, hi[1], 0))[1])
    # zone utile
    t.rect(P["X_cmin"], ysp0, P["X_cmax"], ysp0 + P["Y_course"])
    t.dim_h((P["X_cmin"], ysp0 + P["Y_course"] * 0.5, 0), (P["X_cmax"], ysp0 + P["Y_course"] * 0.5, 0), 0, "course X %s" % fmt(round(P["X_course"])))
    t.dim_v((P["X_cmin"] + 100, ysp0, 0), (P["X_cmin"] + 100, ysp0 + P["Y_course"], 0), 0, "course Y %s" % fmt(P["Y_course"]))
    t.note((P["X_cmin"] + 40, ysp0 + 40, 0), 25, 14, "zone utile de la broche\n(CALCULÉ ; hypothèse : butées = bout des patins)", fs=5.2)
    ox, oy = t.W((0, 0, 0))
    ax.plot([ox - 3, ox + 3], [oy, oy], color="#b00020", lw=0.6, zorder=12); ax.plot([ox, ox], [oy - 3, oy + 3], color="#b00020", lw=0.6, zorder=12)
    ax.text(ox + 5, oy - 13, "O (0, 0, 0) : coin avant-gauche, au sol", fontsize=5.5, color="#b00020", zorder=12)
    return fig


# ============================================================ page 4 : cadre
def page4():
    fig, ax = new_page("Cadre : pieds, traverses, lattes", 4, TOTAL, "1:10")
    sel = pick(grps=("Cadre",))
    lo, hi = bounds(sel)
    t = View(ax, O(sel), (0, 0, 1), (0, 1, 0), 0.1, 34, 60, pad=6, label="Vue de dessus (cadre seul)")
    f = View(ax, O(sel), F, UP, 0.1, 232, 50, pad=6, label="Vue de face (cadre seul)")
    # dessus : cotes lattes
    ys = [P["S_pied"]] + [P["S_pied"] + 1500.0 * i / 6 for i in range(1, 6)]
    # position des lattes (axe) : 60+250 i  -> on cote entre axes
    cy = [30 + 0] + [P["S_pied"] + 1500.0 * i / 6 for i in range(1, 6)]
    for a, b in zip([P["S_pied"]] + cy[1:-1], cy[1:]):
        t.dim_v((hi[0], a, 0), (hi[0], b, 0), 8, "250", ref=t.W((hi[0], 0, 0))[0])
    t.dim_v((hi[0], P["L_cadre"] - P["S_pied"], 0), (hi[0], P["L_cadre"], 0), 8, "60", ref=t.W((hi[0], 0, 0))[0])
    t.dim_h((0, 0, 0), (P["L_cadre"], 0, 0), -9, "%s" % fmt(P["L_cadre"]), ref=t.W((0, lo[1], 0))[1])
    t.dim_h((0, 0, 0), (60, 0, 0), -3.5, "60", ref=t.W((0, lo[1], 0))[1] + 0)
    t.dim_h((30 + 0, 0, 0), (P["L_cadre"] - 30, 0, 0), -16, "1500 (traverses basses 3030)", ref=t.W((0, lo[1], 0))[1])
    # repères
    t.bubble((30, 30, 0), -12, -5, 1)
    t.bubble((P["L_cadre"] - 30, 760, 0), 14, 6, 2)
    t.bubble((900, 30, 0), 0, -14, 3)
    t.bubble((600, P["S_pied"] + 1500.0 * 3 / 6, 0), 0, 9, 4)
    t.bubble((30 - 25.8 + 45, 30 - 45 + 45, 0), -12, 14, 5)
    # face
    x_l = lo[0]
    for z1, z2, tx, off in [(0, P["H_roue"], "%s roulette (hyp.)" % fmt(P["H_roue"]), -8), (P["H_roue"], P["Z_pied_bas"], "", -8),
                            (P["Z_pied_bas"], P["Z_pied_haut"], "%s" % fmt(P["H_pied"]), -8), (P["Z_pied_haut"], P["Z_table"], "30", -8)]:
        if tx:
            f.dim_v((x_l, 0, z1), (x_l, 0, z2), off, tx)
    f.dim_v((x_l, 0, P["Z_pied_bas"]), (x_l, 0, P["Z_pied_bas"] + P["H_trav_bas"]), -17, "%s (hyp.)" % fmt(P["H_trav_bas"]))
    f.dim_h((0, 0, 0), (P["L_cadre"], 0, 0), -10, "%s" % fmt(P["L_cadre"]))
    f.bubble((30, 0, 600), -12, 20, 1)
    f.bubble((800, 0, P["Z_pied_bas"] + P["H_trav_bas"] + 15), 0, -16, 2)
    f.bubble((1000, 0, P["Z_pied_haut"] + 15), 0, 14, 3)
    f.bubble((30 + 10, 0, 160), 14, 0, 5)
    f.bubble((30 + 10, 0, 60), 14, -4, 6)
    rows = [
        ("1", "Pied profilé 6060", "4", "1000", "SOURCE ; position interprétée (coins)"),
        ("2", "Traverse basse 3030", "4", "1500", "SOURCE ; hauteur estimée (H_trav_bas)"),
        ("3", "Traverse haute 3060 à plat", "2", "1620", "SOURCE ; sur le dessus des pieds"),
        ("4", "Latte 3030 (sous le plateau)", "5", "1620", "SOURCE ; pas de 250 interprété"),
        ("5", "Semelle WheelFoot (STL)", "4", "—", "MESURÉ (STL) ; repère = assemblage (hyp.)"),
        ("6", "Roulette pivotante (indicative)", "4", "—", "ESTIMÉ ; hors liste"),
    ]
    table(ax, 14, 46, (8, 52, 8, 14, 90), [list(r) for r in rows], header=("Rep.", "Désignation", "Qté", "Long.", "Statut / remarque"), fs=5.2, rh=4.4)
    return fig


# ============================================================ page 5 : axe Y gauche
def page5():
    fig, ax = new_page("Axe Y (paire gauche) : profilés, rails, chariot, colonne", 5, TOTAL, "1:5 (face 1:5)")
    sel = pick(grps=("Axe Y G", "Colonne G"))
    lo, hi = bounds(sel)
    s = View(ax, O(sel), (1, 0, 0), UP, 0.2, 24, 172, pad=7, label="Vue de côté (intérieur de la paire gauche, avant à gauche)", label_pos="tl")
    t = View(ax, O(sel), (0, 0, 1), (-1, 0, 0), 0.2, 24, 123, pad=7, label="Vue de dessus")
    f = View(ax, O(sel), F, UP, 0.2, 24, 14, pad=7, label="Vue de face")
    zb = lo[2]
    yk = P["Yk"]
    # --- cote
    s.dim_h((0, 0, zb), (0, P["L_cadre"], zb), -4.5, "%s profilés 3060" % fmt(P["L_cadre"]))
    s.dim_h((0, 0, zb), (0, P["Y_rail_y0"], zb), -10, "%s (début des rails)" % fmt(P["Y_rail_y0"]))
    s.dim_h((0, P["Y_rail_y0"], zb), (0, P["Y_rail_y0"] + P["Rail_L"], zb), -10, "rail HGR20 %s" % fmt(P["Rail_L"]))
    s.dim_h((0, yk - P["Pat_EY"] / 2, P["Z_paire_h"] + 55), (0, yk + P["Pat_EY"] / 2, P["Z_paire_h"] + 55), -2.5, "%s entraxe patins" % fmt(P["Pat_EY"]))
    ya = P["Yk"] - P["Pos_Y"]
    s.dim_h((0, ya, P["Z_paire_h"] + 75), (0, ya + P["Y_course"], P["Z_paire_h"] + 75), 4, "course Y %s (centre Y_kart : %s -> %s)" % (fmt(P["Y_course"]), fmt(ya), fmt(ya + P["Y_course"])))
    s.dim_h((0, 0, P["Z_col_bas"] + 120), (0, yk, P["Z_col_bas"] + 120), -0.0, "Yk = %s (Pos_Y = %s)" % (fmt(yk), fmt(P["Pos_Y"])))
    xr = hi[1]
    for z1, z2, tx, off in [(P["Z_paire_h"] - 60, P["Z_paire_h"], "60 paire 3060", 8), (P["Z_paire_h"], P["Z_paire_h"] + P["Rail_H"], "", 8),
                            (P["Z_paire_h"], P["Z_plaque_h"], "%s" % fmt(P["Z_plaque_h"] - P["Z_paire_h"]), 16), (P["Z_plaque_h"], P["Z_col_bas"], "%s base" % fmt(P["E_base"]), 25),
                            (P["Z_col_bas"], P["Z_pout_h"], "%s montants" % fmt(P["H_col"]), 16)]:
        if tx:
            s.dim_v((0, xr, z1), (0, xr, z2), off, tx)
    s.note((0, P["Y_mot0"] + 40, P["Z_paire_h"] + 15), 12, 24, "support moteur XY\n(MESURÉ STL)")
    s.note((0, P["L_cadre"] + 40, P["Z_axe_Y"]), -6, 24, "bride d'about\n6 mm (STL)")
    s.note((0, yk - 90, P["Z_plaque_h"] - 5), 105, 62, "plaque Y_kart (STL) sur 2 patins / rail")
    s.note((0, P["Vis_dep"] + 700, P["Z_paire_h"] + 3), 105, 48, "rails HGR20 x1500 (x2) ; vis SFU1605 x1500, axe z = %s" % fmt(P["Z_axe_Y"]), fs=5.4)
    # --- dessus : v = -x
    for x1, x2, tx in [(P["X_Y_G"] - 60, P["X_Y_G"] + 60, "120"), (P["X_Y_G"] - 45, P["X_Y_G"] + 45, "")]:
        pass
    ref = t.W((0, 0, 0))[0]
    # cotes en largeur : u=y, v=-x -> cotes verticales sur le bord gauche
    xg = P["X_Y_G"]
    t.dim_v((xg - 60, 0, 0), (xg + 60, 0, 0), -9, "120", ref=t.W((0, lo[1], 0))[0])
    t.dim_v((xg - 45, 0, 0), (xg + 45, 0, 0), -3.5, "90 entraxe", ref=t.W((0, lo[1], 0))[0])
    # --- face : u = x
    xl = xg - 60
    f.dim_h((xg - 60, 0, zb), (xg + 60, 0, zb), -3.5, "120")
    f.dim_h((xg - 45, 0, P["Z_paire_h"] + 25), (xg + 45, 0, P["Z_paire_h"] + 25), 0, "90 entraxe rails")
    f.dim_v((xg + 60, 0, P["Z_paire_h"] - 60), (xg + 60, 0, P["Z_paire_h"]), 6, "60")
    f.dim_v((xg + 60, 0, P["Z_paire_h"]), (xg + 60, 0, P["Z_pout_h"]), 12, "%s au-dessus de la paire" % fmt(P["Z_pout_h"] - P["Z_paire_h"]))
    f.note((xg, 0, P["Z_paire_h"] - 30), -38, -10, "profilés 3060 debout\n30 x 60, entraxe 90", fs=5.2)
    # tableau
    rows = [
        ("Profilé 3060x1620 debout x2 (paire)", "SOURCE", "entraxe 90 ; vide 60 entre les deux"),
        ("Rail HGR20 x1500 x2 ; 4 patins HGH20CA", "SOURCE / DONNÉE", "début à Y = 120 (HYPOTHÈSE)"),
        ("Vis SFU1605 x1500 + boîtier DSG16H", "SOURCE / ESTIMÉ", "axe à 30 sous le dessus de la paire (STL)"),
        ("Y_kart + DSG16H_to_YAxis_Kart + support moteur XY", "MESURÉ (STL)", "repères déduits des trous de patins"),
        ("Base 3060x240 à plat + 2 montants 3060x325", "SOURCE / INTERPRÉTÉ", "2 montants côte à côte (60 x 60)"),
        ("Bride d'about End_bearing_holder_6mm_Y", "MESURÉ (STL)", "sur la face d'about arrière (trous 90 x 30)"),
    ]
    table(ax, 130, 120, (84, 32, 62), [list(r) for r in rows], header=("Ensemble (par côté)", "Statut", "Remarque"), fs=5.0, rh=4.2)
    return fig


# ============================================================ page 6 : portique
def page6():
    fig, ax = new_page("Portique : axe X, colonnes et poutres", 6, TOTAL, "1:5")
    sel = pick(excl_grps=("Cadre",))
    lo, hi = bounds(sel)
    v = View(ax, O(sel), F, UP, 0.2, 24, 112, pad=7)
    ax.text(25, 109.5, "Vue de face (observateur côté opérateur)", fontsize=7.5, weight="bold", va="top", ha="left", zorder=9)
    zb = lo[2]
    # haut : cotes X
    ztop = hi[2]
    v.dim_h((P["X_cmin"], 0, ztop), (P["X_cmax"], 0, ztop), 5, "course X (centre du connecteur) %s" % fmt(round(P["X_course"])))
    v.dim_h((0, 0, ztop), (P["X_cmin"], 0, ztop), 5, "%s" % fmt(P["X_cmin"]))
    v.dim_h((P["X_cmax"], 0, ztop), (P["L_cadre"], 0, ztop), 5, "%s" % fmt(P["L_cadre"] - P["X_cmax"]))
    v.dim_h((P["X_rail_x0"], 0, P["Z_pout_h"] + 30), (P["X_rail_x0"] + P["Rail_L"], 0, P["Z_pout_h"] + 30), 21, "rail HGR20 %s (début à X = %s, HYPOTHÈSE)" % (fmt(P["Rail_L"]), fmt(P["X_rail_x0"])))
    v.dim_h((0, 0, zb), (P["L_cadre"], 0, zb), -6, "%s (profilés 6060x1620)" % fmt(P["L_cadre"]))
    # z a droite
    xr = hi[0]
    for z1, z2, tx, off in [(P["Z_pout_h"] - 60, P["Z_pout_h"], "60", 6), (P["Z_pout_b"] + 60, P["Z_pout_h"] - 60, "%s" % fmt(P["Gap_X"]), 6),
                            (P["Z_pout_b"], P["Z_pout_b"] + 60, "60", 6), (P["Z_pout_b"], P["Z_pout_h"], "%s" % fmt(P["Z_pout_h"] - P["Z_pout_b"]), 14),
                            (P["Z_col_bas"], P["Z_pout_h"], "%s montants 3060" % fmt(P["H_col"]), 22), (P["Zp_bas"], P["Zp_haut"], "%s profilé Z 30x120" % fmt(P["Zp_L"]), 30)]:
        v.dim_v((xr, 0, z1), (xr, 0, z2), off, tx)
    # reperes de Z (gauche)
    xl = lo[0]
    v.dim_v((xl, 0, P["Z_paire_h"]), (xl, 0, P["Z_pout_b"]), -6, "%s" % fmt(P["Z_pout_b"] - P["Z_paire_h"]))
    v.note((P["Xc"], 0, P["Zp_haut"] + 40), 50, 8, "axe Z (Pos_X = %s)" % fmt(P["Pos_X"]))
    v.note((P["Xc"] + 60, 0, P["Z_pout_h"] - 50), 55, 0, "connecteur X_kart_to_ZAxis (STL)\ndouble : haut / bas retourné", fs=5.2)
    v.note((1500, 0, P["Z_vis_X"]), 0, -33, "vis SFU1605 x1500\naxe z = %s (milieu du vide)" % fmt(P["Z_vis_X"]), fs=5.4)
    v.note((P["L_cadre"] + 34, 0, P["Z_vis_X"]), 12, 22, "bride d'about 5 mm (STL)", fs=5.2)
    rows = [
        ("Poutres X : 2 profilés 6060x1620", "SOURCE", "dessus à 1660, entraxe 90 (Gap_X = 30 INTERPRÉTÉ)"),
        ("Rails HGR20 x1500 (haut / bas) + 4 patins HGH20CA", "SOURCE / DONNÉE", "rail haut sur le dessus, rail bas sous la poutre basse (face avant)"),
        ("2 connecteurs X_kart_to_ZAxis (STL)", "MESURÉ (STL)", "étrier de 120 : le profilé Z 30x120 traverse (entraxe des boulons 240 + Gap_X)"),
        ("Vis SFU1605 x1500 + écrou", "SOURCE / ESTIMÉ", "dans le vide entre poutres ; boîtier d'écrou et moteur X non placés"),
        ("Colonnes : 2 x (base 3060x240 + 2 montants 3060x325)", "SOURCE / INTERPRÉTÉ", "posées sur la plaque Y_kart ; goussets (plaques d'angle) non modélisés"),
    ]
    table(ax, 24, 98, (92, 34, 120), [list(r) for r in rows], header=("Ensemble", "Statut", "Remarque"), fs=5.0, rh=4.4)
    # vue de cote du portique (fenetre autour de la broche)
    extS = (640, P["Z_paire_h"] - 70, 1030, hi[2] + 8)
    sv = View(ax, O(sel), (1, 0, 0), UP, 0.2, 290, 52, ext=extS, label="Vue de côté (fenêtre Y 640 à 1030)", label_pos="bl")
    sv.dim_h((0, P["Y_pout_av"], P["Z_pout_h"]), (0, P["Y_pout_av"] + 60, P["Z_pout_h"]), 3, "60 poutres 6060")
    sv.dim_h((0, P["Yk"] - 120, P["Z_plaque_h"]), (0, P["Yk"] + 120, P["Z_plaque_h"]), -3, "240 base")
    sv.dim_h((0, P["Y_zf"], P["Zp_bas"] - 18), (0, P["Y_zf"] + 30, P["Zp_bas"] - 18), -3, "30")
    sv.dim_v((0, P["Yk"] + 30 + 40, P["Z_col_bas"]), (0, P["Yk"] + 30 + 40, P["Z_pout_h"]), 8, "%s" % fmt(P["H_col"]), ref=sv.W((0, P["Y_pout_av"] + 60, 0))[0])
    return fig


# ============================================================ page 7 : axe Z
def page7():
    fig, ax = new_page("Axe Z : profilé, rails, Z_kart, support moteur, broche", 7, TOTAL, "1:3")
    sel = pick(grps=("Axe Z", "Axe X"))
    zb, zt = P["Zp_bas"] - 40, P["Zc"] - 58 - 115 - P["Out_L"]
    zlo, zhi = zt - 12, P["Zp_haut"] + 15 + 112 + 12
    Xc, Yz = P["Xc"], P["Y_zf"]
    extF = (Xc - 150, zlo, Xc + 150, zhi)
    f = View(ax, O(sel), F, UP, 1 / 3.0, 26, 40, ext=extF, label="Vue de face")
    extS = (Yz - 230, zlo, Yz + 170, zhi)
    s = View(ax, O(sel), (1, 0, 0), UP, 1 / 3.0, 150, 40, ext=extS, label="Vue de côté (avant à gauche)")
    extT = (Xc - 150, Yz - 230, Xc + 150, Yz + 80)
    t = View(ax, O(sel), (0, 0, 1), (0, 1, 0), 1 / 3.0, 295, 170, ext=extT, label="Vue de dessus")
    # face
    f.dim_v((Xc - 75, 0, P["Zp_bas"]), (Xc - 75, 0, P["Zp_haut"]), -6, "%s profilé 30x120" % fmt(P["Zp_L"]))
    f.dim_v((Xc + 75, 0, P["Zc"] - P["Pat_EZ"] / 2), (Xc + 75, 0, P["Zc"] + P["Pat_EZ"] / 2), 12, "%s entraxe patins" % fmt(P["Pat_EZ"]))
    f.dim_h((Xc - 45, 0, P["Zp_bas"] - 10), (Xc + 45, 0, P["Zp_bas"] - 10), -4, "90 entraxe rails")
    f.dim_h((Xc - 60, 0, P["Zp_bas"] - 25), (Xc + 60, 0, P["Zp_bas"] - 25), -4, "120")
    f.dim_h((Xc - 75, 0, P["Zc"] - 100), (Xc + 75, 0, P["Zc"] - 100), 0, "collier 150")
    f.dim_v((Xc + 40, 0, P["Zc"] - 58 - 115), (Xc + 40, 0, P["Zc"] - 58 - 115 + P["Br_L"]), 34, "broche %s (ESTIMÉ)" % fmt(P["Br_L"]))
    f.note((Xc, 0, P["Zp_haut"] + 70), 30, 10, "moteur NEMA23 (112 estimé)", fs=5.0)
    f.note((Xc, 0, P["Zc"] + 40), -34, 12, "Z_kart (STL)", fs=5.0)
    f.note((Xc, 0, P["Zp_haut"] - 20), 36, 8, "Z_Nema23_holder (STL)", fs=5.0)
    f.note((Xc, 0, P["Zp_bas"] - 5), 34, -8, "End_Z_bearing_holder (STL)", fs=5.0)
    # cote
    s.dim_h((0, Yz, P["Zp_bas"] - 20), (0, Yz + 30, P["Zp_bas"] - 20), -4, "30")
    s.dim_h((0, Yz - 17.5, P["Zp_bas"] - 34), (0, Yz, P["Zp_bas"] - 34), -4, "17,5")
    s.dim_h((0, Yz - 125, P["Zc"] - 58 - 115 - 55), (0, Yz, P["Zc"] - 58 - 115 - 55), -4, "125 axe broche / face")
    s.dim_h((0, Y_vis := P["Y_vis_Z"], P["Zp_haut"] + 15 + 112 + 6), (0, Yz, P["Zp_haut"] + 15 + 112 + 6), 3, "27 axe vis")
    s.note((0, Yz - 125 - 40, P["Zc"] - 58 - 115 + 200), -14, 8, "broche Ø80", fs=5.0)
    s.note((0, Yz + 15, P["Z_pout_h"] - 30), 8, 40, "poutres X 6060", fs=5.0)
    # dessus
    t.dim_h((Xc - 75, Yz, 0), (Xc + 75, Yz, 0), -8, "150 collier", ref=t.W((0, Yz - 175, 0))[1])
    t.dim_v((Xc + 75, Yz - 165, 0), (Xc + 75, Yz - 60, 0), 6, "105", ref=t.W((Xc + 75, 0, 0))[0])
    rows = [
        ("Profilé alu 30x120x450", "SOURCE", "30 (y) x 120 (x) ; dans l'étrier des connecteurs"),
        ("Rails HGR20 x450 x2 + 4 patins HGH20CA", "SOURCE / DONNÉE", "bas flush ; entraxe 90 ; ⚠ heurtent le support moteur sur ~50 mm"),
        ("Vis SFU1605 x450 + écrou", "SOURCE / ESTIMÉ", "axe 27 mm devant la face (gorge du Z_kart, paliers STL)"),
        ("Z_kart + ZKart_end_dragchain (STL)", "MESURÉ (STL)", "dos sur les patins ; gorge de 18 x 7 pour la vis"),
        ("Z_Nema23_holder part1/2/3 + moteur NEMA23", "MESURÉ / ESTIMÉ", "étrier 120 sur le haut du profilé"),
        ("End_Z_bearing_holder part1/2", "MESURÉ (STL)", "plaque sous le profilé (palier bas)"),
        ("Collier de broche + broche 2,2 kW Ø80", "ESTIMÉ / SOURCE", "collier hors liste ; broche : dimensions estimées"),
    ]
    table(ax, 262, 150, (50, 24, 70), [list(r) for r in rows], header=("Ensemble Z", "Statut", "Remarque"), fs=4.9, rh=4.2)
    ax.text(262, 105, "Chaîne porte-câbles, capots moteur et boîtier d'écrou X :\nSTL fournis, non placés (rangée d'exposition du modèle).", fontsize=5.4, va="top")
    return fig


# ============================================================ page 8 : profiles
def section_poly(key, **kw):
    """Section reelle (fichiers fabricants, _profils/sections) ; repli : section simplifiee."""
    p = A.section_polygon(key)
    return p if p is not None else section_poly_simplifiee(key, **kw)


def section_poly_simplifiee(key, slot_open=6.2, lip=2.0, cav_w=13.0, cav_d=7.0, bore=5.0):
    w, h = S.SECTIONS[key]
    hw, hh = w / 2.0, h / 2.0
    nx, ny = int(round(w / 30.0)), int(round(h / 30.0))
    shp = sbox(-hw, -hh, hw, hh)
    o, c = slot_open / 2.0, cav_w / 2.0
    prof = [(-o, -0.5), (o, -0.5), (o, lip), (c, lip), (c, cav_d), (-c, cav_d), (-c, lip), (-o, lip)]
    cuts = []

    def slot(side, cen):
        pts = []
        for u, d in prof:
            pts.append({"top": (cen + u, hh - d), "bottom": (cen + u, -hh + d), "right": (hw - d, cen + u), "left": (-hw + d, cen + u)}[side])
        cuts.append(Polygon(pts))
    for k in range(nx):
        cen = (k - (nx - 1) / 2.0) * 30.0
        slot("top", cen); slot("bottom", cen)
    for k in range(ny):
        cen = (k - (ny - 1) / 2.0) * 30.0
        slot("right", cen); slot("left", cen)
    for i in range(nx):
        for j in range(ny):
            cuts.append(Point((i - (nx - 1) / 2.0) * 30.0, (j - (ny - 1) / 2.0) * 30.0).buffer(bore / 2.0, 32))
    return shp.difference(unary_union(cuts))


def draw_poly(ax, poly, ox, oy, fc="#c9ccd1"):
    polys = [poly] if poly.geom_type == "Polygon" else list(poly.geoms)
    for p in polys:
        verts, codes = [], []
        for ring in [p.exterior] + list(p.interiors):
            xy = np.array(ring.coords)
            verts += [(ox + x, oy + y) for x, y in xy]
            codes += [Path.MOVETO] + [Path.LINETO] * (len(xy) - 2) + [Path.CLOSEPOLY]
        ax.add_patch(PathPatch(Path(verts, codes), fc=fc, ec="#222", lw=0.6, zorder=4))


def page8():
    fig, ax = new_page("Profilés à fente 6 : sections (1:1) et débit", 8, TOTAL, "1:1 (sections)")
    ax.text(16, 275, "Sections utilisées par le modèle : profilés type I fente 6 (compatibles item Ligne 6), géométrie des fichiers fabricants", fontsize=8, weight="bold")
    pos = {"3030": (45, 240), "3060": (95, 228), "6060": (160, 228), "30120": (265, 218)}
    for k, (ox, oy) in pos.items():
        poly = section_poly(k)
        draw_poly(ax, poly, ox, oy)
        w, h = S.SECTIONS[k]
        ax.plot([ox - w / 2, ox + w / 2], [oy - h / 2 - 5, oy - h / 2 - 5], color="k", lw=0.4)
        ax.text(ox, oy - h / 2 - 9, "%s x %s" % (w, h), fontsize=7, ha="center", weight="bold")
        ax.text(ox, oy - h / 2 - 14, k, fontsize=6, ha="center", color="#555")
        src = S.SECTION_REF.get(k, "") if A.section_polygon(k) is not None else "section simplifiée"
        ax.text(ox, oy - h / 2 - 18.5, src.replace(" I-Type Slot 6", "\nI-Type Slot 6"), fontsize=4.6, ha="center", va="top", color="#555")
        ax.text(ox, oy - h / 2 - 27, "aire %.0f mm²  ·  %.2f kg/m" % (poly.area, poly.area * 2.7e-3), fontsize=5, ha="center", va="top")
    ax.text(16, 165, "Fentes : largeur 6 mm, profondeur 9,9 mm (Motedis) ; alésages de cœur au pas de 30 mm ; écrous en T M5 / M6 type I fente 6.", fontsize=5.6)
    # tableau de debit
    g = {}
    for c in COMPS:
        if c["kind"] == "prof":
            g.setdefault((c["sect"], S.ev(c["L"], P)), []).append(c)
    rows = []
    for (sect, L), cs in sorted(g.items(), key=lambda kv: (kv[0][0], -kv[0][1])):
        w, h = S.SECTIONS[sect]
        area = section_poly(sect).area
        rows.append((sect, fmt(L), len(cs), "%.0f" % (area), "%.2f" % (area * L * 2.7e-6), " ".join(sorted({c["id"].split("_")[0] for c in cs}))))
    ax.text(16, 142, "Débit des profilés (liste de composants : 6060x1000 x4, 3030x1500 x4, 3060x1620 x6, 3030x1620 x5, 6060x1620 x2, 3060x240 x2, 3060x325 x4, 30120x450 x1, 6060x145 x2)", fontsize=6.5, weight="bold")
    table(ax, 16, 138, (24, 24, 14, 30, 36, 90), [list(map(str, r)) for r in rows],
          header=("Section", "Longueur", "Qté", "Aire section mm²", "Masse alu kg/pièce", "Repères"), fs=5.4, rh=4.4)
    ax.text(16, 85, "Remarques : (1) sections réelles (versions allégées « L » / « light ») : masse calculée avec 2,7 g/cm³ ; la variante exacte de l'auteur n'est pas précisée ; (2) 6060x145 (x2, « jonction Y/X ») :\n"
                    "position non établie, non modélisé ; (3) les équerres (6060 x8, 3030 x40), plaques perforées et d'angle, visserie M5/M6 et écrous en T (~500) ne sont pas modélisés.", fontsize=5.6, va="top")
    return fig


# ============================================================ page 9 : pieces imprimees
def page9():
    fig, ax = new_page("Pièces imprimées 3D (STL de l'auteur)", 9, TOTAL, "échelle par vignette")
    names = sorted({os.path.basename(p)[:-4] for p in glob.glob(os.path.join(HERE, "stl", "*.stl"))})
    placed = {}
    for c in COMPS:
        if c["kind"] == "stl":
            placed.setdefault(c["stl"], []).append(c["id"])
    cols, rowsN = 6, 5
    cw, ch = 64, 47
    x0, ytop = 14, 283
    for k, n in enumerate(names):
        r, cidx = divmod(k, cols)
        gx = x0 + cidx * cw; gy = ytop - (r + 1) * ch
        m = trimesh.load(os.path.join(HERE, "stl", n + ".stl"), force="mesh")
        b = m.bounds
        ext3 = b[1] - b[0]
        nrm = np.array((0.6, -0.7, 0.55))
        up = (0, 0, 1)
        uu, vv, _ = __import__("rend2").basis(nrm, np.array(up, float))
        pts = np.array(m.vertices)
        us, vs = pts.dot(uu), pts.dot(vv)
        du, dv = us.max() - us.min(), vs.max() - vs.min()
        sc = min((cw - 8) / du, (ch - 17) / dv)
        sc = min(sc, 0.6)
        ext = (us.min() - 2 / sc, vs.min() - 2 / sc, us.max() + 2 / sc, vs.max() + 2 / sc)
        w_, h_ = (ext[2] - ext[0]) * sc, (ext[3] - ext[1]) * sc
        View(ax, [(pts, np.array(m.faces), PL.pastel(S.COLORS["imprime"]))], nrm, up, sc, gx + (cw - w_) / 2, gy + 11 + (ch - 17 - h_) / 2, ext=ext, ss=3)
        ax.add_patch(Rectangle((gx + 1, gy + 1), cw - 2, ch - 2, fill=False, ec="#999", lw=0.4, zorder=1))
        ax.text(gx + 3, gy + 8.5, n.replace("_", "_​"), fontsize=5.0, weight="bold", va="center", zorder=9)
        vol = (REP or {}).get("stl", {}).get(n, {}).get("vol_fc")
        ax.text(gx + 3, gy + 5.2, "%.0f x %.0f x %.0f mm%s" % (ext3[0], ext3[1], ext3[2], ("  %.1f cm³" % (vol / 1000.0)) if vol else ""), fontsize=4.6, va="center", zorder=9)
        st = ("placé ×%d : %s" % (len(placed[n]), " ".join(placed[n]))) if n in placed else "NON PLACÉ (rangée d'exposition)"
        ax.text(gx + 3, gy + 2.6, st, fontsize=4.4, va="center", zorder=9, color="#0b3d91" if n in placed else "#b00020")
    return fig


# ============================================================ page 10 : parametres
def page10():
    fig, ax = new_page("Feuille Params : paramètres du modèle", 10, TOTAL, "—")
    rows = []
    for a, v, u, s, d in S.PARAMS:
        val = P[a]
        formule = "" if v.replace(".", "").replace("-", "").isdigit() else v
        rows.append((a, fmt(val, 2), u, B.STAT.get(s, s), formule, d))
    cols = (24, 16, 9, 24, 70, 242)
    n_half = (len(rows) + 1) // 2
    # une seule colonne large : 76 lignes a 3.35 mm
    table(ax, 10, 285, cols, [[r[0], r[1], r[2], r[3], clip(r[4], 62), clip(r[5], 175)] for r in rows], header=("Alias", "Valeur", "Unité", "Statut", "Formule", "Description"), fs=5.0, rh=3.5, bold_first=True)
    return fig


# ============================================================ page 11 : nomenclature
def page11():
    fig, ax = new_page("Nomenclature", 11, TOTAL, "—")
    rows = B.bom_rows(P, COMPS, REP)
    data = []
    for r in rows:
        data.append([r[0], clip(r[1], 58), clip(r[2], 18), clip(r[3], 34), r[4], r[5], r[6], clip(r[8], 150)])
    table(ax, 10, 285, (22, 74, 24, 46, 11, 11, 22, 186), data, header=("Groupe", "Désignation", "Matière", "Dimensions", "Q. mod.", "Q. liste", "Statut", "Remarques"), fs=4.8, rh=3.8)
    return fig


def main(out_pdf, png_dir=None, pages=None):
    funcs = [page1, page2, page3, page4, page5, page6, page7, page8, page9, page10, page11]
    figs = []
    with PdfPages(out_pdf) as pdf:
        for k, fn in enumerate(funcs, start=1):
            if pages and k not in pages:
                continue
            fig = fn()
            pdf.savefig(fig)
            if png_dir:
                fig.savefig(os.path.join(png_dir, "p%02d.png" % k), dpi=75)
            plt.close(fig)
            print("page", k, "ok")


if __name__ == "__main__":
    out = sys.argv[1]
    png = sys.argv[2] if len(sys.argv) > 2 else None
    pg = [int(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else None
    main(out, png, pg)
