# -*- coding: utf-8 -*-
"""Kanawa tsugi (金輪継ぎ), enture japonaise clavetée : modèle paramétrique.

Repère : x = fil de la poutre, y = sens de la coupe, z = sens de la clé. Origine au centre de l'enture, au bas de la poutre.
Les deux pièces sont identiques : la seconde est la première tournée d'un demi-tour autour de z."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from commun import *
M, D, E, P, R = 'mesuré', 'documenté', 'estimé', 'proportion', 'transposé'

PARAMS = [
 ('largeur', 'Largeur de la poutre (sens de la coupe)', 'mm', 'W : on y trace la coupe oblique'),
 ('hauteur', 'Hauteur de la poutre (sens de la clé)', 'mm', 'H : la clé traverse toute cette cote'),
 ('enture', 'Longueur de l\'enture, d\'un épaulement à l\'autre', 'mm', 'L : 2 à 3 fois la largeur selon la base de données japonaise, 3 à 4 fois selon Andrew Hunter'),
 ('cran', 'Cran central', 'mm', 'e : décalage entre les deux coupes, donc côté de la clé dans le sens de la coupe'),
 ('cle', 'Clé : côté le long de la poutre', 'mm', 'Au moins égal à la languette, sinon l\'enture ne se monte pas'),
 ('languette', 'Languette : longueur', 'mm', 'f : 15 mm environ sur une poutre'),
 ('epais', 'Languette : épaisseur au bout', 'mm', 'La face extérieure de la languette est parallèle à la poutre'),
 ('barrette', 'Barrette : largeur', 'mm', 'Partie de la languette qui monte jusqu\'à la face, en T'),
 ('nb', 'Barrettes : nombre (0 à 3)', '', 'Une seule sur les petites sections, deux ou trois sur les poutres hautes'),
 ('entraxe', 'Barrettes : entraxe', 'mm', 'Sans effet avec une seule barrette'),
 ('reste', 'Longueur de poutre montrée après l\'enture', 'mm', 'Pour l\'affichage seulement'),
]
def mod(nom, video, bois, source, **v):
    return dict(nom=nom, video=video, bois=bois, source=source, valeurs={k: (x if isinstance(x, tuple) else (x, E)) for k, x in v.items()})
SU = ('sugi', 'sugi', 'kashi'); C_ = 'affichage'
MODELES = [
 mod('Poutre 120 × 150, une barrette (Fujimoto Koumuten)', '7RFDNpXAz6I', SU, 'Vidéo « Cutting a (210 mm) Japanese Scarf Joint ». Échelle prise sur l\'équerre graduée visible à l\'image ; les 210 mm du titre correspondent à la demi-longueur mesurée. Mortaise mesurée à 16,5 mm de profondeur : la languette, non mesurée, est prise à 15',
     largeur=(120, M), hauteur=(150, M), enture=(420, M), cran=(15, M), cle=(25, M), languette=(15, E), epais=(15, M), barrette=(30, M), nb=(1, M), entraxe=(60, '-'), reste=(150, C_)),
 mod('Poutre 120 × 300, deux barrettes (Fujimoto Koumuten)', 'TF9htiiAozQ', SU, 'Vidéo « Cutting a Giant (300 mm) Japanese Scarf Joint ». Hauteur du titre, contrôlée à 4 % près sur la règle ; longueur trouvée à 468 mm sur deux images. Mortaise mesurée à 16,5 mm de profondeur : la languette, non mesurée, est prise à 15',
     largeur=(120, M), hauteur=(300, D), enture=(470, M), cran=(25, M), cle=(25, E), languette=(15, E), epais=(15, M), barrette=(35, M), nb=(2, M), entraxe=(125, M), reste=(150, C_)),
 mod('Poutre 105 × 210, trois barrettes (Takami Kawai, Suikoushya)', 'IPahRJ4Kgzc et jm3Y00IuYns', SU, 'Aucune règle à l\'image : proportions relevées, posées sur la section courante de 105 × 210. La hauteur est partagée en sept parts à peu près égales, prises égales',
     largeur=(105, P), hauteur=(210, P), enture=(465, P), cran=(15, E), cle=(15, E), languette=(15, E), epais=(15, P), barrette=(30, P), nb=(3, M), entraxe=(60, P), reste=(130, C_)),
 mod('Carré de 60, deux barrettes', '7lDmEG0kGoE', ('sapelli', 'hinoki', 'hinoki'), 'Aucune règle à l\'image : proportions relevées, section de 60 mm supposée. La face est partagée en cinq parts à peu près égales, prises égales',
     largeur=(60, P), hauteur=(60, P), enture=(195, P), cran=(11.5, P), cle=(12, P), languette=(10.5, P), epais=(10.5, P), barrette=(12, P), nb=(2, M), entraxe=(24, P), reste=(70, C_)),
 mod('Carré de 50, une barrette (Dylan Iwakuni)', 'GkZr4v08rFI', ('noyer', 'bouleau', 'bouleau'), 'Aucune règle à l\'image : proportions relevées, section de 50 mm supposée. Tout y vaut à peu près le cinquième de la section',
     largeur=(50, P), hauteur=(50, P), enture=(125, P), cran=(10, P), cle=(11, E), languette=(10, P), epais=(10, P), barrette=(10, P), nb=(1, M), entraxe=(20, '-'), reste=(55, C_)),
 mod('Carré de 89 (Andrew Hunter, Fine Woodworking)', 'article', ('hinoki', 'hinoki', 'kashi'), 'Bois de 3 1/2 pouces, enture de 13 pouces, réglet de traçage de 5/8 de pouce. La languette reprend la largeur du réglet, sa longueur n\'est pas dans la partie libre de l\'article',
     largeur=(88.9, D), hauteur=(88.9, D), enture=(330.2, D), cran=(15.9, D), cle=(15.9, D), languette=(15.9, R), epais=(15.9, R), barrette=(15.9, R), nb=(1, D), entraxe=(30, '-'), reste=(95, C_)),
 mod('Éprouvette C2-2, 120 × 180 (base de données japonaise)', 'essai de traction', ('sugi', 'sugi', 'kashi'), 'Figure cotée redessinée par 展開図ラボ d\'après la base de données des constructions traditionnelles. Aucune barrette n\'y est dessinée',
     largeur=(120, D), hauteur=(180, D), enture=(300, D), cran=(30, D), cle=(30, D), languette=(15, D), epais=(15, D), barrette=(30, '-'), nb=(0, E), entraxe=(60, '-'), reste=(130, C_)),
]
#           coupe croisant l'axe au bout de la languette ; clé d'équerre à la coupe ; surprofondeur de mortaise
OPTIONS = [(0, 1, 1.5), (0, 1, 1.5), (0, 1, 0), (1, 1, 0), (1, 1, 0), (0, 1, 0), (0, 0, 0)]
PARAMS2 = [('croise', 'Coupe : 0 = croise l\'axe à l\'épaulement, 1 = au bout de la languette', '', 'Les deux tracés existent'),
           ('equerre', 'Clé : 0 = d\'équerre à la poutre, 1 = d\'équerre à la coupe', '', 'Le réglet de traçage incliné donne une clé d\'équerre à la coupe'),
           ('fond', 'Mortaise : surprofondeur au bout de la languette', 'mm', 'Les épaulements ferment avant la languette')]
STATUTS2 = [(E, E, E), (E, E, E), (E, E, E), (M, M, E), (M, E, E), (D, D, E), (D, D, E)]
COEURS = [((6, 62), (-14, 88)), ((10, 120), (-8, 190)), ((-6, 70), (12, 150)), ((0, -70), (20, 130)), ((-30, -60), (10, 120)), ((-90, 60), (110, 30)), ((8, 60), (-10, 110))]

for _m, _c in zip(MODELES, COEURS): _m['coeurs'] = _c


def calculs(doc):
    C = 'Cotes.'
    L = [(None, None, 'Valeurs déduites des cotes : ne pas modifier'),
     ('demi', 'Cotes.enture / 2', 'demi-longueur : abscisse des épaulements'),
     ('axe', 'demi + Option.croise * Cotes.languette', 'abscisse où la coupe croise l\'axe de la poutre'),
     ('pente', 'Cotes.cran / (2 * axe)', 'pente de la coupe (mm par mm)'),
     ('biais', 'sqrt(1 + pente^2)', 'allongement dû à la pente'),
     ('ext', 'Cotes.epais + pente * Cotes.languette * (1 - Option.croise)', 'distance de l\'axe à la face extérieure de la languette'),
     ('bout', 'demi + Cotes.languette', 'abscisse du bout de la pièce'),
     ('mort', 'demi + Cotes.languette + Option.fond', 'abscisse du fond de mortaise'),
     ('gauche', 'mort + max(Cotes.reste; 5)', 'abscisse du bout montré'),
     ('demi_w', 'Cotes.largeur / 2', 'demi-largeur'),
     (None, None, 'Cran : les deux angles de la clé côté pièce A'),
     ('kx1', 'Option.equerre == 0 ? Cotes.cle / 2 : Cotes.cle / 2 / biais - pente * Cotes.cran / 2 / biais^2', 'pied du cran, x'),
     ('ky1', '-pente * (kx1 + axe)', 'pied du cran, y'),
     ('kx2', 'Option.equerre == 0 ? Cotes.cle / 2 : Cotes.cle / 2 / biais + pente * Cotes.cran / 2 / biais^2', 'tête du cran, x'),
     ('ky2', '-pente * (kx2 - axe)', 'tête du cran, y'),
     ('y_bout', '-pente * (bout - axe)', 'coupe au bout de la languette, y'),
     ('y_mort', 'pente * (mort - axe)', 'coupe au fond de la mortaise, y'),
     (None, None, 'Barrettes'),
     ('n_bar', 'min(3; max(0; round(Cotes.nb)))', 'nombre retenu'),
     ('z1', 'Cotes.hauteur / 2 - (max(n_bar; 1) - 1) / 2 * Cotes.entraxe - Cotes.barrette / 2', 'bas de la première barrette'),
     ('z2', 'n_bar >= 2 ? z1 + Cotes.entraxe : z1', 'bas de la deuxième (confondue avec la première si elle n\'existe pas)'),
     ('z3', 'n_bar >= 3 ? z1 + 2 * Cotes.entraxe : z1', 'bas de la troisième'),
     ('bar_long', 'n_bar >= 1 ? Cotes.languette + 2 : 1', 'longueur du bloc de barrette, 2 mm pris dans la pièce'),
     ('bar_y', 'n_bar >= 1 ? ext - Cotes.epais / 2 : demi_w + 50', 'départ de la mortaise de barrette (hors du bois sans barrette)'),
     (None, None, 'Clé'),
     ('cle_haut', 'Cotes.cran / biais', 'épaisseur de la clé d\'équerre à la coupe'),
     ('cle_long', 'Cotes.hauteur + 2 * Cotes.depasse', 'longueur de la clé')]
    return formules(doc, 'Calculs', 'Calculs (automatique)', 'Géométrie de l\'enture', L)


def option(doc):
    """réglages fins propres à chaque modèle"""
    m = len(MODELES); s = feuille(doc, 'Option', 'Options de tracé')
    titre(s, 'A1', 'Options de tracé, propres à chaque modèle'); entete(s, 3, ['Option', 'Valeur active', 'Ma valeur (-1 = celle du modèle)', 'Unité', 'Statut', 'Remarque'])
    for i, (al, lib, u, rem) in enumerate(PARAMS2):
        r = 4 + i; c = col(1 + i); T(s, 'A%d' % r, lib); s.set('C%d' % r, '-1'); T(s, 'D%d' % r, u); T(s, 'F%d' % r, rem)
        s.set('B%d' % r, '=C%d >= 0 ? C%d : %s' % (r, r, choix('Reglages.Modele', ['%s%d' % (c, 11 + k) for k in range(m)]))); s.setAlias('B%d' % r, al)
        s.set('E%d' % r, '=C%d >= 0 ? <<ma valeur>> : %s' % (r, choix('Reglages.Modele', ['%s%d' % (c, 11 + m + 2 + k) for k in range(m)])))
    s.setBackground('B4:B6', ACT); s.setBackground('C4:C6', SAI)
    entete(s, 10, ['Modèle', 'Croisement', 'Équerre de la clé', 'Surprofondeur (mm)']); entete(s, 10 + m + 2, ['Statut', 'Croisement', 'Équerre de la clé', 'Surprofondeur'])
    for k, mo in enumerate(MODELES):
        T(s, 'A%d' % (11 + k), mo['nom']); T(s, 'A%d' % (13 + m + k), mo['nom'])
        for i in range(3): s.set('%s%d' % (col(1 + i), 11 + k), nombre(OPTIONS[k][i])); T(s, '%s%d' % (col(1 + i), 13 + m + k), STATUTS2[k][i])
    for r in range(3, 7): s.mergeCells('F%d:I%d' % (r, r))
    s.setColumnWidth('A', 430); s.setColumnWidth('B', 130); s.setColumnWidth('C', 200); s.setColumnWidth('D', 140); s.setColumnWidth('E', 130); return s


def tracage(doc):
    K, C = 'Calculs.', 'Cotes.'; t = lambda e: 'round((%s) * 100) / 100' % e
    L = [(None, None, 'Coupe oblique'),
     ('angle', t('atan(%spente) / 1 deg' % K), 'angle de la coupe avec l\'axe (°)'), ('un_sur', t('1 / %spente' % K), 'pente : 1 mm pour ... mm'),
     ('cran_eq', t(K + 'cle_haut'), 'cran mesuré d\'équerre à la coupe (mm) : largeur du réglet de traçage'),
     (None, None, 'Repères le long de la pièce, depuis son bout (mm)'),
     ('r_ep', t(C + 'languette'), 'épaulement de la languette'), ('r_tete', t('%sbout - %skx2' % (K, K)), 'cran, côté haut'), ('r_pied', t('%sbout - %skx1' % (K, K)), 'cran, côté creux'),
     ('r_centre', t(K + 'bout'), 'centre de l\'enture'), ('r_ep2', t('%sbout + %sdemi' % (K, K)), 'épaulement opposé'), ('r_fond', t('%sbout + %smort' % (K, K)), 'fond de la mortaise'),
     (None, None, 'Écarts à l\'axe de la poutre (mm)'),
     ('e_haut', t(K + 'ky2'), 'coupe au haut du cran'), ('e_bas', t('-%sky1' % K), 'coupe au creux du cran, de l\'autre côté de l\'axe'), ('e_ext', t(K + 'ext'), 'face extérieure de la languette'),
     (None, None, 'Clé et volume'),
     ('cle_a', t(C + 'cle'), 'clé : côté le long de la poutre'), ('cle_b', t(K + 'cle_haut'), 'clé : autre côté'), ('cle_l', t(K + 'cle_long'), 'clé : longueur')]
    return formules(doc, 'Tracage', 'Fiche de traçage', 'Fiche de traçage du modèle actif', L)


def geometrie(doc, g):
    C, K = 'Cotes.', 'Calculs.'; W, H, L, e, c, f, t = 120., 150., 420., 15., 25., 15., 15.; xa = L / 2; p = e / 2 / xa; bi = (1 + p * p) ** .5; ex = t + p * f; X = L / 2 + f + 1.5 + 150; mo = L / 2 + f + 1.5
    kx1 = c / 2 / bi - p * e / 2 / bi ** 2; kx2 = c / 2 / bi + p * e / 2 / bi ** 2; k = K
    S = [('-' + k + 'gauche', '-' + k + 'demi_w', -X, -W / 2), (k + 'demi', '-' + k + 'demi_w', L / 2, -W / 2), (k + 'demi', '-' + k + 'ext', L / 2, -ex), (k + 'bout', '-' + k + 'ext', L / 2 + f, -ex),
         (k + 'bout', k + 'y_bout', L / 2 + f, -p * f), (k + 'kx2', k + 'ky2', kx2, -p * (kx2 - xa)), (k + 'kx1', k + 'ky1', kx1, -p * (kx1 + xa)), ('-' + k + 'mort', k + 'y_mort', -mo, p * (mo - xa)),
         ('-' + k + 'mort', k + 'ext + ' + C + 'jeu', -mo, ex), ('-' + k + 'demi', k + 'ext + ' + C + 'jeu', -L / 2, ex), ('-' + k + 'demi', k + 'demi_w', -L / 2, W / 2), ('-' + k + 'gauche', k + 'demi_w', -X, W / 2)]
    es = polygone(doc, 'Esq_profil', 'Tracé de l\'enture, vu dans l\'axe de la clé', S); pr = extrusion(doc, 'Profil', 'Profil sur toute la hauteur', es, (0, 0, 1), C + 'hauteur')
    B, Q = [], []
    for i in (1, 2, 3):
        B.append(boite(doc, 'Barrette_%d' % i, 'Barrette %d' % i, (k + 'demi - 2', '-' + k + 'demi_w', k + 'z%d' % i), (k + 'bar_long', '%sdemi_w - %sext + %sepais / 2' % (k, k, C), C + 'barrette')))
        Q.append(boite(doc, 'Mortaise_%d' % i, 'Mortaise de barrette %d' % i, ('-' + k + 'mort', k + 'bar_y', '%sz%d - %sjeu' % (k, i, C)), ('%smort - %sdemi + 2' % (k, k), k + 'demi_w + 2', '%sbarrette + 2 * %sjeu' % (C, C))))
    fb = fusion(doc, 'Avec_barrettes', 'Profil et barrettes', [pr] + B); fm = fusion(doc, 'Mortaises', 'Mortaises de barrette', Q); a = coupe(doc, 'Piece', 'Pièce (deux exemplaires identiques)', fb, fm)
    # clé
    y = lambda x, s: -p * (x - s * xa)
    S = [('-' + k + 'kx2', '-' + k + 'ky2', -kx2, -y(kx2, 1)), (k + 'kx1', k + 'ky1', kx1, y(kx1, -1)), (k + 'kx2', k + 'ky2', kx2, y(kx2, 1)), ('-' + k + 'kx1', '-' + k + 'ky1', -kx1, -y(kx1, -1))]
    ec = polygone(doc, 'Esq_cle', 'Section de la clé', S); cl = extrusion(doc, 'Cle_solide', 'Clé (栓)', ec, (0, 0, 1), k + 'cle_long'); cl.setExpression('.Placement.Base.z', '-' + C + 'depasse')
    for o in [es, pr] + B + Q + [fb, fm, ec]: g.addObject(o)
    return a, cl


def vue(doc):
    C, K = 'Cotes.', 'Calculs.'
    L = [(None, None, 'Trajet de démontage : la clé sort, les pièces reculent dans l\'axe, puis s\'écartent'),
     ('ecl', 'Affichage.Eclatement / 100', 'avancement'), ('t1', 'min(1; ecl / 0.35)', 'sortie de la clé'), ('t2', 'max(0; min(1; (ecl - 0.35) / 0.15))', 'recul dans l\'axe'), ('t3', 'max(0; (ecl - 0.5) / 0.5)', 'écartement'),
     ('recul', '(max(%scle; %slanguette) + %slanguette) / 4' % (C, C, C), 'recul de chaque pièce : à elles deux, plus que la languette et moins que la clé'),
     ('dz_cle', 't1 * (%scle_long + 0.25 * %shauteur)' % (K, C), 'sortie de la clé'), ('dx', 't2 * recul + max(0; t3 - 0.5) * 0.24 * %senture' % C, 'recul des pièces'), ('dy', 't3 * 0.55 * %slargeur' % C, 'écartement des pièces')]
    P = []
    s = formules(doc, 'Vue', 'Calculs d\'affichage (automatique)', 'Valeurs déduites de « Affichage » : ne pas modifier', L); return s


NOTICE = '''KANAWA TSUGI (金輪継ぎ) : enture japonaise clavetée

1. « Réglages » > Modele : sept entures, relevées dans les vidéos ou tirées de documents.
2. Feuille « Cotes » : la colonne « Ma valeur » remplace une cote du modèle ; 0 y revient.
   Jeu et dépassement de la clé sont dessous. Les contrôles disent si l'enture se monte.
3. Feuille « Options de tracé » : croisement de la coupe avec l'axe, équerre de la clé, surprofondeur de mortaise.
4. Feuille « Fiche de traçage » : angle de la coupe, repères depuis le bout de la pièce, section de la clé.
5. « Affichage » > Eclatement : de 0 à 50, la clé sort et les pièces reculent dans l'axe ; de 50 à 100, elles s'écartent.
6. Le bois est calculé pour chaque modèle. Après une cote modifiée, les pièces passent en couleur unie :
   lancer la macro « Habiller_assemblage » (copie dans l'arbre) pour refaire le bois.

Les deux pièces sont identiques : on trace et on coupe deux fois la même.
'''


def construire(habiller=None):
    """habiller(doc, k) écrit les peaux du modèle k et renvoie son empreinte ; None = modèle sans texture"""
    doc = nouveau('Kanawa_Tsugi')
    v = doc.addObject('App::VarSet', 'Reglages'); v.Label = 'Réglages'; enumeration(v, 'Modele', 'Enture', 'Enture préréglée', [m['nom'] for m in MODELES])
    affichage(doc)
    ctl = [('La clé est au moins aussi large que la languette est longue', 'cle >= languette ? <<OK : l\'enture se monte>> : <<impossible à monter>>'),
           ('Longueur de l\'enture', '<<L = >> + str(round(enture / largeur * 100) / 100) + (enture / largeur < 2 ? <<  x largeur : courte>> : (enture / largeur > 4 ? << x largeur : longue>> : << x largeur : usuel (2 à 4)>>))'),
           ('Cran', 'abs(cran - 15) < 0.5 ? <<OK : 15 mm>> : (min(cran - enture / 20; enture / 15 - cran) >= 0 ? <<OK : entre L/20 et L/15>> : <<hors de la règle L/20 à L/15>>)'),
           ('Les barrettes tiennent dans la hauteur', 'nb < 2 ? <<OK>> : (min(hauteur - (nb - 1) * entraxe - barrette; entraxe - barrette) > 0 ? <<OK>> : <<entraxe à revoir>>)'),
           ('La languette laisse du bois à l\'épaulement', 'largeur / 2 - epais > epais ? <<OK>> : <<languette trop épaisse>>')]
    s, pos = cotes(doc, 'KANAWA TSUGI (金輪継ぎ) : cotes', PARAMS, MODELES, [('depasse', 'Clé : dépassement de chaque côté', 6., 'mm', 'affichage', 'À araser après montage ; entre 0 et la longueur voulue'),
        ('jeu', 'Jeu entre deux faces en regard (languette, barrettes)', 0., 'mm', 'à régler', '0 = ajustement serré de main ; 0,2 à 0,3 pour une impression 3D ou une CNC')], ctl, 'Chaque cote porte un statut : mesuré, documenté, proportion (rapport relevé, échelle supposée), transposé ou estimé')
    option(doc); k = calculs(doc)
    # empreinte des cotes : la texture ne reste affichée que si elle correspond au solide
    noms = ['Cotes.' + p[0] for p in PARAMS] + ['Option.' + p[0] for p in PARAMS2] + ['Cotes.depasse', 'Cotes.jeu']; r = 40
    titre(k, 'A%d' % (r - 1), 'Suivi de la texture'); T(k, 'A%d' % r, 'empreinte des cotes'); k.set('B%d' % r, '=' + ' + '.join('%.4f * %s' % ((i * .618034) % 1 + .13, a) for i, a in enumerate(noms, 1))); k.setAlias('B%d' % r, 'empreinte')
    m = len(MODELES); T(k, 'A%d' % (r + 1), 'empreinte du modèle d\'origine'); k.set('B%d' % (r + 1), '=' + choix('Reglages.Modele', ['E%d' % (r + i) for i in range(m)])); k.setAlias('B%d' % (r + 1), 'emp_std')
    T(k, 'A%d' % (r + 2), 'empreinte de la dernière texture sur mesure (écrite par la macro)'); k.set('B%d' % (r + 2), '0'); k.setAlias('B%d' % (r + 2), 'emp_perso')
    T(k, 'A%d' % (r + 3), 'texture à poser : numéro du modèle, ou %d = sur mesure' % m); k.set('B%d' % (r + 3), '=abs(empreinte - emp_std) < 0.0001 ? Reglages.Modele : %d' % m); k.setAlias('B%d' % (r + 3), 'num_peau')
    T(k, 'A%d' % (r + 4), '1 = la texture correspond aux cotes'); k.set('B%d' % (r + 4), '=num_peau < %d ? 1 : (abs(empreinte - emp_perso) < 0.0001 ? 1 : 0)' % m); k.setAlias('B%d' % (r + 4), 'peau_ok')
    T(k, 'A%d' % (r + 5), 'fichier de bois à lire'); k.set('B%d' % (r + 5), '=num_peau < %d ? num_peau : (emp_perso == 0 ? Reglages.Modele : %d)' % (m, m)); k.setAlias('B%d' % (r + 5), 'num_fichier')
    for i in range(m): T(k, 'D%d' % (r + i), MODELES[i]['nom']); k.set('E%d' % (r + i), '0')
    k.setColumnWidth('D', 380)
    vu = vue(doc); T(vu, 'A14', 'bois texturé visible'); vu.set('B14', '=Affichage.Rendu == 0 ? Calculs.peau_ok : 0'); vu.setAlias('B14', 'peau'); T(vu, 'A15', 'solides unis visibles'); vu.set('B15', '=1 - peau'); vu.setAlias('B15', 'uni')
    tracage(doc); feuille_bois(doc, MODELES, True)
    ens = piece(doc, 'Enture', 'Enture kanawa tsugi'); pa, pb, pc = piece(doc, 'Piece_A', 'Pièce A', ens), piece(doc, 'Piece_B', 'Pièce B, tournée d\'un demi-tour', ens), piece(doc, 'Cle', 'Clé (栓)', ens)
    g = doc.addObject('App::DocumentObjectGroup', 'Construction'); g.Label = 'Construction (esquisses et blocs)'
    a, cl = geometrie(doc, g); pa.addObject(a); lb = lien(doc, 'Piece_B_solide', 'Pièce identique', a); pb.addObject(lb); pc.addObject(cl)
    pa.setExpression('.Placement.Base.x', '-Vue.dx'); pa.setExpression('.Placement.Base.y', '-Vue.dy')
    pb.Placement = App.Placement(V(0, 0, 0), App.Rotation(V(0, 0, 1), 180)); pb.setExpression('.Placement.Base.x', 'Vue.dx'); pb.setExpression('.Placement.Base.y', 'Vue.dy'); pc.setExpression('.Placement.Base.z', 'Vue.dz_cle')
    doc.recompute()
    if habiller:
        for i in range(m): doc.Reglages.Modele = i; doc.recompute(); habiller(doc, i); k.set('E%d' % (r + i), repr(float(k.empreinte)))
        doc.Reglages.Modele = 0; doc.recompute()
        for part, code, lab in ((pa, 'A', 'Bois de la pièce A'), (pb, 'B', 'Bois de la pièce B'), (pc, 'C', 'Bois de la clé')): peau(doc, part, code, lab, 'Calculs.num_fichier')
        for q in (pa, pb, pc): pass
        for o in ('Peau_A', 'Peau_B', 'Peau_C'): doc.getObject(o).setExpression('Visibility', 'Vue.peau')
        for o in (a, lb, cl): o.setExpression('Visibility', 'Vue.uni')
        doc.Affichage.setExpression('Etat_texture', 'Calculs.peau_ok == 1 ? <<à jour>> : <<à refaire : lancer la macro Habiller_assemblage>>')
    texte(doc, 'Mode_d_emploi', "Mode d'emploi", NOTICE); doc.recompute(); return doc


def formes(doc):
    """les trois solides en place, assemblés"""
    a = doc.Piece.Shape.copy(); b = a.copy(); b.rotate(V(0, 0, 0), V(0, 0, 1), 180); c = doc.Cle_solide.Shape.copy(); return a, b, c
