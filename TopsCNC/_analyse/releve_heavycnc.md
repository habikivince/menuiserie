# Relevé — HeavyCNC « Heavy Metal » (TopsCNC / Create For Curiosity)

Date : 15/11/2026, mis à jour le 01/12/2026 (sections réelles des profilés). Relevé établi pour la reconstruction paramétrique FreeCAD de la machine.
Repère : X gauche→droite, Y avant (opérateur)→arrière, Z vers le haut, sol à Z = 0, origine au coin avant-gauche de l'empattement.

## 1. Sources et niveau de lecture

| Source | Contenu | Utilisation | Limite |
|---|---|---|---|
| **Vidéo** « TopsCNC HeavyMetal : Ma nouvelle CNC DIY Enorme, Imprimée en 3D », chaîne Create For Curiosity, publiée le 22/06/2021, 16 min 55 s, 1920×1080, 25 i/s (https://www.youtube.com/watch?v=USBe1YniGIM) | architecture de la machine, assemblage, vues de la machine terminée | lecture sur images (29 images clés extraites) pour l'architecture et les positions relatives | **bande son = musique seule** (transcription : « [Musique] » toutes les 25 s) : aucune cote n'est prononcée. Toute cote vient donc de la liste, des STL, du catalogue ou du calcul. |
| **Page « composants »** du design « TopsCNC Heavy Metal » (auteur Topsie, 18/04/2022) https://createforcuriosity.com/fr/designs/topscnc-heavy-metal | liste des profilés, rails, patins, vis, moteurs, plaques, visserie et **quantités des pièces imprimées** ; plastique ≈ 4 kg (≈ 5 kg avec chaînes) | statut **SOURCE** | surface utile / courses **non indiquées** ; licence non indiquée ; STL derrière connexion (fournis par Vincent). |
| **Article** « Présentation de la TopsCNC Heavy Metal » (18/04/2022) https://createforcuriosity.com/fr/articles/topscnc-heavy-metal | — | **NON LU** | la page est interdite aux robots (robots.txt) : je ne l'ai pas contournée. Si l'article donne courses, zone utile ou plans, je ne les ai pas. |
| **30 fichiers STL** de l'auteur (dossier `STL_createforcuriosity`) | géométrie exacte des 30 pièces imprimées | statut **MESURÉ (STL)** : encombrements, trous (entraxes patins 164,5 / 88 / 134,5 mm), plaques, brides | l'assemblage des pièces n'est pas dans les STL : positions déduites des trous et des cotes d'interface. |
| **Catalogue HIWIN série HG** (https://almotion.nl/wp-content/uploads/2020/01/HG_QH_serie.pdf) | patin HGH20CA : H 30, H1 4,6, W 44, L 77,5 ; rail HGR20 : largeur 20, hauteur 17,5 | statut **DONNÉE (catalogue)** | — |

Statuts utilisés : SOURCE (liste de composants), MESURÉ (STL), DONNÉE (catalogue), CALCULÉ (formule de la feuille Params), INTERPRÉTÉ (lu dans les images de la vidéo et cohérent avec les STL), ESTIMÉ (valeur plausible non vérifiée), HYPOTHÈSE (choix de modélisation à confirmer).

## 2. Architecture (INTERPRÉTÉ à partir de la vidéo et des STL)

- **Cadre / table** : 4 pieds 6060×1000, traverses basses 3030×1500, traverses hautes 3060×1620 à plat, 5 lattes 3030×1620 sous le plateau sacrificiel ; semelles imprimées « WheelFoot » ×4 sur roulettes.
- **Axe Y** : deux paires de profilés 3060×1620 debout (entraxe des rails 90 mm), un rail HGR20×1500 sur chaque profilé (2 rails, 4 patins HGH20CA par côté), vis à billes SFU1605×1500 entre les deux profilés, moteur NEMA23 en about avant.
- **Colonnes** : sur chaque chariot Y (pièce imprimée Y_kart), une base 3060×240 à plat portant deux montants 3060×325.
- **Axe X** : deux poutres 6060×1620 (haute et basse) entre les colonnes ; rail HGR20×1500 sur le dessus de la poutre haute et un sous la poutre basse (4 patins), vis SFU1605×1500 dans le vide entre les poutres.
- **Axe Z** : profilé 30×120×450 traversant les deux connecteurs X_kart_to_ZAxis ; 2 rails HGR20×450, 4 patins, vis SFU1605×450 ; Z_kart (imprimé) porte le collier de broche 2,2 kW refroidie par eau.
- **Motorisation** : 4 moteurs NEMA23 4,2 A / 3 Nm + drivers (X, Y gauche, Y droit, Z), Arduino/GRBL, variateur (VFD).

## 3. Cotes principales (valeurs actuelles du modèle)

| Grandeur | Valeur | Statut |
|---|---|---|
| Empattement (axes des pieds) | 1620 × 1620 mm | CALCULÉ |
| Encombrement hors tout | 1669 × 1722 × 1937 mm (X −15…1654, Y −68…1654, Z 0…1937) | CALCULÉ |
| Dessus des lattes | 1195 mm | CALCULÉ (roulettes HYPOTHÈSE) |
| Course X (axe broche) | 1252 mm | CALCULÉ — hypothèse : butées = bout des patins |
| Course Y | 1258 mm | CALCULÉ — idem |
| Course Z | 238 mm | CALCULÉ — réelle plus faible (supports moteur / palier) |
| Rails | HGR20 ×6 de 1500, ×2 de 450 | SOURCE |
| Patins | HGH20CA ×16 | SOURCE |
| Vis | SFU1605 ×3 de 1500, ×1 de 450 | SOURCE |
| Broche | 2,2 kW Ø80 × 230 mm | SOURCE (type) / ESTIMÉ (dimensions) |

## 4. Paramètres du modèle (feuille « Params »)

| Alias | Valeur | Unité | Statut | Description |
|---|---|---|---|---|
| L_cadre | 1620 | mm | CALCULÉ | Empattement carre : 1500 (traverses basses 3030x1500) + 2 x 60 (pieds 6060) |
| S_pied | 60 | mm | SOURCE | Section des pieds 6060 |
| H_pied | 1000 | mm | SOURCE | Longueur des pieds 6060x1000 (x4, optionnels selon la page) |
| H_roue | 145 | mm | HYPOTHÈSE | Hauteur sol -> dessous de la semelle (roulette) ; deduit de la cote Z=145 du STL WheelFoot (repere assemblage ?) |
| E_semelle | 20 | mm | MESURÉ (STL) | Epaisseur de la piece imprimee WheelFoot (Z 145..165 dans le STL) |
| Z_pied_bas | 165 | mm | CALCULÉ | Dessous des pieds 6060 |
| Z_pied_haut | 1165 | mm | CALCULÉ | Dessus des pieds 6060 |
| H_trav_bas | 100 | mm | ESTIMÉ | Hauteur du dessous des traverses basses 3030 au-dessus du pied (images) |
| Z_table | 1195 | mm | CALCULÉ | Dessus des lattes 3030 (support du plateau sacrificiel) |
| Ent_rail | 90 | mm | MESURÉ (STL) | Entraxe des rails (et des profils 3060 de la paire) : trous de patins des STL Y_kart/Z_kart |
| X_Y_G | 60 | mm | CALCULÉ | Axe de la paire Y gauche (paire 3060 de 30 + vide 60 + 30 = 120 de large, au coin) |
| X_Y_D | 1560 | mm | CALCULÉ | Axe de la paire Y droite |
| Z_paire_h | 1255 | mm | CALCULÉ | Dessus de la paire 3060 debout (traverse 3060 a plat de 30 sous la paire) |
| Rail_L | 1500 | mm | SOURCE | Rail HGR20 (x6 de 1500) |
| Rail_W | 20 | mm | DONNÉE (catalogue) | Largeur rail HIWIN HGR20 |
| Rail_H | 17.5 | mm | DONNÉE (catalogue) | Hauteur rail HIWIN HGR20 |
| Pat_L | 77.5 | mm | DONNÉE (catalogue) | Longueur totale patin HGH20CA |
| Pat_W | 44 | mm | DONNÉE (catalogue) | Largeur patin HGH20CA |
| Pat_H | 30 | mm | DONNÉE (catalogue) | Hauteur patin HGH20CA (base du rail -> dessus) |
| Pat_H1 | 4.6 | mm | DONNÉE (catalogue) | Garde au sol du patin HGH20CA |
| Pat_EY | 164.5 | mm | MESURÉ (STL) | Entraxe des 2 patins d'un meme rail (axe Y) : STL Y_kart |
| Pat_EX | 88 | mm | MESURÉ (STL) | Entraxe des 2 patins d'un meme rail (axe X) : STL X_kart_to_ZAxis_connector |
| Pat_EZ | 134.5 | mm | MESURÉ (STL) | Entraxe des 2 patins d'un meme rail (axe Z) : STL Z_kart |
| Y_rail_y0 | 120 | mm | HYPOTHÈSE | Debut des rails Y (le bout avant de la paire, 120 mm, porte le support moteur) |
| Y_course | 1258 | mm | CALCULÉ | Course Y utile : longueur de rail - encombrement des 2 patins (hypothese : butees = bout des patins) |
| Pos_Y | 629 | mm | PARAMÈTRE | Position Y du chariot dans sa course (0 = avant, Y_course = arriere) |
| Yk | 870 | mm | CALCULÉ | Y du centre du chariot Y_kart |
| Vis_D | 16 | mm | SOURCE | Diametre vis a billes SFU1605 |
| Vis_L | 1500 | mm | SOURCE | Longueur vis SFU1605 (x3 de 1500, x1 de 450) |
| Vis_dep | 128 | mm | HYPOTHÈSE | Debut des vis X et Y (palier cote moteur) ; l'autre extremite entre dans la bride d'about |
| Z_axe_Y | 1225 | mm | MESURÉ (STL) | Axe de la vis Y : mi-hauteur de la paire (support moteur XY retourne, axe a 30 sous le dessus) |
| Ec_W | 52 | mm | ESTIMÉ | Boitier d'ecrou DSG16H : largeur |
| Ec_L | 40 | mm | ESTIMÉ | Boitier d'ecrou DSG16H : longueur (axe) |
| Ec_H | 40 | mm | ESTIMÉ | Boitier d'ecrou DSG16H : hauteur |
| Y_mot0 | 72 | mm | MESURÉ (STL) | Origine Y du support moteur XY (face palier a Y = Y_rail_y0) |
| Z_plaque_h | 1305 | mm | MESURÉ (STL) | Dessus de la plaque Y_kart (dessus du patin Z_paire_h+30, plaque de 20) |
| E_base | 30 | mm | SOURCE | Base 3060x240 a plat sur la plaque |
| H_col | 325 | mm | SOURCE | Montants 3060x325 |
| Z_col_bas | 1335 | mm | CALCULÉ | Pied des montants |
| Z_pout_h | 1660 | mm | INTERPRÉTÉ | Dessus de la poutre X haute (a ras du sommet des montants) |
| Gap_X | 30 | mm | INTERPRÉTÉ | Vide entre les deux poutres 6060 (trous d'about 90 x 30 des brides => entraxe 90 ; images : ~30-45) |
| Z_pout_b | 1510 | mm | CALCULÉ | Dessous de la poutre X basse |
| Y_pout_av | 900 | mm | INTERPRÉTÉ | Face avant des poutres (contre la face arriere des montants) |
| Y_pout_c | 930 | mm | CALCULÉ | Axe Y des poutres |
| X_rail_x0 | 120 | mm | HYPOTHÈSE | Debut des rails X (par analogie avec Y) |
| Con_L | 150 | mm | MESURÉ (STL) | Largeur du connecteur X_kart_to_ZAxis |
| X_cmin | 202.75 | mm | CALCULÉ | X mini du centre du portique mobile (patins en butee gauche) |
| X_cmax | 1455 | mm | CALCULÉ | X maxi du centre (connecteur contre la face interieure du montant droit) |
| X_course | 1252.25 | mm | CALCULÉ | Course X utile (hypothese) |
| Pos_X | 626 | mm | PARAMÈTRE | Position X du chariot portant l'axe Z (0 = gauche, X_course = droite) |
| Xc | 828.75 | mm | CALCULÉ | X de l'axe Z |
| Y_rail_X | 915 | mm | INTERPRÉTÉ | Axe Y des rails X : fente avant des poutres 6060 |
| Z_vis_X | 1585 | mm | CALCULÉ | Axe de la vis X : milieu du vide entre poutres |
| Zp_L | 450 | mm | SOURCE | Profile 30120x450 |
| Zp_mid | 1585 | mm | CALCULÉ | Milieu des poutres : le profile Z est centre sur les deux rangees de boulons des connecteurs (90 mm de depassement de chaque cote) |
| Zp_bas | 1360 | mm | CALCULÉ | Bas du profile Z |
| Zp_haut | 1810 | mm | CALCULÉ | Haut du profile Z |
| Y_zf | 862 | mm | MESURÉ (STL) | Face avant (120) du profile Z : le profile occupe y_zf..y_zf+30 dans l'etrier du connecteur |
| Z_course | 238 | mm | CALCULÉ | Course Z theorique (rail 450 - patins) ; reelle plus faible (supports moteur/palier) |
| Pos_Z | 119 | mm | PARAMÈTRE | Position Z du chariot (0 = bas, Z_course = haut) |
| Zc | 1585 | mm | CALCULÉ | Z du centre du chariot Z_kart |
| Y_vis_Z | 835 | mm | MESURÉ (STL) | Axe de la vis Z : 27 mm devant la face du profile (paliers End_Z et Z_Nema23_holder + gorge du Z_kart) |
| Br_D | 80 | mm | ESTIMÉ | Diametre de la broche (2,2 kW refroidie par eau, colliers 80 mm) |
| Br_L | 230 | mm | ESTIMÉ | Longueur du corps de broche |
| Out_D | 6 | mm | ESTIMÉ | Diametre de fraise (illustratif) |
| Out_L | 50 | mm | ESTIMÉ | Longueur sortie de fraise (illustratif) |
| MDF_E | 18 | mm | HYPOTHÈSE | Epaisseur du plateau MDF sur les lattes (non fournie) |

## 5. Composants achetés — liste de la source et modèle

| Désignation | Dimensions | Q. modèle | Q. liste | Statut |
|---|---|---|---|---|
| Profilé alu 30120 fente 6 | 30120 x 450 | 1 | 1 | SOURCE |
| Profilé alu 3030 fente 6 | 3030 x 1620 | 5 | 5 | SOURCE |
| Profilé alu 3030 fente 6 | 3030 x 1500 | 4 | 4 | SOURCE |
| Profilé alu 3060 fente 6 | 3060 x 1620 | 6 | 6 | SOURCE |
| Profilé alu 3060 fente 6 | 3060 x 325 | 4 | 4 | SOURCE |
| Profilé alu 3060 fente 6 | 3060 x 240 | 2 | 2 | SOURCE |
| Profilé alu 6060 fente 6 | 6060 x 1620 | 2 | 2 | SOURCE |
| Profilé alu 6060 fente 6 | 6060 x 1000 | 4 | 4 | SOURCE |
| Rail HIWIN HGR20 | HGR20 x 1500 | 6 | 6 | SOURCE |
| Rail HIWIN HGR20 | HGR20 x 450 | 2 | 2 | SOURCE |
| Patin HIWIN HGH20CA | 44 x 77,5 x 30 | 16 | 16 | SOURCE |
| Vis à billes SFU1605 | Ø16 x 1500 | 3 | 3 | SOURCE |
| Vis à billes SFU1605 | Ø16 x 450 | 1 | 1 | SOURCE |
| Écrou SFU1605 / boîtier DSG16H (simplifié) | boîtier 52x40x40 (Y) ; tube Ø28x40 (X, Z) | 4 |  | ESTIMÉ |
| Moteur pas à pas NEMA23 4,2 A / 3 Nm | 56,4 x 56,4 x 112 (estimé) | 3 | 4 | SOURCE |
| Broche 2,2 kW refroidie par eau | Ø80 x 230 (estimé) | 1 | 1 | SOURCE |
| Collier de broche 2 demi-coquilles (hors liste) | 150 x 105 x 84 (estimé) | 1 |  | ESTIMÉ |

Hors modèle (SOURCE mais non modélisés) : équerres alu 6060 ×8 et 3030 ×40, plaques perforées 60×120 ×10, 30×90 ×10 et d'angle 90° 120×120 ×4, drivers ×4, variateur de broche, carte Arduino/GRBL + convertisseur PWM 5→10 V, visserie (≈ M5×10 ×100, M5×18 ×400, M5×50 ×20, M6×16 ×50), écrous en T M5 ≈ 500, profilés 6060×145 ×2 (« jonction Y/X », position non établie).

## 6. Pièces imprimées (30 STL) — quantités de la source et modèle

| Pièce imprimée (STL) | Volume | Q. liste | Q. modèle | État dans le modèle |
|---|---|---|---|---|
| DSG16H to XKart | 75.9 cm³ | non listée | 0 | non placée (rangée d'exposition) |
| DSG16H to YAxis Kart | 126.9 cm³ | non listée | 2 | placée |
| Dragchain connector X to Z | 137.9 cm³ | 1 | 0 | non placée (rangée d'exposition) |
| End Z bearing holder part1 | 132.0 cm³ | 1 | 1 | placée |
| End Z bearing holder part2 | 13.6 cm³ | 1 | 1 | placée |
| End bearing holder 5mm X | 111.2 cm³ | 1 | 1 | placée |
| End bearing holder 6mm Y | 110.2 cm³ | 2 | 2 | placée |
| End bearing holder part2 | 10.2 cm³ | 3 | 0 | non placée (rangée d'exposition) |
| End dragchain female | 12.3 cm³ | 2 | 0 | non placée (rangée d'exposition) |
| End dragchain male | 12.3 cm³ | 2 | 0 | non placée (rangée d'exposition) |
| Nema23 Holder Bearing Spacer | 0.8 cm³ | 4 | 1 | placée (1 sur 4) |
| Nema23 cover part1 | 32.9 cm³ | 4 | 0 | non placée (rangée d'exposition) |
| Nema23 cover part2 | 4.5 cm³ | 4 | 0 | non placée (rangée d'exposition) |
| Nema23 spacer if needed | 10.2 cm³ | variable | 0 | non placée (rangée d'exposition) |
| WheelFoot | 98.0 cm³ | 4 | 4 | placée |
| XY Nema23 holder part1 | 328.1 cm³ | 3 | 2 | placée (2 sur 3) |
| XY Nema23 holder part2 | 10.2 cm³ | 3 | 2 | placée (2 sur 3) |
| X kart to ZAxis connector | 273.5 cm³ | 2 | 2 | placée |
| Y kart | 668.5 cm³ | 2 | 2 | placée |
| ZKart end dragchain | 82.1 cm³ | 1 | 1 | placée |
| Z Nema23 holder part1 | 397.8 cm³ | 1 | 1 | placée |
| Z Nema23 holder part2 | 112.7 cm³ | 1 | 1 | placée |
| Z Nema23 holder part3 | 12.2 cm³ | 1 | 1 | placée |
| Z kart | 787.6 cm³ | 1 | 1 | placée |
| drag chain rail holder X | 68.3 cm³ | 3 | 0 | non placée (rangée d'exposition) |
| drag chain rail holder Y | 39.2 cm³ | 4 | 0 | non placée (rangée d'exposition) |
| drag chain rail holder claps | 8.1 cm³ | 7 | 0 | non placée (rangée d'exposition) |
| dragchain | 6.0 cm³ | variable | 0 | non placée (rangée d'exposition) |
| dragchain claps | 1.3 cm³ | variable | 0 | non placée (rangée d'exposition) |
| dragchain support x to y | 49.7 cm³ | 1 | 0 | non placée (rangée d'exposition) |

Remarques : (a) la liste de la page donne 28 noms ; les STL `DSG16H_to_XKart` et `DSG16H_to_YAxis_Kart` ne figurent pas dans cette liste. (b) Cohérences relevées entre les quantités de la source (déductions INTERPRÉTÉES) : 7 clapets de support de chaîne = 3 supports X + 4 supports Y ; 3 supports moteur XY = 2 moteurs Y + 1 moteur X ; 4 capots / 4 entretoises = 4 moteurs; 3 couvercles de palier = 3 brides d'about (1 en X, 2 en Y).

## 7. Points non établis ou en conflit

1. **Article non lu** (robots.txt) — voir §1.
2. **Courses et zone utile** : non fournies ; valeurs du modèle CALCULÉES avec l'hypothèse « butées = bout des patins ».
3. **Rails Z de 450 mm / support moteur Z** : dans le repère du Z_Nema23_holder_part1, les rails (début à la base du profilé) chevauchent le support moteur sur ≈ 50 mm (≈ 14,8 cm³ par rail). Soit le rail est plus court ou décalé, soit le support est monté autrement : **conflit source / géométrie, non tranché**.
4. **Moteur X** : le montage (3ᵉ jeu XY_Nema23_holder, entretoise, capot) n'est pas établi : non placé. DSG16H_to_XKart (plaque 90×55×18) non placée.
5. **Capots moteur ×4, entretoises de palier ×3 manquantes, couvercles de palier ×3, chaîne porte-câbles complète** : non placés (STL en rangée d'exposition devant la machine).
6. **Hauteur des roulettes** (145 mm) : HYPOTHÈSE déduite de la cote Z = 145 du STL WheelFoot ; boîtes de roulette indicatives.
7. **Entraxe des poutres X (Gap_X = 30 mm)** : INTERPRÉTÉ ; les images donnent ≈ 30 à 45 mm (estimation vidéo ≈ 43–45).
8. **Moteurs NEMA23 (112 mm), broche (Ø80 × 230), collier de broche** : ESTIMÉS ; le collier n'est pas dans la liste.
9. **Profilés** : sections réelles type I fente 6 (Motedis 30x30L / 30x60L / 60x60L, item Profile 6 120x30 light), dans `_profils/` ; la variante exacte (standard / allégée) utilisée par l'auteur n'est pas précisée.
10. **Plateau MDF** 1380×1500×18 : HYPOTHÈSE, masqué par défaut.
11. **Interférences résiduelles** (contrôle sur le modèle final) :

```
paires testées en 0.3s, 5 de volume > 20 mm³
     14769  RAILZ_2      ZMOT1        ov=[20.0, 17.5, 62.0]
     14769  RAILZ_1      ZMOT1        ov=[20.0, 17.5, 62.0]
      1331  MOTY_G       NEMAY_G      ov=[56.4, 32.0, 56.4]
      1331  MOTY_D       NEMAY_D      ov=[56.4, 32.0, 56.4]
       319  COLL         BROCHE       ov=[80.0, 80.0, 84.0]
(volumes en mm³ ; ov = recouvrement des boîtes englobantes en mm)
```

- `RAILZ_1/2 × ZMOT1` (14,8 cm³ chacun, 49,5 mm de hauteur de rail dans le support) : le conflit du point 3.
- `MOTY × NEMAY` (1,3 cm³ = 1 mm de recouvrement) : contact entre la bride moteur (position ESTIMÉE) et le cadre du support moteur XY.
- `COLL × BROCHE` (0,3 cm³) : artefact de facettes (cylindre polygonal de la broche dans l'alésage du collier).
- Aucune autre paire de composants ne se recoupe de plus de 20 mm³.
