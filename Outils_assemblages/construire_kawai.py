# -*- coding: utf-8 -*-
"""Kawai tsugite (河合継手) : deux pièces identiques qui s'assemblent bout à bout ou à angle droit, dans trois positions. Modèle paramétrique.

Repère : la barre suit x et s'arrête à x = côté ; le cube du joint occupe [0, côté]^3, à son bout. Tous les plans de joint contiennent la diagonale n = (1, 1, 1),
sauf les deux petites faces x + y + z = côté et x + y + z = 2 côtés, qui lui sont perpendiculaires.
La seconde pièce est la première retournée d'un demi-tour autour d'un axe perpendiculaire à n ; il y a trois axes possibles, donc trois positions."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from commun import *
M, D, E, P = 'mesuré', 'documenté', 'estimé', 'proportion'; C_ = 'affichage'
PARAMS = [('cote', 'Côté de la barre (section carrée)', 'mm', 'Tout le joint en découle'),
          ('longueur', 'Longueur d\'une pièce', 'mm', 'Du bout de la barre à la face du cube ; pour l\'affichage et le débit')]
def mod(nom, video, bois, source, cote, longueur, coeurs): return dict(nom=nom, video=video, bois=bois, source=source, valeurs=dict(cote=cote, longueur=longueur), coeurs=coeurs)
MODELES = [
 mod('40 × 40, érable (Dorian Bracht)', 'ST_lLB9IHwI', ('erable', 'erable'), 'Vidéo : règle graduée à l\'image, à 5 mm près', (40, M), (150, M), ((10, -60), (-40, 90))),
 mod('40 × 40 × 100, impression 3D (gihyo.jp)', 'article', ('noyer', 'erable'), 'Article de Gijutsu-Hyoron : cube de 40, longueur de 100', (40, D), (100, D), ((-20, -70), (10, 80))),
 mod('60 × 60, essai en bois tendre', '-', ('hinoki', 'hinoki'), 'Même forme, agrandie pour s\'exercer', (60, 'choix'), (200, 'choix'), ((0, -70), (50, 90))),
 mod('90 × 90, poteau', '-', ('sugi', 'sugi'), 'Même forme, à l\'échelle d\'un petit poteau', (90, 'choix'), (300, 'choix'), ((-10, 35), (15, 60))),
]


def calculs(doc):
    c, j = 'Cotes.cote', 'Cotes.jeu'
    return formules(doc, 'Calculs', 'Calculs (automatique)', 'Géométrie du joint', [(None, None, 'Valeurs déduites des cotes : ne pas modifier'),
     ('dos', '%s / sqrt(3) - %s / 2' % (c, j), 'fond des entailles, compté sur la diagonale depuis le coin (plan x + y + z = côté)'), ('creux', '2 * %s / sqrt(3) - %s / 2' % (c, j), 'fond du creux central (plan x + y + z = 2 côtés)'),
     ('haut', '1.05 * %s * sqrt(3)' % c, 'au-delà du coin opposé'), ('rayon', '%s' % c, 'portée des entailles, au-delà du cube'), ('pointe', '-%s' % j, 'pointe de l\'entaille (reculée du jeu)'),
     ('demi_l', '(rayon - pointe) / sqrt(3)', 'demi-largeur de l\'entaille au loin (secteur de 60°)'), ('mur', '-%s' % j, 'limite des entailles du côté de la barre : tout le jeu est là, la face d\'en face est une face de barre')])


def geometrie(doc, g):
    K, C = 'Calculs.', 'Cotes.'; S0 = 40.; n = App.Rotation(V(1, 1, -2), V(-1, 1, 0), V(1, 1, 1), 'ZXY'); r3 = 3 ** .5
    es = polygone(doc, 'Esq_entaille', 'Entaille, vue dans l\'axe de la diagonale', [(K + 'pointe', '0', 0, 0), (K + 'rayon', '-' + K + 'demi_l', S0, -S0 / r3), (K + 'rayon', K + 'demi_l', S0, S0 / r3)], App.Placement(V(0, 0, 0), n))
    q = '1.2 * %scote' % C; ec = polygone(doc, 'Esq_creux', 'Creux central, vu dans l\'axe de la diagonale', [('-' + q, '-' + q, -48, -48), (q, '-' + q, 48, -48), (q, q, 48, 48), ('-' + q, q, -48, 48)], App.Placement(V(0, 0, 0), n))
    # les poussées partent du coin : l'avant va jusqu'au-delà du cube, l'arrière est négatif jusqu'au fond
    d = (1 / r3, 1 / r3, 1 / r3); E_ = []
    for i in range(3):
        e = extrusion(doc, 'Entaille_%d' % (i + 1), 'Entaille %d' % (i + 1), es, d, K + 'haut', '-' + K + 'dos'); e.Placement = App.Placement(V(0, 0, 0), App.Rotation(V(1, 1, 1), 120 * i)); E_.append(e)
    cr = extrusion(doc, 'Creux', 'Creux central', ec, d, K + 'haut', '-' + K + 'creux')
    cu = boite(doc, 'Cube', 'Cube du joint', (K + 'mur', 0, 0), ('%scote - %smur' % (C, K), C + 'cote', C + 'cote')); ba = boite(doc, 'Barre', 'Barre', ('%scote - %slongueur' % (C, C), 0, 0), (C + 'longueur', C + 'cote', C + 'cote'))
    ou = commun(doc, 'Outil', 'Bois à enlever', cu, fusion(doc, 'Entailles', 'Entailles et creux', E_ + [cr])); p = coupe(doc, 'Piece', 'Pièce (deux exemplaires identiques)', ba, ou)
    for o in [es, ec] + E_ + [cr, cu, ba, doc.Entailles, ou]: g.addObject(o)
    return p


# axe du demi-tour qui place la seconde pièce : bout à bout, équerre dans le plan horizontal, équerre dans le plan vertical
AXES = [(0, 1, -1), (1, -1, 0), (-1, 0, 1)]
POSITIONS = ['Droite, bout à bout', 'Équerre à plat', 'Équerre debout']


def tracage(doc):
    c = 'Cotes.cote'; t = lambda e: 'round((%s) * 100) / 100' % e
    return formules(doc, 'Tracage', 'Fiche de traçage', 'Fiche de traçage du modèle actif', [(None, None, 'Repères depuis le bout, sur chaque arête de la barre (mm)'),
      ('r1', t(c), 'trait d\'équerre tout autour : le côté de la barre'), ('r2', t(c + ' / 2'), 'milieu du côté'), (None, None, 'Angles'),
      ('a1', t('atan(0.5) / 1 deg'), 'lignes des faces, comptées depuis l\'arête : 1 pour 2 (°)'), ('a2', '45', 'diagonales des faces du cube (°)'), ('a3', t('atan(1 / sqrt(2)) / 1 deg'), 'diagonale du cube avec une face (°)'),
      ('a4', '60', 'angle entre deux joues d\'une entaille, vu dans la diagonale (°)'), (None, None, 'Mesures dans le joint (mm)'), ('d1', t(c + ' * sqrt(3)'), 'diagonale du cube'), ('d2', t(c + ' / sqrt(3)'), 'profondeur des entailles, sur la diagonale'),
      ('d3', t(c + ' * sqrt(2)'), 'diagonale d\'une face')])


NOTICE = '''KAWAI TSUGITE (河合継手) : un joint, trois positions

1. « Réglages » > Modele : quatre tailles. Tout découle du côté de la barre.
2. « Affichage » > Position : bout à bout, équerre à plat, équerre debout. Ce sont les deux mêmes pièces.
3. « Affichage » > Eclatement : les pièces glissent sur la diagonale du cube, seule direction possible.
4. Feuille « Cotes » : la colonne « Ma valeur » remplace une cote ; 0 y revient. Le jeu y est réglable.
5. Feuille « Fiche de traçage » : repères et angles.
6. Après une cote modifiée, les pièces passent en couleur unie : lancer la macro « Habiller_assemblage »
   (copie dans l'arbre) pour refaire le bois.

Rien ne retient le joint dans le sens de la diagonale : sans colle ni broche, il se démonte à la main.
'''


def construire(habiller=None):
    doc = nouveau('Kawai_Tsugite'); m = len(MODELES)
    v = doc.addObject('App::VarSet', 'Reglages'); v.Label = 'Réglages'; enumeration(v, 'Modele', 'Joint', 'Taille préréglée', [x['nom'] for x in MODELES])
    affichage(doc, [('Position', 'Position de la seconde pièce', POSITIONS)])
    s, pos = cotes(doc, 'KAWAI TSUGITE (河合継手) : cotes', PARAMS, MODELES, [('jeu', 'Jeu entre deux faces en regard', 0., 'mm', 'à régler', '0 = ajustement serré de main ; 0,25 dans l\'article de gihyo.jp pour une impression 3D')],
                   [('Montage', '<<sur la diagonale du cube>>'), ('Longueur', 'longueur > 1.2 * cote ? <<OK>> : <<pièce trop courte pour le joint>>')], 'Chaque cote porte un statut : mesuré, documenté ou choix')
    k = calculs(doc); r = 16; T(k, 'A%d' % r, 'empreinte des cotes'); k.set('B%d' % r, '=1.13 * Cotes.cote + 0.37 * Cotes.longueur + 0.71 * Cotes.jeu'); k.setAlias('B%d' % r, 'empreinte'); titre(k, 'A%d' % (r - 1), 'Suivi de la texture')
    for i, (al, ex, com) in enumerate([('emp_std', choix('Reglages.Modele', ['E%d' % (r + i) for i in range(m)]), 'empreinte du modèle d\'origine'), ('emp_perso', '0', 'empreinte de la dernière texture sur mesure (écrite par la macro)'),
        ('num_peau', 'abs(empreinte - emp_std) < 0.0001 ? Reglages.Modele : %d' % m, 'texture à poser : numéro du modèle, ou %d = sur mesure' % m), ('peau_ok', 'num_peau < %d ? 1 : (abs(empreinte - emp_perso) < 0.0001 ? 1 : 0)' % m, '1 = la texture correspond aux cotes'),
        ('num_fichier', 'num_peau < %d ? num_peau : (emp_perso == 0 ? Reglages.Modele : %d)' % (m, m), 'fichier de bois à lire')], 1):
        T(k, 'A%d' % (r + i), com); k.set('B%d' % (r + i), ex if ex == '0' else '=' + ex); k.setAlias('B%d' % (r + i), al)
    for i in range(m): T(k, 'D%d' % (r + i), MODELES[i]['nom']); k.set('E%d' % (r + i), '0')
    k.setColumnWidth('D', 380)
    formules(doc, 'Vue', 'Calculs d\'affichage (automatique)', 'Valeurs déduites de « Affichage » : ne pas modifier', [('ecl', 'Affichage.Eclatement / 100', 'avancement'), ('d', 'Cotes.cote + ecl * 1.05 * Cotes.cote', 'place de la seconde pièce sur la diagonale (x = y = z)'),
        ('ax', choix('Affichage.Position', [str(a[0]) for a in AXES]), 'axe du demi-tour, x'), ('ay', choix('Affichage.Position', [str(a[1]) for a in AXES]), 'axe du demi-tour, y'), ('az', choix('Affichage.Position', [str(a[2]) for a in AXES]), 'axe du demi-tour, z'),
        ('peau', 'Affichage.Rendu == 0 ? Calculs.peau_ok : 0', 'bois texturé visible'), ('uni', '1 - peau', 'solides unis visibles')])
    tracage(doc); feuille_bois(doc, MODELES); ens = piece(doc, 'Joint', 'Joint kawai tsugite'); pa, pb = piece(doc, 'Piece_A', 'Pièce A', ens), piece(doc, 'Piece_B', 'Pièce B, retournée', ens)
    g = doc.addObject('App::DocumentObjectGroup', 'Construction'); g.Label = 'Construction (esquisses et blocs)'; p = geometrie(doc, g); pa.addObject(p); lb = lien(doc, 'Piece_B_solide', 'Pièce identique', p); pb.addObject(lb)
    pb.setExpression('Placement', 'placement(vector(Vue.d; Vue.d; Vue.d); rotation(vector(Vue.ax; Vue.ay; Vue.az); 180))')
    doc.recompute()
    if habiller:
        for i in range(m): doc.Reglages.Modele = i; doc.recompute(); habiller(doc, i); k.set('E%d' % (r + i), repr(float(k.empreinte)))
        doc.Reglages.Modele = 0; doc.recompute()
        for part, code, lab, o in ((pa, 'A', 'Bois de la pièce A', p), (pb, 'B', 'Bois de la pièce B', lb)): peau(doc, part, code, lab, 'Calculs.num_fichier').setExpression('Visibility', 'Vue.peau'); o.setExpression('Visibility', 'Vue.uni')
        doc.Affichage.setExpression('Etat_texture', 'Calculs.peau_ok == 1 ? <<à jour>> : <<à refaire : lancer la macro Habiller_assemblage>>')
    texte(doc, 'Mode_d_emploi', "Mode d'emploi", NOTICE); doc.recompute(); return doc


def formes(doc, pos=0):
    c = float(doc.Cotes.cote); a = doc.Piece.Shape.copy(); b = a.copy(); b.Placement = App.Placement(V(c, c, c), App.Rotation(V(*AXES[pos]), 180)); return a, b
