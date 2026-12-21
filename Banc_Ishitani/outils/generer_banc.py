# -*- coding: utf-8 -*-
"""
Générateur paramétrique du BANC en merisier (ISHITANI FURNITURE, « Making a Bench for Hexagonal Legs Dining Table -
mitered dovetail joint », vidéo oFg3L0h7HyU).

NIVEAU DE CONFIANCE (à lire) :
  * la vidéo ne donne AUCUNE cote : toutes les dimensions sont ESTIMÉES (±15 %) à partir des proportions visibles
    et recalables en changeant UNE seule cote réelle (L_banc, H_banc, ou e_assise) dans le tableur « Params » ;
  * la structure est déduite des images : une assise, deux pieds (planches collées, bas découpé en arc),
    une traverse sous l'assise, des queues d'aronde SUR ONGLET aux deux angles assise/pied ;
  * l'intérieur de l'assemblage n'est pas visible : le dessin des queues (nombre, pente, sens du verrouillage)
    est une INTERPRÉTATION, signalée comme telle dans le rapport.

Utilisation (FreeCAD GUI ou freecadcmd) :
    exec(open('/home/vincent/Menuiserie/Banc_Ishitani/outils/generer_banc.py', encoding='utf-8').read())
    doc = build('Banc_Ishitani')

Repère : X = longueur (0 = extrémité gauche), Y = profondeur (0 = FACE AVANT, W = arrière), Z = hauteur (0 = sol).
Unités : mm.

Assemblage d'angle (par extrémité) = QUEUES D'ARONDE TRAVERSANTES SUR ONGLET :
  - zone d'assemblage = x dans [0 ; e_pied] (pied gauche), z dans [H-e_assise ; H] ;
  - le pied porte n_queues queues (trapèzes dans le plan (y,z), extrudés dans l'épaisseur du pied) ;
    l'assise porte les n_queues+1 broches complémentaires, TOUTES IDENTIQUES (même trapèze) : leur bout d'about affleure
    la face extérieure du pied (les marques foncées vues sur la vidéo : 5 marques = 4 queues + 5 broches) ;
  - PRÉCISION DE VINCENT (29/10/2026) : les éléments les plus externes sont des éléments normaux, de mêmes dimensions que
    les autres, avec la coupe d'onglet juste à côté. La broche de rive est donc identique aux autres et collée à l'onglet.
    CORRECTION du 29/10/2026 (12:58) : l'onglet va JUSQU'À LA QUEUE, sans languette ni fente. Le pas p_queue est calculé pour que
    la broche de rive touche la marge d'onglet là où elle est la plus large ; comme son flanc extérieur est incliné, la zone
    d'onglet n'est donc pas limitée par le plan vertical y = marge_onglet mais par ce FLANC : la diagonale à 45° est prolongée
    jusqu'au flanc de la broche de rive (prolongement de 0 à languette_rive = 4 mm selon le niveau). Le paramètre
    onglet_a_la_queue = 0 redonne la version précédente (onglet arrêté au plan y = marge, avec une languette de bois du pied
    de 4 mm au plus entre la broche de rive et l'onglet) ;
  - sur les marges avant et arrière (largeur m = e_pied selon Y), l'angle est un ONGLET à 45° dans le plan VERTICAL XZ
    (visible sur les faces avant et arrière, vu sur la vidéo à 18:15 et 19:20) : la diagonale va du coin extérieur
    (x = 0, z = H) au coin intérieur (x = e_pied, z = H - e_assise) ; le pied garde le triangle
    (0, z_zone)-(e_pied, z_zone)-(0, H), l'assise garde l'autre triangle.
"""
import math
import FreeCAD as App
import Part
from FreeCAD import Vector, Placement, Rotation

N_QUEUES_DEFAUT = 4      # structurel : nombre de QUEUES (objets créés par le script) ; il y a n+1 broches identiques

# (alias, valeur en mm | formule, description / statut)
PARAMS = [
    # --- cotes générales : ESTIMÉES
    ("L_banc", 1400.0, "Longueur hors-tout [ESTIMÉ ±15 % : aucune cote dans la vidéo] - cote maître possible"),
    ("H_banc", 430.0, "Hauteur d'assise [ESTIMÉ ±15 %] - cote maître possible"),
    ("W_banc", 330.0, "Profondeur de l'assise = largeur des pieds [ESTIMÉ ±15 % ; pieds en 2 planches collées]"),
    ("e_assise", 24.0, "Épaisseur de l'assise [ESTIMÉ ±15 %] - cote maître possible"),
    ("e_pied", 24.0, "Épaisseur des pieds [ESTIMÉ ±15 % ; pieds plutôt >= assise sur la vidéo finale]"),
    # --- queues d'aronde : INTERPRÉTATION
    ("n_queues", float(N_QUEUES_DEFAUT), "Nombre de QUEUES par angle ; n_queues+1 broches identiques, celles de rive collées aux onglets [INTERPRÉTÉ : 5 marques visibles sur la vidéo = 5 broches, donc 4 queues ; STRUCTUREL : relancer le script pour le changer]"),
    ("marge_onglet", "=e_pied", "Largeur (selon Y) de la marge d'onglet avant/arrière = e_pied [déduit des images : bande de rive d'environ e_pied avant la première queue]"),
    ("pente_queue", 6.0, "Pente des queues 1:pente [HYPOTHÈSE : 1:6, valeur usuelle ; non mesurable sur la vidéo]"),
    ("pin_min", 4.0, "Largeur d'about de la plus étroite extrémité d'une broche [ESTIMÉ : broches fines vues sur la vidéo]"),
    ("pin_max", "=pin_min+2*e_assise/pente_queue", "Largeur de l'autre extrémité de la broche (flare = pente sur l'épaisseur e_assise)"),
    ("p_queue", "=(W_banc-2*marge_onglet-pin_max)/n_queues", "Pas des queues = entraxe des broches (une queue + une broche) ; calculé pour que la broche de rive touche la marge d'onglet là où elle est la plus large"),
    ("sens_queues", 1.0, "+1 : queues larges vers le haut, broches étroites en haut (verrouillage vertical, choix par défaut pour la solidité) ; "
                         "-1 : inverse, marques foncées larges en haut sur la face du pied (aspect vu sur la vidéo à 18:10) [INTERPRÉTATION non tranchée]"),
    ("pin_haut", "=pin_min+(1-sens_queues)/2*(pin_max-pin_min)", "Largeur d'about des broches côté face du dessus"),
    ("pin_bas", "=pin_min+(1+sens_queues)/2*(pin_max-pin_min)", "Largeur d'about des broches côté bas de la zone (z = H - e_assise)"),
    ("w_queue_haut", "=p_queue-pin_haut", "Largeur des queues côté face du dessus"),
    ("w_queue_bas", "=p_queue-pin_bas", "Largeur des queues côté bas de la zone"),
    ("languette_rive", "=(pin_max-pin_min)/2", "Décalage maximal entre le plan de la marge d'onglet (y = marge_onglet) et le flanc incliné de la broche de rive, au niveau où la broche est la plus étroite (nul à l'autre niveau) : c'était la largeur de la languette de la version précédente"),
    ("onglet_a_la_queue", 1.0, "1 : l'onglet à 45° est prolongé jusqu'au flanc de la broche de rive (aucune languette, aucune fente) [correction demandée par Vincent le 29/10/2026] ; 0 : onglet limité à la marge e_pied, avec languette de bois du pied (version précédente)"),
    ("prolong_onglet_bas", "=onglet_a_la_queue*(pin_max-pin_bas)/2", "Prolongement de l'onglet au-delà de la marge, au niveau bas de la zone (z = H - e_assise)"),
    ("prolong_onglet_haut", "=onglet_a_la_queue*(pin_max-pin_haut)/2", "Prolongement de l'onglet au-delà de la marge, au niveau du dessus (z = H)"),
    ("prolong_onglet_max", "=onglet_a_la_queue*(pin_max-pin_min)/2", "Prolongement maximal de l'onglet (borne de largeur des prismes d'onglet)"),
    # --- pieds
    ("fleche_arc", 12.0, "Flèche de l'arc de décaissé du bas des pieds [ESTIMÉ ±5]"),
    ("pied_plat", 20.0, "Longueur d'appui plat à chaque bout du bas du pied (avant et arrière) [ESTIMÉ ±8]"),
    ("R_arc", "=((W_banc-2*pied_plat)^2/4+fleche_arc^2)/(2*fleche_arc)", "Rayon de l'arc (calculé)"),
    # --- traverse sous l'assise
    ("h_trav", 105.0, "Hauteur de la traverse [ESTIMÉ ±15 : ~ 1/4 de la hauteur d'assise sur la vidéo finale]"),
    ("e_trav", 18.0, "Épaisseur de la traverse [ESTIMÉ ±15]"),
    ("retrait_trav", "=(W_banc-e_trav)/2", "Retrait de la face avant de la traverse par rapport au bord avant de l'assise : traverse CENTRÉE en profondeur [correction demandée par Vincent]"),
    ("l_tenon", 18.0, "Longueur des tenons de traverse dans les pieds (borgnes) [HYPOTHÈSE]"),
    ("ep_tenon", "=e_trav/3", "Épaisseur des tenons [HYPOTHÈSE : 1/3 de la traverse]"),
    ("epaul_tenon", 12.0, "Épaulement haut et bas des tenons [HYPOTHÈSE]"),
    ("h_tenon", "=h_trav-2*epaul_tenon", "Hauteur des tenons"),
    # --- dérivés
    ("z_zone", "=H_banc-e_assise", "Z du dessous de l'assise = bas de la zone d'assemblage"),
    ("L_trav", "=L_banc-2*e_pied", "Longueur entre pieds de la traverse (hors tenons)"),
]
SANS_UNITE = ('sens_queues', 'n_queues', 'pente_queue', 'onglet_a_la_queue')      # paramètres sans dimension

ROT = {
    'Z': Rotation(),
    'X': Rotation(Vector(0, 1, 0), 90),      # axe local Z -> +X
}

ELEMENTS = [
    ("B01", "Assise (planche(s) de merisier)", 1, "Merisier", "Queues d'aronde sur onglet aux 2 extrémités (n_queues+1 broches identiques par angle, celles de rive contre les onglets), arêtes vives (chanfrein avant non modélisé)"),
    ("B02", "Pied gauche (2 planches collées)", 1, "Merisier", "Queues, onglets à 45° avant/arrière (plan vertical), arc de décaissé en bas, mortaise de traverse en face intérieure"),
    ("B03", "Pied droit (2 planches collées)", 1, "Merisier", "Symétrique du pied gauche"),
    ("B04", "Traverse sous l'assise", 1, "Merisier", "Collée sous l'assise, centrée en profondeur ; tenons borgnes dans les pieds"),
]
COLORS = {'B01': (0.78, 0.47, 0.30), 'B02': (0.74, 0.43, 0.27), 'B03': (0.74, 0.43, 0.27), 'B04': (0.70, 0.40, 0.25)}
P = 'Params.'


def make_sheet(doc, overrides=None):
    sh = doc.addObject('Spreadsheet::Sheet', 'Params')
    sh.set('A1', 'Parametre'); sh.set('B1', 'Valeur'); sh.set('C1', 'Description / statut')
    for i, (alias, val, desc) in enumerate(PARAMS):
        r = i + 2
        if overrides and alias in overrides:
            val = overrides[alias]
        sh.set('A%d' % r, alias)
        if alias in SANS_UNITE:
            sh.set('B%d' % r, '=%.4f' % val)
        else:
            sh.set('B%d' % r, val if isinstance(val, str) else '=%.4f mm' % val)
        sh.set('C%d' % r, desc)
        sh.setAlias('B%d' % r, alias)
    doc.recompute()
    return sh


class Builder:
    def __init__(self, doc, part):
        self.doc, self.part = doc, part

    def prim(self, typ, name, props, base=(0, 0, 0), axis='Z', rot=None):
        o = self.doc.addObject(typ, name)
        self.part.addObject(o)
        nums = [0 if isinstance(b, str) else b for b in base]
        o.Placement = Placement(Vector(*nums), rot if rot is not None else ROT[axis])
        for i, b in enumerate(base):
            if isinstance(b, str):
                o.setExpression('Placement.Base.' + 'xyz'[i], b)
        for k, v in props.items():
            if isinstance(v, str):
                o.setExpression(k, v)
            else:
                setattr(o, k, v)
        return o

    def fuse(self, name, objs):
        f = self.doc.addObject('Part::MultiFuse', name)
        self.part.addObject(f)
        f.Shapes = list(objs)
        f.Refine = True
        return f

    def common(self, name, objs):
        c = self.doc.addObject('Part::MultiCommon', name)
        self.part.addObject(c)
        c.Shapes = list(objs)
        c.Refine = True
        return c

    def cut(self, name, base, tool):
        c = self.doc.addObject('Part::Cut', name)
        self.part.addObject(c)
        c.Base = base
        c.Tool = tool
        c.Refine = True
        return c


def new_part(doc, name, label, eid, matiere):
    p = doc.addObject('App::Part', name)
    p.Label = label
    p.addProperty('App::PropertyString', 'Repere', 'Fabrication').Repere = eid
    p.addProperty('App::PropertyString', 'Matiere', 'Fabrication').Matiere = matiere
    return p


def finish(b, shape_obj, label):
    shape_obj.Label = label + ' (forme)'
    return b.part, shape_obj


# ---------------------------------------------------------------- solides de la zone d'assemblage
def zone_x0(side):
    """expression (str) ou nombre : x du début de la zone d'assemblage (face extérieure du pied)"""
    return 0 if side == 'G' else P + 'L_banc-' + P + 'e_pied'


def zone_pied(b, side, tag, n):
    """Solides de la zone d'assemblage qui appartiennent au PIED (queues + triangles d'onglet) pour l'extrémité
    `side` ('G' ou 'D'). Même géométrie utilisée pour le pied (fusion) et pour l'assise (découpe)."""
    objs = []
    x0 = zone_x0(side)
    x1 = (P + 'e_pied') if side == 'G' else (P + 'L_banc')
    rot_tail = Rotation(Vector(1, 1, 1), 120)        # X local -> Y banc ; Y local -> Z banc ; Z local -> X banc
    # Noyau = toute la zone (y de 0 à W). On lui retire les n+1 BROCHES, toutes identiques (trapèzes, centrées sur l'axe du
    # banc), et les deux ZONES D'ONGLET (avant et arrière) : ce qui reste est le bois du pied (n queues, sans aucune languette).
    # Une zone d'onglet va de la face avant (ou arrière) jusqu'au FLANC de la broche de rive : trapèze dans le plan (y,z),
    # extrudé dans l'épaisseur du pied, de largeur marge_onglet + prolong_onglet_{bas|haut} selon le niveau.
    core = b.prim('Part::Box', tag + '_noyau',
                  {'Length': P + 'e_pied', 'Width': P + 'W_banc', 'Height': P + 'e_assise'},
                  base=(x0, 0, P + 'z_zone'))
    pins = []
    for j in range(n + 1):
        yc = '(%sW_banc/2+%sp_queue*(%d-%r))' % (P, P, j, n / 2.0)
        props = {
            'Xmin': '%s-%spin_bas/2' % (yc, P), 'Xmax': '%s+%spin_bas/2' % (yc, P),
            'Ymin': P + 'z_zone', 'Ymax': P + 'H_banc',
            'Zmin': x0, 'Zmax': x1,
            'X2min': '%s-%spin_haut/2' % (yc, P), 'X2max': '%s+%spin_haut/2' % (yc, P),
            'Z2min': x0, 'Z2max': x1,
        }
        pins.append(b.prim('Part::Wedge', '%s_broche%d' % (tag, j), props, rot=rot_tail))
    zo_av = b.prim('Part::Wedge', tag + '_zone_onglet_av',
                   {'Xmin': 0, 'Xmax': '%smarge_onglet+%sprolong_onglet_bas' % (P, P),
                    'Ymin': P + 'z_zone', 'Ymax': P + 'H_banc', 'Zmin': x0, 'Zmax': x1,
                    'X2min': 0, 'X2max': '%smarge_onglet+%sprolong_onglet_haut' % (P, P), 'Z2min': x0, 'Z2max': x1},
                   rot=rot_tail)
    zo_ar = b.prim('Part::Wedge', tag + '_zone_onglet_ar',
                   {'Xmin': '%sW_banc-%smarge_onglet-%sprolong_onglet_bas' % (P, P, P), 'Xmax': P + 'W_banc',
                    'Ymin': P + 'z_zone', 'Ymax': P + 'H_banc', 'Zmin': x0, 'Zmax': x1,
                    'X2min': '%sW_banc-%smarge_onglet-%sprolong_onglet_haut' % (P, P, P), 'X2max': P + 'W_banc',
                    'Z2min': x0, 'Z2max': x1},
                   rot=rot_tail)
    objs.append(b.cut(tag + '_queues', core, b.fuse(tag + '_evidements', pins + [zo_av, zo_ar])))
    # onglets : plan VERTICAL XZ, sur les zones d'onglet avant et arrière.
    # Le pied garde le triangle rectangle (angle droit au coin bas-extérieur de la zone) ; l'hypoténuse est la diagonale
    # du coin extérieur (x_ext, H) au coin intérieur (x_int, z_zone). Prisme triangulaire (Part::Wedge : triangle dans le plan
    # local XY, extrudé selon Z local) de largeur marge_onglet + prolong_onglet_max, puis intersecté avec la zone d'onglet
    # (dont le bout est le flanc incliné de la broche de rive).
    wl = '%smarge_onglet+%sprolong_onglet_max' % (P, P)
    tri_props = {'Xmin': 0, 'Xmax': P + 'e_pied', 'Ymin': 0, 'Ymax': P + 'e_assise',
                 'Zmin': 0, 'Zmax': wl, 'X2min': 0, 'X2max': 0, 'Z2min': 0, 'Z2max': wl}
    if side == 'G':
        rot_m = Rotation(Vector(1, 0, 0), 90)       # X -> X ; Y local -> +Z ; Z local -> -Y
        tri_av = b.prim('Part::Wedge', tag + '_prisme_onglet_av', dict(tri_props),
                        base=(0, wl, P + 'z_zone'), rot=rot_m)
        tri_ar = b.prim('Part::Wedge', tag + '_prisme_onglet_ar', dict(tri_props),
                        base=(0, P + 'W_banc', P + 'z_zone'), rot=rot_m)
    else:
        rot_m = Rotation(Vector(0, 0, 1), 180).multiply(Rotation(Vector(1, 0, 0), 90))   # X local -> -X ; Y local -> +Z ; Z local -> +Y
        tri_av = b.prim('Part::Wedge', tag + '_prisme_onglet_av', dict(tri_props),
                        base=(P + 'L_banc', 0, P + 'z_zone'), rot=rot_m)
        tri_ar = b.prim('Part::Wedge', tag + '_prisme_onglet_ar', dict(tri_props),
                        base=(P + 'L_banc', P + 'W_banc-(' + wl + ')', P + 'z_zone'), rot=rot_m)
    objs.append(b.common(tag + '_onglet_av', [tri_av, zo_av]))
    objs.append(b.common(tag + '_onglet_ar', [tri_ar, zo_ar]))
    return objs


# ---------------------------------------------------------------- B02 / B03 pieds
def build_foot(doc, side, n):
    eid, nom = ('B02', 'Pied_G') if side == 'G' else ('B03', 'Pied_D')
    label = 'Pied gauche' if side == 'G' else 'Pied droit'
    part = new_part(doc, nom, label + ' (2 planches collées)', eid, 'Merisier')
    b = Builder(doc, part)
    x_out = zone_x0(side)
    # corps du pied : de z=0 à z_zone (sous l'assise)
    body = b.prim('Part::Box', nom + '_corps', {'Length': P + 'e_pied', 'Width': P + 'W_banc', 'Height': P + 'z_zone'},
                  base=(x_out, 0, 0))
    zone = zone_pied(b, side, nom, n)
    raw = b.fuse(nom + '_brut', [body] + zone)
    # arc de décaissé du bas (cylindre d'axe X)
    x_arc = (-1) if side == 'G' else (P + 'L_banc-' + P + 'e_pied-1 mm')
    arc = b.prim('Part::Cylinder', nom + '_arc', {'Radius': P + 'R_arc', 'Height': P + 'e_pied+2 mm'},
                 base=(x_arc, P + 'W_banc/2', P + 'fleche_arc-' + P + 'R_arc'), axis='X')
    # mortaise de la traverse (face intérieure)
    x_m = (P + 'e_pied-' + P + 'l_tenon') if side == 'G' else (P + 'L_banc-' + P + 'e_pied')
    mort = b.prim('Part::Box', nom + '_mortaise',
                  {'Length': P + 'l_tenon', 'Width': P + 'ep_tenon', 'Height': P + 'h_tenon'},
                  base=(x_m, P + 'retrait_trav+(' + P + 'e_trav-' + P + 'ep_tenon)/2',
                        P + 'z_zone-' + P + 'h_trav+' + P + 'epaul_tenon'))
    tools = b.fuse(nom + '_outils', [arc, mort])
    fin = b.cut(nom + '_forme', raw, tools)
    return finish(b, fin, label)


# ---------------------------------------------------------------- B01 assise
def build_top(doc, n):
    part = new_part(doc, 'Assise', 'Assise', 'B01', 'Merisier')
    b = Builder(doc, part)
    box = b.prim('Part::Box', 'assise_brut', {'Length': P + 'L_banc', 'Width': P + 'W_banc', 'Height': P + 'e_assise'},
                 base=(0, 0, P + 'z_zone'))
    tools = zone_pied(b, 'G', 'asG', n) + zone_pied(b, 'D', 'asD', n)
    tl = b.fuse('assise_outils', tools)
    fin = b.cut('assise_forme', box, tl)
    return finish(b, fin, 'Assise')


# ---------------------------------------------------------------- B04 traverse
def build_apron(doc):
    part = new_part(doc, 'Traverse', 'Traverse sous l\'assise', 'B04', 'Merisier')
    b = Builder(doc, part)
    y0 = P + 'retrait_trav'
    zb = P + 'z_zone-' + P + 'h_trav'
    corps = b.prim('Part::Box', 'trav_corps', {'Length': P + 'L_trav', 'Width': P + 'e_trav', 'Height': P + 'h_trav'},
                   base=(P + 'e_pied', y0, zb))
    yt = P + 'retrait_trav+(' + P + 'e_trav-' + P + 'ep_tenon)/2'
    zt = P + 'z_zone-' + P + 'h_trav+' + P + 'epaul_tenon'
    tg = b.prim('Part::Box', 'trav_tenon_G', {'Length': P + 'l_tenon', 'Width': P + 'ep_tenon', 'Height': P + 'h_tenon'},
                base=(P + 'e_pied-' + P + 'l_tenon', yt, zt))
    td = b.prim('Part::Box', 'trav_tenon_D', {'Length': P + 'l_tenon', 'Width': P + 'ep_tenon', 'Height': P + 'h_tenon'},
                base=(P + 'L_banc-' + P + 'e_pied', yt, zt))
    fin = b.fuse('trav_forme', [corps, tg, td])
    return finish(b, fin, "Traverse sous l'assise")


def build(doc_name='Banc_Ishitani', overrides=None):
    doc = App.newDocument(doc_name)
    make_sheet(doc, overrides)
    n = int(round((overrides or {}).get('n_queues', N_QUEUES_DEFAUT)))
    finals = {}
    finals['B01'] = build_top(doc, n)
    finals['B02'] = build_foot(doc, 'G', n)
    finals['B03'] = build_foot(doc, 'D', n)
    finals['B04'] = build_apron(doc)
    doc.recompute()
    for eid, (part, fin) in finals.items():
        for c in part.Group:
            if c is not fin and hasattr(c, 'Visibility'):
                try:
                    c.Visibility = False
                except Exception:
                    pass
        if App.GuiUp:
            try:
                fin.Visibility = True
                fin.ViewObject.ShapeColor = COLORS[eid]
            except Exception:
                pass
    return doc


def getp(doc, alias):
    pm = doc.getObject('Params')
    v = pm.get(pm.getCellFromAlias(alias))
    return float(v.Value) if hasattr(v, 'Value') else float(v)


def set_param(doc, alias, value):
    pm = doc.getObject('Params')
    pm.set(pm.getCellFromAlias(alias), ('=%.4f' % value) if alias in SANS_UNITE else ('=%.4f mm' % value))
    doc.recompute()


def part_shapes(doc):
    """{repère: (App::Part, Shape en coordonnées globales)}"""
    out = {}
    for o in doc.Objects:
        if o.TypeId == 'App::Part' and hasattr(o, 'Repere'):
            fin = [c for c in o.Group if c.Label.endswith('(forme)')][-1]
            s = fin.Shape.copy()
            s.Placement = o.Placement.multiply(s.Placement)
            out[o.Repere] = (o, s)
    return out
