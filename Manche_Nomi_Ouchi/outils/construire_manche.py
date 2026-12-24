# -*- coding: utf-8 -*-
"""Construit le modèle paramétrique « Manche de nomi, forme Ouchi (大内) » dans FreeCAD (testé avec 26.3).

Axe du manche = axe X. X = 0 : face avant de la virole, là où porte le collet du ciseau. X croît vers la frette.
À lancer comme macro depuis le dossier « outils » : le modèle est reconstruit, habillé, puis enregistré à côté du dossier.
"""
import math, os, re, shutil
import FreeCAD as App, Part, Sketcher
V = App.Vector
ICI = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else os.getcwd()
RACINE = os.path.dirname(ICI)
H = {'MODULE': True, '__name__': 'habiller_manche'}      # fonctions d'habillage, partagées avec la macro
exec(compile(open(os.path.join(RACINE, 'Habiller_manche.FCMacro'), encoding='utf-8').read(), 'Habiller_manche.FCMacro', 'exec'), H)

LARGEURS = [3, 6, 9, 12, 15, 18, 21, 24, 27, 30, 36, 45, 54]
SUN = ['1分', '2分', '3分', '4分', '5分', '6分', '7分', '8分', '9分', '1寸', '1寸2分', '1寸5分', '1寸8分']
M, I, E = 'mesuré', 'interpolé', 'extrapolé'
STATUT = [M, M, M, M, M, M, I, M, I, M, M, E, E]
PH = 'Photos de deux jeux Ouchi (chêne blanc et cassia du Siam, 3 à 42 mm), échelle prise sur les 220 mm annoncés'
# alias, libellé, 13 valeurs (mm), statut, source
COTES = [
 ('long_totale', 'Longueur totale (virole comprise)', [115.0]*13, 'documenté', '3 sun 8 bu = 115 mm (Tasai, 追入鑿) ; mesuré à 113-115 mm sur les photos. Un revendeur annonce 12 cm pour Ouchi'),
 ('virole_long', 'Virole : longueur', [18, 18, 18, 18, 18.5, 19.5, 20, 20.5, 21, 21.5, 22, 23, 24], 'mesuré', PH),
 ('virole_d_av', 'Virole : Ø avant (collet du ciseau)', [11.5, 11.5, 11.5, 12, 12.5, 12.5, 13, 13.5, 14, 14.5, 15, 16, 17], 'mesuré', PH),
 ('virole_d_ar', 'Virole : Ø arrière', [15.5, 15.5, 15.5, 16, 16.5, 17, 17.5, 18, 18.5, 19, 19.5, 20.5, 22], 'mesuré', PH),
 ('bois_d_av', 'Bois : Ø à l\'épaulement', [18.5, 18.5, 18.5, 18.5, 19, 19.5, 20, 20.5, 20.5, 21, 21.5, 23, 24.5], 'mesuré', PH),
 ('bois_d_max', 'Bois : Ø au ventre', [19, 19, 19, 19, 19.5, 20, 20.5, 21, 21, 21.5, 22, 23.5, 25], 'mesuré', PH),
 ('bois_d_talon', 'Bois : Ø sous la frette (= Ø intérieur de frette)', [17.5, 17.5, 17.5, 17.5, 18, 18.5, 19, 19.5, 19.5, 20, 20.5, 22, 23.5], 'mesuré', PH),
 ('frette_h', 'Frette : hauteur', [9, 9, 9, 9.5, 9.5, 10, 10, 10, 10.5, 10.5, 11, 11.5, 12], 'mesuré', PH),
 ('frette_d', 'Frette : Ø extérieur au plus fort', [22, 22, 22, 22, 22.5, 23, 23.5, 24, 24.5, 25, 25.5, 27, 28.5], 'mesuré', PH),
 ('soie_cote', 'Soie : côté du carré (constant)', [6.3, 6.3, 6.3, 6.6, 6.9, 6.9, 7.2, 7.4, 7.7, 8.0, 8.3, 8.8, 9.4], 'transposé', '0,55 × Ø du collet, rapport relevé sur la photo de la soie d\'un autre forgeron'),
 ('soie_carre', 'Soie : longueur du carré, pyramide non comprise', [20.5, 20.5, 20.5, 21.5, 22.5, 22.5, 23.5, 24.5, 25.0, 26.0, 27.0, 29.0, 30.5], 'transposé', '1,8 × Ø du collet, relevé sur la photo d\'un ciseau démanché (marque non identifiée). À vérifier sur votre ciseau'),
]
COMMUNS = [
 ('ventre_pos', 'Position du ventre (0 = épaulement, 1 = frette)', 0.30, '', 'mesuré', 'Jeu en cassia ; le ventre du jeu en chêne est plus proche du milieu (0,5)'),
 ('arc_epaul', 'Congé creux de l\'épaulement : longueur le long du manche', 1.5, 'mm', 'choix personnel', 'Le congé prolonge la pente du tenon, sans marche, et finit en arête vive sur le fût. Même longueur que le passage relevé sur les photos Ouchi'),
 ('virole_ep', 'Virole : épaisseur à l\'avant', 1.0, 'mm', 'transposé', 'Environ 1 mm sur la photo d\'une virole démontée (marque non identifiée)'),
 ('virole_bord', 'Virole : épaisseur du bord arrière', 0.1, 'mm', 'choix personnel', 'Bord aminci par l\'intérieur, pour que le congé arrive au ras. Environ 0,6 mm sur la virole photographiée, avant le chanfrein à la lime'),
 ('retrait', 'Retrait du bois à l\'avant de la virole', 1.0, 'mm', 'estimé', 'Le collet du ciseau porte sur la virole ; visible sur la photo d\'un manche démonté'),
 ('depasse', 'Dépassement du bois au-dessus de la frette', 2.0, 'mm', 'documenté', 'Environ 2 mm une fois la frette descendue (blog d\'un charpentier) ; 0 = comme livré par Ouchi. Bout à angle vif'),
 ('facettes', 'Frette : nombre de facettes par rang (8 à 24)', 18, '', 'mesuré', 'Largeur des facettes d\'environ 4 mm sur les photos'),
 ('frette_haut', 'Frette : retrait du Ø côté bout', 0.9, 'mm', 'mesuré', PH),
 ('frette_bas', 'Frette : retrait du Ø côté bois', 1.9, 'mm', 'mesuré', PH),
 ('soie_jeu', 'Logement de la soie : jeu sur le côté (négatif = serrage)', 0.0, 'mm', 'à régler', '0 = logement identique à la soie'),
 ('soie_fond', 'Logement de la soie : réserve au fond', 1.0, 'mm', 'à régler', 'Espace au bout de la pyramide'),
]
EMPREINTE = ['long_totale', 'virole_long', 'virole_d_av', 'virole_d_ar', 'bois_d_av', 'bois_d_max', 'bois_d_talon', 'frette_h', 'soie_cote', 'soie_carre', 'soie_pyr',
             'ventre_pos', 'arc_epaul', 'virole_ep', 'virole_bord', 'retrait', 'depasse', 'soie_jeu', 'soie_fond']
COL = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
L0 = 41      # première ligne du tableau des 13 largeurs


def feuille(doc):
    s = doc.addObject('Spreadsheet::Sheet', 'Cotes'); s.Label = 'Cotes (13 largeurs)'
    T = lambda c, t: s.set(c, "'" + t)
    T('A1', 'MANCHE DE NOMI, FORME OUCHI (大内) : cotes. La largeur se choisit dans « Réglages », en haut de l\'arbre')
    T('A3', 'Largeur active du ciseau'); T('C3', 'mm')
    n = len(LARGEURS); n1 = len(COTES)
    s.set('B3', '=Reglages.Largeur >= %d ? Reglages.Largeur_libre / 1 mm : (%s)' % (n, ' + '.join('(Reglages.Largeur == %d ? A%d : 0)' % (i, L0 + i) for i in range(n)))); s.setAlias('B3', 'largeur')
    for c, t in zip('ABCDEF', ('Cotes selon la largeur', 'Valeur active', 'Ma valeur (0 = tableau)', 'Unité', 'Statut', 'Source / remarque')): T(c + '5', t)
    cp = COL[2 + len(COTES) + 1]      # colonne des poids
    for k, (al, lib, val, st, src) in enumerate(COTES):
        r = 6 + k; c = COL[2 + k]
        T('A%d' % r, lib); s.set('C%d' % r, '0'); T('D%d' % r, 'mm'); T('E%d' % r, st); T('F%d' % r, src)
        s.set('B%d' % r, '=C%d > 0 ? C%d : (%s)' % (r, r, ' + '.join('%s%d * %s%d' % (cp, L0 + i, c, L0 + i) for i in range(n)))); s.setAlias('B%d' % r, al)
    r = 6 + n1; T('A%d' % r, 'Soie : hauteur de la pyramide'); s.set('C%d' % r, '0'); T('D%d' % r, 'mm'); T('E%d' % r, 'à vérifier'); T('F%d' % r, 'Automatique : la moitié du côté, donc quatre pans à 45° et un profil en triangle rectangle')
    s.set('B%d' % r, '=C%d > 0 ? C%d : soie_cote / 2' % (r, r)); s.setAlias('B%d' % r, 'soie_pyr')
    for c, t in zip('ABCDEF', ('Réglages communs à toutes les largeurs', 'Valeur', '', 'Unité', 'Statut', 'Source / remarque')): T(c + '20', t)
    for k, (al, lib, val, u, st, src) in enumerate(COMMUNS):
        r = 21 + k; T('A%d' % r, lib); s.set('B%d' % r, repr(val)); s.setAlias('B%d' % r, al); T('D%d' % r, u); T('E%d' % r, st); T('F%d' % r, src)
    r = 34
    T('A%d' % r, 'Contrôles'); T('B%d' % r, 'Résultat')
    T('A35', 'La soie passe dans la virole'); s.set('B35', '=sqrt(2) * (soie_cote + max(soie_jeu; 0)) < virole_d_av - 2 * virole_ep ? <<OK>> : <<soie trop large pour la virole>>')
    T('A36', 'Bois restant au bout de la soie'); s.set('B36', '=min(long_totale - soie_carre - soie_pyr - soie_fond - 25; soie_carre - 10) > 0 ? <<OK>> : <<longueur de soie à revoir>>')
    T('A37', 'Ventre plus gros que les extrémités'); s.set('B37', '=min(bois_d_max - bois_d_av; bois_d_max - bois_d_talon) > 0 ? <<OK>> : <<Ø au ventre à augmenter>>')
    T('C35', 'Après une cote modifiée, lancer la macro « Habiller_manche » pour refaire la texture ; en attendant, le bois s\'affiche uni.')
    h = L0 - 1
    T('A%d' % (h - 1), 'TABLEAU DES 13 LARGEURS (mm) : ces valeurs se modifient ; entre deux lignes, le modèle interpole')
    T('A%d' % h, 'Largeur'); T('B%d' % h, 'Nom japonais')
    for k, (al, lib, *_ ) in enumerate(COTES): T('%s%d' % (COL[2 + k], h), lib)
    cs = COL[2 + len(COTES)]; T('%s%d' % (cs, h), 'Statut de la ligne'); T('%s%d' % (cp, h), 'Poids (calcul)')
    for i, w in enumerate(LARGEURS):
        r = L0 + i; s.set('A%d' % r, str(w)); T('B%d' % r, SUN[i]); T('%s%d' % (cs, r), STATUT[i])
        for k, c in enumerate(COTES): s.set('%s%d' % (COL[2 + k], r), repr(float(c[2][i])))
        g = '1' if i == 0 else '(largeur - A%d) / (A%d - A%d)' % (r - 1, r, r - 1)
        d = '1' if i == n - 1 else '(A%d - largeur) / (A%d - A%d)' % (r + 1, r + 1, r)
        s.set('%s%d' % (cp, r), '=max(0; min(1; %s; %s))' % (g, d))
    return s


def calculs(doc):
    s = doc.addObject('Spreadsheet::Sheet', 'Calculs'); s.Label = 'Calculs (automatique)'
    s.set('A1', "'Valeurs déduites des cotes : ne pas modifier")
    P = [('r_tenon_av', 'Cotes.virole_d_av / 2 - Cotes.virole_ep + (r_tenon_ar - Cotes.virole_d_av / 2 + Cotes.virole_ep) * Cotes.retrait / Cotes.virole_long', 'rayon du tenon à l\'avant'),
         ('r_tenon_ar', 'Cotes.virole_d_ar / 2 - Cotes.virole_bord', 'rayon du tenon au bord arrière de la virole, départ du congé'),
         ('x_bois', 'Cotes.virole_long + max(Cotes.arc_epaul; Cotes.bois_d_av / 2 - r_tenon_ar)', 'arête du congé, début du galbe'),
         ('x_frette', 'Cotes.long_totale - Cotes.depasse - Cotes.frette_h', 'bord de la frette côté bois'),
         ('x_ventre', 'x_bois + (x_frette - x_bois) * min(max(Cotes.ventre_pos; 0.05); 0.95)', 'plan du ventre'),
         ('r_max', 'max(Cotes.bois_d_max; max(Cotes.bois_d_av; Cotes.bois_d_talon) + 0.1) / 2', 'rayon au ventre'),
         ('x_haut', 'Cotes.long_totale - Cotes.depasse', 'bord de la frette côté bout'),
         ('soie_long', 'Cotes.soie_carre + Cotes.soie_pyr', 'soie : longueur totale'),
         ('log_cote', 'Cotes.soie_cote + Cotes.soie_jeu', 'logement : côté du carré'),
         ('log_droite', 'Cotes.soie_carre + Cotes.soie_fond', 'logement : pied de la pyramide'),
         ('log_bout', 'soie_long + Cotes.soie_fond', 'logement : pointe'),
         ('pente', 'atan((r_tenon_ar - r_tenon_av) / (Cotes.virole_long - Cotes.retrait))', 'pente du tenon'),
         ('r_arc', '((x_bois - Cotes.virole_long)^2 + (Cotes.bois_d_av / 2 - r_tenon_ar)^2) / (2 * ((Cotes.bois_d_av / 2 - r_tenon_ar) * cos(pente) - (x_bois - Cotes.virole_long) * sin(pente)))', 'rayon du congé de l\'épaulement'),
         ('x_rang', 'x_haut - 0.45 * Cotes.frette_h', 'limite entre les deux rangs de facettes'),
         ('pas_fac', '360 / Cotes.facettes', 'angle d\'une facette (°)'),
         ('empreinte', ' + '.join('%.4f * Cotes.%s' % ((k * .618034) % 1 + .13, a) for k, a in enumerate(EMPREINTE, 1)), 'empreinte des cotes du bois (compare la texture au modèle)'),
         ('emp_std', ' + '.join('(Reglages.Largeur == %d ? E%d : 0)' % (i, 2 + i) for i in range(len(LARGEURS))), 'empreinte de la largeur choisie, cotes d\'origine'),
         ('emp_perso', None, 'empreinte de la dernière texture sur mesure (écrite par la macro « Habiller_manche »)'),
         ('num_peau', 'abs(empreinte - emp_std) < 0.00001 ? Reglages.Largeur : 13', 'texture à poser : 0 à 12 = largeurs standard, 13 = sur mesure'),
         ('peau_ok', 'num_peau < 13 ? 1 : (abs(empreinte - emp_perso) < 0.00001 ? 1 : 0)', '1 = la texture correspond aux cotes')]
    s.set('D1', "'Largeur"); s.set('E1', "'Empreinte d\'origine")
    for i, w in enumerate(LARGEURS): s.set('D%d' % (2 + i), str(w)); s.set('E%d' % (2 + i), '0')
    for i, (al, ex, com) in enumerate(P):
        r = 2 + i; s.set('A%d' % r, "'" + com); s.set('B%d' % r, '=' + ex if ex else '0'); s.setAlias('B%d' % r, al)
    return s


def vue(doc):
    s = doc.addObject('Spreadsheet::Sheet', 'Vue'); s.Label = 'Calculs d\'affichage (automatique)'
    s.set('A1', "'Valeurs déduites de « Affichage » : ne pas modifier")
    P = [('ecl', 'Affichage.Eclatement / 100', 'part de la vue éclatée'), ('dx_virole', '-ecl * (Cotes.virole_long + 14)', 'recul de la virole'),
         ('dx_soie', '-ecl * (Cotes.virole_long + 14 + Calculs.soie_long + 6)', 'recul de la soie'), ('dx_frette', 'ecl * (Cotes.frette_h + 16)', 'recul de la frette'),
         ('peau', 'Affichage.Rendu == 0 ? Calculs.peau_ok : 0', '1 = bois texturé, 0 = solide uni'), ('bois', '1 - peau', 'solide visible'),
         ('tag', 'Affichage.Essence == 0 ? peau : 0', 'texture cassia du Siam visible'), ('che', 'Affichage.Essence == 1 ? peau : 0', 'texture chêne visible')]
    for i, (al, ex, com) in enumerate(P):
        r = 2 + i; s.set('A%d' % r, "'" + com); s.set('B%d' % r, '=' + ex); s.setAlias('B%d' % r, al)
    return s


class Esq:
    """petite aide : esquisse dont chaque cote nommée est liée à une expression"""
    def __init__(self, doc, corps, nom, label, plan, decal=None, rot=None):
        self.s = s = corps.newObject('Sketcher::SketchObject', nom); s.Label = label
        s.AttachmentSupport = [(plan, '')]; s.MapMode = 'FlatFace'
        if decal: s.setExpression('.AttachmentOffset.Base.z', decal)
    def poly(self, pts, ferme=True):
        n = len(pts); ids = []
        for i in range(n if ferme else n - 1):
            ids.append(self.s.addGeometry(Part.LineSegment(V(*pts[i], 0), V(*pts[(i + 1) % n], 0)), False))
        for i in range(len(ids) - (0 if ferme else 1)): self.s.addConstraint(Sketcher.Constraint('Coincident', ids[i], 2, ids[(i + 1) % len(ids)], 1))
        return ids
    def c(self, *a): return self.s.addConstraint(Sketcher.Constraint(*a))
    def cote(self, typ, args, nom, expr, val):
        k = self.s.addConstraint(Sketcher.Constraint(typ, *args, val)); self.s.renameConstraint(k, nom); self.s.setExpression('Constraints.' + nom, expr); return k


def corps(doc, part, nom, label):
    b = doc.addObject('PartDesign::Body', nom); b.Label = label; part.addObject(b); return b


def plan(b, role): return [o for o in b.Origin.OriginFeatures if o.Role == role][0]


def revolution(b, esq, nom, label, soustraire=False):
    r = b.newObject('PartDesign::Groove' if soustraire else 'PartDesign::Revolution', nom); r.Label = label; r.Profile = esq
    r.ReferenceAxis = (esq, ['H_Axis']); r.Angle = 360.0; esq.Visibility = False; return r


def bois(doc, part):
    b = corps(doc, part, 'Bois', 'Manche en bois (柄)'); C = 'Cotes.'; K = 'Calculs.'
    e = Esq(doc, b, 'Esq_profil_bois', 'Profil du bois', plan(b, 'XY_Plane')); s = e.s
    x0, Lv, L = 1., 20.5, 115.; r0, r1, r3, rm, rt = 5.9, 8.9, 10.25, 10.5, 9.75; xb, xm, xf = 22., 46., 103.
    g = e.poly([(x0, 0), (x0, r0), (Lv, r1)], False)
    def arc(p, q, cx):      # arc passant par p et q, centre sur la verticale x = cx (q ou p au sommet)
        (x, r), rr = (p if abs(p[0] - cx) > 1e-6 else q), rm; d = abs(x - cx); h = rr - r; R = (d * d + h * h) / (2 * h)
        c = V(cx, rr - R, 0); a = [math.atan2(t[1] - c.y, t[0] - c.x) for t in (q, p)]
        return Part.ArcOfCircle(Part.Circle(c, V(0, 0, 1), R), min(a), max(a))
    a1 = s.addGeometry(arc((xb, r3), (xm, rm), xm), False)      # extrémité 2 = côté épaulement, 1 = ventre
    a2 = s.addGeometry(arc((xm, rm), (xf, rt), xm), False)      # 2 = ventre, 1 = frette
    # congé creux de l'épaulement : il prolonge la pente du tenon, sans marche, et remonte jusqu'à une arête vive sur le fût
    t = math.atan2(r1 - r0, Lv - x0); a, h = xb - Lv, r3 - r1; R0 = (a * a + h * h) / (2 * (h * math.cos(t) - a * math.sin(t))); c = V(Lv - R0 * math.sin(t), r1 + R0 * math.cos(t), 0)
    a0 = s.addGeometry(Part.ArcOfCircle(Part.Circle(c, V(0, 0, 1), R0), math.atan2(r1 - c.y, Lv - c.x), math.atan2(r3 - c.y, xb - c.x)), False)      # 1 = tenon, 2 = fût
    l1 = s.addGeometry(Part.LineSegment(V(xf, rt, 0), V(L, rt, 0)), False)
    l2 = s.addGeometry(Part.LineSegment(V(L, rt, 0), V(L, 0, 0)), False)      # bout à angle vif
    l3 = s.addGeometry(Part.LineSegment(V(L, 0, 0), V(x0, 0, 0)), False)
    for x in (('Tangent', g[1], 2, a0, 1), ('Coincident', a0, 2, a1, 2), ('Coincident', a1, 1, a2, 2), ('Coincident', a2, 1, l1, 1), ('Coincident', l1, 2, l2, 1), ('Coincident', l2, 2, l3, 1), ('Coincident', l3, 2, g[0], 1)): e.c(*x)
    e.c('Vertical', g[0]); e.c('Horizontal', l1); e.c('Vertical', l2); e.c('PointOnObject', l3, 1, -1); e.c('PointOnObject', l3, 2, -1)
    e.c('Vertical', a1, 3, a1, 1); e.c('Vertical', a2, 3, a2, 2)      # centres à l'aplomb du ventre : galbe continu
    e.cote('DistanceX', (-1, 1, g[0], 1), 'retrait', C + 'retrait', x0); e.cote('DistanceY', (-1, 1, g[0], 2), 'tenon_av', K + 'r_tenon_av', r0)
    e.cote('DistanceX', (-1, 1, g[1], 2), 'virole', C + 'virole_long', Lv); e.cote('DistanceY', (-1, 1, g[1], 2), 'tenon_ar', K + 'r_tenon_ar', r1)
    e.cote('DistanceX', (-1, 1, a1, 2), 'x_bois', K + 'x_bois', xb); e.cote('DistanceY', (-1, 1, a1, 2), 'r_bois_av', C + 'bois_d_av / 2', r3)
    e.cote('DistanceX', (-1, 1, a1, 1), 'x_ventre', K + 'x_ventre', xm); e.cote('DistanceY', (-1, 1, a1, 1), 'r_ventre', K + 'r_max', rm)
    e.cote('DistanceX', (-1, 1, l1, 1), 'x_frette', K + 'x_frette', xf); e.cote('DistanceY', (-1, 1, l1, 1), 'r_talon', C + 'bois_d_talon / 2', rt)
    e.cote('DistanceX', (-1, 1, l3, 1), 'longueur', C + 'long_totale', L)
    revolution(b, s, 'Tournage', 'Tournage du manche')
    # logement de la soie : carré de section constante, puis pyramide à quatre pans
    c1 = carre(doc, b, 'Esq_logement', 'Logement : carré', C + 'retrait', K + 'log_cote', 7.4)
    k = b.newObject('PartDesign::Pocket', 'Logement_carre'); k.Label = 'Logement de la soie : carré de section constante'; k.Profile = c1; k.Reversed = True; k.Type = 'Length'; k.Length = 24.5; k.setExpression('Length', K + 'log_droite - ' + C + 'retrait')
    c2 = carre(doc, b, 'Esq_logement_pied', 'Logement : pied de la pyramide', K + 'log_droite', K + 'log_cote', 7.4); pt = pointe(doc, b, 'Esq_logement_bout', 'Logement : pointe', K + 'log_bout')
    p = b.newObject('PartDesign::SubtractiveLoft', 'Logement_pyramide'); p.Label = 'Logement de la soie : pyramide'; p.Profile = c2; p.Sections = [(pt, ['Vertex1'])]; p.Ruled = True
    for o in (c1, c2, pt): o.Visibility = False
    b.Tip = p; return b


def carre(doc, b, nom, label, x, cote, val):
    """carré centré sur l'axe, faces parallèles et perpendiculaires au plat de la lame"""
    e = Esq(doc, b, nom, label, plan(b, 'YZ_Plane'), decal=x); h = val / 2
    g = e.poly([(-h, -h), (h, -h), (h, h), (-h, h)])
    e.c('Horizontal', g[0]); e.c('Horizontal', g[2]); e.c('Vertical', g[1]); e.c('Vertical', g[3]); e.c('Symmetric', g[0], 1, g[1], 2, -1, 1)
    e.c('Equal', g[0], g[1]); e.cote('DistanceX', (g[0], 1, g[0], 2), 'cote', cote, val); return e.s


def pointe(doc, b, nom, label, x):
    e = Esq(doc, b, nom, label, plan(b, 'YZ_Plane'), decal=x); k = e.s.addGeometry(Part.Point(V(0, 0, 0)), False); e.c('Coincident', k, 1, -1, 1); return e.s


def virole(doc, part):
    b = corps(doc, part, 'Virole', 'Virole (口金)'); C = 'Cotes.'
    e = Esq(doc, b, 'Esq_virole', 'Profil de la virole', plan(b, 'XY_Plane'))
    g = e.poly([(0, 5.75), (0, 6.75), (20.5, 9.), (20.5, 8.9)]); e.c('Vertical', g[0]); e.c('Vertical', g[2]); e.c('PointOnObject', g[0], 1, -2)
    e.cote('DistanceY', (-1, 1, g[0], 2), 'r_avant', C + 'virole_d_av / 2', 6.75); e.cote('DistanceY', (-1, 1, g[1], 2), 'r_arriere', C + 'virole_d_ar / 2', 9.)
    e.cote('DistanceY', (g[0], 1, g[0], 2), 'ep_avant', C + 'virole_ep', 1.); e.cote('DistanceY', (g[2], 2, g[2], 1), 'ep_arriere', C + 'virole_bord', .1)
    e.cote('DistanceX', (-1, 1, g[1], 2), 'longueur', C + 'virole_long', 20.5)
    revolution(b, e.s, 'Tournage_virole', 'Virole tournée'); b.setExpression('.Placement.Base.x', 'Vue.dx_virole'); return b


def frette(doc, part):
    b = corps(doc, part, 'Frette', 'Frette martelée (桂)'); C = 'Cotes.'; K = 'Calculs.'
    # anneau : alésage au Ø du bois, extérieur laissé en surcote, lèvre lisse côté bois et arête cassée côté bout
    e = Esq(doc, b, 'Esq_frette', 'Profil de la frette', plan(b, 'XY_Plane'))
    x0, x1, ri, re = 103., 113., 9.75, 12.
    g = e.poly([(x0, ri), (x0, re - 1.35), (x0 + 1.4, re + .12), (x1 - .5, re + .12), (x1, re - .95), (x1, ri)])
    e.c('Vertical', g[0]); e.c('Horizontal', g[2]); e.c('Vertical', g[4]); e.c('Horizontal', g[5])
    e.cote('DistanceX', (-1, 1, g[0], 1), 'x_bas', K + 'x_frette', x0); e.cote('DistanceX', (-1, 1, g[4], 1), 'x_haut', K + 'x_haut', x1)
    e.cote('DistanceY', (-1, 1, g[0], 1), 'alesage', C + 'bois_d_talon / 2', ri)
    e.cote('DistanceY', (-1, 1, g[2], 1), 'surcote', C + 'frette_d / 2 / cos(180 / %sfacettes) + 0.02' % C, re + .12)
    e.cote('DistanceY', (-1, 1, g[0], 2), 'levre', 'max(%sfrette_d / 2 - %sfrette_bas / 2 - 0.35; %sbois_d_talon / 2 + 0.45)' % (C, C, C), re - 1.35)
    e.cote('DistanceX', (g[1], 1, g[1], 2), 'levre_h', '0.14 * %sfrette_h' % C, 1.4)
    e.cote('DistanceY', (-1, 1, g[4], 1), 'bout', '%sfrette_d / 2 - %sfrette_haut / 2 - 0.3' % (C, C), re - .95); e.cote('DistanceX', (g[3], 1, g[3], 2), 'bout_h', '0.05 * %sfrette_h' % C, .5)
    revolution(b, e.s, 'Anneau', 'Anneau')
    # deux rangs de facettes en quinconce : une facette, répétée autour de l'axe
    haut = facette(doc, b, 'A', 'côté bout', 0, C + 'frette_haut', K + 'x_haut', +1)
    bas = facette(doc, b, 'B', 'côté bois', K + 'pas_fac / 2', C + 'frette_bas', K + 'x_frette', -1)
    b.Tip = bas; b.setExpression('.Placement.Base.x', 'Vue.dx_frette'); return b


def facette(doc, b, code, cote_txt, angle, retrait, x_bord, sens):
    """plan incliné : rayon frette_d/2 à la limite des rangs, réduit de « retrait »/2 au bord ; prolongé au-delà"""
    e = Esq(doc, b, 'Esq_facette_' + code, 'Facette %s' % cote_txt, plan(b, 'XY_Plane')); s = e.s
    if angle: s.setExpression('.AttachmentOffset.Rotation.Angle', angle)
    s.AttachmentOffset = App.Placement(V(0, 0, 0), App.Rotation(V(1, 0, 0), 10.0 if angle else 0.0))
    if angle: s.setExpression('.AttachmentOffset.Rotation.Angle', angle)
    xr, xb, rr = 108.5, 113. if sens > 0 else 103., 12.; rb = rr - .7
    # triangle au-dessus de la droite (xr, rr)-(xb, rb), prolongée des deux côtés
    dx = (xb - xr); pe = (rb - rr) / dx; xa, xc = xr - sens * 12, xb + sens * 4; y = lambda x: rr + pe * (x - xr)
    g = e.poly([(xa, y(xa)), (xc, y(xc)), (xc, rr + 8), (xa, rr + 8)])
    e.c('Vertical', g[1]); e.c('Horizontal', g[2]); e.c('Vertical', g[3])
    p1 = s.addGeometry(Part.Point(V(xr, rr, 0)), True); p2 = s.addGeometry(Part.Point(V(xb, rb, 0)), True)
    e.c('PointOnObject', p1, 1, g[0]); e.c('PointOnObject', p2, 1, g[0])
    e.cote('DistanceX', (-1, 1, p1, 1), 'x_rang', 'Calculs.x_rang', xr); e.cote('DistanceY', (-1, 1, p1, 1), 'r_rang', 'Cotes.frette_d / 2', rr)
    e.cote('DistanceX', (-1, 1, p2, 1), 'x_bord', x_bord, xb); e.cote('DistanceY', (-1, 1, p2, 1), 'r_bord', '(Cotes.frette_d - %s) / 2' % retrait, rb)
    if sens > 0: e.cote('DistanceX', (g[0], 1, p1, 1), 'avant', '12', 12.); e.cote('DistanceX', (p2, 1, g[0], 2), 'apres', '4', 4.)
    else: e.cote('DistanceX', (p1, 1, g[0], 1), 'avant', '12', 12.); e.cote('DistanceX', (g[0], 2, p2, 1), 'apres', '4', 4.)
    e.cote('DistanceY', (p1, 1, g[2], 1), 'dessus', '8', 8.)
    base = b.Tip; k = b.newObject('PartDesign::Pocket', 'Facette_' + code); k.BaseFeature = base; k.Label = 'Facette %s' % cote_txt; k.Profile = s; k.Type = 'Length'; k.Length = 40; k.SideType = 'Symmetric'; s.Visibility = False
    r = b.newObject('PartDesign::PolarPattern', 'Rang_' + code); r.Label = 'Rang de facettes %s' % cote_txt; r.Originals = [k]; r.Axis = (plan(b, 'X_Axis'), ['']); r.Angle = 360.; r.Occurrences = 18; r.setExpression('Occurrences', 'Cotes.facettes')
    b.Tip = r; return r


def soie(doc, part):
    b = corps(doc, part, 'Soie', 'Soie du ciseau (中子), pour contrôle'); C = 'Cotes.'; K = 'Calculs.'
    e = Esq(doc, b, 'Esq_collet', 'Amorce du col', plan(b, 'XY_Plane'))
    g = e.poly([(-14, 0), (-14, 5.4), (0, 6.75), (0, 0)]); e.c('Vertical', g[0]); e.c('Vertical', g[2]); e.c('Horizontal', g[3]); e.c('Coincident', g[2], 2, -1, 1)
    e.cote('DistanceX', (g[0], 1, -1, 1), 'long', '14', 14.); e.cote('DistanceY', (-1, 1, g[1], 2), 'r_collet', C + 'virole_d_av / 2', 6.75); e.cote('DistanceY', (g[0], 1, g[0], 2), 'r_col', '0.40 * %svirole_d_av' % C, 5.4)
    revolution(b, e.s, 'Collet', 'Collet et amorce du col')
    c1 = carre(doc, b, 'Esq_soie', 'Soie : carré', '0', C + 'soie_cote', 7.4)
    l = b.newObject('PartDesign::Pad', 'Soie_carree'); l.Label = 'Soie : carré de section constante'; l.Profile = c1; l.Type = 'Length'; l.Length = 24.5; l.setExpression('Length', C + 'soie_carre')
    c2 = carre(doc, b, 'Esq_soie_pied', 'Soie : pied de la pyramide', C + 'soie_carre', C + 'soie_cote', 7.4); pt = pointe(doc, b, 'Esq_soie_bout', 'Soie : pointe', K + 'soie_long')
    p = b.newObject('PartDesign::AdditiveLoft', 'Soie_pyramide'); p.Label = 'Soie : pyramide'; p.Profile = c2; p.Sections = [(pt, ['Vertex1'])]; p.Ruled = True
    for o in (c1, c2, pt): o.Visibility = False
    b.Tip = p; b.setExpression('.Placement.Base.x', 'Vue.dx_soie'); return b


def reglages(doc):
    v = doc.addObject('App::VarSet', 'Reglages'); v.Label = 'Réglages'
    v.addProperty('App::PropertyEnumeration', 'Largeur', 'Manche', 'Largeur de lame du ciseau : règle toutes les cotes du manche')
    v.Largeur = ['%d mm (%s)' % (w, s) for w, s in zip(LARGEURS, SUN)] + ['Autre (Largeur libre)']; v.Largeur = '24 mm (8分)'
    v.addProperty('App::PropertyLength', 'Largeur_libre', 'Manche', 'Utilisée quand « Largeur » vaut « Autre » ; interpolée entre 3 et 54 mm'); v.Largeur_libre = 42
    v.addProperty('App::PropertyEnumeration', 'Definition', 'Texture', 'Ultra : images de 8192 x 8192 points. Légère : quatre fois moins de points par côté'); v.Definition = ['Ultra (8K)', 'Légère (2K)']; v.Definition = 'Ultra (8K)'
    a = doc.addObject('App::VarSet', 'Affichage'); a.Label = 'Affichage'
    a.addProperty('App::PropertyEnumeration', 'Essence', 'Bois', 'Texture posée sur le bois'); a.Essence = ['Cassia du Siam (鉄刀木)', 'Chêne clair']; a.Essence = 'Cassia du Siam (鉄刀木)'
    a.addProperty('App::PropertyEnumeration', 'Rendu', 'Bois', 'Automatique : la texture se masque si elle ne correspond plus aux cotes'); a.Rendu = ['Automatique', 'Solides seuls']; a.Rendu = 'Automatique'
    a.addProperty('App::PropertyString', 'Etat_texture', 'Bois', 'Indique si la texture correspond aux cotes du moment')
    a.setEditorMode('Etat_texture', 1)
    a.addProperty('App::PropertyIntegerConstraint', 'Eclatement', 'Vue', '0 = assemblé, 100 = éclaté'); a.Eclatement = (0, 0, 100, 10)
    a.addProperty('App::PropertyBool', 'Montrer_la_soie', 'Vue', 'Montre la soie du ciseau (elle n\'est pas comprise dans le manche)'); a.Montrer_la_soie = False
    return v


def peaux(doc, part, textures):
    """une peau texturée par essence ; le fichier affiché suit la largeur, la définition et l'empreinte des cotes"""
    c = doc.Calculs; largeur = doc.Reglages.Largeur
    for i, w in enumerate(LARGEURS):
        doc.Reglages.Largeur = i; doc.recompute(); H['ecrire_peaux'](doc, i, '%d mm' % w); c.set('E%d' % (2 + i), repr(float(c.empreinte)))
    doc.Reglages.Largeur = len(LARGEURS); doc.recompute(); H['ecrire_peaux'](doc, 13, 'sur mesure'); c.set('emp_perso', repr(float(c.empreinte)))
    doc.Reglages.Largeur = largeur; doc.recompute()
    for code, essence, nom in H['ESSENCES']:
        g = doc.addObject('App::Part', 'Habit_' + code); g.Label = 'Texture : ' + nom; part.addObject(g)
        o = doc.addObject('App::VRMLObject', 'Peau_' + code); o.Label = 'Peau texturée : ' + nom; g.addObject(o); rep = os.path.join(doc.TransientDir, o.Name)
        for q, suf in H['QUALITES']:
            for im in H['IMAGES']: shutil.copy(os.path.join(textures, '%s_%s%s' % (essence, im, suf)), rep)
        o.VrmlFile = os.path.join(rep, 'u%d.iv' % int(c.num_peau)); o.Urls = [os.path.join(rep, f) for f in sorted(os.listdir(rep), key=lambda f: (f.endswith('.iv'), f))]
        o.setExpression('VrmlFile', 'Reglages._self.Document.TransientDir + <</%s/>> + (Reglages.Definition == 0 ? <<u>> : <<l>>) + str(Calculs.num_peau) + <<.iv>>' % o.Name)
        g.setExpression('Visibility', 'Vue.tag' if code == 'T' else 'Vue.che')
    doc.Bois.setExpression('Visibility', 'Vue.bois'); doc.Soie.setExpression('Visibility', 'Affichage.Montrer_la_soie')
    doc.Affichage.setExpression('Etat_texture', 'Calculs.peau_ok == 1 ? <<à jour>> : <<à refaire : lancer la macro Habiller_manche>>')
    doc.recompute()


NOTICE = '''MANCHE DE NOMI, FORME OUCHI (大内)

1. « Réglages » > Largeur : choisir une des 13 largeurs (3 à 54 mm). « Autre » prend la valeur de Largeur libre.
2. « Affichage » > Essence : cassia du Siam (鉄刀木) ou chêne clair. Eclatement de 0 à 100, Montrer la soie, Rendu « Solides seuls ».
3. Feuille « Cotes » : la colonne « Ma valeur » remplace la cote du tableau ; 0 y revient. Les réglages communs sont dessous.
4. La texture suit les 13 largeurs toute seule. Après une cote modifiée ou une largeur libre, lancer la macro
   « Habiller_manche » (copie dans l'arbre) ; en attendant, le bois s'affiche en couleur unie.
5. Si l'affichage est lent : « Réglages » > Definition > Légère (2K).

La soie du ciseau n'a pas pu être mesurée chez Ouchi : relever celle du ciseau avant de percer, puis reporter ses cotes.
'''


def textes(doc):
    n = doc.addObject('App::TextDocument', 'Mode_d_emploi'); n.Label = "Mode d'emploi"; n.Text = NOTICE
    m = doc.addObject('App::TextDocument', 'Macro_Habiller'); m.Label = 'Macro Habiller_manche (copie)'; m.Text = open(os.path.join(RACINE, 'Habiller_manche.FCMacro'), encoding='utf-8').read()


def construire(nom='Manche_Nomi_Ouchi', textures=None):
    """textures = dossier des images ; None = modèle sans habillage"""
    doc = App.newDocument(nom); doc.Label = nom
    doc.License = 'Creative Commons Attribution-ShareAlike 4.0'; doc.LicenseURL = 'https://creativecommons.org/licenses/by-sa/4.0/'
    reglages(doc); feuille(doc); calculs(doc); vue(doc); doc.recompute()
    p = doc.addObject('App::Part', 'Manche'); p.Label = 'Manche de nomi (大内)'
    bois(doc, p); virole(doc, p); frette(doc, p); soie(doc, p); doc.recompute()
    if textures: peaux(doc, p, textures)
    textes(doc); doc.recompute(); return doc


# ---------------------------------------------------------------- présentation (interface graphique seulement)
METAUX = {'Virole': ((.205, .220, .260), (.66, .70, .78), .55), 'Frette': ((.150, .153, .162), (.52, .53, .56), .26), 'Soie': ((.42, .43, .45), (.75, .75, .78), .60), 'Bois': ((.46, .31, .18), (.18, .16, .14), .25)}


def orientation(devers, hauteur):
    """caméra tournée vers l'axe du manche : devers = angle vers le bout, hauteur = angle au-dessus de l'horizon"""
    a, h = math.radians(devers), math.radians(hauteur); d = V(math.sin(a) * math.cos(h), -math.cos(a) * math.cos(h), math.sin(h)); x = V(0, 0, 1).cross(d); x.normalize()
    return App.Rotation(x, d.cross(x), d, 'ZXY')


def cadrer(v, devers, hauteur, zoom=1.45):
    v.setCameraOrientation(orientation(devers, hauteur)); v.fitAll()
    v.setCamera(re.sub(r'(\n\s*height\s+)([-+.\deE]+)', lambda m: m.group(1) + '%.4f' % (float(m.group(2)) / zoom), v.getCamera()))


def finir(doc):
    import FreeCADGui as Gui
    for nom, (rvb, spec, bril) in METAUX.items():
        b = doc.getObject(nom); m = App.Material(DiffuseColor=rvb, AmbientColor=tuple(.4 * c for c in rvb), SpecularColor=spec, Shininess=bril)
        for o in [b] + list(b.Group):
            g = o.ViewObject
            if hasattr(g, 'ShapeAppearance'): g.ShapeAppearance = (m,)
            if o.TypeId != 'Sketcher::SketchObject' and 'Shaded' in g.listDisplayModes(): g.DisplayMode = 'Shaded'
    for o in doc.Objects:
        if o.TypeId == 'App::Origin' or o.TypeId == 'Sketcher::SketchObject': o.ViewObject.Visibility = False
    s = doc.Cotes; n = len(COTES)
    s.setColumnWidth('A', 330); s.setColumnWidth('B', 170); s.setColumnWidth('C', 160); s.setColumnWidth('D', 120); s.setColumnWidth('E', 120)
    for k in range(5, n + 4): s.setColumnWidth(COL[k], 120)
    der = COL[n + 3]
    for r in ['A5:%s5' % der, 'A20:%s20' % der, 'A34:%s34' % der, 'A%d:%s%d' % (L0 - 1, der, L0 - 1)]: s.setBackground(r, (.23, .17, .12)); s.setForeground(r, (1., 1., 1.)); s.setStyle(r, 'bold')
    for r in ['A1', 'A3:C3', 'A%d' % (L0 - 2)]: s.setStyle(r, 'bold')
    for r in ['C6:C%d' % (6 + n), 'B21:B%d' % (20 + len(COMMUNS)), 'C%d:%s%d' % (L0, COL[1 + n], L0 + len(LARGEURS) - 1)]: s.setBackground(r, (1., .97, .84))      # cases à remplir
    for r in list(range(6, 7 + n)) + list(range(21, 21 + len(COMMUNS))): s.mergeCells('F%d:%s%d' % (r, der, r))
    s.mergeCells('A1:%s1' % der); s.mergeCells('A%d:%s%d' % (L0 - 2, der, L0 - 2))
    for f in (doc.Calculs, doc.Vue): f.setColumnWidth('A', 430); f.setColumnWidth('B', 120); f.setStyle('A1', 'bold')
    doc.recompute(); g = Gui.getDocument(doc.Name); g.ActiveView.setCameraType('Orthographic'); cadrer(g.ActiveView, 18, 38)


def exporter_step(doc, dossier):
    """un fichier STEP par largeur : trois solides nommés (bois, virole, frette), assemblés"""
    import Import
    os.makedirs(dossier, exist_ok=True); garde = doc.Reglages.Largeur, doc.Affichage.Eclatement; doc.Affichage.Eclatement = 0; fichiers = []
    for i, w in enumerate(LARGEURS):
        doc.Reglages.Largeur = i; doc.recompute(); t = App.newDocument('Manche_nomi_%02d_mm' % w, hidden=True, temp=True); obj = []
        for nom, lib in (('Bois', 'Manche_bois'), ('Virole', 'Virole'), ('Frette', 'Frette')):
            o = t.addObject('Part::Feature', lib); o.Shape = doc.getObject(nom).Shape; obj.append(o)
        f = os.path.join(dossier, 'Manche_nomi_%02d_mm.step' % w); Import.export(obj, f); App.closeDocument(t.Name); fichiers.append(f)
    doc.Reglages.Largeur, doc.Affichage.Eclatement = garde; doc.recompute(); return fichiers


if __name__ == '__main__' and App.GuiUp:
    images = os.path.join(RACINE, 'textures')
    if not os.path.exists(os.path.join(images, 'tagayasan_fil.jpg')): raise RuntimeError('Images absentes : lancer d\'abord textures/generer_textures.py')
    doc = construire(textures=images); finir(doc); doc.saveAs(os.path.join(RACINE, 'Manche_Nomi_Ouchi_reconstruit.FCStd'))
