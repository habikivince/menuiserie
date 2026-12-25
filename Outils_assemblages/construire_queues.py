# -*- coding: utf-8 -*-
"""Queues d'aronde diagonales : nejire kumi tsugi, nejiri arigata, sunrise dovetail. Deux modèles paramétriques, même construction.

Repère : la planche A suit x, la planche B suit y, z est la largeur des planches. L'arête extérieure du coin est l'axe z.
Tous les plans de joint contiennent la direction (1, -1, 0) : c'est le seul sens où l'assemblage se ferme.
Un plan de joint coupe donc la face extérieure de A selon une droite, tracée ici de l'arête (t = 0) à l'épaulement (t = épaisseur) ;
au-delà, la même droite se prolonge sur le bois de bout et sur la face intérieure."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from commun import *
M, D, E, P, R = 'mesuré', 'documenté', 'estimé', 'proportion', 'transposé'
NQ = 9                                # nombre de queues prévues dans le modèle
PARAMS = [
 ('largeur', 'Largeur des planches', 'mm', 'Sens z, le long de l\'arête du coin'),
 ('epaisseur', 'Épaisseur des planches', 'mm', 'La même pour les deux'),
 ('long_a', 'Planche A : longueur montrée', 'mm', 'Depuis la face extérieure de B ; pour l\'affichage'),
 ('long_b', 'Planche B : longueur montrée', 'mm', 'Depuis la face extérieure de A ; pour l\'affichage'),
]
C_ = 'affichage'


def mod(nom, court, video, bois, source, dims, queues, statut_q, onglet=(0, '-'), arret=(0, '-'), coeurs=((10, -60), (-20, -80))):
    """queues = [(bas à l'arête, bas à l'épaulement, haut à l'arête, haut à l'épaulement)], z depuis le chant du bas"""
    v = {k: (x if isinstance(x, tuple) else (x, E)) for k, x in zip(('largeur', 'epaisseur', 'long_a', 'long_b'), dims)}
    v['onglet'], v['arret'] = onglet, arret
    return dict(nom=nom, court=court, video=video, bois=bois, source=source, valeurs=v, queues=[tuple(round(c, 4) for c in q) for q in queues], statut_q=statut_q, coeurs=coeurs)


# ---------------------------------------------------------------- premier fichier : nejire kumi tsugi, nejiri arigata
def q_nejire(W=150., T=13.5, q=7., pas=(28, 22, 28, 22, 28), pente=.25):
    """queues à côtés parallèles, inclinées tour à tour dans un sens et dans l'autre"""
    c = [(W - sum(pas)) / 2]; [c.append(c[-1] + p) for p in pas]; r = []
    for i, z in enumerate(c): s = pente * (-1 if i % 2 else 1) * T; r.append((z - q / 2, z - q / 2 + s, z + q / 2, z + q / 2 + s))
    return r


def q_nejiri(W=76.2, T=15.9, z=(9.5, 25.5, 33.), pente=1 / 7):
    """trois queues au septième ; z = lignes à l'épaulement"""
    d = pente * T; a, b, c = z; bas = [(a + d, a, b - d, b), (c - d, c, W - c + d, W - c), (W - b + d, W - b, W - a - d, W - a)]; return bas


def q_onglet(W=60., T=13.):
    """tracé irrégulier relevé sur la vue SketchUp de la vidéo (fractions de la largeur, à l'arête et par épaisseur)"""
    L = [(0, 0, .143, .001), (.184, .040, .371, -.072), (.402, -.047, .461, -.016), (.493, .035, .551, .069), (.584, .099, .782, -.020), (.833, .017, .928, 0)]
    f = lambda v: round(v * W * 5) / 5; return [(f(a) if a else -1, f(a + b) if a else -1, f(c), f(c + d)) for a, b, c, d in L]


NEJIRE = [
 mod('Nejire kumi tsugi, six queues à 76°', 'nejire', 'kQ3UiaqSAUw', ('noyer', 'noyer'), 'Vidéo : image de face, coin à 45°. Rapports à la largeur relevés à 1 % près ; la largeur de 150 mm est supposée, elle donne des cotes rondes',
     ((150, P), (13.5, P), (140, P), (140, P)), q_nejire(), M),
 mod('Nejiri arigata au septième, trois queues (Jake Gevorgian)', 'septieme', 'bPCK-OxE6TU', ('erable', 'erable'), 'Vidéo : 3 pouces de large au réglet ; épaisseur de 5/8 de pouce et pente trouvées sur deux vues, l\'auteur annonce 1 pour 7',
     ((76.2, M), (15.9, M), (120, C_), (120, C_)), q_nejiri(), M),
 mod('Tracé irrégulier à rive d\'onglet', 'onglet', 'TMeyOF2MFvE', ('noyer', 'noyer'), 'Vidéo : vue SketchUp redressée par le calcul (écart moyen 0,8 pixel). Largeur de 60 mm supposée',
     ((60, P), (13, P), (110, C_), (110, C_)), q_onglet(), P, onglet=(4.4, P), coeurs=((5, -50), (15, -70))),
]


# ---------------------------------------------------------------- second fichier : sunrise dovetail
def q_eventail(W, T, cale, pas, n, garde):
    """fig. 1 de Theo Cook : lignes rayonnant d'un point situé à « cale » au-dessus du bout, écartées de « pas » à l'épaulement"""
    k = [(i - (n - 1) / 2) * pas for i in range(n)]; r = cale / (cale + T); return [(W / 2 + k[i] * r, W / 2 + k[i], W / 2 + k[i + 1] * r, W / 2 + k[i + 1]) for i in garde]


def q_large(W=200., T=28., cale=10.):
    """fig. 1, planche de 200 : cotes du haut (sommet de la cale) et du bas (épaulement)"""
    haut = [10, 25, 45, 70] + [100] * 10 + [130, 155, 175, 190]; bas = [10, 18, 30, 45, 64, 72, 80, 88, 96, 104, 112, 120, 128, 136, 155, 170, 182, 190]
    ar = [h + (b - h) * cale / (cale + T) for h, b in zip(haut, bas)]; return [(ar[i], bas[i], ar[i + 1], bas[i + 1]) for i in range(0, 18, 2)]


def q_soleil(W=109., T=19., cale=20.5, fuite=50.):
    """dessin de la vidéo aze8IcksD14 : segments de 8, 10, 12, 14, 16 et 18 mm au sommet de la cale, fuyant vers un point à 50 mm"""
    x = [4, 14, 26, 40, 56, 74]; a, b = 1 - cale / fuite, 1 - (cale + T) / fuite; r = []
    for i, j in ((5, 4), (3, 2), (1, 0)): r.append((W / 2 - x[i] * a, W / 2 - x[i] * b, W / 2 - x[j] * a, W / 2 - x[j] * b))
    for i, j in ((0, 1), (2, 3), (4, 5)): r.append((W / 2 + x[i] * a, W / 2 + x[i] * b, W / 2 + x[j] * a, W / 2 + x[j] * b))
    return r


F1 = 'Theo Cook, Australian Wood Review, figure 1 : '
SUNRISE = [
 mod('Sunrise à quatre queues, planche de 95', 'soleil4', 'article', ('noyer', 'erable'), F1 + 'cale de 12, lignes espacées de 7,7 mm', ((95, D), (28, D), (130, C_), (130, C_)), q_eventail(95., 28., 12., 7.7, 8, (0, 2, 4, 6)), D),
 mod('Sunrise à deux queues, planche de 64', 'soleil2', '0I4daFLnO5c', ('noyer', 'erable'), F1 + 'cale de 19, lignes espacées de 11,5 mm ; c\'est l\'assemblage de la vidéo', ((64, D), (28, D), (120, C_), (120, C_)), q_eventail(64., 28., 19., 11.5, 4, (0, 2)), D),
 mod('Sunrise à trois queues, planche de 64', 'soleil3', 'article', ('noyer', 'erable'), F1 + 'cale de 10, lignes espacées de 6 mm', ((64, D), (28, D), (120, C_), (120, C_)), q_eventail(64., 28., 10., 6., 6, (0, 2, 4)), D),
 mod('Sunrise à neuf queues, planche de 200', 'soleil9', 'article', ('noyer', 'erable'), F1 + 'cale de 10, cotes données au sommet de la cale et à l\'épaulement', ((200, D), (28, D), (150, C_), (150, C_)), q_large(), D),
 mod('Soleil inversé à six queues (« toughest »)', 'inverse', 'aze8IcksD14', ('bubinga', 'morta'), 'Vidéo : dessin de l\'auteur redressé par le calcul. L\'échelle vient des segments de 8, 10, 12, 14, 16 et 18 mm portés au sommet de la cale',
     ((109, M), (19, M), (120, C_), (120, C_)), q_soleil(), M, arret=(1.38, M)),
]
AUTRES = [('onglet', 'Onglet en rive haute (0 = sans)', 'mm', 'Le chant du haut montre un onglet ; aucune queue ne doit y monter'),
          ('arret', 'Arrêt des queues, en épaisseurs depuis l\'arête (0 = sans)', '', 'Pour les tracés qui se resserrent : au-delà, tout le bois est à B')]


def traces(doc, modeles):
    """feuille « Tracé » : tracé actif à gauche, tracé libre, puis celui de chaque modèle"""
    s = feuille(doc, 'Trace', 'Tracé des queues'); m = len(modeles)
    titre(s, 'A1', 'Tracé des queues de la planche A : hauteurs z depuis le chant du bas (mm)')
    T(s, 'A2', 'Chaque ligne se trace de l\'arête du bout à l\'épaulement. Pour un tracé à soi : « Réglages » > Trace_libre = vrai, puis remplir les colonnes jaunes (0 partout = queue absente)')
    blocs = ['TRACÉ ACTIF', 'TRACÉ LIBRE'] + [x['nom'] for x in modeles]
    for b, nom in enumerate(blocs):
        c0 = 1 + 5 * b; titre(s, col(c0) + '4', nom); entete(s, 5, ['bas, à l\'arête', 'bas, à l\'épaulement', 'haut, à l\'arête', 'haut, à l\'épaulement'], c0)
        for i in range(NQ):
            q = (modeles[max(b - 2, 0)]['queues'] + [(0, 0, 0, 0)] * NQ)[i]
            for j in range(4):
                c = '%s%d' % (col(c0 + j), 6 + i)
                if b == 0: s.set(c, '=Reglages.Trace_libre ? %s%d : %s' % (col(6 + j), 6 + i, choix('Reglages.Modele', ['%s%d' % (col(11 + 5 * k + j), 6 + i) for k in range(m)]))); s.setAlias(c, 'q%d_%s' % (i + 1, ('b0', 'bt', 'h0', 'ht')[j]))
                else: s.set(c, nombre(q[j]))
        if b < 2: s.setBackground('%s6:%s%d' % (col(c0), col(c0 + 3), 5 + NQ), ACT if b == 0 else SAI)
        for j in range(4): s.setColumnWidth(col(c0 + j), 140)
        s.setColumnWidth(col(c0 + 4), 30)
    T(s, 'A5', 'Queue')
    for i in range(NQ): T(s, 'A%d' % (6 + i), 'queue %d' % (i + 1))
    T(s, 'A%d' % (7 + NQ), 'Statut du tracé'); s.set('B%d' % (7 + NQ), '=Reglages.Trace_libre ? <<mon tracé>> : %s' % choix('Reglages.Modele', ['<<%s>>' % x['statut_q'] for x in modeles]))
    s.setColumnWidth('A', 130)
    for r in (1, 2): s.mergeCells('A%d:J%d' % (r, r))
    return s


def calculs(doc):
    e, t, C = 'Cotes.epaisseur', 'Trace.', 'Cotes.'
    L = [(None, None, 'Valeurs déduites des cotes : ne pas modifier'), ('fin', '%sarret > 0 ? min(2; %sarret) * %s : 2 * %s + 1' % (C, C, e, e), 'fin des queues, mesurée depuis l\'arête (t = x + y)'),
         ('ong_z', '%songlet > 0 ? %slargeur - %songlet : %slargeur + 500' % (C, C, C, C), 'départ de l\'onglet (hors du bois sans onglet)'), ('ong_h', '%songlet > 0 ? %songlet + 1 : 1' % (C, C), 'hauteur du bloc d\'onglet')]
    for i in range(1, NQ + 1):
        q = 'q%d_' % i; a = t + q
        L += [(None, None, 'Queue %d' % i), (q + 'ok', 'max(%sh0; %sht) - max(%sb0; %sbt) > 0.01 ? 1 : 0' % (a, a, a, a), '1 = queue présente'),
              (q + 'sb', '%sok == 1 ? (%sbt - %sb0) / %s : 0' % (q, a, a, e), 'pente de la ligne du bas'), (q + 'sh', '%sok == 1 ? (%sht - %sh0) / %s : 0' % (q, a, a, e), 'pente de la ligne du haut'),
              (q + 'jb', '%sjeu * sqrt(1 + 2 * %ssb^2)' % (C, q), 'retrait du bas pour le jeu, mesuré sur z'), (q + 'jh', '%sjeu * sqrt(1 + 2 * %ssh^2)' % (C, q), 'retrait du haut'),
              (q + 'zb', '%sok == 1 ? %sb0 : %slargeur + %d' % (q, a, C, 20 * i), 'bas à l\'arête (hors du bois si la queue est absente)'), (q + 'zh', '%sok == 1 ? %sh0 : %slargeur + %d' % (q, a, C, 20 * i + 8), 'haut à l\'arête'),
              (q + 'te', 'min(fin; %ssb - %ssh > 0.0001 ? (%szh - %szb - 0.2) / (%ssb - %ssh) : fin)' % ((q,) * 6), 'fin de la queue : arrêtée à 0,2 mm d\'épaisseur si ses côtés se rejoignent'),
              (q + 'ta', 'min(fin - (%sarret > 0 ? 1.41422 * %sjeu : 0); %ssb - %ssh > 0.0001 ? (%szh - %szb - %sjh - %sjb - 0.2) / (%ssb - %ssh) : fin)' % ((C, C) + (q,) * 8), 'la même, jeu déduit')]
    return formules(doc, 'Calculs', 'Calculs (automatique)', 'Géométrie des plans de joint', L)


def tracage(doc):
    def dit(i, j, e):
        """un tiret quand la queue est absente, « chant » quand elle va jusqu'au chant de la planche"""
        t = 'Trace.q%d_%s0' % (i, j); return 'Calculs.q%d_ok == 0 ? <<->> : (%s ? <<chant>> : round(%s * 100) / 100)' % (i, t + ' <= 0' if j == 'b' else t + ' >= Cotes.largeur', e)
    nom = {'b': 'bas', 'h': 'haut'}
    L = [(None, None, 'Angles à régler sur la fausse équerre : 0 = parallèle au chant, négatif = la ligne descend vers l\'épaulement')]
    L += [('a%d_%s' % (i, j), dit(i, j, 'atan(Calculs.q%d_s%s) / 1 deg' % (i, j)), 'queue %d, ligne du %s (°)' % (i, nom[j])) for i in range(1, NQ + 1) for j in 'bh']
    L += [(None, None, 'Trusquins'), ('tr', 'Cotes.epaisseur', 'épaulement, sur les deux faces des deux planches (mm)')]
    L += [('fi', 'round((min(Calculs.fin; 2 * Cotes.epaisseur) - Cotes.epaisseur) * 100) / 100', 'fin des lignes sur la face intérieure, depuis le bout de la planche (mm)')]
    L += [(None, None, 'Hauteurs au bout de ces lignes (mm) ; une queue qui finit en pointe s\'arrête avant')]
    L += [('i%d_%s' % (i, j), dit(i, j, '(Trace.q%d_%s0 + Calculs.q%d_s%s * min(Calculs.q%d_te; 2 * Cotes.epaisseur))' % (i, j, i, j, i)), 'queue %d, %s' % (i, nom[j])) for i in range(1, NQ + 1) for j in 'bh']
    return formules(doc, 'Tracage', 'Fiche de traçage', 'Fiche de traçage du modèle actif', L)


def geometrie(doc, g):
    C, K = 'Cotes.', 'Calculs.'; plan = App.Placement(V(0, 0, 0), App.Rotation(V(1, 0, 0), 90)); T0, W0 = 20., 100.
    def contours(jeu):
        r = []
        for i in range(1, NQ + 1):
            q = K + 'q%d_' % i; te = q + ('ta' if jeu else 'te'); jb, jh = (' + %sjb' % q, ' - %sjh' % q) if jeu else ('', ''); z0, z1 = 10. * i, 10. * i + 5
            r.append([('-1', '%szb - %ssb%s' % (q, q, jb), -1, z0), (te, '%szb + %ssb * %s%s' % (q, q, te, jb), 41, z0), (te, '%szh + %ssh * %s%s' % (q, q, te, jh), 41, z1), ('-1', '%szh - %ssh%s' % (q, q, jh), -1, z1)])
        return r
    # l'esquisse est le tracé même de la face extérieure de A ; on la pousse dans la direction de montage
    ea = polygones(doc, 'Esq_queues', 'Tracé des queues sur la face extérieure de A (jeu déduit)', contours(True), plan); eb = polygones(doc, 'Esq_entailles', 'Tracé des entailles de B', contours(False), plan)
    d = (-1, 1, 0); ext = [extrusion(doc, n, l, e, d, 'sqrt(2) * (%sepaisseur + 2)' % C, 'sqrt(2) * 2') for n, l, e in (('Queues', 'Queues, dans le sens du montage', ea), ('Entailles', 'Entailles, dans le sens du montage', eb))]
    x = lambda s: C + 'epaisseur + 2'
    eo = polygone(doc, 'Esq_onglet', 'Part de A dans l\'onglet', [('-2', '-2', -2, -2), (x(0), '-2', T0 + 2, -2), (x(0), x(0), T0 + 2, T0 + 2)]); eo.setExpression('.Placement.Base.z', K + 'ong_z')
    og = extrusion(doc, 'Onglet_bloc', 'Onglet de rive', eo, (0, 0, 1), K + 'ong_h')
    ca, cb = boite(doc, 'Coin_A', 'Coin commun', (0, 0, 0), (C + 'epaisseur', C + 'epaisseur', C + 'largeur')), boite(doc, 'Coin_B', 'Coin commun (copie)', (0, 0, 0), (C + 'epaisseur', C + 'epaisseur', C + 'largeur'))
    pa = boite(doc, 'Corps_A', 'Planche A, sans ses queues', (C + 'epaisseur', 0, 0), ('%slong_a - %sepaisseur' % (C, C), C + 'epaisseur', C + 'largeur')); pb = boite(doc, 'Corps_B', 'Planche B, sans ses entailles', (0, C + 'epaisseur', 0), (C + 'epaisseur', '%slong_b - %sepaisseur' % (C, C), C + 'largeur'))
    qa = commun(doc, 'Queues_A', 'Queues de A', ca, fusion(doc, 'Outil_A', 'Queues et onglet', [ext[0], og])); a = fusion(doc, 'Planche_A', 'Planche A', [pa, qa])
    qb = coupe(doc, 'Restes_B', 'Bois de B dans le coin', cb, fusion(doc, 'Outil_B', 'Entailles et onglet', [ext[1], og])); b = fusion(doc, 'Planche_B', 'Planche B', [pb, qb])
    for o in [ea, eb, eo] + ext + [og, ca, cb, pa, pb, doc.Outil_A, doc.Outil_B, qa, qb]: g.addObject(o)
    return a, b


NOTICE = '''%s

1. « Réglages » > Modele : %s.
2. Feuille « Cotes » : la colonne « Ma valeur » remplace une cote du modèle ; 0 y revient.
3. Feuille « Tracé des queues » : hauteur de chaque ligne à l'arête et à l'épaulement. Pour un tracé à soi, mettre
   « Réglages » > Trace_libre à vrai et remplir les colonnes jaunes (jusqu'à neuf queues).
4. Feuille « Fiche de traçage » : angles à régler sur la fausse équerre et hauteurs sur la face intérieure.
5. « Affichage » > Eclatement : les planches s'écartent dans la seule direction possible, la diagonale du coin.
6. Le bois est calculé pour chaque modèle. Après une cote modifiée, les pièces passent en couleur unie :
   lancer la macro « Habiller_assemblage » (copie dans l'arbre) pour refaire le bois.

Tous les plans de joint sont parallèles à la diagonale du coin. L'assemblage ne se tire ni dans un sens ni dans l'autre :
il s'ouvre seulement en écartant les deux planches à la fois, à 45°.
'''


def construire(nom, titre_, modeles, notice, habiller=None):
    doc = nouveau(nom); m = len(modeles)
    v = doc.addObject('App::VarSet', 'Reglages'); v.Label = 'Réglages'; enumeration(v, 'Modele', 'Assemblage', 'Assemblage préréglé', [x['nom'] for x in modeles])
    v.addProperty('App::PropertyBool', 'Trace_libre', 'Assemblage', 'Vrai : les queues suivent les colonnes jaunes de la feuille « Tracé des queues »'); affichage(doc)
    ctl = [('Montage', '<<en diagonale, à 45°>>'), ('Épaisseur et largeur', 'largeur > 2 * epaisseur ? <<OK>> : <<planches très épaisses pour leur largeur>>')]
    s, pos = cotes(doc, titre_, PARAMS + AUTRES, modeles, [('jeu', 'Jeu entre deux faces en regard', 0., 'mm', 'à régler', '0 = ajustement serré de main ; 0,1 à 0,2 pour une impression 3D ou une CNC. Pris sur les queues de A')], ctl,
                   'Chaque cote porte un statut : mesuré, documenté, proportion (rapport relevé, échelle supposée) ou estimé. Le tracé des queues est dans la feuille voisine')
    traces(doc, modeles); k = calculs(doc)
    r = 5 + (NQ * 11) + 6; noms = ['Cotes.' + p[0] for p in PARAMS + AUTRES] + ['Cotes.jeu'] + ['Trace.q%d_%s' % (i, z) for i in range(1, NQ + 1) for z in ('b0', 'bt', 'h0', 'ht')]
    titre(k, 'A%d' % (r - 1), 'Suivi de la texture'); T(k, 'A%d' % r, 'empreinte des cotes'); k.set('B%d' % r, '=' + ' + '.join('%.4f * %s' % ((i * .618034) % 1 + .13, a) for i, a in enumerate(noms, 1))); k.setAlias('B%d' % r, 'empreinte')
    for i, (al, ex, com) in enumerate([('emp_std', choix('Reglages.Modele', ['E%d' % (r + i) for i in range(m)]), 'empreinte du modèle d\'origine'), ('emp_perso', '0', 'empreinte de la dernière texture sur mesure (écrite par la macro)'),
        ('num_peau', 'abs(empreinte - emp_std) < 0.0001 ? Reglages.Modele : %d' % m, 'texture à poser : numéro du modèle, ou %d = sur mesure' % m), ('peau_ok', 'num_peau < %d ? 1 : (abs(empreinte - emp_perso) < 0.0001 ? 1 : 0)' % m, '1 = la texture correspond aux cotes'),
        ('num_fichier', 'num_peau < %d ? num_peau : (emp_perso == 0 ? Reglages.Modele : %d)' % (m, m), 'fichier de bois à lire')], 1):
        T(k, 'A%d' % (r + i), com); k.set('B%d' % (r + i), ex if ex == '0' else '=' + ex); k.setAlias('B%d' % (r + i), al)
    for i in range(m): T(k, 'D%d' % (r + i), modeles[i]['nom']); k.set('E%d' % (r + i), '0')
    k.setColumnWidth('D', 380)
    vu = formules(doc, 'Vue', 'Calculs d\'affichage (automatique)', 'Valeurs déduites de « Affichage » : ne pas modifier', [('ecl', 'Affichage.Eclatement / 100', 'avancement'), ('d', 'ecl * (0.9 * Cotes.epaisseur + 0.12 * Cotes.largeur)', 'écart de chaque planche sur x et y'),
        ('peau', 'Affichage.Rendu == 0 ? Calculs.peau_ok : 0', 'bois texturé visible'), ('uni', '1 - peau', 'solides unis visibles')])
    tracage(doc); feuille_bois(doc, modeles); ens = piece(doc, 'Coin', 'Assemblage d\'angle'); pa, pb = piece(doc, 'Piece_A', 'Planche A (queues)', ens), piece(doc, 'Piece_B', 'Planche B (entailles)', ens)
    g = doc.addObject('App::DocumentObjectGroup', 'Construction'); g.Label = 'Construction (esquisses et blocs)'; a, b = geometrie(doc, g); pa.addObject(a); pb.addObject(b)
    for q, sg in ((pa, 1), (pb, -1)): q.setExpression('.Placement.Base.x', '%sVue.d' % ('' if sg > 0 else '-')); q.setExpression('.Placement.Base.y', '%sVue.d' % ('-' if sg > 0 else ''))
    doc.recompute()
    if habiller:
        for i in range(m): doc.Reglages.Modele = i; doc.recompute(); habiller(doc, i); k.set('E%d' % (r + i), repr(float(k.empreinte)))
        doc.Reglages.Modele = 0; doc.recompute()
        for part, code, lab, o in ((pa, 'A', 'Bois de la planche A', a), (pb, 'B', 'Bois de la planche B', b)): peau(doc, part, code, lab, 'Calculs.num_fichier').setExpression('Visibility', 'Vue.peau'); o.setExpression('Visibility', 'Vue.uni')
        doc.Affichage.setExpression('Etat_texture', 'Calculs.peau_ok == 1 ? <<à jour>> : <<à refaire : lancer la macro Habiller_assemblage>>')
    texte(doc, 'Mode_d_emploi', "Mode d'emploi", notice); doc.recompute(); return doc


def nejire(habiller=None):
    return construire('Nejire_Kumi_Tsugi', 'NEJIRE KUMI TSUGI, NEJIRI ARIGATA (捻り蟻形) : cotes', NEJIRE, NOTICE % ('NEJIRE KUMI TSUGI, NEJIRI ARIGATA : queues d\'aronde tordues', 'trois tracés, relevés dans les vidéos'), habiller)


def sunrise(habiller=None):
    return construire('Sunrise_Dovetail', 'SUNRISE DOVETAIL (Theo Cook) : cotes', SUNRISE, NOTICE % ('SUNRISE DOVETAIL : queues d\'aronde en rayons de soleil', 'les quatre tracés publiés par Theo Cook et son soleil inversé'), habiller)


def formes(doc): return doc.Planche_A.Shape.copy(), doc.Planche_B.Shape.copy()
