# -*- coding: utf-8 -*-
"""Plans d'execution TechDraw du banc Ishitani (chene, queues d'aronde sur onglet).
Toutes les cotes sont des cotes TechDraw rattachees a la geometrie du modele (aucune valeur saisie a la main)."""
import os, Part
exec(open('/home/vincent/Menuiserie/Banc_Ishitani/Plans_execution/outils/td_lib.py', encoding='utf-8').read())
D = A = G = Dr = T = None; TOUT = []
NB = 6
def champs(n, sous, ech, poids=''):
    return {'NomAuteur': 'Vincent', 'DateDeCreation': '21/12/2026', 'A3': 'A3', 'Echelle': ech, 'Poids': poids,
            'Version': 'A', 'Feuille': '%d / %d' % (n, NB), 'Titre': 'BANC EN CHÊNE',
            'Sous_titre': sous, 'Societe': 'Chêne massif – cotes en mm', 'COPYRIGHT': "D'après Ishitani Furniture"}
def nettoie(nom):
    return
    p = D.getObject(nom)
    if not p: return
    noms = [o.Name for o in D.Objects if o.TypeId.startswith('TechDraw') and o.Name != nom and
            (o in p.Views or (hasattr(o, 'findParentPage') and o.findParentPage() == p))]
    t = p.Template.Name if p.Template else None
    for n in noms + [nom] + ([t] if t else []):
        if D.getObject(n):
            try: D.removeObject(n)
            except Exception: pass
def legende(p, nom, txt, x, y, t=3.5):
    a = texte(D, p, nom, [txt], x, y, t); a.TextStyle = 'Bold'; return a


def decoupe(nom, src, x=(-1, 1401), y=(-1, 331), z=(-1, 431), dep=V(0, 0, 0)):
    """morceau d'une piece pour les vues de detail (cotes toujours rattachees a la geometrie reelle)"""
    o = D.getObject(nom) or D.addObject('Part::Feature', nom)
    b = Part.makeBox(x[1] - x[0], y[1] - y[0], z[1] - z[0], V(x[0], y[0], z[0]))
    s = src.Shape.common(b); s.translate(dep); o.Shape = s
    try: o.ViewObject.Visibility = False
    except Exception: pass
    return o

# ---------------------------------------------------------------- feuille 1 : ensemble
def f1():
    nettoie('F1_Ensemble'); p = page(D, 'F1_Ensemble', champs(1, 'Ensemble – vues générales', '1 : 10', '≈ 14'))
    fa = vue(D, p, 'F1_face', TOUT, V(0, -1, 0), V(1, 0, 0), .1, 115, 222)
    de = vue(D, p, 'F1_dessus', TOUT, V(0, 0, 1), V(1, 0, 0), .1, 115, 152)
    ga = vue(D, p, 'F1_gauche', TOUT, V(-1, 0, 0), V(0, -1, 0), .1, 232, 222)
    so = vue(D, p, 'F1_dessous', TOUT, V(0, 0, -1), V(1, 0, 0), .1, 115, 92)
    iso = vue(D, p, 'F1_iso', TOUT, V(-1, -1.4, .9), V(1.4, -1, 0), .1, 330, 205)
    D.recompute(); attendre([fa, de, ga, so, iso])
    cote(D, fa, V(0, 0, 0), V(1400, 0, 0), 'DistanceX', 0, -10)
    cote(D, fa, V(24, 156, 301), V(1376, 156, 301), 'DistanceX', 0, -5)
    cote(D, fa, V(0, 0, 0), V(0, 0, 430), 'DistanceY', -9, 0)
    cote(D, fa, V(1376, 0, 406), V(1400, 0, 430), 'DistanceY', 9, 0)
    cote(D, fa, V(24, 156, 301), V(24, 156, 406), 'DistanceY', 18, 0)
    cote(D, fa, V(1376, 0, 0), V(1400, 0, 0), 'DistanceX', 0, -4)
    cote(D, fa, V(1376, 156, 301), V(1400, 0, 0), 'DistanceY', 9, 0)
    cote(D, de, V(0, 0, 430), V(0, 330, 430), 'DistanceY', -9, 0)
    cote(D, so, V(24, 156, 301), V(0, 0, 0), 'DistanceY', -9, 0)
    cote(D, so, V(24, 156, 301), V(24, 174, 301), 'DistanceY', 6, 0)
    cote(D, ga, V(0, 0, 0), V(0, 20, 0), 'DistanceX', 0, -5)
    cote(D, ga, V(0, 0, 0), V(0, 330, 0), 'DistanceX', 0, -10)
    for v, t, x, y in ((fa, 'VUE DE FACE', 115, 252), (de, 'VUE DE DESSUS', 115, 176), (ga, 'VUE DE GAUCHE', 232, 252),
                       (so, 'VUE DE DESSOUS', 115, 116), (iso, 'PERSPECTIVE', 330, 262)):
        legende(p, 'L_' + v.Name, t + ' – 1:10', x, y)
    texte(D, p, 'F1_notes', [
        "Projection européenne. Cotes en mm. Hauteur d'assise 430 ; assise et pieds en 24 d'épaisseur.",
        "Traverse 105 × 18 collée sous l'assise, centrée (156 de chaque côté), tenons borgnes.",
        "Arc de décaissé sous les pieds : R 882, flèche 12, plats de 20 à chaque bout (feuille 2).",
        "Angles : 5 broches (assise) et 4 queues d'aronde (pieds), onglets à 45° avant et arrière (feuilles 2, 3 et 5)."], 112, 54, 3.0)
    D.recompute(); return p

# ---------------------------------------------------------------- feuille 2 : pieds
def f2():
    nettoie('F2_Pieds'); p = page(D, 'F2_Pieds', champs(2, 'Pieds B02 (gauche) et B03 (droit, symétrique)', '1:4 et 2:1', '2,3 / pied'))
    co = decoupe('Pied_coin', G, y=(-1, 97.5), z=(395, 431))
    ex = vue(D, p, 'F2_exterieure', [G], V(-1, 0, 0), V(0, -1, 0), .25, 60, 220)
    ch = vue(D, p, 'F2_chant', [G], V(0, -1, 0), V(1, 0, 0), .25, 124, 220)
    it = vue(D, p, 'F2_interieure', [G], V(1, 0, 0), V(0, 1, 0), .25, 188, 220)
    de = vue(D, p, 'F2_dessus', [G], V(0, 0, 1), V(0, 1, 0), .5, 318, 252)
    dx = vue(D, p, 'F2_coin_ext', [co], V(-1, 0, 0), V(0, -1, 0), 2., 112, 95)
    dc = vue(D, p, 'F2_coin_chant', [co], V(0, -1, 0), V(1, 0, 0), 2., 268, 178)
    D.recompute(); attendre([ex, ch, it, de, dx, dc])
    cote(D, ex, V(0, 0, 0), V(0, 330, 0), 'DistanceX', 0, -8)
    cote(D, ex, V(0, 310, 0), V(0, 330, 0), 'DistanceX', 0, -3)
    cote(D, ex, V(0, 0, 0), V(0, 20, 0), 'DistanceX', 0, -3)
    cote(D, ex, V(0, 0, 0), V(0, 0, 430), 'DistanceY', 8, 0)
    cote(D, ch, V(0, 0, 0), V(24, 0, 0), 'DistanceX', 0, -3)
    cote(D, ch, V(24, 0, 406), V(24, 0, 0), 'DistanceY', 7, 0)
    cote(D, it, V(24, 0, 406), V(24, 162, 313), 'DistanceX', 0, -96)
    cote(D, it, V(24, 162, 313), V(24, 168, 313), 'DistanceX', 0, -4)
    cote(D, it, V(24, 168, 313), V(24, 168, 394), 'DistanceY', 9, 0)
    cote(D, it, V(24, 330, 406), V(24, 168, 394), 'DistanceY', 24, 0)
    cote(D, de, V(0, 0, 430), V(0, 330, 430), 'DistanceX', 0, -14)
    cote(D, de, V(0, 32, 430), V(0, 95.5, 430), 'DistanceX', 0, -8)
    cote(D, de, V(0, 32, 430), V(24, 32, 430), 'DistanceY', -8, 0)
    cote(D, dx, V(0, 0, 395), V(0, 24, 406), 'DistanceX', 0, -30)
    cote(D, dx, V(0, 24, 406), V(0, 36, 406), 'DistanceX', 0, -30)
    cote(D, dx, V(0, 36, 406), V(0, 91.5, 406), 'DistanceX', 0, -30)
    cote(D, dx, V(0, 28, 430), V(0, 32, 430), 'DistanceX', 0, 8)
    cote(D, dx, V(0, 32, 430), V(0, 95.5, 430), 'DistanceX', 0, 8)
    cote(D, dx, V(0, 0, 430), V(0, 28, 430), 'DistanceX', 0, 8)
    cote(D, dx, V(0, 24, 406), V(0, 28, 430), 'DistanceY', -45, 0)
    cote(D, dc, V(0, 0, 395), V(24, 0, 395), 'DistanceX', 0, -8) if False else None
    cote(D, dc, V(0, 0, 430), V(24, 0, 406), 'DistanceX', 0, -52)
    cote(D, dc, V(24, 0, 406), V(0, 0, 430), 'DistanceY', 34, 0)
    for v, t, x, y in ((ex, 'FACE EXTÉRIEURE – 1:4', 60, 281), (ch, 'CHANT – 1:4', 124, 281),
                       (it, 'FACE INTÉRIEURE – 1:4', 188, 281), (de, 'DESSUS – 1:2', 318, 270),
                       (dx, 'COIN AVANT, FACE EXTÉRIEURE – 2:1', 112, 148), (dc, 'ONGLET, CHANT – 2:1', 268, 220)):
        legende(p, 'L_' + v.Name, t, x, y)
    texte(D, p, 'F2_arc', ['Arc R 882, flèche 12'], 60, 172, 3.0)
    texte(D, p, 'F2_arc2', ['Arc R 882, flèche 12'], 188, 172, 3.0)
    texte(D, p, 'F2_notes', [
        "Fil VERTICAL. 2 planches collées (joint vertical).",
        "B03 = symétrique de B02.",
        "4 queues, pente 1:6, LARGES EN HAUT : 63,5 en haut,",
        "55,5 en bas ; broches 4 en haut, 12 en bas ; pas 67,5.",
        "Onglets 45° (24 × 24) avant et arrière, prolongés jusqu'au",
        "flanc de la broche de rive (4 en haut, 0 en bas).",
        "Mortaise borgne 6 × 81, profondeur 18, centrée.",
        "Arc : R 882, flèche 12 au milieu, plats de 20.",
        "Tracer l'arc à la latte souple."], 345, 108, 3.0)
    D.recompute(); return p

# ---------------------------------------------------------------- feuille 3 : assise
def f3():
    p = page(D, 'F3_Assise', champs(3, 'Assise B01', '1:5 à 2:1', '≈ 7,5'))
    bo_s = decoupe('Assise_bout', A, x=(-1, 30), y=(-1, 105))
    xd_s = decoupe('Assise_ext', A, x=(-1, 45), y=(-1, 105))
    de = vue(D, p, 'F3_dessus', [A], V(0, 0, 1), V(1, 0, 0), .2, 168, 245)
    fa = vue(D, p, 'F3_face', [A], V(0, -1, 0), V(1, 0, 0), .2, 168, 192)
    bo = vue(D, p, 'F3_bout', [bo_s], V(-1, 0, 0), V(0, -1, 0), 2., 118, 112)
    xd = vue(D, p, 'F3_ext_dessus', [xd_s], V(0, 0, 1), V(1, 0, 0), 1., 345, 178)
    D.recompute(); attendre([de, fa, bo, xd])
    cote(D, de, V(0, 0, 430), V(0, 330, 430), 'DistanceY', -10, 0)
    cote(D, fa, V(0, 0, 430), V(1400, 0, 430), 'DistanceX', 0, -10)
    cote(D, fa, V(24, 0, 406), V(0, 0, 430), 'DistanceY', -8, 0)
    cote(D, fa, V(0, 0, 430), V(24, 0, 406), 'DistanceX', 0, 7)
    cote(D, bo, V(0, 24, 406), V(0, 36, 406), 'DistanceX', 0, -9)
    cote(D, bo, V(0, 36, 406), V(0, 91.5, 406), 'DistanceX', 0, -9)
    cote(D, bo, V(0, 0, 430), V(0, 28, 430), 'DistanceX', 0, 8)
    cote(D, bo, V(0, 28, 430), V(0, 32, 430), 'DistanceX', 0, 8)
    cote(D, bo, V(0, 32, 430), V(0, 95.5, 430), 'DistanceX', 0, 8)
    cote(D, bo, V(0, 28, 430), V(0, 95.5, 430), 'DistanceX', 0, 16)
    cote(D, bo, V(0, 24, 406), V(0, 28, 430), 'DistanceY', -40, 0)
    cote(D, xd, V(0, 32, 430), V(0, 95.5, 430), 'DistanceY', -10, 0)
    cote(D, xd, V(0, 95.5, 430), V(24, 95.5, 430), 'DistanceX', 0, 8)
    for v, t, x, y in ((de, 'DESSUS – 1:5', 168, 283), (fa, 'FACE AVANT – 1:5', 168, 200),
                       (bo, "BOUT GAUCHE, CÔTÉ AVANT (broches vues en bout) – 2:1", 118, 166),
                       (xd, 'EXTRÉMITÉ GAUCHE, DESSUS – 1:1', 345, 240)):
        legende(p, 'L_' + v.Name, t, x, y)
    texte(D, p, 'F3_notes', [
        "Fil LONGITUDINAL. 2 planches collées sur chant.",
        "À chaque bout : 5 broches identiques, 4 en haut,",
        "12 en bas, longueur 24 (= épaisseur du pied) ; pas 67,5.",
        "4 logements de queues sur toute l'épaisseur (24).",
        "Onglets 45° avant et arrière, jusqu'au flanc de la",
        "broche de rive (4 en haut, 0 en bas).",
        "Bout droit : symétrique."], 345, 95, 3.0)
    D.recompute(); return p

# ---------------------------------------------------------------- feuille 4 : traverse
def f4():
    p = page(D, 'F4_Traverse', champs(4, "Traverse B04 et liaison avec les pieds", '1:5 et 1:1', '≈ 1,8'))
    tb = decoupe('Trav_bout', T, x=(0, 45))
    pc = decoupe('Pied_mortaise', G, y=(135, 195), x=(-1, 25), z=(290, 353.5))
    tm = decoupe('Trav_mortaise', T, x=(0, 60), z=(290, 353.5))
    fa = vue(D, p, 'F4_face', [T], V(0, -1, 0), V(1, 0, 0), .2, 160, 250)
    de = vue(D, p, 'F4_dessus', [T], V(0, 0, 1), V(1, 0, 0), .2, 160, 203)
    bf = vue(D, p, 'F4_bout_face', [tb], V(0, -1, 0), V(1, 0, 0), 1., 50, 118)
    bd = vue(D, p, 'F4_bout_dessus', [tb], V(0, 0, 1), V(1, 0, 0), 1., 140, 140)
    ac = vue(D, p, 'F4_assemblage', [pc, tm], V(0, 0, 1), V(1, 0, 0), 1., 330, 168)
    D.recompute(); attendre([fa, de, bf, bd, ac])
    cote(D, fa, V(24, 156, 301), V(1376, 156, 301), 'DistanceX', 0, -9)
    cote(D, fa, V(6, 156, 313), V(1394, 156, 313), 'DistanceX', 0, -18)
    cote(D, fa, V(1376, 156, 301), V(1376, 156, 406), 'DistanceY', 11, 0)
    cote(D, de, V(24, 156, 406), V(24, 174, 406), 'DistanceY', -10, 0)
    cote(D, bf, V(6, 156, 313), V(24, 156, 313), 'DistanceX', 0, -18)
    cote(D, bf, V(6, 156, 313), V(6, 156, 394), 'DistanceY', -10, 0)
    cote(D, bf, V(24, 156, 394), V(24, 156, 406), 'DistanceY', 30, 0)
    cote(D, bf, V(24, 156, 301), V(24, 156, 313), 'DistanceY', 30, 0)
    cote(D, bd, V(6, 162, 406), V(6, 168, 406), 'DistanceY', -8, 0)
    cote(D, bd, V(24, 156, 406), V(24, 162, 406), 'DistanceY', 30, 0)
    cote(D, bd, V(6, 162, 406), V(24, 162, 406), 'DistanceX', 0, -14)
    for v, t, x, y in ((fa, 'FACE – 1:5', 160, 272), (de, 'DESSUS – 1:5', 160, 196),
                       (bf, 'BOUT, FACE – 1:1', 50, 180), (bd, 'BOUT, DESSUS – 1:1', 140, 158),
                       (ac, 'COUPE HORIZONTALE À MI-HAUTEUR DU TENON – 1:1', 330, 216)):
        legende(p, 'L_' + v.Name, t, x, y)
    cote(D, ac, V(0, 135, 353.5), V(6, 162, 353.5), 'DistanceX', 0, -38)
    cote(D, ac, V(6, 162, 353.5), V(24, 162, 353.5), 'DistanceX', 0, -48)
    cote(D, ac, V(24, 156, 353.5), V(24, 174, 353.5), 'DistanceY', 45, 0)
    texte(D, p, 'F4_notes', [
        "Longueur entre épaulements 1352 (entre les faces intérieures",
        "des pieds) ; longueur hors tenons 1388.",
        "Tenons 18 × 6 × 81 : épaulements de 12 en haut et en bas,",
        "de 6 sur chaque face ; tenons centrés.",
        "Dessus de la traverse collé sur toute sa longueur sous",
        "l'assise (même sens de fil : rien à compenser).",
        "Mortaise : 0,5 à 1 de plus en profondeur pour la colle ;",
        "tenon ajusté gras, à la main."], 320, 92, 3.0)
    D.recompute(); return p

# ---------------------------------------------------------------- feuille 5 : assemblage d'angle
def coupe(p, base, nom, y, lettre, x, yy):
    c = D.addObject('TechDraw::DrawViewSection', nom); p.addView(c)
    c.BaseView = base; c.Source = base.Source
    c.SectionNormal = V(0, -1, 0); c.Direction = V(0, -1, 0); c.XDirection = V(1, 0, 0)
    c.SectionOrigin = V(35, y, 395); c.SectionSymbol = lettre
    c.ScaleType = 'Custom'; c.Scale = 2.0; c.X = x; c.Y = yy
    try: c.HardHidden = False; c.SmoothHidden = False; c.SeamHidden = False
    except Exception: pass
    return c

def f5():
    p = page(D, 'F5_Angle', champs(5, "Assemblage d'angle – queues d'aronde sur onglet", '1:2 et 2:1', ''))
    aa = decoupe('Angle_assise', A, x=(-1, 70), y=(-1, 110), z=(395, 431))
    ap = decoupe('Angle_pied', G, x=(-1, 70), y=(-1, 110), z=(395, 431))
    ea = decoupe('Eclate_assise', A, x=(-1, 90), y=(-1, 110), z=(380, 431))
    ep = decoupe('Eclate_pied', G, x=(-1, 90), y=(-1, 110), z=(370, 431), dep=V(-60, 0, 0))
    ba = vue(D, p, 'F5_dessus', [aa, ap], V(0, 0, 1), V(1, 0, 0), .5, 26, 215)
    ec = vue(D, p, 'F5_eclate', [ea, ep], V(-1, -1.3, 1), V(1.3, -1, 0), .5, 300, 140)
    D.recompute(); attendre([ba, ec])
    ca = coupe(p, ba, 'F5_coupe_A', 63.75, 'A', 135, 235)
    cb = coupe(p, ba, 'F5_coupe_B', 30.0, 'B', 300, 235)
    cc = coupe(p, ba, 'F5_coupe_C', 12.0, 'C', 135, 150)
    D.recompute(); attendre([ca, cb, cc])
    for c in (ca, cb, cc):
        cu, cw, lu, lw = centre_reel(c); s2 = c.Scale
        c.X = float(c.X) - cu * s2; c.Y = float(c.Y) - cw * s2      # recentre la geometrie dessinee sur la position voulue
        D.recompute(); cu, cw, lu, lw = centre_reel(c)
        x0, y0 = float(c.X) + cu * s2, float(c.Y) + cw * s2
        # geometrie dessinee : x 0..70 (gauche = exterieur), z 395..430 ; reperes places par rapport a ce cadre
        for t, xx, zz in (('PIED', 12, 400), ('ASSISE', 52, 418)):
            u = (xx - 35) * s2; w = (zz - 412.5) * s2
            texte(D, p, 'E_%s_%s' % (c.Name, t), [t], x0 + u, y0 + w, 3.0)
    for v, t, x, y in ((ba, 'DESSUS – 1:2', 28, 252), (ca, "COUPE A-A (axe d'une queue) – 2:1", 135, 280),
                       (cb, "COUPE B-B (axe d'une broche) – 2:1", 300, 280), (cc, "COUPE C-C (marge d'onglet) – 2:1", 135, 195),
                       (ec, "ÉCLATÉ DE L'ANGLE, pied écarté de 60 – 1:2", 300, 195)):
        legende(p, 'L_' + v.Name, t, x, y)
    texte(D, p, 'F5_notes', [
        "MONTAGE : chaque pied s'engage HORIZONTALEMENT, dans le sens de la",
        "longueur, sur l'extrémité de l'assise, en même temps que le tenon de la",
        "traverse entre dans sa mortaise. Les queues, larges en haut, empêchent",
        "le pied de descendre ; les onglets avant et arrière se ferment en fin de course.",
        "",
        "ORDRE : tailler les queues (pieds) d'abord, reporter au couteau sur l'assise,",
        "tailler les broches, puis couper les onglets jusqu'au flanc de la broche de rive.",
        "Ajuster à blanc, à la main, sans forcer."], 115, 70, 3.0)
    D.recompute(); return p

# ---------------------------------------------------------------- feuille 6 : nomenclature, debit, fabrication
NOMENCL = [
    ['Rep.', 'Désignation', 'Qté', 'Fini L × l × ép.', 'Brut conseillé', 'Composition', 'Fil', 'Masse'],
    ['B01', 'Assise', '1', '1400 × 330 × 24', '1440 × 340 × 30', '2 planches ≈ 175 collées', 'longitudinal', '7,5 kg'],
    ['B02', 'Pied gauche', '1', '430 × 330 × 24', '450 × 340 × 30', '2 planches ≈ 175 collées', 'VERTICAL', '2,3 kg'],
    ['B03', 'Pied droit (symétrique)', '1', '430 × 330 × 24', '450 × 340 × 30', '2 planches ≈ 175 collées', 'VERTICAL', '2,3 kg'],
    ['B04', 'Traverse (tenons compris)', '1', '1388 × 105 × 18', '1408 × 111 × 22', '1 planche', 'longitudinal', '1,8 kg'],
    ['', 'Total (chêne sec ≈ 0,70 g/cm³)', '', '', '', '', '', '≈ 14 kg']]

def f6():
    p = page(D, 'F6_Fabrication', champs(6, 'Nomenclature, débit et fabrication', '–', '≈ 14'))
    larg = [max(len(r[j]) for r in NOMENCL) for j in range(len(NOMENCL[0]))]
    lignes = []
    for k, row in enumerate(NOMENCL):
        lignes.append(('  '.join(c.ljust(larg[j]) for j, c in enumerate(row)).rstrip()).replace(' ', '\u00a0'))
        if k == 0 or k == len(NOMENCL) - 2: lignes.append('-' * (sum(larg) + 2 * (len(larg) - 1)))
    t = texte(D, p, 'F6_nomenclature', lignes, 205, 255, 3.0)
    try: t.Font = 'DejaVu Sans Mono'
    except Exception: pass
    legende(p, 'L_F6_nomenclature', 'NOMENCLATURE ET DÉBIT', 205, 280)
    texte(D, p, 'F6_bois', [
        'MATÉRIAU ET PRÉPARATION',
        "• Chêne (Quercus robur ou petraea), qualité menuiserie, sans aubier, nœuds ni gerces ; débit sur quartier",
        "  ou faux-quartier de préférence (stabilité, maillure régulière).",
        "• Humidité du bois 8 à 10 % (meuble d'intérieur chauffé) ; laisser le bois 1 à 2 semaines à l'atelier.",
        "• Corroyer à 24 (assise, pieds) et 18 (traverse). Panneaux collés sur chant, joints parallèles au fil,",
        "  cernes alternés. Fil des pieds VERTICAL (indispensable pour les queues).",
        '',
        'TOLÉRANCES',
        "• Cotes générales ± 0,5 ; épaisseurs ± 0,2 ; équerrage pied / assise ≤ 0,5 sur la hauteur.",
        "• Queues, broches, onglets et tenons ajustés à la main : serrage léger, sans jour à l'extérieur."], 112, 200, 3.0)
    texte(D, p, 'F6_gamme', [
        'ORDRE DE FABRICATION',
        "1. Mettre à dimension : assise 1400 × 330, pieds 430 × 330, traverse 1388 × 105 ; bouts d'équerre.",
        "2. Tracer au trusquin l'épaisseur 24 aux deux bouts de l'assise et en tête des pieds ; tracer les onglets.",
        "3. Tailler les 4 queues des pieds (pente 1:6, larges en haut) ; reporter au couteau sur l'assise.",
        "4. Tailler les 5 broches de chaque bout d'assise ; couper les onglets à 45° jusqu'au flanc des broches de rive.",
        "5. Mortaises 6 × 81, profondeur 18 (+ 0,5 à 1 pour la colle) ; tenons de traverse ajustés gras.",
        "6. Chantourner l'arc sous les pieds (R 882, flèche 12, plats de 20) ; dresser au rabot ou au cylindre.",
        "7. Poncer les faces avant collage (180). Montage à blanc complet.",
        "8. Collage (colle vinylique D3) : traverse sous l'assise, puis les deux pieds engagés horizontalement",
        "   avec leurs tenons ; serrer, contrôler équerrage et planéité, nettoyer la colle.",
        "9. Affleurer queues et broches, poncer 120 → 180 → 240, casser les arêtes à 0,5.",
        '',
        'FINITION',
        "• Huile dure (huile-cire) en 2 à 3 couches, égrenage au 320 entre les couches."], 112, 118, 3.0)
    texte(D, p, 'F6_coherence', [
        "Toutes les cotes des feuilles 1 à 5 sont mesurées",
        "sur le modèle 3D (FreeCAD) et non saisies à la main."], 320, 170, 3.0)
    D.recompute(); return p

# ---------------------------------------------------------------- construction complete
BASE = '/home/vincent/Menuiserie/Banc_Ishitani/Plans_execution/outils/plans_base.FCStd'
CIBLE = '/home/vincent/Menuiserie/Banc_Ishitani/Plans_execution/Banc_Ishitani_plans_execution.FCStd'
def ouvrir_neuf():
    """repart toujours d'un document sans aucune feuille (supprimer des feuilles affichees fait planter FreeCAD)"""
    global D, A, G, Dr, T, TOUT
    for d in list(App.listDocuments().values()):
        if d.FileName in (CIBLE, BASE): App.closeDocument(d.Name)
    D = App.openDocument(BASE); D.saveAs(CIBLE)
    A, G, Dr, T = D.Assise, D.Pied_gauche, D.Pied_droit, D.Traverse; TOUT = [A, G, Dr, T]
    return D
import TechDrawGui
def exporter(p, n):
    p.ViewObject.doubleClicked()
    for i in range(10): Gui.updateGui(); time.sleep(.2)
    f = '/home/vincent/Menuiserie/Banc_Ishitani/Plans_execution/_svg/%s.svg' % n; os.makedirs(os.path.dirname(f), exist_ok=True)
    TechDrawGui.exportPageAsSvg(p, f); return f

def tout_construire(feuilles=('F1', 'F2', 'F3', 'F4', 'F5', 'F6')):
    ouvrir_neuf(); res = []
    F = {'F1': f1, 'F2': f2, 'F3': f3, 'F4': f4, 'F5': f5, 'F6': f6}
    for n in feuilles:
        try:
            p = F[n](); D.save(); res.append(exporter(p, n))
        except Exception:
            import traceback; res.append(n + ' ERREUR ' + traceback.format_exc()[-700:]); D.save()
    return res
