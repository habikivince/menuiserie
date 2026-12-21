# -*- coding: utf-8 -*-
"""
Planches A3 du banc en merisier -> Banc_Ishitani/Plans/Banc_Ishitani_plans.pdf (+ aperçus PNG)
Toutes les cotes sont lues dans la feuille « Params » / la géométrie du modèle FreeCAD (aucune cote saisie à la main).
Exécution : freecadcmd (ou execute_code_headless) ; ONLY_PAGES = [n, ...] pour n'essayer que certaines planches.
"""
import os, csv, itertools, traceback, textwrap
BASE = '/home/vincent/Menuiserie/Banc_Ishitani'
exec(open(BASE + '/outils/generer_banc.py', encoding='utf-8').read())
exec(open(BASE + '/outils/plans_lib.py', encoding='utf-8').read())

OUTDIR = BASE + '/Plans'
ONLY = globals().get('ONLY_PAGES')
if ONLY:
    TEST = OUTDIR + '/_essais'
    os.makedirs(TEST, exist_ok=True)
else:
    os.makedirs(OUTDIR + '/apercus', exist_ok=True)
PDF = OUTDIR + '/Banc_Ishitani_plans.pdf'
TOTAL = 7

doc = build('plans_banc')
SH = doc.getObject('Params')
SRC = ("Reconstruction d'après vidéo : AUCUNE COTE dans la vidéo, dimensions ESTIMÉES (±15 %) ; "
       "recalage sur une cote réelle (L_banc, H_banc ou e_assise). Assemblage d'angle : INTERPRÉTATION (feuille 7).")
HF, HA, HT = '//////', '\\\\\\\\\\\\', '||||||'      # hachures : pied, assise, traverse
MAT = {'B01': HA, 'B02': HF, 'B03': HF, 'B04': HT}


def prm(n):
    q = SH.get(SH.getCellFromAlias(n))
    return float(q.Value) if hasattr(q, 'Value') else float(q)


def glob_compound(reps=None):
    return Part.makeCompound([s for k, (_, s) in part_shapes(doc).items() if reps is None or k in reps])


def shp(rep):
    return part_shapes(doc)[rep][1]


def place(ax, sview, k, x, y):
    x0, x1, y0, y1 = extent(sview)
    return View(ax, (x - k * x0, y - k * y0), k), (x0, x1, y0, y1)


def note(ax, x, y, text, width=125, fs=6.4):
    ax.text(x, y, '\n'.join(textwrap.fill(par, width) for par in text.split('\n')), fontsize=fs, va='top', linespacing=1.3)


def thin(V, p, q, lw=0.3, color='k', ls='-'):
    a, b = V.pt(*p), V.pt(*q)
    V.ax.plot([a[0], b[0]], [a[1], b[1]], color=color, lw=lw, ls=ls, zorder=3)


def tag(V, u, v, text, fs=8):
    x, y = V.pt(u, v)
    V.ax.text(x, y, text, fontsize=fs, fontweight='bold', va='bottom', ha='left', zorder=5)


def sec_mark(V, p1, p2, letter, d=(0, 1)):
    """repère de coupe : trait fort + flèches + lettre aux deux bouts (d = sens de regard en coordonnées de vue)"""
    ax = V.ax
    a, b = V.pt(*p1), V.pt(*p2)
    ax.plot([a[0], b[0]], [a[1], b[1]], color='#b00000', lw=0.5, ls=(0, (9, 2, 1.5, 2)), zorder=4)
    dd = np.array(d, float); dd /= np.hypot(*dd)
    for P in (a, b):
        ax.annotate('', xy=P + dd * 6, xytext=P, zorder=5, arrowprops=dict(arrowstyle='-|>', color='#b00000', lw=0.6, mutation_scale=6))
        ax.text(P[0] + dd[0] * 8, P[1] + dd[1] * 8, letter, fontsize=8, fontweight='bold', color='#b00000', ha='center', va='center', zorder=5)


def sec_view(V, parts, u, v, depth, window, lw=0.55, hid=False):
    """Coupe d'un sous-ensemble de pièces (dict rep -> shape) par le plan z'=depth du repère de vue ; hachures par pièce."""
    comp = Part.makeCompound(list(parts.values()))
    cut, _ = section(comp, u, v, depth)
    nl, npch = len(V.ax.lines), len(V.ax.patches)
    vis, _h = hlr_view(cut, hidden=False)
    V.draw(vis, lw=lw)
    for rep, s in parts.items():
        _c, faces = section(s, u, v, depth)
        if faces:
            V.draw([], faces=faces, lw=0, hatch=MAT.get(rep, HF))
    V.clip_to(window, nl, npch)
    return cut


def image_box(ax, path, x, y, w, caption=None, fs=5.8):
    from PIL import Image
    im = Image.open(path).convert('RGB')
    h = w * im.height / im.width
    ax.imshow(np.asarray(im), extent=(x, x + w, y, y + h), zorder=1, aspect='auto')
    ax.add_patch(Rectangle((x, y), w, h, fill=False, lw=0.4, ec='k', zorder=2))
    if caption:
        ax.text(x + 1, y - 1.2, caption, fontsize=fs, va='top')
    return h


FAIL = []
pages = []


def page(fn):
    pages.append(fn)
    return fn


# ============================================================ 1. ENSEMBLE
@page
def p_ensemble(n):
    L, W, H, T, Tp = prm('L_banc'), prm('W_banc'), prm('H_banc'), prm('e_assise'), prm('e_pied')
    fig, ax = new_sheet("Banc en merisier – Vue d'ensemble",
                        "Élévation de face (observateur côté avant, y<0), vue de dessus, vue de l'extrémité droite (observateur en +X) et aperçu 3D ombré. "
                        "Repères B01 à B04 : nomenclature, feuille 6.",
                        n, TOTAL, echelle='0,19:1', matiere='Merisier', source=SRC)
    k = 0.19
    comp = glob_compound()
    # --- élévation de face
    sv = to_view(comp, (1, 0, 0), (0, 0, 1))
    V1, _ = place(ax, sv, k, 28, 180)
    vis, hid = hlr_view(sv, hidden=True)
    V1.draw(vis, hid)
    tag(V1, 0, H + 14, 'ÉLÉVATION DE FACE')
    dim(V1, (0, 0), (L, 0), off=-10)
    dim(V1, (L, 0), (L, H), off=-12)
    dim(V1, (L, H - T), (L, H), off=-24, fs=6)
    dim(V1, (0, H - T - prm('h_trav')), (0, H - T), off=10, fs=6)
    dim(V1, (0, 0), (0, H - T - prm('h_trav')), off=10, fs=6)
    leader(V1, (L * 0.5, H - T - prm('h_trav') / 2), 0, -34, 'B04 traverse')
    leader(V1, (L * 0.3, H - T / 2), 14, 7, 'B01 assise')
    leader(V1, (Tp / 2, H * 0.5), 24, 0, 'B02 pied gauche')
    leader(V1, (L - Tp / 2, H * 0.4), -24, 0, 'B03 pied droit')
    # --- vue de dessus
    sp = to_view(comp, (1, 0, 0), (0, 1, 0))
    V2, _ = place(ax, sp, k, 28, 96)
    vis, hid = hlr_view(sp, hidden=False)
    V2.draw(vis)
    # traverse (cachée sous l'assise)
    _v, hd2 = hlr_view(to_view(shp('B04'), (1, 0, 0), (0, 1, 0)), hidden=False)
    for p in _v:
        V2.ax.plot(V2.org[0] + V2.k * p[:, 0], V2.org[1] + V2.k * p[:, 1], color='#555555', lw=0.3, ls=(0, (3, 1.6)), zorder=1.5)
    tag(V2, 0, W + 6, 'VUE DE DESSUS (traverse en tirets)')
    dim(V2, (0, 0), (0, W), off=10)
    dim(V2, (0, 0), (L, 0), off=-10)
    dim(V2, (L / 2, 0), (L / 2, prm('retrait_trav')), off=-12, fs=5.8)
    # --- vue d'extrémité droite
    se = to_view(comp, (0, 1, 0), (0, 0, 1))
    V3, _ = place(ax, se, k, 318, 180)
    vis, hid = hlr_view(se, hidden=True)
    V3.draw(vis, hid)
    tag(V3, 0, H + 14, "EXTRÉMITÉ DROITE")
    dim(V3, (0, 0), (W, 0), off=-10)
    dim(V3, (W, 0), (W, H), off=-12)
    # --- aperçu 3D
    pimg = BASE + '/apercus/Banc_apercu_ensemble.png'
    if os.path.exists(pimg):
        image_box(ax, pimg, 328, 108, 74, 'Aperçu 3D (rendu ombré, merisier)')
    note(ax, 24, 70, "Repère : X = longueur, Y = profondeur (0 = face avant), Z = hauteur (0 = sol). "
         "Tous les bords sont droits ; le bas des pieds est décaissé en arc. Le chanfrein du bord avant de l'assise vu sur la vidéo n'est pas modélisé. "
         "Cotes ESTIMÉES : voir bandeau.", width=150)


# ============================================================ 2. ASSEMBLAGE D'ANGLE
@page
def p_angle(n):
    L, W, H, T, Tp = prm('L_banc'), prm('W_banc'), prm('H_banc'), prm('e_assise'), prm('e_pied')
    m, p = prm('marge_onglet'), prm('p_queue')
    N = int(round(prm('n_queues')))
    fig, ax = new_sheet("Assemblage d'angle – queues d'aronde sur onglet (INTERPRÉTATION)",
                        "Extrémité gauche : assise (B01, broches) et pied (B02, queues). Face extérieure du pied, vue de dessus de l'angle, coupes A-A (axe d'une queue) "
                        "et B-B (axe d'une broche), éclaté 3D. Même assemblage à droite (symétrique).",
                        n, TOTAL, echelle='variable (voir vues)', matiere='Merisier', source=SRC)
    both = {'B01': shp('B01'), 'B02': shp('B02')}
    comp = Part.makeCompound(list(both.values()))
    # --- (1) face extérieure du pied : observateur en -X ; horizontal = -y, vertical = z
    k = 0.62
    sv = to_view(comp, (0, -1, 0), (0, 0, 1))
    win = (-W - 3, 3, H - 58, H + 4)
    V1 = View(ax, (24 - k * win[0], 226 - k * win[2]), k)
    nl, npch = len(ax.lines), len(ax.patches)
    vis, hid = hlr_view(sv, hidden=False)
    V1.draw(vis, lw=0.6)
    V1.clip_to(win, nl, npch)
    tag(V1, -W, H + 9, "1 – FACE EXTÉRIEURE DU PIED (vue selon +X) – bouts des broches de l'assise")
    # cotes de la denture : en coordonnées de vue u' = -y
    yt = lambda i: W / 2 + p * (i + 0.5 - N / 2.0)     # centre de la queue i (0..N-1)
    yp = lambda j: W / 2 + p * (j - N / 2.0)           # centre de la broche j (0..N) : N+1 broches identiques
    wt, wb = prm('w_queue_haut'), prm('w_queue_bas')
    zt = H + 0.0
    dim(V1, (-m, H + 1), (0, H + 1), off=4, fs=5.8, text=fmt(m) + ' (onglet)')   # marge d'onglet avant
    dim(V1, (-yp(1), H + 1), (-yp(0), H + 1), off=4, fs=5.8, prefix='pas p = ', text=fmt(p))
    lang = prm('languette_rive') * prm('onglet_a_la_queue')
    if lang > 0.05:
        leader(V1, (-(m + lang / 2.0), H - 0.5 * T), -14, -22, "l'onglet va jusqu'au flanc de la queue")
    dim(V1, (-W, H - T), (-W, H), off=-8, fs=6)
    # --- détail d'une queue et d'une broche, 2,5 : 1
    kd = 2.0
    ia_ = (N - 1) // 2
    ucd = -yt(ia_)
    wd = (ucd - p * 0.62, ucd + p * 0.62, H - T - 7, H + 8)
    VD = View(ax, (24 - kd * wd[0], 44 - kd * wd[2]), kd)
    nl, npch = len(ax.lines), len(ax.patches)
    vis, hid = hlr_view(sv, hidden=False)
    VD.draw(vis, lw=0.8)
    VD.clip_to(wd, nl, npch)
    tag(VD, wd[0], wd[3] + 1, "3 – DÉTAIL D'UNE QUEUE ET D'UNE BROCHE (face extérieure du pied) – 2 : 1")
    dim(VD, (ucd - wt / 2, H), (ucd + wt / 2, H), off=7, fs=6.2, prefix='queue haut ', text=fmt(wt))
    dim(VD, (ucd - wb / 2, H - T), (ucd + wb / 2, H - T), off=-7, fs=6.2, prefix='queue bas ', text=fmt(wb))
    ub = -yt(ia_ + 1)
    dim(VD, (ub + wt / 2, H), (ucd - wt / 2, H), off=7, fs=6.2, prefix='broche haut ', text=fmt(prm('pin_haut')))
    dim(VD, (ub + wb / 2, H - T), (ucd - wb / 2, H - T), off=-7, fs=6.2, prefix='broche bas ', text=fmt(prm('pin_bas')))
    dim(VD, (wd[0] + 1, H - T), (wd[0] + 1, H), off=7, fs=6.2, prefix='e_assise ', text=fmt(T))
    note(ax, 24, 40 + 0, "Pente des flancs : 1:%g (soit %.1f°), sens_queues = %+g." % (prm('pente_queue'), math.degrees(math.atan(1.0 / prm('pente_queue'))), prm('sens_queues')), width=60, fs=6.0)
    # --- (2) vue de dessus de l'angle : horizontal = y, vertical = -x (x = 0 en haut)
    k2 = 0.62
    sp = to_view(comp, (0, 1, 0), (-1, 0, 0))
    win2 = (-3, W + 3, -70, 3)
    V2 = View(ax, (24 - k2 * win2[0], 150 - k2 * win2[2]), k2)
    nl, npch = len(ax.lines), len(ax.patches)
    vis, hid = hlr_view(sp, hidden=False)
    V2.draw(vis, lw=0.6)
    V2.clip_to(win2, nl, npch)
    tag(V2, 0, 24, "2 – VUE DE DESSUS DE L'ANGLE : bouts des queues au ras du dessus, marges d'onglet avant/arrière")
    dim(V2, (0, 0), (0, -m), off=-8, fs=6)
    dim(V2, (0, 0), (m, 0), off=7, fs=6, text=fmt(m) + " (marge d'onglet)")
    dim(V2, (W - m, 0), (W, 0), off=7, fs=6, text=fmt(m))
    # --- (3) coupe A-A (axe de la queue centrale) : plan y = yt(ia) ; observateur en -Y : u=(1,0,0), v=(0,0,1), depth = -y
    ia = (N - 1) // 2
    ya = yt(ia)
    yb_ = yp(ia + 1)
    k3 = 1.5
    wsec = (-2, 52, H - 40, H + 3)
    V3 = View(ax, (232 - k3 * wsec[0], 205 - k3 * wsec[2]), k3)
    sec_view(V3, both, (1, 0, 0), (0, 0, 1), -ya, wsec, lw=0.7)
    tag(V3, 0, H + 8, "COUPE A-A (axe d'une queue) – 1,5 : 1")
    dim(V3, (0, H - T), (0, H), off=8, fs=6)
    dim(V3, (0, H + 1), (Tp, H + 1), off=-5, fs=6, prefix='e_pied ', text=fmt(Tp))
    sec_mark(V2, (ya, 4), (ya, -Tp - 8), 'A', d=(1, 0))
    sec_mark(V2, (yb_, 4), (yb_, -Tp - 8), 'B', d=(1, 0))
    sec_mark(V2, (m / 2, 4), (m / 2, -Tp - 8), 'C', d=(1, 0))
    leader(V3, (Tp / 2, H - T - 8), 34, -10, 'B02 pied (queue)')
    leader(V3, (Tp + 14, H - 12), 26, -34, 'B01 assise')
    # --- (4) coupe B-B (axe d'une broche)
    yb = yp(ia + 1)
    V4 = View(ax, (325 - k3 * wsec[0], 205 - k3 * wsec[2]), k3)
    sec_view(V4, both, (1, 0, 0), (0, 0, 1), -yb, wsec, lw=0.7)
    tag(V4, 0, H + 8, "COUPE B-B (axe d'une broche) – 1,5 : 1")
    # --- (4b) coupe C-C : marge d'onglet avant (y = m/2) ; la diagonale à 45° sépare le pied de l'assise
    k5 = 1.2
    V5 = View(ax, (340 - k5 * wsec[0], 128 - k5 * wsec[2]), k5)
    sec_view(V5, both, (1, 0, 0), (0, 0, 1), -(m / 2), wsec, lw=0.7)
    tag(V5, 0, H + 8, "COUPE C-C (marge d'onglet) – 1,2 : 1")
    dim(V5, (0, H - T), (0, H), off=8, fs=6)
    leader(V5, (Tp * 0.5, H - T * 0.5), 26, -14, 'onglet 45°')
    # --- (5) éclaté 3D
    pimg = BASE + '/apercus/Banc_apercu_angle_eclate.png'
    if os.path.exists(pimg):
        image_box(ax, pimg, 232, 112, 100, "Éclaté de l'angle (pied descendu de 70 mm)")
    note(ax, 232, 104, "Lecture : le pied (B02) porte %d queues trapézoïdales (plan y-z) traversant l'épaisseur du pied ; l'assise (B01) "
         "porte les %d broches complémentaires, toutes identiques (la broche de rive est une broche normale, collée à l'onglet), dont le bout affleure la face extérieure. Pente 1:%g sur l'épaisseur de l'assise ; "
         "sens_queues = %+g (%s). Sur les marges avant et arrière (largeur %s = e_pied), l'angle est un onglet à 45° dans le plan VERTICAL (visible sur les faces avant et arrière, coupe C-C) : la diagonale va du coin extérieur du dessus au coin intérieur du dessous de l'assise ; le pied garde le triangle inférieur-extérieur, l'assise l'autre. L'onglet est prolongé jusqu'au flanc incliné de l'élément de rive (de 0 à %s au-delà de la marge selon le niveau)."
         % (N, N + 1, prm('pente_queue'), prm('sens_queues'), 'queues larges vers le haut : verrouillage vertical' if prm('sens_queues') > 0 else 'inverse',
            fmt(m), fmt(prm('languette_rive') * prm('onglet_a_la_queue'))), width=150, fs=6.1)
    note(ax, 232, 80, "INTERPRÉTATION : seul l'extérieur de l'assemblage est visible sur la vidéo (marques foncées en bout de broches sur la face du pied, "
         "traits d'onglet sur la face avant). Nombre de queues, pente et sens du verrouillage sont donc des hypothèses ; la vidéo finale montre des marques "
         "plutôt larges en haut (sens_queues = -1), la solidité mécanique plaide pour +1. Précision de Vincent (29/10/2026) : les éléments les plus externes "
         "sont normaux, de mêmes dimensions que les autres, avec l'onglet juste à côté : les %d marques sont donc identiques et l'onglet va jusqu'à la queue de rive, "
         "sans languette ni fente (correction du 29/10/2026). Paramètre onglet_a_la_queue = %g (0 : onglet arrêté à la marge, avec une languette de bois du pied, version précédente)."
         % (N + 1, prm('onglet_a_la_queue')), width=150, fs=6.1)


# ============================================================ 3. PIED
@page
def p_pied(n):
    L, W, H, T, Tp = prm('L_banc'), prm('W_banc'), prm('H_banc'), prm('e_assise'), prm('e_pied')
    fs_, pp, Ra = prm('fleche_arc'), prm('pied_plat'), prm('R_arc')
    zz = prm('z_zone'); ht, hte, ept, lt = prm('h_trav'), prm('h_tenon'), prm('ep_tenon'), prm('l_tenon')
    ret, et, ep = prm('retrait_trav'), prm('e_trav'), prm('epaul_tenon')
    fig, ax = new_sheet("B02 – Pied gauche (B03 symétrique)",
                        "2 planches de merisier collées (joint de collage sur l'axe de la largeur). Face extérieure (côté queues), face intérieure (mortaise de traverse), "
                        "vue de dessus (queues + onglets) et coupe C-C par la mortaise.",
                        n, TOTAL, repere='B02', matiere='Merisier', echelle='0,45:1 – détails 3:1', source=SRC)
    s = shp('B02')
    k = 0.45
    # face extérieure : observateur en -X (u = -y, v = z)
    so = to_view(s, (0, -1, 0), (0, 0, 1))
    V1, _ = place(ax, so, k, 30, 66)
    vis, hid = hlr_view(so, hidden=False)
    V1.draw(vis)
    tag(V1, -W, H + 6, 'FACE EXTÉRIEURE (observateur en -X)')
    dim(V1, (0, 0), (0, H), off=-12) if False else None
    dim(V1, (-W, 0), (0, 0), off=-10)
    dim(V1, (-W, 0), (-W, H), off=10)
    dim(V1, (-pp, 0), (-W + pp, 0), off=-20, text=fmt(W - 2 * pp) + ' (corde de l\'arc)', fs=6)
    dim(V1, (-W, 0), (-W + pp, 0), off=-10, fs=5.6)
    leader(V1, (-W / 2, fs_), 0, -22, 'arc R%s, flèche %s' % (fmt(Ra), fmt(fs_)))
    dim(V1, (-W / 2, 0), (-W / 2, fs_), off=8, fs=5.8)
    V1.cl_v(-W / 2, 0, H, ext=3)
    # face intérieure : observateur en +X (u = y, v = z), arêtes cachées visibles pour la mortaise
    si = to_view(s, (0, 1, 0), (0, 0, 1))
    V2, _ = place(ax, si, k, 196, 66)
    vis, hid = hlr_view(si, hidden=True)
    V2.draw(vis, hid)
    tag(V2, 0, H + 6, 'FACE INTÉRIEURE (observateur en +X)')
    ym0 = ret + (et - ept) / 2
    zm0 = zz - ht + ep
    dim(V2, (0, 0), (W, 0), off=-10)
    dim(V2, (0, zm0 + hte / 2), (ym0, zm0 + hte / 2), off=0, fs=5.6) if False else None
    dim(V2, (ym0, zm0), (ym0 + ept, zm0), off=-8, fs=5.8, prefix='mortaise ')
    dim(V2, (ym0 + ept, zm0), (ym0 + ept, zm0 + hte), off=-8, fs=5.8)
    dim(V2, (0, zm0 + hte), (ym0, zm0 + hte), off=6, fs=5.8, prefix='y = ')
    dim(V2, (W, 0), (W, zm0), off=-10, fs=5.8)
    leader(V2, (ym0 + ept / 2, zm0 + hte / 2), 22, 14, 'mortaise %s x %s x prof. %s' % (fmt(ept), fmt(hte), fmt(lt)))
    # vue de dessus : u = y, v = -x (bout supérieur du pied : queues et onglets)
    sd = to_view(s, (0, 1, 0), (-1, 0, 0))
    V3, _ = place(ax, sd, 0.45, 30, 268)
    vis, hid = hlr_view(sd, hidden=False)
    V3.draw(vis)
    tag(V3, 0, 8, "VUE DE DESSUS : bout supérieur (queues + onglets)")
    dim(V3, (0, 0), (W, 0), off=-7) if False else None
    dim(V3, (0, -Tp), (0, 0), off=-6, fs=5.6)
    # coupe C-C : plan y = ret + et/2 ; observateur en -Y : depth = -y
    k4 = 0.9
    V4 = View(ax, (368 - k4 * (-2), 150 - k4 * (zz - ht - 6)), k4)
    cy_ = ret + et / 2
    sec_view(V4, {'B02': s}, (1, 0, 0), (0, 0, 1), -cy_, (-2, Tp + 2, zz - ht - 6, zz + 6), lw=0.7)
    tag(V4, -2, zz + 8, 'COUPE C-C')
    dim(V4, (Tp - lt, zm0 + hte), (Tp, zm0 + hte), off=-6, fs=6, prefix='prof. ')
    dim(V4, (Tp, zm0), (Tp, zm0 + hte), off=-9, fs=6)
    dim(V4, (0, zm0), (0, zz), off=8, fs=5.8, prefix='')
    note(ax, 352, 282, "Arc de décaissé : cercle de rayon R "
         "passant par les deux méplats d'appui (largeur %s chacun) ; flèche %s.\nLa mortaise reçoit le tenon borgne de la "
         "traverse B04 (profondeur %s) ; elle est invisible de l'extérieur."
         % (fmt(pp), fmt(fs_), fmt(lt)), width=36, fs=6.1)


# ============================================================ 4. ASSISE
@page
def p_assise(n):
    L, W, H, T, Tp = prm('L_banc'), prm('W_banc'), prm('H_banc'), prm('e_assise'), prm('e_pied')
    m, p = prm('marge_onglet'), prm('p_queue')
    N = int(round(prm('n_queues')))
    fig, ax = new_sheet("B01 – Assise",
                        "Planche(s) de merisier : plan, élévation de face, détail des broches et des demi-onglets à l'extrémité gauche (identique à droite).",
                        n, TOTAL, repere='B01', matiere='Merisier', echelle='0,22:1 – détail 0,9:1', source=SRC)
    s = shp('B01')
    k = 0.22
    sp = to_view(s, (1, 0, 0), (0, 1, 0))
    V1, _ = place(ax, sp, k, 30, 200)
    vis, hid = hlr_view(sp, hidden=False)
    V1.draw(vis)
    tag(V1, 0, W + 8, 'PLAN (vue de dessus)')
    dim(V1, (0, 0), (L, 0), off=-9)
    dim(V1, (0, 0), (0, W), off=9)
    sf = to_view(s, (1, 0, 0), (0, 0, 1))
    V2, _ = place(ax, sf, k, 30, 165)
    vis, hid = hlr_view(sf, hidden=True)
    V2.draw(vis, hid)
    tag(V2, 0, H + 4, 'ÉLÉVATION DE FACE')
    dim(V2, (L, H - T), (L, H), off=-10)
    # détail extrémité gauche : horizontal = y, vertical = -x
    sd = to_view(s, (0, 1, 0), (-1, 0, 0))
    kd = 0.9
    wd = (-3, W + 3, -2 * Tp - 3, 3)
    V3 = View(ax, (30 - kd * wd[0], 100 - kd * wd[2]), kd)
    nl, npch = len(ax.lines), len(ax.patches)
    vis, hid = hlr_view(sd, hidden=False)
    V3.draw(vis, lw=0.65)
    V3.clip_to(wd, nl, npch)
    tag(V3, 0, 13, "DÉTAIL DE L'EXTRÉMITÉ GAUCHE (vue de dessus) : broches et demi-onglets")
    yp = lambda j: W / 2 + p * (j - N / 2.0)           # centre de la broche j (0..N)
    dim(V3, (0, 0), (m, 0), off=7, fs=6, text=fmt(m))
    dim(V3, (W - m, 0), (W, 0), off=7, fs=6, text=fmt(m))
    dim(V3, (yp(0), -Tp), (yp(1), -Tp), off=-6, fs=6, prefix='pas ', text=fmt(p))
    dim(V3, (0, -Tp), (0, 0), off=-8, fs=6, prefix='e_pied ', text=fmt(Tp))
    note(ax, 30, 78, "Les trapèzes évidés dans l'épaisseur de l'assise à ses deux extrémités reçoivent les queues du pied ; "
         "il reste %d broches identiques (largeur d'about %s côté dessus, %s côté dessous), dont les deux broches de rive collées aux onglets (la diagonale va jusqu'au flanc de ces broches, sans languette), et les demi-onglets de rive (onglets à 45° dans le plan vertical : voir l'élévation de face ci-dessus et la coupe C-C de la feuille 2). "
         "Aucun trait de scie ou de défonce n'est modélisé : formes finies." % (N + 1, fmt(prm('pin_haut')), fmt(prm('pin_bas'))), width=120, fs=6.2)


# ============================================================ 5. TRAVERSE + COUPE D-D
@page
def p_traverse(n):
    L, W, H, T, Tp = prm('L_banc'), prm('W_banc'), prm('H_banc'), prm('e_assise'), prm('e_pied')
    ht, et, lt, ept, hte, ep = prm('h_trav'), prm('e_trav'), prm('l_tenon'), prm('ep_tenon'), prm('h_tenon'), prm('epaul_tenon')
    ret = prm('retrait_trav')
    fig, ax = new_sheet("B04 – Traverse sous l'assise, coupe transversale D-D",
                        "Traverse collée sous l'assise, centrée en profondeur, tenons borgnes dans les pieds. Coupe D-D à mi-longueur.",
                        n, TOTAL, repere='B04', matiere='Merisier', echelle='0,25:1 – détails 1,2:1 et 0,5:1', source=SRC)
    s = shp('B04')
    bb = s.BoundBox
    k = 0.25
    sf = to_view(s, (1, 0, 0), (0, 0, 1))
    V1, _ = place(ax, sf, k, 30, 238)
    vis, hid = hlr_view(sf, hidden=False)
    V1.draw(vis)
    tag(V1, bb.XMin, bb.ZMax + 6, 'ÉLÉVATION DE FACE')
    dim(V1, (bb.XMin, bb.ZMin), (bb.XMax, bb.ZMin), off=-8, text=fmt(bb.XLength) + ' (tenons compris)')
    dim(V1, (Tp, bb.ZMin), (L - Tp, bb.ZMin), off=-16, text=fmt(L - 2 * Tp) + ' (entre pieds)')
    dim(V1, (bb.XMax, bb.ZMin), (bb.XMax, bb.ZMax), off=-8)
    sp = to_view(s, (1, 0, 0), (0, 1, 0))
    V2, _ = place(ax, sp, k, 30, 196)
    vis, hid = hlr_view(sp, hidden=False)
    V2.draw(vis)
    tag(V2, bb.XMin, bb.YMax + 3, 'VUE DE DESSUS')
    dim(V2, (bb.XMax, bb.YMin), (bb.XMax, bb.YMax), off=-6, fs=5.6)
    # détail du tenon gauche : u = x, v = z
    k2 = 1.2
    wd = (bb.XMin - 6, bb.XMin + 40, bb.ZMin - 6, bb.ZMax + 6)
    V3 = View(ax, (30 - k2 * wd[0], 28 - k2 * wd[2]), k2)
    nl, npch = len(ax.lines), len(ax.patches)
    vis, hid = hlr_view(sf, hidden=False)
    V3.draw(vis, lw=0.7)
    V3.clip_to(wd, nl, npch)
    tag(V3, wd[0], wd[3] + 2, 'DÉTAIL DU TENON GAUCHE – 1,2 : 1')
    dim(V3, (bb.XMin, bb.ZMin + ep), (bb.XMin, bb.ZMax - ep), off=-8, fs=6, prefix='h tenon ')
    dim(V3, (bb.XMin, bb.ZMin), (bb.XMin, bb.ZMax), off=8, fs=6, prefix='h traverse ')
    dim(V3, (bb.XMin, bb.ZMin - 1), (Tp, bb.ZMin - 1), off=-5, fs=6, prefix='tenon ', text=fmt(lt))
    # coupe D-D à mi-longueur : observateur en +X, u = y, v = z ; depth = x = L/2
    allp = {k_: v_[1] for k_, v_ in part_shapes(doc).items() if k_ in ('B01', 'B04')}
    k4 = 0.5
    wsec = (-4, W + 4, H - T - ht - 6, H + 4)
    V4 = View(ax, (232 - k4 * wsec[0], 90 - k4 * wsec[2]), k4)
    sec_view(V4, allp, (0, 1, 0), (0, 0, 1), L / 2, wsec, lw=0.7)
    tag(V4, 0, H + 8, 'COUPE D-D (x = L/2) – 0,5 : 1')
    dim(V4, (0, H), (W, H), off=8, fs=6)
    dim(V4, (0, H - T), (0, H), off=-9, fs=6)
    dim(V4, (0, H - T - ht), (ret, H - T - ht), off=-8, fs=5.8, prefix='retrait ')
    dim(V4, (ret, H - T - ht), (ret + et, H - T - ht), off=-16, fs=5.8, prefix='e = ')
    dim(V4, (ret + et, H - T - ht), (W, H - T - ht), off=-8, fs=5.8, prefix='retrait arrière ')
    dim(V4, (W, H - T - ht), (W, H - T), off=-8, fs=5.8, prefix='h = ')
    note(ax, 130, 130, "La traverse est collée contre le dessous de l'assise (dessus de traverse = dessous d'assise) ; ses tenons borgnes "
         "(épaulements haut/bas %s) entrent dans les mortaises des faces intérieures des pieds. "
         "Dimensions de la traverse et des tenons ESTIMÉES / HYPOTHÈSE (non visibles sur la vidéo)." % fmt(ep), width=48, fs=6.1)


# ============================================================ 6. NOMENCLATURE
DENS_MERISIER = 5.8e-7        # kg/mm3 (0,58 g/cm3 : merisier / cerisier, bois sec à 12 %)


def debit_table():
    L, W, H, T, Tp = prm('L_banc'), prm('W_banc'), prm('H_banc'), prm('e_assise'), prm('e_pied')
    ht, et, lt = prm('h_trav'), prm('e_trav'), prm('l_tenon')
    sh = part_shapes(doc)
    rows = []
    brut = {'B01': (L + 40, W + 10, T + 6, 'plateau (1 ou 2 planches collées), 20 mm de réserve en longueur'),
            'B02': (H + 20, W + 10, Tp + 6, '2 planches collées (largeur ~ W/2 chacune)'),
            'B03': (H + 20, W + 10, Tp + 6, '2 planches collées (largeur ~ W/2 chacune)'),
            'B04': (L - 2 * Tp + 2 * lt + 20, ht + 6, et + 4, '1 planche, tenons à la défonceuse / à la scie')}
    for rep, des, qte, mat, rem in ELEMENTS:
        v = sh[rep][1].Volume
        bb = sh[rep][1].BoundBox
        b = brut[rep]
        rows.append([rep, des, qte, '%s x %s x %s' % (fmt(bb.XLength), fmt(bb.YLength), fmt(bb.ZLength)),
                     '%s x %s x %s' % (fmt(b[0]), fmt(b[1]), fmt(b[2])), '%.0f' % (v / 1e3), '%.2f' % (v * DENS_MERISIER), b[3]])
    return rows


@page
def p_nomenclature(n):
    fig, ax = new_sheet("Nomenclature, débit et ordre d'assemblage",
                        "Pièces, encombrements finis, brut conseillé, volumes et masses (merisier 0,58 g/cm3), puis ordre de montage déduit de la vidéo.",
                        n, TOTAL, matiere='Merisier', echelle='-', source=SRC)
    rows = debit_table()
    hdr = ['Rep.', 'Désignation', 'Qté', 'Fini L x l x ép (mm)', 'Brut conseillé (mm)', 'Vol. (cm3)', 'Masse (kg)', 'Remarque']
    wd = [12, 58, 9, 38, 38, 18, 18, 190 - 12 - 58 - 9 - 38 - 38 - 18 - 18 + 90]
    y = table(ax, 14, 280, wd, [[r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7]] for r in rows], header=hdr, row_h=7.5, fs=6.0)
    tot = sum(float(r[6]) * r[2] for r in rows)
    ax.text(14, y - 5, 'Masse totale du banc : %.1f kg (valeur de calcul, bois sec)' % tot, fontsize=7, fontweight='bold')
    note(ax, 14, y - 14,
         "ORDRE D'ASSEMBLAGE (déduit de la vidéo, 16:30 – 18:10) :\n"
         "1. Coller les deux planches de chaque pied, dégauchir/raboter, scier les queues (traits de scie en biais) et évider à la gouge/ciseau.\n"
         "2. Tracer et couper les broches de l'assise à partir des pieds (méthode « pieds sur l'assise », repères R/L sur les pièces).\n"
         "3. Mortaises de traverse en face intérieure des pieds ; tenons de la traverse à la dimension.\n"
         "4. À sec : monter l'assise renversée sur l'établi, les deux pieds, la traverse ; vérifier l'onglet avant/arrière.\n"
         "5. Collage en une fois, assise face en bas : colle sur broches, queues, onglets et dessous de l'assise le long de la traverse ; "
         "ruban adhésif en travers des onglets, serre-joints longs entre les pieds.\n"
         "6. Poncer le dessus et les bouts, huiler ; chanfrein léger de l'arête avant de l'assise (non modélisé).", width=190, fs=6.4)
    note(ax, 14, y - 78,
         "ÉTAT DE LA CONFIANCE : longueur, hauteur, profondeur, épaisseurs, hauteur et épaisseur de la traverse, arc : ESTIMÉS (±15 %). "
         "Nombre de queues, pente, sens et dimension des broches, tenons et mortaises : INTERPRÉTATION. "
         "Détail dans le rapport (Banc_Ishitani_rapport_reconstruction.md).", width=190, fs=6.4)


# ============================================================ 7. RELEVÉ VIDÉO
@page
def p_video(n):
    fig, ax = new_sheet("Relevé vidéo et interprétation de l'assemblage",
                        "Images de la vidéo ISHITANI FURNITURE (oFg3L0h7HyU) à l'appui de la reconstruction ; légendes = lecture de Vincent/Claude à vérifier.",
                        n, TOTAL, matiere='-', echelle='-', source=SRC)
    items = [('t10950', "18:15 – angle assemblé : marques foncées (bouts de broches) sur la face du pied, onglet à 45° visible à l'avant, bande du dessus à traits obliques."),
             ('t11600', "19:20 – même angle à la finition : 5 marques foncées en bout de broches le long de l'arête, onglet avant."),
             ('t03450', "5:45 – bout du pied : traits de scie et poches triangulaires/trapézoïdales évidées au ciseau, près de l'arête de l'extrémité."),
             ('t10200', "17:00 – assise retournée : peigne de broches à son extrémité ; le pied vient s'y emboîter.")]
    for i, (t, cap) in enumerate(items):
        pth = BASE + '/images/cles/%s.jpg' % t
        x = 20 + (i % 2) * 195
        y = 182 if i < 2 else 74
        if os.path.exists(pth):
            h = image_box(ax, pth, x, y, 170, None)
            note(ax, x, y - 2, cap, width=100, fs=6.0)
        else:
            ax.text(x, y + 60, '(image %s non disponible)' % t, fontsize=7)
    note(ax, 20, 283, "Les images sont celles de la vidéo téléchargée par Vincent, utilisées ici à titre de référence de travail personnelle.", width=190, fs=5.8)


# ============================================================ exécution
def render_all():
    pdf_path = (TEST + '/_essai.pdf') if ONLY else PDF
    with PdfPages(pdf_path) as pdf:
        for i, fn in enumerate(pages, 1):
            if ONLY and i not in ONLY:
                continue
            try:
                n_before = plt.get_fignums()
                fn(i)
                fig = plt.gcf()
                png = (TEST + '/page_%d.png' % i) if ONLY else (OUTDIR + '/apercus/Banc_plan_%d.png' % i)
                save_page(pdf, fig, png)
            except Exception:
                FAIL.append((i, traceback.format_exc()))
                plt.close('all')


render_all()
print('pages :', len(pages), ' échecs :', len(FAIL))
for i, tb in FAIL:
    print('--- page', i)
    print(tb)
