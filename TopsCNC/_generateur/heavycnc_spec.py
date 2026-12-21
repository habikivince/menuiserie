# -*- coding: utf-8 -*-
"""
HeavyCNC (TopsCNC / createforcuriosity) - specification parametrique de l'assemblage.
Module Python pur (aucune dependance FreeCAD) : utilise par le generateur FreeCAD ET par les
scripts de plans / apercus.  Toutes les positions sont des EXPRESSIONS texte en alias de Params.

Repere machine : X = largeur (gauche -> droite), Y = profondeur (avant -> arriere), Z = vertical (haut).
Origine : coin avant-gauche de l'empattement, sol a Z=0.

Statuts : SOURCE (liste de composants createforcuriosity) / VIDEO / STL (deduit des STL de l'auteur) /
          CALCULE / INTERPRETE / ESTIME / HYPOTHESE / CATALOGUE.
"""
import re

# ------------------------------------------------------------------ paramètres
# (alias, valeur ou formule, unité, statut, description)
PARAMS = [
 # --- cadre
 ("L_cadre", "1620", "mm", "CALCULE", "Empattement carre : 1500 (traverses basses 3030x1500) + 2 x 60 (pieds 6060)"),
 ("S_pied", "60", "mm", "SOURCE", "Section des pieds 6060"),
 ("H_pied", "1000", "mm", "SOURCE", "Longueur des pieds 6060x1000 (x4, optionnels selon la page)"),
 ("H_roue", "145", "mm", "HYPOTHESE", "Hauteur sol -> dessous de la semelle (roulette) ; deduit de la cote Z=145 du STL WheelFoot (repere assemblage ?)"),
 ("E_semelle", "20", "mm", "STL", "Epaisseur de la piece imprimee WheelFoot (Z 145..165 dans le STL)"),
 ("Z_pied_bas", "H_roue + E_semelle", "mm", "CALCULE", "Dessous des pieds 6060"),
 ("Z_pied_haut", "Z_pied_bas + H_pied", "mm", "CALCULE", "Dessus des pieds 6060"),
 ("H_trav_bas", "100", "mm", "ESTIME", "Hauteur du dessous des traverses basses 3030 au-dessus du pied (images)"),
 ("Z_table", "Z_pied_haut + 30", "mm", "CALCULE", "Dessus des lattes 3030 (support du plateau sacrificiel)"),
 # --- axes Y (gauche/droite identiques)
 ("Ent_rail", "90", "mm", "STL", "Entraxe des rails (et des profils 3060 de la paire) : trous de patins des STL Y_kart/Z_kart"),
 ("X_Y_G", "60", "mm", "CALCULE", "Axe de la paire Y gauche (paire 3060 de 30 + vide 60 + 30 = 120 de large, au coin)"),
 ("X_Y_D", "L_cadre - 60", "mm", "CALCULE", "Axe de la paire Y droite"),
 ("Z_paire_h", "Z_pied_haut + 30 + 60", "mm", "CALCULE", "Dessus de la paire 3060 debout (traverse 3060 a plat de 30 sous la paire)"),
 ("Rail_L", "1500", "mm", "SOURCE", "Rail HGR20 (x6 de 1500)"),
 ("Rail_W", "20", "mm", "CATALOGUE", "Largeur rail HIWIN HGR20"),
 ("Rail_H", "17.5", "mm", "CATALOGUE", "Hauteur rail HIWIN HGR20"),
 ("Pat_L", "77.5", "mm", "CATALOGUE", "Longueur totale patin HGH20CA"),
 ("Pat_W", "44", "mm", "CATALOGUE", "Largeur patin HGH20CA"),
 ("Pat_H", "30", "mm", "CATALOGUE", "Hauteur patin HGH20CA (base du rail -> dessus)"),
 ("Pat_H1", "4.6", "mm", "CATALOGUE", "Garde au sol du patin HGH20CA"),
 ("Pat_EY", "164.5", "mm", "STL", "Entraxe des 2 patins d'un meme rail (axe Y) : STL Y_kart"),
 ("Pat_EX", "88", "mm", "STL", "Entraxe des 2 patins d'un meme rail (axe X) : STL X_kart_to_ZAxis_connector"),
 ("Pat_EZ", "134.5", "mm", "STL", "Entraxe des 2 patins d'un meme rail (axe Z) : STL Z_kart"),
 ("Y_rail_y0", "120", "mm", "HYPOTHESE", "Debut des rails Y (le bout avant de la paire, 120 mm, porte le support moteur)"),
 ("Y_course", "Rail_L - Pat_EY - Pat_L", "mm", "CALCULE", "Course Y utile : longueur de rail - encombrement des 2 patins (hypothese : butees = bout des patins)"),
 ("Pos_Y", "629", "mm", "PARAMETRE", "Position Y du chariot dans sa course (0 = avant, Y_course = arriere)"),
 ("Yk", "Y_rail_y0 + (Pat_EY + Pat_L)/2 + Pos_Y", "mm", "CALCULE", "Y du centre du chariot Y_kart"),
 ("Vis_D", "16", "mm", "SOURCE", "Diametre vis a billes SFU1605"),
 ("Vis_L", "1500", "mm", "SOURCE", "Longueur vis SFU1605 (x3 de 1500, x1 de 450)"),
 ("Vis_dep", "128", "mm", "HYPOTHESE", "Debut des vis X et Y (palier cote moteur) ; l'autre extremite entre dans la bride d'about"),
 ("Z_axe_Y", "Z_paire_h - 30", "mm", "STL", "Axe de la vis Y : mi-hauteur de la paire (support moteur XY retourne, axe a 30 sous le dessus)"),
 ("Ec_W", "52", "mm", "ESTIME", "Boitier d'ecrou DSG16H : largeur"),
 ("Ec_L", "40", "mm", "ESTIME", "Boitier d'ecrou DSG16H : longueur (axe)"),
 ("Ec_H", "40", "mm", "ESTIME", "Boitier d'ecrou DSG16H : hauteur"),
 ("Y_mot0", "Y_rail_y0 - 48", "mm", "STL", "Origine Y du support moteur XY (face palier a Y = Y_rail_y0)"),
 # --- colonnes et poutres X
 ("Z_plaque_h", "Z_paire_h + 50", "mm", "STL", "Dessus de la plaque Y_kart (dessus du patin Z_paire_h+30, plaque de 20)"),
 ("E_base", "30", "mm", "SOURCE", "Base 3060x240 a plat sur la plaque"),
 ("H_col", "325", "mm", "SOURCE", "Montants 3060x325"),
 ("Z_col_bas", "Z_plaque_h + E_base", "mm", "CALCULE", "Pied des montants"),
 ("Z_pout_h", "Z_col_bas + H_col", "mm", "INTERPRETE", "Dessus de la poutre X haute (a ras du sommet des montants)"),
 ("Gap_X", "30", "mm", "INTERPRETE", "Vide entre les deux poutres 6060 (trous d'about 90 x 30 des brides => entraxe 90 ; images : ~30-45)"),
 ("Z_pout_b", "Z_pout_h - 120 - Gap_X", "mm", "CALCULE", "Dessous de la poutre X basse"),
 ("Y_pout_av", "Yk + 30", "mm", "INTERPRETE", "Face avant des poutres (contre la face arriere des montants)"),
 ("Y_pout_c", "Y_pout_av + 30", "mm", "CALCULE", "Axe Y des poutres"),
 ("X_rail_x0", "120", "mm", "HYPOTHESE", "Debut des rails X (par analogie avec Y)"),
 ("Con_L", "150", "mm", "STL", "Largeur du connecteur X_kart_to_ZAxis"),
 ("X_cmin", "X_rail_x0 + (Pat_EX + Pat_L)/2", "mm", "CALCULE", "X mini du centre du portique mobile (patins en butee gauche)"),
 ("X_cmax", "L_cadre - 90 - Con_L/2", "mm", "CALCULE", "X maxi du centre (connecteur contre la face interieure du montant droit)"),
 ("X_course", "X_cmax - X_cmin", "mm", "CALCULE", "Course X utile (hypothese)"),
 ("Pos_X", "626", "mm", "PARAMETRE", "Position X du chariot portant l'axe Z (0 = gauche, X_course = droite)"),
 ("Xc", "X_cmin + Pos_X", "mm", "CALCULE", "X de l'axe Z"),
 ("Y_rail_X", "Y_pout_av + 15", "mm", "INTERPRETE", "Axe Y des rails X : fente avant des poutres 6060"),
 ("Z_vis_X", "Z_pout_b + 60 + Gap_X/2", "mm", "CALCULE", "Axe de la vis X : milieu du vide entre poutres"),
 # --- axe Z
 ("Zp_L", "450", "mm", "SOURCE", "Profile 30120x450"),
 ("Zp_mid", "(Z_pout_h + Z_pout_b)/2", "mm", "CALCULE", "Milieu des poutres : le profile Z est centre sur les deux rangees de boulons des connecteurs (90 mm de depassement de chaque cote)"),
 ("Zp_bas", "Zp_mid - Zp_L/2", "mm", "CALCULE", "Bas du profile Z"),
 ("Zp_haut", "Zp_bas + Zp_L", "mm", "CALCULE", "Haut du profile Z"),
 ("Y_zf", "Yk - 8", "mm", "STL", "Face avant (120) du profile Z : le profile occupe y_zf..y_zf+30 dans l'etrier du connecteur"),
 ("Z_course", "Zp_L - Pat_EZ - Pat_L", "mm", "CALCULE", "Course Z theorique (rail 450 - patins) ; reelle plus faible (supports moteur/palier)"),
 ("Pos_Z", "119", "mm", "PARAMETRE", "Position Z du chariot (0 = bas, Z_course = haut)"),
 ("Zc", "Zp_bas + (Pat_EZ + Pat_L)/2 + Pos_Z", "mm", "CALCULE", "Z du centre du chariot Z_kart"),
 ("Y_vis_Z", "Y_zf - 27", "mm", "STL", "Axe de la vis Z : 27 mm devant la face du profile (paliers End_Z et Z_Nema23_holder + gorge du Z_kart)"),
 ("Br_D", "80", "mm", "ESTIME", "Diametre de la broche (2,2 kW refroidie par eau, colliers 80 mm)"),
 ("Br_L", "230", "mm", "ESTIME", "Longueur du corps de broche"),
 ("Out_D", "6", "mm", "ESTIME", "Diametre de fraise (illustratif)"),
 ("Out_L", "50", "mm", "ESTIME", "Longueur sortie de fraise (illustratif)"),
 # --- plateau sacrificiel (optionnel)
 ("MDF_E", "18", "mm", "HYPOTHESE", "Epaisseur du plateau MDF sur les lattes (non fournie)"),
]

SECTIONS = {  # w (local x), h (local y), nb fentes par face (w-face, h-face)
 "3030": (30, 30), "3060": (30, 60), "6060": (60, 60), "30120": (30, 120),
}
SECTION_REF = {  # origine des sections reelles (_profils/sections/section_<cle>.brep), type I fente 6 (item Ligne 6)
 "3030": "Motedis Profile 30x30L I-Type Slot 6 (019597)",
 "3060": "Motedis Profile 30x60L I-Type Slot 6 (019598)",
 "6060": "Motedis Profile 60x60L I-Type Slot 6",
 "30120": "item Profile 6 120x30 light (0.0.419.08)",
}

# ------------------------------------------------------------------ outils d'expression
_ID = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")

def param_names():
    return [p[0] for p in PARAMS]

def eval_params(over=None):
    """Evalue les parametres dans l'ordre ; over = dict de surcharges numeriques."""
    P = {}
    for a, v, u, s, d in PARAMS:
        if over and a in over:
            P[a] = float(over[a])
        else:
            P[a] = float(eval(v, {"__builtins__": {}}, P))
    return P

def ev(expr, P):
    if isinstance(expr, (int, float)):
        return float(expr)
    return float(eval(expr, {"__builtins__": {}}, P))

def to_fc(expr):
    """Expression texte -> expression FreeCAD (alias prefixes 'Params.')."""
    if isinstance(expr, (int, float)):
        return repr(float(expr))
    names = set(param_names())
    return _ID.sub(lambda m: ("Params." + m.group(0)) if m.group(0) in names else m.group(0), expr)

# ------------------------------------------------------------------ rotations
def _axis_vec(s):
    sign = -1 if s[0] == '-' else 1
    ax = s[-1]
    v = [0, 0, 0]
    v["xyz".index(ax)] = sign
    return v

def rot_from(cx, cy, cz):
    """Matrice 3x3 dont les colonnes sont les images des axes locaux x,y,z (ex. '+x', '-z').
    Si la matrice est une symetrie, l'image de y est inversee (profiles symetriques)."""
    X, Y, Z = _axis_vec(cx), _axis_vec(cy), _axis_vec(cz)
    def det(X, Y, Z):
        return (X[0]*(Y[1]*Z[2]-Y[2]*Z[1]) - Y[0]*(X[1]*Z[2]-X[2]*Z[1]) + Z[0]*(X[1]*Y[2]-X[2]*Y[1]))
    if det(X, Y, Z) < 0:
        Y = [-c for c in Y]
    return tuple(tuple(r) for r in zip(X, Y, Z))   # colonnes -> matrice

I3 = ((1, 0, 0), (0, 1, 0), (0, 0, 1))

# ------------------------------------------------------------------ composants
COMPS = []

def _add(**k):
    k.setdefault("R", I3)
    k.setdefault("status", "")
    k.setdefault("note", "")
    k.setdefault("qty_group", None)
    COMPS.append(k)
    return k

def prof(id, label, sect, w_axis, h_axis, ext, L, c0, grp, status, note="", ref=None):
    """Profile alu : section centree sur c0 (debut), extrusion +ext sur L."""
    R = rot_from(w_axis, h_axis, ext)
    _add(id=id, label=label, kind="prof", sect=sect, L=str(L), t=tuple(c0), R=R, grp=grp, mat="aluminium",
         status=status, note=note, ref=ref or ("Profile alu " + sect + " (fente 6)"))

def box(id, label, mn, dims, grp, mat, status, note="", ref=""):
    _add(id=id, label=label, kind="box", dims=tuple(str(d) for d in dims), t=tuple(mn), grp=grp, mat=mat,
         status=status, note=note, ref=ref)

def cyl(id, label, axis, c0, L, D, grp, mat, status, note="", ref="", Di=None):
    """Cylindre (ou tube si Di) : base centree sur c0, axe +axis ('+x','-z',...)."""
    lz = _axis_vec(axis)
    lx = [1, 0, 0] if abs(lz[0]) != 1 else [0, 1, 0]
    ly = [lz[1]*lx[2]-lz[2]*lx[1], lz[2]*lx[0]-lz[0]*lx[2], lz[0]*lx[1]-lz[1]*lx[0]]
    R = tuple(tuple(r) for r in zip(lx, ly, lz))
    _add(id=id, label=label, kind="cyl", L=str(L), D=str(D), Di=(str(Di) if Di else None), t=tuple(c0), R=R,
         grp=grp, mat=mat, status=status, note=note, ref=ref)

def hbox(id, label, mn, dims, hole_axis, hole_c, hole_D, grp, mat, status, note="", ref=""):
    """Boite percee d'un trou rond traversant (hole_c = (a,b) coordonnees absolues dans le plan perpendiculaire)."""
    _add(id=id, label=label, kind="hbox", dims=tuple(str(d) for d in dims), t=tuple(mn), hole_axis=hole_axis,
         hole_c=tuple(hole_c), hole_D=str(hole_D), grp=grp, mat=mat, status=status, note=note, ref=ref)

def carriage(id, label, axis, ctr, grp, status, note="", flip=False):
    """Patin HGH20CA : boite 44 x 77.5 x (30-4.6) avec canal de rail. axis = direction du rail ('x','y'),
    ctr = (cx, cy, z_base_rail) centre du patin dans le plan et cote de la base du rail ; flip = patin sous le rail."""
    _add(id=id, label=label, kind="carriage", axis=axis, t=tuple(ctr), flip=flip, grp=grp, mat="patin",
         status=status, note=note, ref="Patin HIWIN HGH20CA")

def stl(id, label, name, R, t, grp, status, note="", ref="Impression 3D (STL de l'auteur)"):
    _add(id=id, label=label, kind="stl", stl=name, R=R, t=tuple(t), grp=grp, mat="imprime", status=status,
         note=note, ref=ref)

def build():
    COMPS.clear()
    # ============================== CADRE
    legs = [("AVG", "30", "30"), ("AVD", "L_cadre - 30", "30"), ("ARG", "30", "L_cadre - 30"), ("ARD", "L_cadre - 30", "L_cadre - 30")]
    for k, cx, cy in legs:
        prof("PIED_" + k, "Pied 6060 " + k, "6060", "+x", "+y", "+z", "H_pied", (cx, cy, "Z_pied_bas"), "Cadre",
             "SOURCE", "6060x1000 x4 ; position INTERPRETEE (coins, sous les traverses)")
        stl("SEM_" + k, "Semelle de roulette WheelFoot " + k, "WheelFoot", I3, ("(%s) - 25.8" % cx, "(%s) - 45" % cy, "0"), "Cadre",
            "STL", "Position HYPOTHESE : repere STL = repere assemblage (Z 145..165)")
        box("ROUE_" + k, "Roulette pivotante " + k + " (volume indicatif)", ("(%s) - 40" % cx, "(%s) - 40" % cy, "0"), (80, 80, "H_roue"), "Cadre",
            "roulette", "ESTIME", "Modele volumique simplifie : roulette non fournie dans la liste", "Roulette pivotante (non precisee)")
    # traverses basses 3030x1500 (entre les pieds)
    tb = [("G", "30", "S_pied", "+y"), ("D", "L_cadre - 30", "S_pied", "+y")]
    for k, cx, y0, ax in tb:
        prof("TRAV_" + k, "Traverse basse 3030 " + k, "3030", "+x", "+z", "+y", 1500, (cx, "S_pied", "Z_pied_bas + H_trav_bas + 15"), "Cadre",
             "SOURCE", "3030x1500 x4 ; hauteur ESTIMEE")
    for k, cy in (("AV", "30"), ("AR", "L_cadre - 30")):
        prof("TRAV_" + k, "Traverse basse 3030 " + k, "3030", "+y", "+z", "+x", 1500, ("S_pied", cy, "Z_pied_bas + H_trav_bas + 15"), "Cadre",
             "SOURCE", "3030x1500 x4 ; hauteur ESTIMEE")
    # traverses hautes 3060 a plat sur les pieds (avant / arriere)
    for k, cy in (("AV", "30"), ("AR", "L_cadre - 30")):
        prof("CHAP_" + k, "Traverse haute 3060 a plat " + k, "3060", "+z", "+y", "+x", "L_cadre", ("0", cy, "Z_pied_haut + 15"), "Cadre",
             "SOURCE", "3060x1620 (6 au total : 2 traverses + 4 profils Y) ; a plat sur les pieds : INTERPRETE")
    # lattes 3030x1620 sous la paire, le long de X
    for i in range(5):
        cy = "S_pied + 1500*%d/6" % (i + 1)
        prof("LATTE_%d" % (i + 1), "Latte 3030 n°%d" % (i + 1), "3030", "+y", "+z", "+x", "L_cadre", ("0", cy, "Z_pied_haut + 15"), "Cadre",
             "SOURCE", "3030x1620 x5 ; repartition regulière INTERPRETEE (images f_01442 / f_01502)")
    box("MDF", "Plateau sacrificiel MDF (optionnel, masque par defaut)", ("120", "S_pied", "Z_table"), (1380, 1500, "MDF_E"), "Cadre", "MDF",
        "HYPOTHESE", "Dimensions non fournies : place entre les paires Y et les traverses (1380 x 1500)")

    # ============================== AXES Y
    for s, xc in (("G", "X_Y_G"), ("D", "X_Y_D")):
        for j, sg in (("e", "-"), ("i", "+")):   # profils : xc-45 / xc+45
            prof("PY_%s%s" % (s, j), "Profil 3060 debout, paire Y %s (%d)" % (s, 1 if j == "e" else 2), "3060", "+x", "+z", "+y", "L_cadre",
                 ("(%s) %s 45" % (xc, sg), "0", "Z_paire_h - 30"), "Axe Y " + s, "SOURCE", "3060x1620 debout (30 large x 60 haut), paire entraxe 90")
        for j, sg in (("1", "-"), ("2", "+")):
            xr = "(%s) %s 45" % (xc, sg)
            box("RAILY_%s%s" % (s, j), "Rail HGR20 1500, Y %s (%s)" % (s, j), ("%s - Rail_W/2" % xr, "Y_rail_y0", "Z_paire_h"), ("Rail_W", "Rail_L", "Rail_H"), "Axe Y " + s,
                "rail", "SOURCE", "HGR20x1500 (x6)", "Rail HIWIN HGR20")
            for q, dy in (("a", "- Pat_EY/2"), ("b", "+ Pat_EY/2")):
                carriage("PATY_%s%s%s" % (s, j, q), "Patin HGH20CA, Y %s %s%s" % (s, j, q), "y", (xr, "Yk %s" % dy, "Z_paire_h"), "Axe Y " + s,
                         "SOURCE", "HGH20CA x16 (patins Y : 8)")
        cyl("VISY_" + s, "Vis a billes SFU1605 1500, Y " + s, "+y", (xc, "Vis_dep", "Z_axe_Y"), "Vis_L", "Vis_D", "Axe Y " + s, "vis", "SOURCE",
            "SFU1605x1500 ; debut ESTIME", "SFU1605")
        hbox("ECY_" + s, "Boitier d'ecrou DSG16H, Y " + s, ("(%s) - Ec_W/2" % xc, "Yk - Ec_L/2", "Z_axe_Y - Ec_H/2"), ("Ec_W", "Ec_L", "Ec_H"), "y",
             (xc, "Z_axe_Y"), "Vis_D + 0.6", "Axe Y " + s, "ecrou", "ESTIME", "Boitier DSG16H simplifie (box 52x40x40, alesage 16)", "DSG16H (ecrou SFU1605)")
        stl("YKART_" + s, "Plaque Y_kart " + s, "Y_kart", I3, ("(%s) - 5" % xc, "Yk - 20", "Z_paire_h + 35"), "Axe Y " + s, "STL",
            "Repere STL : trous de patins a x=-40/50 (c/c 90), y=-62,25/+102,25 ; plaque posee sur les patins")
        stl("DSGY_" + s, "Entretoise DSG16H_to_YAxis_Kart " + s, "DSG16H_to_YAxis_Kart", I3, ("(%s) - 20" % xc, "Yk - 12", "Z_paire_h + 15"), "Axe Y " + s,
            "STL", "Face +z contre le dessous de la plaque ; ecrou sous l'entretoise (gabarit 40x50 / 40x24)")
        R_mot = ((0, 1, 0), (1, 0, 0), (0, 0, -1))
        stl("MOTY_" + s, "Support moteur XY (axe Y) " + s, "XY_Nema23_holder_part1", R_mot, (xc, "Y_mot0", "Z_paire_h + 15"), "Axe Y " + s, "STL",
            "Retourne sur le dessus de la paire ; trous de socle a 90 (centres des profils) ; moteur dans le vide de 60 ; axe a 30 sous le dessus")
        stl("MOTY2_" + s, "Couvercle palier XY (part2) " + s, "XY_Nema23_holder_part2", R_mot, (xc, "Y_mot0", "Z_paire_h + 15"), "Axe Y " + s, "STL",
            "Meme repere que le support (part2 = End_bearing_holder_part2, doublon)")
        box("NEMAY_" + s, "Moteur NEMA23 (3 Nm, 4,2 A), Y " + s, ("(%s) - 28.2" % xc, "Y_mot0 - 28 - 112", "Z_axe_Y - 28.2"), (56.4, 112, 56.4), "Axe Y " + s,
            "moteur", "ESTIME", "NEMA23 3 Nm ~ 112 mm de long (video : ~112) ; face de bride contre le cadre du support (cadre 56 x 56 a x=-28 dans le STL)", "Moteur pas a pas NEMA23 4,2 A / 3 Nm")
        R_end = ((1, 0, 0), (0, 0, -1), (0, 1, 0))
        stl("ENDY_" + s, "Bride d'about End_bearing_holder_6mm_Y " + s, "End_bearing_holder_6mm_Y", R_end, (xc, "L_cadre + 34", "Z_axe_Y"), "Axe Y " + s, "STL",
            "Sur la face d'about arriere de la paire (trous 90 x 30) ; poche de palier vers l'exterieur ; axe a mi-hauteur de la paire (59,5 de haut = 60)")
        # colonne
        prof("BASE_" + s, "Base 3060x240 a plat sur la plaque " + s, "3060", "+z", "+x", "+y", 240, (xc, "Yk - 120", "Z_plaque_h + E_base/2"), "Colonne " + s,
             "SOURCE", "3060x240 (x2) a plat (trous de plaque x=-10/20 aux stations des patins) ; epaisseur 30 = petit cote du 3060")
        prof("MONT_%s1" % s, "Montant 3060x325 " + s + " (1)", "3060", "+x", "+y", "+z", "H_col", ("(%s) - 15" % xc, "Yk", "Z_col_bas"), "Colonne " + s, "SOURCE",
             "3060x325 (x4) : deux montants cote a cote, section 60 x 60 : INTERPRETE")
        prof("MONT_%s2" % s, "Montant 3060x325 " + s + " (2)", "3060", "+x", "+y", "+z", "H_col", ("(%s) + 15" % xc, "Yk", "Z_col_bas"), "Colonne " + s, "SOURCE",
             "3060x325 (x4)")
    # ============================== AXE X (portique)
    for k, cz in (("H", "Z_pout_h - 30"), ("B", "Z_pout_b + 30")):
        prof("POUTRE_" + k, "Poutre X 6060x1620 (%s)" % ("haute" if k == "H" else "basse"), "6060", "+y", "+z", "+x", "L_cadre", ("0", "Y_pout_c", cz), "Axe X",
             "SOURCE", "6060x1620 x2, entraxe 60+Gap_X ; hauteur INTERPRETEE")
    box("RAILX_H", "Rail HGR20 1500, X haut (dessus de la poutre haute)", ("X_rail_x0", "Y_rail_X - Rail_W/2", "Z_pout_h"), ("Rail_L", "Rail_W", "Rail_H"), "Axe X", "rail", "SOURCE",
        "HGR20x1500", "Rail HIWIN HGR20")
    box("RAILX_B", "Rail HGR20 1500, X bas (dessous de la poutre basse)", ("X_rail_x0", "Y_rail_X - Rail_W/2", "Z_pout_b - Rail_H"), ("Rail_L", "Rail_W", "Rail_H"), "Axe X", "rail",
        "SOURCE", "HGR20x1500", "Rail HIWIN HGR20")
    for q, dx in (("a", "- Pat_EX/2"), ("b", "+ Pat_EX/2")):
        carriage("PATX_H%s" % q, "Patin HGH20CA, X haut " + q, "x", ("Xc %s" % dx, "Y_rail_X", "Z_pout_h"), "Axe X", "SOURCE", "")
        carriage("PATX_B%s" % q, "Patin HGH20CA, X bas " + q, "x", ("Xc %s" % dx, "Y_rail_X", "Z_pout_b"), "Axe X", "SOURCE", "", flip=True)
    stl("CONX_H", "Connecteur X_kart_to_ZAxis (haut)", "X_kart_to_ZAxis_connector", I3, ("Xc + 51", "Yk + 29", "Z_pout_h + 20"), "Axe X", "STL",
        "Etrier de 120 de large (profile 30120) ; patins sous la face z=10 ; rangee de boulons a z=40")
    stl("CONX_B", "Connecteur X_kart_to_ZAxis (bas, retourne)", "X_kart_to_ZAxis_connector", ((-1, 0, 0), (0, 1, 0), (0, 0, -1)), ("Xc - 51", "Yk + 29", "Z_pout_b - 20"), "Axe X",
        "STL", "Rotation 180 deg autour de Y")
    cyl("VISX", "Vis a billes SFU1605 1500, X", "+x", ("Vis_dep", "Y_pout_c", "Z_vis_X"), "Vis_L", "Vis_D", "Axe X", "vis", "SOURCE", "dans le vide entre poutres (hypothese)", "SFU1605")
    cyl("ECX", "Ecrou SFU1605 (X)", "+x", ("Xc - 20", "Y_pout_c", "Z_vis_X"), 40, 28, "Axe X", "ecrou", "ESTIME", "tube Ø28 / Ø16,6 : ecrou seul (boitier non place)", "SFU1605", Di="Vis_D + 0.6")
    R_endx = ((0, 0, -1), (0, 1, 0), (1, 0, 0))
    stl("ENDX", "Bride d'about End_bearing_holder_5mm_X (droite)", "End_bearing_holder_5mm_X", R_endx, ("L_cadre + 34", "Y_pout_c", "Z_vis_X"), "Axe X", "STL",
        "Sur la face d'about droite des deux poutres (trous 90 vertical x 30)")
    # ============================== AXE Z
    prof("PZ", "Profile Z 30120x450", "30120", "+y", "+x", "+z", "Zp_L", ("Xc", "Y_zf + 15", "Zp_bas"), "Axe Z", "SOURCE",
         "Section 30 (y) x 120 (x) ; dans l'etrier des connecteurs", ref="Profile alu 30120 (fente 6)")
    for j, sg in (("1", "-"), ("2", "+")):
        box("RAILZ_" + j, "Rail HGR20 450, Z (%s)" % j, ("Xc %s 45 - Rail_W/2" % sg, "Y_zf - Rail_H", "Zp_bas"), ("Rail_W", "Rail_H", 450), "Axe Z", "rail", "SOURCE", "HGR20x450 (x2)",
            "Rail HIWIN HGR20")
        for q, dz in (("a", "- Pat_EZ/2"), ("b", "+ Pat_EZ/2")):
            _add(id="PATZ_%s%s" % (j, q), label="Patin HGH20CA, Z %s%s" % (j, q), kind="carriage", axis="z", t=("Xc %s 45" % sg, "Y_zf", "Zc %s" % dz), flip=False, grp="Axe Z",
                 mat="patin", status="SOURCE", note="", ref="Patin HIWIN HGH20CA")
    cyl("VISZ", "Vis a billes SFU1605 450, Z", "+z", ("Xc", "Y_vis_Z", "Zp_bas - 5"), 450, "Vis_D", "Axe Z", "vis", "SOURCE", "SFU1605x450", "SFU1605")
    cyl("ECZ", "Ecrou SFU1605 (Z)", "+z", ("Xc", "Y_vis_Z", "Zc - 20"), 40, 28, "Axe Z", "ecrou", "ESTIME", "", "SFU1605", Di="Vis_D + 0.6")
    R_zk = ((1, 0, 0), (0, 0, -1), (0, 1, 0))
    stl("ZKART", "Plaque broche Z_kart", "Z_kart", R_zk, ("Xc - 5", "Y_zf - 30", "Zc - 5"), "Axe Z", "STL", "Dos (z=0) sur les patins ; gorge de 18 x 7 pour la vis a 27 devant le profile")
    stl("ZKEND", "ZKart_end_dragchain", "ZKart_end_dragchain", R_zk, ("Xc - 5", "Y_zf - 30", "Zc - 5"), "Axe Z", "STL", "Meme repere que Z_kart (z 32..55 sur la face avant)")
    R_zt = ((1, 0, 0), (0, -1, 0), (0, 0, -1))
    t_zt = ("Xc", "Y_zf", "Zp_haut - 57")
    stl("ZMOT1", "Z_Nema23_holder_part1 (etrier haut de profile Z)", "Z_Nema23_holder_part1", R_zt, t_zt, "Axe Z", "STL",
        "Etrier de 120 (profile 30120) ; plaque moteur part2 sur le haut du profile (z=-57 du STL)")
    stl("ZMOT2", "Z_Nema23_holder_part2 (plaque moteur)", "Z_Nema23_holder_part2", R_zt, t_zt, "Axe Z", "STL", "Meme repere que part1")
    stl("ZMOT3", "Z_Nema23_holder_part3 (couvercle de palier)", "Z_Nema23_holder_part3", R_zt, t_zt, "Axe Z", "STL", "Meme repere que part1")
    stl("ZSPC", "Nema23_Holder_Bearing_Spacer", "Nema23_Holder_Bearing_Spacer", R_zt, t_zt, "Axe Z", "STL", "Meme repere (disque Ø31 dans la poche de palier)")
    box("NEMAZ", "Moteur NEMA23 (Z)", ("Xc - 28.2", "Y_vis_Z - 28.2", "Zp_haut + 15"), (56.4, 56.4, 112), "Axe Z", "moteur", "ESTIME", "sur la plaque moteur (part2)", "Moteur pas a pas NEMA23 4,2 A / 3 Nm")
    stl("ENDZ1", "End_Z_bearing_holder_part1 (palier bas)", "End_Z_bearing_holder_part1", I3, ("Xc - 60", "Y_zf", "Zp_bas - 15"), "Axe Z", "STL", "Plaque de 120 sous le profile (trous centraux 4 x 30)")
    stl("ENDZ2", "End_Z_bearing_holder_part2 (couvercle palier)", "End_Z_bearing_holder_part2", I3, ("Xc - 60", "Y_zf", "Zp_bas - 15"), "Axe Z", "STL", "Meme repere")
    # broche
    hbox("COLL", "Collier de broche (aluminium, 2 demi-coquilles)", ("Xc - 75", "Y_zf - 165", "Zc - 100"), (150, 105, 84), "z", ("Xc", "Y_zf - 125"), "Br_D", "Axe Z",
         "collier", "ESTIME", "Collier metallique (hors liste) : 2 x 3 vis M8 sur Z_kart (trous M8 a 129 x 30)", "Collier alu pour broche Ø80")
    cyl("BROCHE", "Broche 2,2 kW refroidie par eau (Ø80)", "+z", ("Xc", "Y_zf - 125", "Zc - 58 - 115"), "Br_L", "Br_D", "Axe Z", "broche", "SOURCE",
        "2,2 kW (ou 1,5 kW) refroidie par eau ; dimensions ESTIMEES", "Broche 2,2 kW refroidie par eau")
    cyl("FRAISE", "Fraise (illustratif)", "-z", ("Xc", "Y_zf - 125", "Zc - 58 - 115"), "Out_L", "Out_D", "Axe Z", "acier", "ESTIME", "illustratif", "")
    return COMPS

def carriage_geom(c, P):
    """Retourne (corps_min, corps_dim, canal_min, canal_dim) en coordonnees monde (listes de 3 flottants)."""
    cx, cy, zb = (ev(c["t"][0], P), ev(c["t"][1], P), ev(c["t"][2], P))
    L, W, H, H1, RH = P["Pat_L"], P["Pat_W"], P["Pat_H"], P["Pat_H1"], P["Rail_H"]
    cw = 20.4
    ax = c["axis"]
    if ax == "x":
        bmin = [cx - L/2, cy - W/2, 0]; bd = [L, W, H - H1]
        cmin = [cx - L/2 - 1, cy - cw/2, 0]; cd = [L + 2, cw, RH + 0.2 - H1]
        if not c.get("flip"):
            bmin[2] = zb + H1; cmin[2] = zb + H1 - 0.01
        else:
            bmin[2] = zb - H; cmin[2] = zb - RH - 0.2
    elif ax == "y":
        bmin = [cx - W/2, cy - L/2, 0]; bd = [W, L, H - H1]
        cmin = [cx - cw/2, cy - L/2 - 1, 0]; cd = [cw, L + 2, RH + 0.2 - H1]
        if not c.get("flip"):
            bmin[2] = zb + H1; cmin[2] = zb + H1 - 0.01
        else:
            bmin[2] = zb - H; cmin[2] = zb - RH - 0.2
    else:   # 'z' : rail sur la face avant (normale -y), cz = centre en z, yb = face
        yb = cy
        cz = zb
        bmin = [cx - W/2, yb - H, cz - L/2]; bd = [W, H - H1, L]
        cmin = [cx - cw/2, yb - RH - 0.2, cz - L/2 - 1]; cd = [cw, RH + 0.2 - H1, L + 2]
        cmin[1] = yb - RH - 0.2
    return bmin, bd, cmin, cd

# pieces imprimees fournies mais non placees (rangee d'exposition devant la machine)
STL_NONPLACEES = [
 ("DSG16H_to_XKart", "Adaptateur d'ecrou X (plaque 90x55x18)", "motif 60x35 / 24x40 ; fixation precise non etablie"),
 ("XY_Nema23_holder_part1", "Support moteur XY (axe X)", "moteur X : montage non etabli (vide entre poutres = 30 mm < moteur)"),
 ("XY_Nema23_holder_part2", "Couvercle de palier XY (axe X)", "idem"),
 ("Nema23_cover_part1", "Capot moteur (part1) : cadre creux 52 x 90 x 22,5", "position non etablie : dans le repere Z_Nema23_holder il chevauche le moteur (16,7 cm3) -> n'est pas un manchon autour du moteur"),
 ("Nema23_cover_part2", "Capot moteur (part2)", "idem"),
 ("Nema23_spacer_if_needed", "Cale facultative support moteur", "6 x 59,5 x 60 ; a placer entre bride moteur et support si besoin"),
 ("Nema23_Holder_Bearing_Spacer", "Disque d'appui de palier - exemplaire supplementaire", "idem"),
 ("Dragchain_connector_X_to_Z", "Connecteur de chaine porte-cables X->Z", "repere non etabli"),
 ("dragchain_support_x_to_y", "Support de chaine X->Y", "repere non etabli"),
 ("drag_chain_rail_holder_X", "Support de chaine sur rail X", "repere non etabli"),
 ("drag_chain_rail_holder_Y", "Support de chaine sur rail Y", "repere non etabli"),
 ("drag_chain_rail_holder_claps", "Clapets support de chaine", "repere non etabli"),
 ("dragchain", "Maillon de chaine porte-cables", "repete N fois"),
 ("dragchain_claps", "Clapet de maillon", "repete N fois"),
 ("End_dragchain_female", "Embout de chaine femelle", "repere non etabli"),
 ("End_dragchain_male", "Embout de chaine male", "repere non etabli"),
 ("End_bearing_holder_part2", "Couvercle de palier (doublon de XY_Nema23_holder_part2)", "geometrie identique (10 x 45 x 45) ; usage avec les brides d'about (non etabli)"),
]

# quincaillerie et pieces de liste NON modelisees (nomenclature seulement)
BOM_EXTRA = [
 ("Profile 6060x145 (jonction Y/X)", 2, "SOURCE", "position non etablie (jonction Y/X)"),
 ("Profile 3060x240 (base de colonne)", 2, "SOURCE", "modelise (2 BASE_)"),
 ("Equerre 6060 (supports)", 8, "SOURCE", "non modelisee"),
 ("Equerre 3030", 40, "SOURCE", "non modelisee"),
 ("Plaque perforee 60x120 (8 trous Ø6)", 10, "SOURCE", "non modelisee"),
 ("Plaque perforee 30x90 (3 trous Ø6)", 10, "SOURCE", "non modelisee"),
 ("Plaque d'angle 90° 120x120 (12 trous Ø6)", 4, "SOURCE", "non modelisee (gousset base de colonne)"),
 ("Driver moteur pas a pas", 4, "SOURCE", "non modelise"),
 ("Variateur (VFD) pour broche", 1, "SOURCE", "non modelise"),
 ("Carte Arduino / GRBL + convertisseur PWM 5->10 V", 1, "SOURCE", "non modelise"),
 ("Vis M5x10", 100, "SOURCE", "non modelisee"),
 ("Vis M5x18", 400, "SOURCE", "non modelisee"),
 ("Vis M5x50", 20, "SOURCE", "non modelisee"),
 ("Vis M6x16", 50, "SOURCE", "non modelisee"),
 ("Ecrou en T M5 (fente 6)", 500, "SOURCE", "non modelise"),
 ("Chaines porte-cables (~1 kg de plastique)", 1, "SOURCE", "plastique total ~4 kg (~5 kg avec chaines)"),
]

# couleurs (R,G,B 0..1) pour FreeCAD / apercus
COLORS = {
 "aluminium": (0.78, 0.79, 0.81), "rail": (0.25, 0.26, 0.28), "patin": (0.20, 0.65, 0.30), "vis": (0.55, 0.55, 0.58),
 "ecrou": (0.45, 0.45, 0.48), "moteur": (0.10, 0.10, 0.11), "imprime": (0.97, 0.97, 0.95), "broche": (0.62, 0.64, 0.68),
 "collier": (0.70, 0.72, 0.76), "roulette": (0.20, 0.20, 0.22), "MDF": (0.80, 0.66, 0.46), "acier": (0.5, 0.5, 0.5),
}

STL_DIR = "STL_createforcuriosity"
