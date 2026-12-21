# -*- coding: utf-8 -*-
"""
Keycaps de type « Keymacs » (polyuréthane, double injection) sur la disposition Kyria ergo-L de Vincent.
Génère (avec ou sans interface graphique : freecadcmd / execute_code_headless ou console FreeCAD) :
  - Keycaps_Keymacs_Kyria_ergoL.FCStd : feuilles Params, Touches et Aide + 48 touches (App::Part « Kxx » : corps « Kxx_corps »
    et un insert par légende « Kxx_leg1 » à « Kxx_leg4 »)
  - STEP/ : assemblage des 48 touches, une touche maîtresse sans légende par sculpture (R2, R3, R4, Pouce)
  - controles_keycaps.json, Keycaps_nomenclature.csv, Keycaps_parametres.csv
Les formes sont reconstruites par ce script. Pour modifier le modèle :
  * depuis FreeCAD : changer des cellules des feuilles Params (cotes) ou Touches (couleurs, textes, positions), puis lancer la macro
    Keycaps_mettre_a_jour (les couleurs seules : macro Keycaps_couleurs, instantanée) ;
  * ou modifier PARAMS / Keycaps_parametres.csv / un CSV de disposition puis relancer ce script.
Variables facultatives à définir AVANT l'exécution : ONLY_KEYS = [0, 3] (sous-ensemble de touches), NO_SAVE = True,
CSV_IN_OVERRIDE = '/chemin/vers/touches.csv' (par défaut entrees/kyria_ergol_v10.csv, jamais modifié par ce script),
PROFIL = 'XDA' ou 'DSA' (valeurs de profils/Keycaps_parametres_<PROFIL>.csv, mesurées sur des modèles de référence ; absent = profil
Keymacs par hypothèse d'origine), OUT_TAG = '_XDA' (suffixe ajouté aux fichiers produits : le modèle principal n'est alors pas touché).
Repère d'une touche : origine au centre de la base, X vers la droite, Y vers le fond (loin de l'utilisateur), Z vers le haut.
"""
import os, csv, math, json, time, shutil
import FreeCAD as App
import Part
from FreeCAD import Vector, Placement, Rotation

BASE = '/home/vincent/Menuiserie/Keycaps_Keymacs'
CSV_IN = globals().get('CSV_IN_OVERRIDE') or BASE + '/entrees/kyria_ergol_v10.csv'
KC = {}
exec(open(BASE + '/outils/keycaps_couleurs.py', encoding='utf-8').read(), KC)
hexcol, col_lettre = KC['hexcol'], KC['col_lettre']
FONT_DIR = '/usr/share/fonts/TTF/'
FONT_B, FONT_R = 'DejaVuSans-Bold.ttf', 'DejaVuSans.ttf'
ONLY = globals().get('ONLY_KEYS')
NO_SAVE = globals().get('NO_SAVE', False)
T0 = time.time()

# alias, valeur, statut, description (détail et source)
PARAMS = [
    ('pas', 19.05, 'DONNÉE', "Pas entre touches 1U [DONNÉE : les x du CSV de Vincent sont des multiples de 19,05 ; cohérent avec la page keycapspecs.com (¾ de pouce)]"),
    ('base_w', 18.4, 'SOURCE', "Largeur de la base d'une touche 1U (sens X) [SOURCE : fil Deskthority « Custom Polyurethane Keycaps by Keymacs », message de lispnick du 23/06/2022 d'après un résumé automatique de la page : 18,4 mm ; à vérifier sur une touche réelle]"),
    ('base_d', 18.4, 'SOURCE', "Profondeur de la base (sens Y) [même source ; base supposée carrée]"),
    ('r_base', 1.2, 'HYPOTHÈSE', "Rayon des angles de la base [HYPOTHÈSE]"),
    ('top_w', 14.0, 'HYPOTHÈSE', "Largeur du dessus (sens X) [HYPOTHÈSE d'après un profil Cherry R1 : dessus 10,7 x 14 mm sur base 18,5 x 18 mm (Jelly Key, d'après keycapspecs.com) ; orientation des deux cotes incertaine]"),
    ('top_d', 11.0, 'HYPOTHÈSE', "Profondeur du dessus (sens Y) [HYPOTHÈSE, même source, arrondie]"),
    ('r_top', 2.0, 'HYPOTHÈSE', "Rayon des angles du dessus [HYPOTHÈSE]"),
    ('paroi', 1.6, 'HYPOTHÈSE', "Épaisseur des parois [HYPOTHÈSE]"),
    ('ep_dessus', 2.2, 'HYPOTHÈSE', "Distance entre le plan du dessus et le plafond de la cavité [HYPOTHÈSE]"),
    ('dish_prof', 0.8, 'HYPOTHÈSE', "Profondeur de la cuvette du dessus (cylindrique, axe X) [HYPOTHÈSE]"),
    ('dish_R', 45.0, 'HYPOTHÈSE', "Rayon de la cuvette [HYPOTHÈSE]"),
    ('h_R2', 9.8, 'HYPOTHÈSE', "Hauteur totale (point le plus haut, bas de jupe = 0), sculpture R2 [HYPOTHÈSE : plage 9,4 (Cherry, Das Keyboard) à 10,2 mm (Cherry R1, Jelly Key) d'après keycapspecs.com ; la page précise que ce sont des ordres de grandeur]"),
    ('h_R3', 9.0, 'HYPOTHÈSE', "Hauteur totale (point le plus haut), sculpture R3 [HYPOTHÈSE]"),
    ('h_R4', 9.6, 'HYPOTHÈSE', "Hauteur totale (point le plus haut), sculpture R4 [HYPOTHÈSE]"),
    ('h_Pouce', 9.0, 'HYPOTHÈSE', "Hauteur totale (point le plus haut), sculpture Pouce [HYPOTHÈSE]"),
    ('tilt_R2', 5.0, 'HYPOTHÈSE', "Inclinaison du dessus, R2 (° ; positif = avant plus bas) [HYPOTHÈSE]"),
    ('tilt_R3', 2.0, 'HYPOTHÈSE', "Inclinaison du dessus, R3 [HYPOTHÈSE]"),
    ('tilt_R4', -1.0, 'HYPOTHÈSE', "Inclinaison du dessus, R4 [HYPOTHÈSE]"),
    ('tilt_Pouce', 0.0, 'HYPOTHÈSE', "Inclinaison du dessus, Pouce [HYPOTHÈSE]"),
    ('pied_d', 5.5, 'HYPOTHÈSE', "Diamètre extérieur du pied MX [HYPOTHÈSE : valeur courante, aucune source primaire consultée]"),
    ('pied_bas', 0.6, 'HYPOTHÈSE', "Hauteur du bas du pied au-dessus du bas de la jupe [HYPOTHÈSE]"),
    ('croix_L', 4.1, 'SOURCE', "Longueur de la croix du pied MX [SOURCE : keycapspecs.com, 4,1 mm +0,05]"),
    ('croix_e', 1.17, 'SOURCE', "Épaisseur des branches de la croix [SOURCE : keycapspecs.com, 1,17 mm ±0,02]"),
    ('croix_prof', 4.5, 'HYPOTHÈSE', "Profondeur de la croix [HYPOTHÈSE : aucune source publiée consultée]"),
    ('leg_prof', 0.9, 'HYPOTHÈSE', "Épaisseur de l'insert de légende sous la cuvette (légende affleurante) [HYPOTHÈSE simplifiée : dans la vidéo l'insert est coulé d'abord (Smooth-Cast 310), puis surmoulé en noir]"),
    ('leg_marge', 0.8, 'HYPOTHÈSE', "Marge libre entre une légende et le bord du dessus ; une légende trop large est réduite pour la respecter [HYPOTHÈSE]"),
    ('police_k', 0.72, 'HYPOTHÈSE', "Rapport hauteur de capitale / corps du CSV (police DejaVu Sans, pas Arial/Poppins) [HYPOTHÈSE]"),
    ('dish_sph', 0, 'HYPOTHÈSE', "Forme de la cuvette : 0 = cylindre d'axe X (profil d'origine), 1 = sphère (profils XDA et DSA de référence) [HYPOTHÈSE pour le profil d'origine]"),
    ('mid1_z', 0.0, 'HYPOTHÈSE', "Section intermédiaire 1 : hauteur en fraction de la hauteur du plan du dessus (0 à 1). Les flancs ne sont droits que si mid1_w = 0 [pour suivre le galbe mesuré d'un profil de référence]"),
    ('mid1_w', 0.0, 'HYPOTHÈSE', "Section intermédiaire 1 : largeur (sens X) en mm ; 0 = section désactivée"),
    ('mid1_d', 0.0, 'HYPOTHÈSE', "Section intermédiaire 1 : profondeur (sens Y) en mm"),
    ('mid2_z', 0.0, 'HYPOTHÈSE', "Section intermédiaire 2 : hauteur en fraction de la hauteur du plan du dessus (0 à 1)"),
    ('mid2_w', 0.0, 'HYPOTHÈSE', "Section intermédiaire 2 : largeur (sens X) en mm ; 0 = section désactivée"),
    ('mid2_d', 0.0, 'HYPOTHÈSE', "Section intermédiaire 2 : profondeur (sens Y) en mm"),
]
# surcharge facultative par Keycaps_parametres.csv (séparateur « ; », colonnes alias;valeur;statut;description) :
# les valeurs (et, si présents, statuts et descriptions) de ce fichier priment sur PARAMS ; un profil de référence (PROFIL)
# prime sur les deux
P = {a: v for a, v, s, d in PARAMS}
PINFO = {a: (s, d) for a, v, s, d in PARAMS}


def _lire_surcharge(chemin):
    n = 0
    for r in csv.reader(open(chemin, encoding='utf-8-sig'), delimiter=';'):
        if r and r[0] in P:
            try:
                P[r[0]] = float(r[1].replace(',', '.'))
            except Exception:
                continue
            n += 1
            if len(r) >= 4 and r[2].strip() and r[3].strip():
                PINFO[r[0]] = (r[2].strip(), r[3].strip())
    return n


_surcharge = BASE + '/Keycaps_parametres.csv'
PROFIL = globals().get('PROFIL')
TAG = globals().get('OUT_TAG') or ''
if not PROFIL and os.path.exists(_surcharge):
    _lire_surcharge(_surcharge)
if PROFIL and PROFIL != 'defaut':
    _pf = BASE + '/profils/Keycaps_parametres_%s.csv' % PROFIL
    if not os.path.exists(_pf):
        raise RuntimeError('profil introuvable : ' + _pf)
    _lire_surcharge(_pf)


# ---------------------------------------------------------------------------------------------------------------
def rrect(w, d, r, z, tilt=0.0):
    """Rectangle à coins arrondis centré, dans le plan z (incliné de tilt° autour de X passant par le centre)."""
    hw, hd = w / 2.0, d / 2.0
    r = max(0.05, min(r, hw - 0.01, hd - 0.01))
    def arc(cx, cy, a0, a1):
        return Part.ArcOfCircle(Part.Circle(Vector(cx, cy, 0), Vector(0, 0, 1), r), math.radians(a0), math.radians(a1)).toShape()
    def line(x0, y0, x1, y1):
        return Part.LineSegment(Vector(x0, y0, 0), Vector(x1, y1, 0)).toShape()
    E = [arc(hw - r, hd - r, 0, 90), line(hw - r, hd, -(hw - r), hd), arc(-(hw - r), hd - r, 90, 180),
         line(-hw, hd - r, -hw, -(hd - r)), arc(-(hw - r), -(hd - r), 180, 270), line(-(hw - r), -hd, hw - r, -hd),
         arc(hw - r, -(hd - r), 270, 360), line(hw, -(hd - r), hw, hd - r)]
    w_ = Part.Wire(E)
    w_.translate(Vector(0, 0, z))
    if abs(tilt) > 1e-9:
        w_.rotate(Vector(0, 0, z), Vector(1, 0, 0), tilt)
    return w_


def sculpture_de(row):
    return {'R2': 'R2', 'R3': 'R3', 'R4': 'R4', 'Thumb': 'Pouce'}[row]


def corps_maitre(sc):
    """Renvoie (corps_creux_avec_pied, enveloppe_pleine_avec_cuvette, hauteur_du_plan_du_dessus_au_centre) d'une sculpture.
    P['h_<sc>'] est la hauteur MAXIMALE de la touche (point le plus haut) : la hauteur du plan du dessus est ajustée pour l'atteindre."""
    cible, tilt = P['h_' + sc], P['tilt_' + sc]
    h = cible
    for _ in range(3):
        corps, env = _construire(h, tilt)
        v, f = env.tessellate(0.02)
        zmax = max(p.z for p in v)
        h += cible - zmax
    corps, env = _construire(h, tilt)
    return corps, env, h


def _sections_exterieures(h):
    """[(z, largeur, profondeur, rayon d'angle)] de la base au dessus (non incliné), avec les sections intermédiaires éventuelles."""
    S = [(0.0, P['base_w'], P['base_d'], P['r_base'])]
    for k in (1, 2):
        w_, d_, f_ = P.get('mid%d_w' % k, 0.0), P.get('mid%d_d' % k, 0.0), P.get('mid%d_z' % k, 0.0)
        if w_ > 0 and d_ > 0 and 0.02 < f_ < 0.98:
            S.append((f_ * h, w_, d_, P['r_base'] + f_ * (P['r_top'] - P['r_base'])))
    S.sort(key=lambda t: t[0])
    S.append((h, P['top_w'], P['top_d'], P['r_top']))
    return S


def _interp(S, z, i):
    """Interpolation linéaire de la colonne i (1 largeur, 2 profondeur, 3 rayon) des sections S à la hauteur z."""
    if z <= S[0][0]:
        return S[0][i]
    for a_, b_ in zip(S[:-1], S[1:]):
        if a_[0] <= z <= b_[0]:
            t = (z - a_[0]) / (b_[0] - a_[0])
            return a_[i] + t * (b_[i] - a_[i])
    return S[-1][i]


def _construire(h, tilt):
    bw, bd, tw, td = P['base_w'], P['base_d'], P['top_w'], P['top_d']
    e, ep = P['paroi'], P['ep_dessus']
    S = _sections_exterieures(h)
    sec = [rrect(w_, d_, r_, z_) for z_, w_, d_, r_ in S[:-1]] + [rrect(tw, td, P['r_top'], h, tilt)]
    outer = Part.makeLoft(sec, True, len(S) == 2)
    a = math.radians(tilt)
    n = Vector(0, -math.sin(a), math.cos(a))
    c = Vector(0, 0, h) + n * (P['dish_R'] - P['dish_prof'])
    if P.get('dish_sph', 0) > 0.5:
        cuv = Part.makeSphere(P['dish_R'], c)
    else:
        cuv = Part.makeCylinder(P['dish_R'], 60.0, Vector(-30.0, c.y, c.z), Vector(1, 0, 0))
    enveloppe = outer.cut(cuv)
    zc = h - ep
    cs = [rrect(_interp(S, 0.0, 1) - 2 * e, _interp(S, 0.0, 2) - 2 * e, max(P['r_base'] - e, 0.3), -0.2)]
    for z_, w_, d_, r_ in S[1:-1]:
        if z_ < zc - 0.6:
            cs.append(rrect(w_ - 2 * e, d_ - 2 * e, max(r_ - e, 0.3), z_))
    if len(S) == 2:  # profil d'origine (flancs droits) : dessus de la cavité = dessus extérieur diminué des parois
        cs.append(rrect(tw - 2 * e, td - 2 * e, max(P['r_top'] - e, 0.3), zc, tilt))
    else:            # profil galbé : largeur extérieure à la hauteur du plafond, diminuée des parois
        cs.append(rrect(_interp(S, zc, 1) - 2 * e, _interp(S, zc, 2) - 2 * e, max(_interp(S, zc, 3) - e, 0.3), zc, tilt))
    cav = Part.makeLoft(cs, True, len(cs) == 2)
    coque = enveloppe.cut(cav)
    z_pied0 = P['pied_bas']
    pied = Part.makeCylinder(P['pied_d'] / 2.0, (h - ep + 0.4) - z_pied0, Vector(0, 0, z_pied0), Vector(0, 0, 1))
    corps = coque.fuse(pied)
    L, t, pr = P['croix_L'], P['croix_e'], P['croix_prof']
    b1 = Part.makeBox(L, t, pr + 0.1, Vector(-L / 2, -t / 2, z_pied0 - 0.1))
    b2 = Part.makeBox(t, L, pr + 0.1, Vector(-t / 2, -L / 2, z_pied0 - 0.1))
    corps = corps.cut(b1.fuse(b2)).removeSplitter()
    return corps, enveloppe


# ---- légendes ------------------------------------------------------------------------------------------------
_cap_ratio = {}


def _k_font(bold):
    key = FONT_B if bold else FONT_R
    if key not in _cap_ratio:
        w = Part.makeWireString('H', FONT_DIR, key, 10.0, 0)
        ys = [x.BoundBox for c in w for x in c]
        _cap_ratio[key] = (max(b.YMax for b in ys) - min(b.YMin for b in ys)) / 10.0
    return _cap_ratio[key]


def _face(w):
    f = Part.Face(w)
    if f.normalAt(0, 0).z < 0:
        f.reverse()
    return f


def _combine(faces):
    """Faces de contours d'un caractère : parité de l'imbrication (trous / îlots)."""
    if not faces:
        return None
    prof = []
    for i, fi in enumerate(faces):
        pt = fi.CenterOfMass
        d = 0
        for j, fj in enumerate(faces):
            if i != j and fj.Area > fi.Area and fj.distToShape(Part.Vertex(pt))[0] < 1e-6:
                d += 1
        prof.append(d)
    pos = [f for f, d in zip(faces, prof) if d % 2 == 0]
    neg = [f for f, d in zip(faces, prof) if d % 2 == 1]
    res = pos[0]
    for f in pos[1:]:
        res = res.fuse(f)
    for f in neg:
        res = res.cut(f)
    return res


def _poly_face(pts):
    p = [Vector(x, y, 0) for x, y in pts]
    return _face(Part.makePolygon(p + [p[0]]))


def _pictogramme(nom, s):
    """Pictogrammes simples (⏯, 🎮) : le caractère n'existe pas dans la police utilisée. s = facteur d'échelle."""
    if nom == 'play_pause':
        tri = _poly_face([(-2.6 * s, -1.9 * s), (-2.6 * s, 1.9 * s), (-0.2 * s, 0.0)])
        b1 = _poly_face([(0.5 * s, -1.9 * s), (1.3 * s, -1.9 * s), (1.3 * s, 1.9 * s), (0.5 * s, 1.9 * s)])
        b2 = _poly_face([(1.9 * s, -1.9 * s), (2.7 * s, -1.9 * s), (2.7 * s, 1.9 * s), (1.9 * s, 1.9 * s)])
        return tri.fuse(b1).fuse(b2)
    if nom == 'manette':
        corps = _poly_face([(-2.6 * s, -1.5 * s), (2.6 * s, -1.5 * s), (2.6 * s, 1.5 * s), (-2.6 * s, 1.5 * s)])
        for sx in (-1, 1):
            c = _face(Part.Wire(Part.makeCircle(1.5 * s, Vector(sx * 2.6 * s, 0, 0), Vector(0, 0, 1))))
            corps = corps.fuse(c)
        croix = _poly_face([(-2.2 * s, -0.25 * s), (-1.2 * s, -0.25 * s), (-1.2 * s, 0.25 * s), (-2.2 * s, 0.25 * s)]).fuse(
            _poly_face([(-1.95 * s, -0.5 * s), (-1.45 * s, -0.5 * s), (-1.45 * s, 0.5 * s), (-1.95 * s, 0.5 * s)]))
        corps = corps.cut(croix)
        for (x, y) in ((1.2 * s, 0.35 * s), (1.9 * s, -0.35 * s)):
            corps = corps.cut(_face(Part.Wire(Part.makeCircle(0.35 * s, Vector(x, y, 0), Vector(0, 0, 1)))))
        return corps
    return None


def face_texte(txt, taille, gras):
    """Face(s) du texte, centrées sur l'origine du repère de la légende ; (face, avertissement|None)."""
    if txt == '⏯':
        return _pictogramme('play_pause', taille / 5.4), 'pictogramme simplifié'
    if txt == '🎮':
        return _pictogramme('manette', taille / 5.4), 'pictogramme simplifié'
    font = FONT_B if gras else FONT_R
    h = P['police_k'] * taille / _k_font(gras)
    res = Part.makeWireString(txt, FONT_DIR, font, h, 0)
    out = None
    for contours in res:
        faces = []
        for w in contours:
            try:
                faces.append(_face(w))
            except Exception:
                pass
        r = _combine(faces)
        if r is not None:
            out = r if out is None else out.fuse(r)
    return out, None


def prismes_legendes(row, tilt, h):
    """Liste [(k, solide)] : un solide par légende (repère local de la touche), + liste d'avertissements."""
    prismes, warn = [], []
    prof = P['dish_prof'] + P['leg_prof']
    for k in range(1, 5):
        txt = row['legend%d_text' % k]
        try:
            taille = float(row['legend%d_font_size' % k] or 0)
        except ValueError:
            taille = 0
        if not txt or taille < 1.5:
            if txt:
                warn.append('légende %d « %s » ignorée (corps %.1f trop petit)' % (k, txt, taille))
            continue
        gras = row['legend%d_font_bold' % k].upper() == 'TRUE'
        f, av = face_texte(txt, taille, gras)
        if av:
            warn.append('« %s » : %s' % (txt, av))
        if f is None or f.Area < 1e-6:
            warn.append('légende « %s » vide (glyphe absent de la police ?)' % txt)
            continue
        bb = f.BoundBox
        ox, oy = float(row['legend%d_offset_x' % k] or 0), float(row['legend%d_offset_y' % k] or 0)
        al = row['legend%d_align' % k]
        demi = P['top_w'] / 2.0 - P['leg_marge']
        dispo = 2 * demi if al == 'Center' else (ox + demi if al == 'Right' else demi - ox)
        if bb.XLength > dispo > 0.5:
            s_ = dispo / bb.XLength
            f = f.copy()
            f.scale(s_, bb.Center)
            bb = f.BoundBox
            warn.append('légende « %s » réduite à %.0f %% pour tenir sur le dessus (largeur disponible %.1f mm)' % (txt, 100 * s_, dispo))
        dx = ox - ((bb.XMin + bb.XMax) / 2 if al == 'Center' else (bb.XMax if al == 'Right' else bb.XMin))
        dy = oy - (bb.YMin + bb.YMax) / 2
        f = f.copy()
        f.translate(Vector(dx, dy, 2.0))
        pr = f.extrude(Vector(0, 0, -(2.0 + prof)))
        pr.rotate(Vector(0, 0, 0), Vector(1, 0, 0), tilt)
        pr.translate(Vector(0, 0, h))
        prismes.append((k, pr))
    return prismes, warn


# ---- lecture du CSV ------------------------------------------------------------------------------------------------
_lecteur = csv.DictReader(open(CSV_IN, encoding='utf-8-sig'))
rows = list(_lecteur)
ENTETES = list(_lecteur.fieldnames)
for r_ in rows:  # couleurs : noms du configurateur (black, red, yellow) ou hexadécimal -> hexadécimal
    r_['color'] = hexcol(r_['color'])
    for k_ in range(1, 5):
        r_['legend%d_font_color' % k_] = hexcol(r_['legend%d_font_color' % k_])
cles = list(range(len(rows))) if ONLY is None else list(ONLY)

# ---- document ------------------------------------------------------------------------------------------------------
nom_doc = 'Keycaps_Keymacs_Kyria_ergoL' + TAG
for n_ in list(App.listDocuments().keys()):
    if n_ == nom_doc:
        App.closeDocument(n_)
doc = App.newDocument(nom_doc)
sh = doc.addObject('Spreadsheet::Sheet', 'Params')
sh.set('A1', 'Alias'); sh.set('B1', 'Valeur'); sh.set('C1', 'Statut'); sh.set('D1', 'Description')
for i, (a, v, s0, d0) in enumerate(PARAMS):
    r = i + 2
    s, d = PINFO[a]
    sh.set('A%d' % r, a); sh.set('B%d' % r, repr(P[a])); sh.set('C%d' % r, "'" + s); sh.set('D%d' % r, "'" + d)
    sh.setAlias('B%d' % r, a)


def _est_num(h):
    return h in ('x', 'y', 'z', 'x_rotation', 'y_rotation', 'z_rotation') or h.endswith(('_font_size', '_offset_x', '_offset_y', '_rotation'))


# feuille Touches : une ligne par touche, mêmes colonnes que le CSV du configurateur (colonne A = identifiant Kxx)
st = doc.addObject('Spreadsheet::Sheet', 'Touches')
st.set('A1', 'id')
for j, h_ in enumerate(ENTETES):
    st.set('%s1' % col_lettre(2 + j), "'" + h_)
for i_, r_ in enumerate(rows):
    st.set('A%d' % (i_ + 2), "'K%02d" % i_)
    for j, h_ in enumerate(ENTETES):
        v_ = r_[h_]
        if v_ == '':
            continue
        adr = '%s%d' % (col_lettre(2 + j), i_ + 2)
        if _est_num(h_):
            try:
                st.set(adr, repr(float(v_)) if '.' in v_ else str(int(float(v_))))
                continue
            except ValueError:
                pass
        st.set(adr, "'" + v_)
sa = doc.addObject('Spreadsheet::Sheet', 'Aide')
_aide = ["Keycaps Keymacs sur Kyria ergo-L : mode d'emploi des feuilles",
         "",
         "Feuille Touches : une ligne par touche (K00 à K47), mêmes colonnes que le CSV du configurateur.",
         "  - color : couleur du corps (#RRGGBB ou black, red, yellow, white, blue, orange, pink, green…).",
         "  - legend1_font_color à legend4_font_color : couleur de chaque légende (un insert par légende : Kxx_leg1 à Kxx_leg4).",
         "  - legendK_text, font_size, offset_x, offset_y, align, font_bold : texte, taille, position de la légende K.",
         "  - x, z, y_rotation : position et rotation de la touche (rotation positive = sens horaire vu de dessus).",
         "Feuille Params : cotes du modèle (colonne B) avec leur statut (colonne C) et leur source (colonne D).",
         "",
         "Après avoir modifié des COULEURS : macro Keycaps_couleurs (instantané, pas de recalcul des formes).",
         "Après avoir modifié des COTES, TEXTES ou POSITIONS : macro Keycaps_mettre_a_jour (régénère toutes les formes, environ 1 minute).",
         "Les macros se trouvent dans Keycaps_Keymacs/Macros (menu Macro > Macros…, emplacement des macros utilisateur).",
         "Le CSV d'origine du configurateur (entrees/kyria_ergol_v10.csv) n'est jamais modifié."]
for i_, t_ in enumerate(_aide):
    if t_:
        sa.set('A%d' % (i_ + 1), "'" + t_)
doc.recompute()

maitres, info_maitre = {}, {}
for sc in ('R2', 'R3', 'R4', 'Pouce'):
    corps, env, h_plan = corps_maitre(sc)
    maitres[sc] = (corps, env, h_plan)
    vv, ff = corps.tessellate(0.02)
    info_maitre[sc] = dict(volume=round(corps.Volume, 2), valide=bool(corps.isValid()), solides=len(corps.Solids),
                           hauteur_max=round(max(p.z for p in vv), 3), hauteur_min=round(min(p.z for p in vv), 3),
                           h_plan_centre=round(h_plan, 3), tilt_deg=P['tilt_' + sc],
                           xlen=round(max(p.x for p in vv) - min(p.x for p in vv), 3), ylen=round(max(p.y for p in vv) - min(p.y for p in vv), 3))
print('maîtres', info_maitre, '%.1f s' % (time.time() - T0))

touches, controles, nomencl = [], [], []
for i in cles:
    r = rows[i]
    sc = sculpture_de(r['row'])
    tilt = P['tilt_' + sc]
    corps0, env, h = maitres[sc]
    liste, warn = prismes_legendes(r, tilt, h)
    inserts = []
    if liste:
        pr_all = liste[0][1]
        for _k, q in liste[1:]:
            pr_all = pr_all.fuse(q)
        corps_k = corps0.cut(pr_all)
        for k_, pr_ in liste:
            ins_ = env.common(pr_)
            if ins_.Volume > 1e-6:
                inserts.append((k_, ins_))
    else:
        corps_k = corps0
    x, zc, rot = float(r['x']), float(r['z']), float(r['y_rotation'])
    pl = Placement(Vector(x, -zc, 0), Rotation(Vector(0, 0, 1), -rot))
    lab = ' · '.join(r['legend%d_text' % k] for k in range(1, 5) if r['legend%d_text' % k])
    part = doc.addObject('App::Part', 'K%02d' % i)
    part.Label = 'K%02d %s (%s)' % (i, lab or 'vierge', r['row'])
    part.Placement = pl
    cobj = doc.addObject('Part::Feature', 'K%02d_corps' % i)
    cobj.Label = 'K%02d corps' % i
    cobj.Shape = corps_k
    part.addObject(cobj)
    iobjs = []
    for k_, ins_ in inserts:
        io = doc.addObject('Part::Feature', 'K%02d_leg%d' % (i, k_))
        io.Label = 'K%02d légende %d « %s »' % (i, k_, r['legend%d_text' % k_])
        io.Shape = ins_
        part.addObject(io)
        iobjs.append(io)
    touches.append((i, part, cobj, iobjs, r, sc))
    infos_ins = [dict(nom='K%02d_leg%d' % (i, k_), legende=k_, texte=r['legend%d_text' % k_], couleur=r['legend%d_font_color' % k_],
                      volume=round(ins_.Volume, 3), valide=bool(ins_.isValid()), solides=len(ins_.Solids),
                      recouvrement_corps=round(ins_.common(corps_k).Volume, 6)) for k_, ins_ in inserts]
    cinfo = dict(id=i, row=r['row'], sculpture=sc, legendes=lab, couleur=r['color'],
                 corps_volume=round(corps_k.Volume, 2), corps_valide=bool(corps_k.isValid()), corps_solides=len(corps_k.Solids),
                 inserts=infos_ins, avertissements=warn)
    controles.append(cinfo)
    nomencl.append([i, r['row'], sc, r['color'], lab, ','.join(r['legend%d_font_color' % k_] for k_, _ in inserts), '%.2f' % x, '%.2f' % zc, '%.0f' % rot,
                    'K%02d_corps' % i, ','.join('K%02d_leg%d' % (i, k_) for k_, _ in inserts), '; '.join(warn)])
    print('K%02d %-12s %s  corps %.0f mm3 inserts %s %s (%.1f s)' % (i, lab, sc, corps_k.Volume, [round(q.Volume, 1) for _, q in inserts], warn, time.time() - T0))
doc.recompute()

# ---- contrôles globaux ---------------------------------------------------------------------------------------------
interf = []
shp = {}
for i, pt, c, ins, r, sc in touches:
    s = c.Shape.copy(); s.Placement = pt.Placement
    shp[i] = s
ids = [t[0] for t in touches]
for a in range(len(ids)):
    for b in range(a + 1, len(ids)):
        sa, sb = shp[ids[a]], shp[ids[b]]
        if sa.BoundBox.intersect(sb.BoundBox):
            v = sa.common(sb).Volume
            if v > 1e-3:
                interf.append(dict(a=ids[a], b=ids[b], volume_mm3=round(v, 3)))
# distance minimale entre touches voisines (plus proche voisine de chaque touche)
dmin = {}
for a in ids:
    best = 1e9
    bba = App.BoundBox(shp[a].BoundBox)
    bba.enlarge(3.0)
    for b in ids:
        if a != b and bba.intersect(shp[b].BoundBox):
            best = min(best, shp[a].distToShape(shp[b])[0])
    dmin[a] = round(best, 3) if best < 1e8 else None
resume = dict(
    n_touches=len(touches),
    couleurs_corps={c: sum(1 for t in touches if t[4]['color'] == c) for c in sorted(set(t[4]['color'] for t in touches))},
    n_inserts=sum(len(c['inserts']) for c in controles),
    maitres=info_maitre,
    toutes_valides=all(c['corps_valide'] and c['corps_solides'] == 1 and c['corps_volume'] > 0 for c in controles),
    inserts_valides=all(i_['valide'] and i_['solides'] <= 12 and i_['recouvrement_corps'] < 1e-3 for c in controles for i_ in c['inserts']),
    interferences_corps=interf,
    distance_min_voisines_mm=dict(min=min([v for v in dmin.values() if v is not None], default=None), par_touche=dmin),
    parametres={a: (P[a], PINFO[a][0]) for a, v, s, d in PARAMS},
    duree_s=round(time.time() - T0, 1))
resume['GLOBAL'] = bool(resume['toutes_valides'] and resume['inserts_valides'] and not interf and len(touches) == len(cles))

if App.GuiUp:
    print(KC['appliquer'](doc, verbose=False))

if not NO_SAVE and ONLY is None:
    os.makedirs(BASE + '/STEP', exist_ok=True)
    chemin = BASE + '/' + nom_doc + '.FCStd'
    if os.path.exists(chemin):
        arch = BASE + '/_archive/%s_FCStd_avant_regeneration' % time.strftime('%Y%m%d-%H%M%S')
        os.makedirs(arch, exist_ok=True)
        shutil.copy2(chemin, arch)
    doc.saveAs(chemin)
    import Import
    Import.export([t[1] for t in touches], BASE + '/STEP/Kyria_ergoL_ensemble_48_touches' + TAG + '.step')
    for sc, (corps, env, h_plan) in maitres.items():
        o = doc.addObject('Part::Feature', 'Maitre_' + sc)
        o.Shape = corps
        Import.export([o], BASE + '/STEP/Keycap_%s_sans_legende%s.step' % (sc, TAG))
        doc.removeObject(o.Name)
    with open(BASE + '/Keycaps_nomenclature' + TAG + '.csv', 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f, delimiter=';')
        w.writerow(['Id', 'Rangée', 'Sculpture', 'Couleur du corps', 'Légendes', 'Couleurs des légendes', 'x (mm)', 'z (mm)', 'Rotation (°, sens horaire)', 'Corps', 'Inserts', 'Avertissements'])
        w.writerows(nomencl)
    with open(BASE + '/Keycaps_parametres' + TAG + '.csv', 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f, delimiter=';')
        w.writerow(['Alias (feuille Params)', 'Valeur', 'Statut', 'Description (détail et source)'])
        for a, v, s0, d0 in PARAMS:
            w.writerow([a, str(P[a]).replace('.', ','), PINFO[a][0], PINFO[a][1]])
    json.dump(dict(resume=resume, touches=controles), open(BASE + '/controles_keycaps' + TAG + '.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    doc.save()
print('GLOBAL', resume['GLOBAL'], 'interférences', interf, 'dmin', resume['distance_min_voisines_mm']['min'], '%.1f s' % (time.time() - T0))
