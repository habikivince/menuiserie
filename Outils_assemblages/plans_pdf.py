# -*- coding: utf-8 -*-
"""Feuilles de traçage PDF (A4 à l'italienne), une page par modèle, à partir de plans_export.py.
Kawai et queues d'aronde : gabarits à l'échelle 1 à plier autour du bout, quand ils tiennent dans la page. Kanawa : épure cotée."""
import json, math, os, sys
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
ICI = os.path.dirname(os.path.abspath(__file__)); R = os.environ.get('RENDU', os.path.join(ICI, 'rendu')); S = os.environ.get('SORTIE', os.path.join(ICI, '..'))
F = next(d for d in ('/usr/share/fonts/truetype/dejavu/', '/usr/share/fonts/TTF/', '/usr/share/fonts/dejavu/') if os.path.exists(d + 'DejaVuSansCondensed.ttf'))      # Debian, Arch, autres
for n, f in (('N', 'DejaVuSansCondensed.ttf'), ('G', 'DejaVuSansCondensed-Bold.ttf'), ('I', 'DejaVuSansCondensed-Oblique.ttf')): pdfmetrics.registerFont(TTFont(n, F + f))
LP, HP = 297., 210.; ENCRE, BRUN, GRIS, BLEU, CHUTE = (.10, .09, .08), (.45, .28, .15), (.50, .50, .50), (.10, .30, .55), (.93, .87, .78)
fr = lambda v, d=1: (('%.' + str(d) + 'f') % v).rstrip('0').rstrip('.').replace('.', ',') if d else '%d' % round(v)


class Page:
    def __init__(s, c): s.c = c
    def trait(s, x1, y1, x2, y2, e=.25, coul=ENCRE, tirets=None):
        c = s.c; c.setLineWidth(e * mm); c.setStrokeColorRGB(*coul); c.setDash(*([[t * mm for t in tirets]] if tirets else [])); c.setLineCap(1); c.line(x1 * mm, y1 * mm, x2 * mm, y2 * mm)
    def poly(s, P, e=.25, coul=ENCRE, fond=None, ferme=True, tirets=None):
        c = s.c; p = c.beginPath(); p.moveTo(P[0][0] * mm, P[0][1] * mm); [p.lineTo(x * mm, y * mm) for x, y in P[1:]]; p.close() if ferme else None; c.setDash(*([[t * mm for t in tirets]] if tirets else [])); c.setLineWidth((e or .1) * mm); c.setStrokeColorRGB(*coul); c.setLineJoin(1)
        if fond: c.setFillColorRGB(*fond)
        c.drawPath(p, stroke=1 if e else 0, fill=1 if fond else 0)
    def texte(s, x, y, t, h=2.6, f='N', coul=ENCRE, al='g', ang=0):
        c = s.c; c.saveState(); c.translate(x * mm, y * mm); c.rotate(ang); c.setFont(f, h / .72 * mm); c.setFillColorRGB(*coul); {'g': c.drawString, 'c': c.drawCentredString, 'd': c.drawRightString}[al](0, 0, t); c.restoreState()
    def larg(s, t, h, f='N'): return pdfmetrics.stringWidth(t, f, h / .72 * mm) / mm
    def para(s, x, y, t, l, h=2.5, f='N', coul=ENCRE, inter=1.45):
        ligne = ''
        for m in t.split():
            if s.larg(ligne + ' ' + m, h, f) > l and ligne: s.texte(x, y, ligne, h, f, coul); y -= h * inter; ligne = m
            else: ligne = (ligne + ' ' + m).strip()
        if ligne: s.texte(x, y, ligne, h, f, coul); y -= h * inter
        return y
    def fleche(s, x, y, a, t=1.6):
        P = [(x, y)] + [(x - t * math.cos(a + d), y - t * math.sin(a + d)) for d in (.24, -.24)]; s.poly(P, 0, fond=BLEU)
    def cote(s, x1, y1, x2, y2, t, dec=0, h=2.3, ang=None, cote_txt=1):
        """cote alignée ; dec : décalage de la ligne de cote, perpendiculaire à la mesure"""
        a = math.atan2(y2 - y1, x2 - x1); nx, ny = -math.sin(a), math.cos(a); p, q = (x1 + nx * dec, y1 + ny * dec), (x2 + nx * dec, y2 + ny * dec); L = math.hypot(x2 - x1, y2 - y1); sg = 1 if dec >= 0 else -1
        if abs(dec) > .6: [s.trait(u[0] + nx * sg * .6, u[1] + ny * sg * .6, v[0] + nx * sg * 1., v[1] + ny * sg * 1., .10, BLEU) for u, v in (((x1, y1), p), ((x2, y2), q))]
        w = s.larg(t, h); A = math.degrees(a); A = A - 180 if A > 90.5 else A + 180 if A < -89.5 else A; b = math.radians(A); ux, uy = -math.sin(b), math.cos(b)
        if L > 4.6: s.trait(*p, *q, .13, BLEU); s.fleche(*q, a); s.fleche(*p, a + math.pi)
        else: s.trait(p[0] - 3 * math.cos(a), p[1] - 3 * math.sin(a), q[0] + 3 * math.cos(a), q[1] + 3 * math.sin(a), .13, BLEU); s.fleche(*p, a); s.fleche(*q, a + math.pi)
        if L > w + 1.2: m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); s.texte(m[0] + ux * .7, m[1] + uy * .7, t, h, 'N', BLEU, 'c', A)
        else: k = 3.4 if L <= 4.6 else .8; s.texte(q[0] + k * math.cos(a) + ux * -.8, q[1] + k * math.sin(a) + uy * -.8, t, h, 'N', BLEU, 'g' if math.cos(a - b) > 0 else 'd', A)
    def cadre(s, titre, sous, page, n, pied):
        s.poly([(7, 7), (LP - 7, 7), (LP - 7, HP - 7), (7, HP - 7)], .35); s.trait(7, HP - 19, LP - 7, HP - 19, .25); s.texte(11, HP - 13.2, titre, 3.9, 'G', BRUN); s.texte(11, HP - 17.4, sous, 2.4, 'N', GRIS); s.texte(LP - 11, HP - 13.2, '%d / %d' % (page, n), 2.6, 'N', GRIS, 'd'); s.texte(11, 9.3, pied, 2.1, 'N', GRIS)
    def temoin(s, x, y, L=100, ech=1.):
        s.trait(x, y, x + L, y, .25)
        for i in range(0, L + 1, 10): s.trait(x + i, y, x + i, y + (2.2 if i % 50 == 0 else 1.2), .2)
        s.texte(x + L / 2, y - 3.4, 'Témoin : %d mm sur la feuille. Imprimer sans ajustement à la page.' % L, 2.2, 'N', GRIS, 'c')
    def vue(s, seg, x, y, l, h):
        X = [v for a in seg for v in (a[0], a[2])]; Y = [v for a in seg for v in (a[1], a[3])]; k = min(l / (max(X) - min(X)), h / (max(Y) - min(Y))); ox, oy = x + (l - k * (max(X) - min(X))) / 2 - k * min(X), y + (h - k * (max(Y) - min(Y))) / 2 - k * min(Y)
        for a in seg: s.trait(ox + k * a[0], oy + k * a[1], ox + k * a[2], oy + k * a[3], .22)
    def hachures(s, P, pas=2.2, coul=(.72, .58, .42)):
        c = s.c; c.saveState(); p = c.beginPath(); p.moveTo(P[0][0] * mm, P[0][1] * mm); [p.lineTo(x * mm, y * mm) for x, y in P[1:]]; p.close(); c.clipPath(p, stroke=0, fill=0); x0, x1 = min(a[0] for a in P), max(a[0] for a in P); y0, y1 = min(a[1] for a in P), max(a[1] for a in P); h = y1 - y0; x = x0 - h
        while x < x1: s.trait(x, y0, x + h, y1, .12, coul); x += pas
        c.restoreState()


PIED = 'Vincent (habikivince), CC BY-SA 4.0. Tracé tiré du modèle FreeCAD. Vérifier avant de couper : cet assemblage n\'a pas été fabriqué.'
STAT = 'Statuts : mesuré sur la vidéo, documenté, proportion (rapport relevé, échelle supposée), transposé, estimé.'


# ---------------------------------------------------------------- queues d'aronde diagonales
def bande(p, faces, qui, W, T, x0, y0, k, miroir):
    """les trois faces du bout, dépliées : face extérieure, bois de bout, face intérieure ; z en travers"""
    X = (lambda z: x0 + k * (W - z)) if miroir else (lambda z: x0 + k * z)
    i = {'A': 0, 'B': 1}[qui]; j = 1 - i      # coordonnée le long de la planche, coordonnée dans l'épaisseur
    for z0, z1, nom in ((2 * T, 3 * T, 'ext'), (T, 2 * T, 'bout'), (0, T, 'int')): R_ = [(X(0), y0 + k * z0), (X(W), y0 + k * z0), (X(W), y0 + k * z1), (X(0), y0 + k * z1)]; p.poly(R_, 0, fond=CHUTE); p.hachures(R_)
    for nom, h in (('ext', lambda q: 2 * T + q[i]), ('bout', lambda q: 2 * T - q[j]), ('int', lambda q: T - q[i])):
        for f in faces[qui + '_' + nom]:
            P = [(X(q[2]), y0 + k * h(q)) for q in f[0]]
            b0, b1 = (2 * T, 3 * T) if nom == 'ext' else (T, 2 * T) if nom == 'bout' else (0, T); c = p.c; c.saveState(); cl = c.beginPath(); cl.rect((x0 - .05) * mm, (y0 + k * b0) * mm, (k * W + .1) * mm, k * (b1 - b0) * mm); c.clipPath(cl, stroke=0, fill=0); p.poly(P, .28, fond=(1, 1, 1)); c.restoreState()
    for t in (0, T, 2 * T, 3 * T): p.trait(x0, y0 + k * t, x0 + k * W, y0 + k * t, .18 if t in (T, 2 * T) else .35, ENCRE, [2, 1] if t in (T, 2 * T) else None)
    p.trait(x0, y0, x0, y0 + 3 * k * T, .35); p.trait(x0 + k * W, y0, x0 + k * W, y0 + 3 * k * T, .35)
    for t, s in ((2.5, 'face extérieure'), (1.5, 'bois de bout'), (.5, 'face intérieure')): p.texte(x0 + k * W + 2, y0 + k * T * t - 1, s, 2.3, 'N', GRIS)
    p.texte(x0 - 1.5, y0 + 1.5 * k * T, 'chant du %s' % ('haut' if miroir else 'bas'), 2.2, 'N', GRIS, 'c', 90); p.texte(x0 + k * W + 2, y0 + k * T * 2 - .8, 'pli : arête extérieure', 2., 'I', BRUN); p.texte(x0 + k * W + 2, y0 + k * T - .8, 'pli : arête intérieure', 2., 'I', BRUN)
    p.texte(x0, y0 + 3 * k * T + 1.4, 'PLANCHE %s : %s' % (qui, 'queues' if qui == 'A' else 'entailles'), 2.7, 'G')


def queues(J, nom, titre, fichier):
    c = canvas.Canvas(fichier, pagesize=(LP * mm, HP * mm)); c.setTitle(titre); c.setAuthor('Vincent (habikivince)'); L = J[nom]; pages = []
    for m in L: T = m['cotes']['epaisseur']['val']; pages += [(m, 'AB')] if 6 * T < 118 or 2 * m['cotes']['largeur']['val'] < 200 else [(m, 'A'), (m, 'B')]
    for n, (m, qui) in enumerate(pages, 1):
        p = Page(c); C = {a: v['val'] for a, v in m['cotes'].items()}; W, T = C['largeur'], C['epaisseur']; k = 1.; p.cadre(titre + ' : ' + m['nom'], 'Largeur %s mm, épaisseur %s mm. Gabarit à l\'échelle 1 à plier autour du bout : le blanc reste, le hachuré s\'enlève.' % (fr(W), fr(T)), n, len(pages), PIED)
        xg = 16; y = HP - 27 - 3 * k * T; bande(p, m['faces'], qui[0], W, T, xg, y, k, qui[0] == 'A')
        voisin = qui == 'AB' and 6 * T >= 118      # planches épaisses et étroites : les deux gabarits côte à côte
        if voisin: bande(p, m['faces'], 'B', W, T, xg + W + 40, y, k, False)
        elif qui == 'AB': y -= 9 + 3 * k * T; bande(p, m['faces'], 'B', W, T, xg, y, k, False)
        q = [t for t in m['queues'] if max(t[2], t[3]) - max(min(t[0], t[1]), 0) > .01]; ang = lambda a, b: fr(abs(math.degrees(math.atan((b - a) / T))), 1)
        lignes = [(fr(b0, 2) if b0 > 0 else '-', fr(bt, 2) if b0 > 0 else '-', ang(b0, bt) if b0 > 0 else '-', fr(h0, 2), fr(ht, 2), ang(h0, ht)) for b0, bt, h0, ht in q]
        xd = xg + k * W + 33; large = LP - 11 - xd; cote = large >= 82 and not voisin; x1, y1 = (xd, HP - 26) if cote else (xg, y - 9); lt = min(large, 95) if cote else 88
        if qui[0] == 'A':
            y2 = tableau(p, x1, y1, lignes); x3 = x1 if cote else x1 + 98; y3 = (y2 - 3) if cote else y1; lt = lt if cote else 80
            y3 = p.para(x3, y3, 'Hauteurs en mm depuis le chant du bas. Angles à régler sur la fausse équerre : 0 = parallèle au chant.', lt, 2.2, 'N', GRIS)
            if C['onglet'] > 0: y3 = p.para(x3, y3 - 1, 'Rive haute : onglet à 45° sur %s mm. A garde le côté de sa face extérieure.' % fr(C['onglet']), lt, 2.3)
            if C['arret'] > 0: y3 = p.para(x3, y3 - 1, 'Les queues s\'arrêtent sur le plan incliné à 45° situé à %s épaisseur de l\'arête extérieure, en suivant le bout puis la face intérieure.' % fr(C['arret'], 2), lt, 2.3)
            y3 = p.para(x3, y3 - 1, 'Tracé %s. %s.' % (m['statut_q'].replace('proportion', 'en proportion'), m['source']), lt, 2.2, 'N', GRIS)
            if cote: h = min(66, y3 - 30); p.vue(m['vue'], x1, y3 - h - 2, lt, h)
            else: p.vue(m['vue'], LP - 92, 26, 80, min(62, y - 32))
        else: p.para(xg, y - 9, 'La planche B se trace au couteau sur les queues de A une fois coupées ; ce gabarit sert de contrôle.', 120, 2.3, 'N', GRIS)
        p.temoin(LP - 118, 17); c.showPage()
    c.save()


def tableau(p, x, y, lignes, i0=0):
    col = [0, 11, 24, 38, 49, 62, 76]; tet = ['', 'ligne basse', '', '', 'ligne haute', '', '']; te2 = ['queue', 'arête', 'épaul.', 'angle', 'arête', 'épaul.', 'angle']
    for a, t, u in zip(col, tet, te2): p.texte(x + a, y, t, 2.1, 'G', BRUN); p.texte(x + a, y - 2.9, u, 2.1, 'G', BRUN)
    y -= 4; p.trait(x, y, x + 86, y, .2); y -= 3.2
    for i, l in enumerate(lignes, 1 + i0):
        p.texte(x, y, str(i), 2.3)
        for a, t in zip(col[1:], l): p.texte(x + a, y, t, 2.3)
        y -= 3.7
    return y


# ---------------------------------------------------------------- kawai
def kawai(J, fichier):
    c = canvas.Canvas(fichier, pagesize=(LP * mm, HP * mm)); c.setTitle('Kawai tsugite : traçage'); c.setAuthor('Vincent (habikivince)'); L = J['kawai']
    for n, m in enumerate(L, 1):
        p = Page(c); a = m['cotes']['cote']['val']; k = 1. if a <= 60 else .5; p.cadre('Kawai tsugite : ' + m['nom'], 'Gabarit %s des quatre faces et du bout, à plier autour de la barre : le blanc reste, le hachuré s\'enlève. Les deux pièces sont identiques.' % ('à l\'échelle 1' if k == 1 else 'à l\'échelle 1/2'), n, len(L), PIED)
        # les quatre faces à la suite ; vers le haut : le bout de la barre
        x0, y0 = 14, HP - 25 - k * a * 2; marge = 12
        fs = [('avant', lambda q: a - q[2], 'face avant'), ('dessous', lambda q: q[1], 'dessous'), ('arriere', lambda q: q[2], 'face arrière'), ('dessus', lambda q: a - q[1], 'dessus')]
        for i, (nf, u, lib) in enumerate(fs):
            # vu de l'extérieur, bout en haut : la face suivante est à droite
            X = lambda v, i=i: x0 + k * a * (i + v / a); R_ = [(X(0), y0), (X(a), y0), (X(a), y0 + k * a), (X(0), y0 + k * a)]; p.poly(R_, 0, fond=CHUTE); p.hachures(R_)
            for f in m['faces'][nf]:
                P = [(X(u(q)), y0 + k * max(q[0], -marge / k)) for q in f[0]]; p.poly(P, .28, fond=(1, 1, 1))
            p.trait(X(0), y0, X(0), y0 + k * a, .18, ENCRE, [2, 1]) if i else None; p.texte(X(a / 2), y0 - marge + 2, lib, 2.3, 'N', GRIS, 'c')
        p.trait(x0, y0 - marge, x0, y0 + k * a, .35); p.trait(x0 + 4 * k * a, y0 - marge, x0 + 4 * k * a, y0 + k * a, .35); p.trait(x0, y0 + k * a, x0 + 4 * k * a, y0 + k * a, .2, ENCRE, [2, 1]); p.trait(x0, y0 - marge, x0 + 4 * k * a, y0 - marge, .1, (1, 1, 1))
        p.trait(x0, y0, x0 + 4 * k * a, y0, .13, BLEU, [1, 1]); p.cote(x0 + 4 * k * a, y0, x0 + 4 * k * a, y0 + k * a, fr(a), -4); p.texte(x0 + 4 * k * a + 1.5, y0 - 3.6, 'trait d\'équerre', 2.1, 'N', BLEU)
        # bout de la barre, rabattu au-dessus de la face avant
        yb = y0 + k * a; R_ = [(x0, yb), (x0 + k * a, yb), (x0 + k * a, yb + k * a), (x0, yb + k * a)]; p.poly(R_, 0, fond=CHUTE); p.hachures(R_)
        for f in m['faces']['bout']: p.poly([(x0 + k * (a - q[2]), yb + k * q[1]) for q in f[0]], .28, fond=(1, 1, 1))
        p.poly(R_, .3); p.texte(x0 + k * a / 2, yb + k * a + 1.5, 'bout de la barre, à rabattre', 2.2, 'N', GRIS, 'c')
        xt = x0 + k * a + 14; yt = p.para(xt, HP - 24.5, 'Tout le tracé se fait avec le côté de la barre et sa moitié.', 110, 2.6, 'G', BRUN); T = m['tracage']
        for lib, v, u in (('Trait d\'équerre autour de la barre, depuis le bout', T['r1'][0], 'mm'), ('Milieu du côté', T['r2'][0], 'mm'), ('Lignes des faces, depuis l\'arête (1 pour 2)', T['a1'][0], '°'), ('Diagonales des faces', 45, '°'), ('Ouverture d\'une entaille, vue dans la diagonale', 60, '°'), ('Diagonale du cube avec une face', T['a3'][0], '°'), ('Profondeur des entailles, sur la diagonale du cube', T['d2'][0], 'mm'), ('Longueur d\'une pièce', m['cotes']['longueur']['val'], 'mm')):
            p.texte(xt, yt, lib, 2.3); p.texte(xt + 92, yt, fr(v, 2) + ' ' + u, 2.3, 'G', ENCRE, 'd'); yt -= 3.45
        p.para(xt, yt - 1.5, 'Côté : %s. Longueur : %s. %s.' % (m['cotes']['cote']['statut'], m['cotes']['longueur']['statut'], m['source']), 92, 2.1, 'N', GRIS); h = y0 - marge - 34
        if h > 45: p.vue(m['vue'], 60, 28, 170, h)
        else: p.vue(m['vue'], xt + 100, yt - 6, LP - 14 - xt - 100, HP - 26 - yt + 4)
        p.temoin(LP - 118, 17); c.showPage()
    c.save()


# ---------------------------------------------------------------- kanawa
def kanawa(J, fichier):
    c = canvas.Canvas(fichier, pagesize=(LP * mm, HP * mm)); c.setTitle('Kanawa tsugi : traçage'); c.setAuthor('Vincent (habikivince)'); L = J['kanawa']
    ECH = {1: '1', 2 / 3: '1/1,5', .5: '1/2', .4: '1/2,5', 1 / 3: '1/3', .25: '1/4', .2: '1/5'}
    for n, m in enumerate(L, 1):
        p = Page(c); C = {a: v['val'] for a, v in m['cotes'].items()}; K = {a: v[0] for a, v in m['calculs'].items()}; Tr = {a: v[0] for a, v in m['tracage'].items()}; W, H, Lg, f, t, e, cl = (C[a] for a in ('largeur', 'hauteur', 'enture', 'languette', 'epais', 'cran', 'cle')); nb = int(K['n_bar'])
        ut = 2 * K['mort'] + 14; large = 2 * K['mort'] + 14 < 250 and W + H < 125; k = 1 if large else next(x for x in ECH if x * ut < 192 and x * (W + H) < 110)
        p.cadre('Kanawa tsugi : ' + m['nom'], 'Épure à l\'échelle %s, cotes en mm. Les deux pièces sont identiques : tracer deux fois la même, puis en retourner une.' % ECH[k], n, len(L), PIED)
        x0 = 23 + k * ut / 2; y0 = HP - (30 if large else 33) - k * W / 2; X = lambda v: x0 + k * v; Y = lambda v: y0 + k * v; g = ut / 2; coupe = lambda P: [(X(max(-g, min(g, q[0]))), Y(q[1])) for q in P]
        # vue dans l'axe de la clé : pièce A pleine, pièce B en trait fin
        A = m['faces']['dessus'][0][0]; p.poly(coupe([(-q[0], -q[1]) for q in A]), .13, GRIS); p.poly(coupe(A), .32, ENCRE, (.97, .93, .86)); p.trait(X(-g) - 2, y0, X(g) + 2, y0, .13, BLEU, [5, 1, 1, 1])
        Q = [(X(a), Y(b)) for a, b in [(-K['kx2'], -K['ky2']), (K['kx1'], K['ky1']), (K['kx2'], K['ky2']), (-K['kx1'], -K['ky1'])]]; p.poly(Q, .32, fond=CHUTE); p.hachures(Q, 1.3)
        p.texte(X(-g) + 2, Y(-W / 2) + 2, 'pièce A', 2.4, 'G'); p.texte(X(g) - 2, Y(W / 2) - 3.6, 'pièce B', 2.4, 'N', GRIS, 'd'); yb, yh = Y(-W / 2), Y(W / 2)
        p.cote(X(-Lg / 2), yb, X(Lg / 2), yb, 'L = ' + fr(Lg), -11.5); p.cote(X(0), yb, X(Lg / 2), yb, fr(Lg / 2, 2), -6); p.cote(X(-Lg / 2), yb, X(0), yb, fr(Lg / 2, 2), -6); p.cote(X(Lg / 2), yb, X(Lg / 2 + f), yb, fr(f), -6); p.trait(X(0), yb - 6, X(0), yh + 4, .1, BLEU, [1, 1])
        p.cote(X(-K['mort']), yh, X(-Lg / 2), yh, fr(K['mort'] - Lg / 2), 4.5); p.cote(X(-cl / 2), yh, X(cl / 2), yh, 'clé ' + fr(cl), 4.5); p.cote(X(-g), yb, X(-g), yh, 'W = ' + fr(W), 5); xb = X(Lg / 2 + f); p.cote(xb, Y(-K['ext']), xb, y0, fr(K['ext']), -5 if not large else -4)
        p.texte(X(Lg / 4), Y(K['pente'] * Lg / 4) + 1.4, 'coupe : %s°, 1 pour %s' % (fr(Tr['angle'], 2), fr(Tr['un_sur'], 1)), 2.3, 'N', BRUN, 'c', -Tr['angle'])
        # vue de côté : la face où sortent les barrettes
        y1 = yb - (17 if large else 19) - k * H; Yz = lambda z: y1 + k * z
        xl, zl = X(Lg / 2), K['z1'] if nb else H; p.poly([(xl, Yz(0)), (xb, Yz(0)), (xb, Yz(H)), (xl, Yz(H))], .16, ENCRE, (.88, .81, .70))      # la languette, en retrait, sur toute la hauteur
        for fa in m['faces']['cote']: p.poly([(X(max(-g, q[0])), Yz(q[2])) for q in fa[0]], .32, fond=(.97, .93, .86))
        p.texte((xl + xb) / 2 + .7, Yz(zl / 2), 'languette', 1.9, 'N', ENCRE, 'c', 90) if k * zl > p.larg('languette', 1.9) + 1.2 and xb - xl > 3.6 else None
        p.texte(X(-g) + 2, Yz(H) - 3.6, 'pièce A, vue du côté de la languette (en retrait, plus foncée)', 2.3, 'N', GRIS); p.cote(X(-g), Yz(0), X(-g), Yz(H), 'H = ' + fr(H), 5); prec = 0
        for q in [K['z1'], K['z2'], K['z3']][:nb]: p.cote(xb, Yz(prec), xb, Yz(q), fr(q - prec, 2), -5); p.cote(xb, Yz(q), xb, Yz(q + C['barrette']), fr(C['barrette'], 2), -5); prec = q + C['barrette']
        if nb: p.cote(xb, Yz(prec), xb, Yz(H), fr(H - prec, 2), -5)
        rep = [('Repères depuis le bout de la pièce', None), ('épaulement de la languette', fr(Tr['r_ep'], 2)), ('cran, côté haut', fr(Tr['r_tete'], 2)), ('cran, côté creux', fr(Tr['r_pied'], 2)), ('centre de l\'enture', fr(Tr['r_centre'], 2)), ('épaulement opposé', fr(Tr['r_ep2'], 2)), ('fond de la mortaise', fr(Tr['r_fond'], 2))]
        eca = [('Écarts à l\'axe, clé', None), ('coupe au haut du cran', fr(Tr['e_haut'], 2)), ('coupe au creux du cran', fr(Tr['e_bas'], 2)), ('languette : face extérieure', fr(Tr['e_ext'], 2)), ('languette : épaisseur au bout', fr(t, 2)), ('réglet de traçage : largeur', fr(Tr['cran_eq'], 2)), ('clé : section', '%s × %s' % (fr(cl, 2), fr(Tr['cle_b'], 2)))]
        def liste(x, y, l, L_):
            for lib, v in L_:
                if v is None: p.texte(x, y, lib, 2.5, 'G', BRUN); y -= 4.2
                else: p.texte(x, y, lib, 2.25); p.texte(x + l, y, v, 2.25, 'G', ENCRE, 'd'); y -= 3.6
            return y
        st = {}; court = {'cle': 'clé', 'languette': 'longueur de languette', 'epais': 'épaisseur de languette', 'barrette': 'largeur de barrette', 'nb': 'nombre de barrettes', 'entraxe': 'entraxe', 'largeur': 'W', 'hauteur': 'H', 'enture': 'L', 'cran': 'cran'}
        for a, v in m['cotes'].items():
            if v['statut'] not in ('-', 'affichage'): st.setdefault(v['statut'], []).append(court[a])
        note = ' ; '.join('%s : %s' % (a, ', '.join(b)) for a, b in st.items()); note = note[0].upper() + note[1:] + '. ' + m['source'].replace('展開図ラボ', 'Tenkaizu Lab') + '.'      # la police des feuilles n'a pas les caractères japonais
        if large: y = y1 - 5.5; liste(16, y, 58, rep); liste(84, y, 62, eca); p.para(156, y, note, 62, 2.05, 'N', GRIS); p.vue(m['vue'], 226, 13, 58, y - 10)
        else: xr = 226; y = liste(xr, HP - 26, 60, rep); y = liste(xr, y - 2.5, 60, eca); y = p.para(xr, y - 2.5, note, 60, 2.05, 'N', GRIS); p.vue(m['vue'], xr - 2, 14, 64, y - 16)
        c.showPage()
    c.save()


if __name__ == '__main__':
    J = json.load(open(os.path.join(R, 'plans.json')))
    d = lambda n: (os.makedirs(os.path.join(S, n), exist_ok=True), os.path.join(S, n, n + '_tracage.pdf'))[1]
    kawai(J, d('Kawai_Tsugite')); kanawa(J, d('Kanawa_Tsugi')); queues(J, 'nejire', 'Queues tordues', d('Nejire_Kumi_Tsugi')); queues(J, 'sunrise', 'Sunrise', d('Sunrise_Dovetail'))
