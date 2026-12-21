# Rapport de vérification — Beolab 19, 12 panneaux de 30 mm à biseaux intérieurs

Généré le 20/10/2026 à 14:26 par `beolab19_panneaux.py` (FreeCAD 1.1.4, OpenCASCADE via Part).

Référence : `/home/vincent/Téléchargements/beolab_19_sans_conges.step`

## 1. Référence mesurée (STEP sans congés)

- Solide unique, valide, fermé : 12 faces, 30 arêtes, 20 sommets.
- Volume : 20299121,66 mm³ ; centre de masse : (0,0000 ; 146,5000 ; 0,0000) mm.
- Encombrement (coordonnées des sommets) : 340,7558 × 293,0000 × 358,2919 mm (X × Y × Z).
- Faces : 2 pentagones réguliers (côté 167,519 mm), 10 pentagones irréguliers identiques (côtés 167,519 ; 99,864 ; 154,116 ; 154,116 ; 99,864 mm).
- Toutes les faces sont des plans ; écart maximal des sommets à leur plan : 1,01e-10 mm. Normales sortantes vérifiées par sondage dans le solide.

Familles d'arêtes (chaque arête est partagée par exactement 2 faces) :

| Longueur (mm) | Nombre | Dièdre intérieur (°) |
|---|---|---|
| 167,519 | 10 | 107,70000 (min 107,70000 / max 107,70000) |
| 154,116 | 10 | 129,92606 (min 129,92606 / max 129,92606) |
| 99,864 | 10 | 111,89389 (min 111,89389 / max 111,89389) |

| Face | Type | Aire (mm²) | Normale sortante | Plan n·x = h (mm) |
|---|---|---|---|---|
| F00 | irrégulier | 30285,38 | (0,559960 ; 0,304033 ; 0,770719) | 198,9092 |
| F01 | régulier | 48280,98 | (0,000000 ; 1,000000 ; 0,000000) | 293,0000 |
| F02 | irrégulier | 30285,38 | (-0,000000 ; -0,304033 ; 0,952661) | 109,8275 |
| F03 | régulier | 48280,98 | (0,000000 ; -1,000000 ; -0,000000) | 0,0000 |
| F04 | irrégulier | 30285,38 | (-0,559960 ; 0,304033 ; 0,770719) | 198,9092 |
| F05 | irrégulier | 30285,38 | (0,559960 ; -0,304033 ; -0,770719) | 109,8275 |
| F06 | irrégulier | 30285,38 | (-0,906035 ; -0,304033 ; 0,294389) | 109,8275 |
| F07 | irrégulier | 30285,38 | (-0,559960 ; -0,304033 ; -0,770719) | 109,8275 |
| F08 | irrégulier | 30285,38 | (-0,000000 ; 0,304033 ; -0,952661) | 198,9092 |
| F09 | irrégulier | 30285,38 | (-0,906035 ; 0,304033 ; -0,294389) | 198,9092 |
| F10 | irrégulier | 30285,38 | (0,906035 ; 0,304033 ; -0,294389) | 198,9092 |
| F11 | irrégulier | 30285,38 | (0,906035 ; -0,304033 ; 0,294389) | 109,8275 |

## 2. Méthode

Tout est calculé à partir des sommets et des plans exacts du STEP, sans reconstruction approchée :

1. Plan extérieur de chaque panneau : plan exact de la face de référence ; la matière est du côté de la normale rentrante.
2. Plan intérieur : plan extérieur décalé de 30 mm vers l'intérieur.
3. Plan de biseau de chaque arête commune (i, j) : plan contenant l'arête et dont la normale est n_i − n_j, c'est-à-dire le plan bissecteur du dièdre. Les deux panneaux voisins reçoivent donc le même plan, avec des orientations opposées.
4. Sommets extérieurs = sommets du STEP ; sommets intérieurs = intersection exacte (système 3×3) du plan intérieur et des deux plans de biseau voisins. Chaque panneau est un solide fermé à 7 faces planes (2 pentagones + 5 quadrilatères de biseau).
5. Aux 20 sommets du polyèdre, les trois plans de biseau se coupent suivant la droite équidistante des trois faces : les trois panneaux se rejoignent sans jour et la cavité est le polyèdre décalé de 30 mm.

## 3. Angles de biseau et conventions

Conventions :

- **Angle depuis la face** : angle, mesuré dans la matière, entre la face extérieure du panneau et sa face de biseau. Il vaut la moitié du dièdre intérieur. C'est l'angle aigu côté face extérieure ; côté face intérieure l'angle du panneau est 180° − cette valeur.
- **Angle depuis la coupe droite** : angle entre le plan de biseau et le plan perpendiculaire à la face du panneau (coupe droite à 0°). Il vaut 90° − (angle depuis la face). C'est l'inclinaison de la lame par rapport à la verticale quand le panneau est posé à plat sur la table de la machine, sous réserve que la machine suive cette convention.
- La coupe retire de la matière côté face intérieure : la face extérieure reste la plus grande, avec l'arête vive aiguë.

| Arêtes (mm) | Nombre | Dièdre intérieur (°) | Angle depuis la face (°) | Angle depuis la coupe droite (°) | Largeur de la face de biseau (mm) |
|---|---|---|---|---|---|
| 167,519 | 10 | 107,7000 | 53,8500 | 36,1500 | 37,153 |
| 154,116 | 10 | 129,9261 | 64,9630 | 25,0370 | 33,111 |
| 99,864 | 10 | 111,8939 | 55,9469 | 34,0531 | 36,209 |

La largeur de la face de biseau (mesurée dans le plan de biseau, perpendiculairement à l'arête) vaut ép / sin(angle depuis la face).

## 4. Les 12 panneaux

Numérotation : Panneau_01 et Panneau_02 sont les deux pentagones réguliers, Panneau_03 à Panneau_12 les pentagones irréguliers (ordre des faces de référence).

| Objet | Face de référence | Type | Volume (mm³) | Côtés extérieurs (mm) | Côtés intérieurs (mm) | Angles depuis la coupe droite par côté (°) | Voisins |
|---|---|---|---|---|---|---|---|
| Panneau_01 | F01 | régulier | 1190521,5 | 167,52 ; 167,52 ; 167,52 ; 167,52 ; 167,52 | 135,67 ; 135,67 ; 135,67 ; 135,67 ; 135,67 | 36,150 ; 36,150 ; 36,150 ; 36,150 ; 36,150 | 03 ; 11 ; 09 ; 10 ; 05 |
| Panneau_02 | F03 | régulier | 1190521,5 | 167,52 ; 167,52 ; 167,52 ; 167,52 ; 167,52 | 135,67 ; 135,67 ; 135,67 ; 135,67 ; 135,67 | 36,150 ; 36,150 ; 36,150 ; 36,150 ; 36,150 | 06 ; 12 ; 04 ; 07 ; 08 |
| Panneau_03 | F00 | irrégulier | 739913,0 | 167,52 ; 99,86 ; 154,12 ; 154,12 ; 99,86 | 135,67 ; 78,81 ; 124,16 ; 124,16 ; 78,81 | 36,150 ; 34,053 ; 25,037 ; 25,037 ; 34,053 | 01 ; 05 ; 04 ; 12 ; 11 |
| Panneau_04 | F02 | irrégulier | 739913,0 | 154,12 ; 154,12 ; 99,86 ; 167,52 ; 99,86 | 124,16 ; 124,16 ; 78,81 ; 135,67 ; 78,81 | 25,037 ; 25,037 ; 34,053 ; 36,150 ; 34,053 | 03 ; 05 ; 07 ; 02 ; 12 |
| Panneau_05 | F04 | irrégulier | 739913,0 | 167,52 ; 99,86 ; 154,12 ; 154,12 ; 99,86 | 135,67 ; 78,81 ; 124,16 ; 124,16 ; 78,81 | 36,150 ; 34,053 ; 25,037 ; 25,037 ; 34,053 | 01 ; 10 ; 07 ; 04 ; 03 |
| Panneau_06 | F05 | irrégulier | 739913,0 | 154,12 ; 154,12 ; 99,86 ; 167,52 ; 99,86 | 124,16 ; 124,16 ; 78,81 ; 135,67 ; 78,81 | 25,037 ; 25,037 ; 34,053 ; 36,150 ; 34,053 | 09 ; 11 ; 12 ; 02 ; 08 |
| Panneau_07 | F06 | irrégulier | 739913,0 | 154,12 ; 154,12 ; 99,86 ; 167,52 ; 99,86 | 124,16 ; 124,16 ; 78,81 ; 135,67 ; 78,81 | 25,037 ; 25,037 ; 34,053 ; 36,150 ; 34,053 | 05 ; 10 ; 08 ; 02 ; 04 |
| Panneau_08 | F07 | irrégulier | 739913,0 | 154,12 ; 154,12 ; 99,86 ; 167,52 ; 99,86 | 124,16 ; 124,16 ; 78,81 ; 135,67 ; 78,81 | 25,037 ; 25,037 ; 34,053 ; 36,150 ; 34,053 | 10 ; 09 ; 06 ; 02 ; 07 |
| Panneau_09 | F08 | irrégulier | 739913,0 | 167,52 ; 99,86 ; 154,12 ; 154,12 ; 99,86 | 135,67 ; 78,81 ; 124,16 ; 124,16 ; 78,81 | 36,150 ; 34,053 ; 25,037 ; 25,037 ; 34,053 | 01 ; 11 ; 06 ; 08 ; 10 |
| Panneau_10 | F09 | irrégulier | 739913,0 | 167,52 ; 99,86 ; 154,12 ; 154,12 ; 99,86 | 135,67 ; 78,81 ; 124,16 ; 124,16 ; 78,81 | 36,150 ; 34,053 ; 25,037 ; 25,037 ; 34,053 | 01 ; 09 ; 08 ; 07 ; 05 |
| Panneau_11 | F10 | irrégulier | 739913,0 | 167,52 ; 99,86 ; 154,12 ; 154,12 ; 99,86 | 135,67 ; 78,81 ; 124,16 ; 124,16 ; 78,81 | 36,150 ; 34,053 ; 25,037 ; 25,037 ; 34,053 | 01 ; 03 ; 12 ; 06 ; 09 |
| Panneau_12 | F11 | irrégulier | 739913,0 | 154,12 ; 154,12 ; 99,86 ; 167,52 ; 99,86 | 124,16 ; 124,16 ; 78,81 ; 135,67 ; 78,81 | 25,037 ; 25,037 ; 34,053 ; 36,150 ; 34,053 | 11 ; 03 ; 04 ; 02 ; 06 |

Les côtés sont listés dans l'ordre du contour de la face de référence ; le voisin et l'angle de la même position se correspondent.

## 5. Contrôles numériques

Chaque contrôle est exécuté sur trois états du même résultat : le modèle en mémoire avant export, le STEP exporté puis réimporté, le FCStd enregistré puis rouvert.

| Contrôle | Seuil | Mémoire | STEP réimporté | FCStd rouvert | Résultat |
|---|---|---|---|---|---|
| Nombre de solides | = 12 | 12 | 12 | 12 | OK |
| Solides valides (isValid) | = 12 | 12 | 12 | 12 | OK |
| Coques fermées | = 12 | 12 | 12 | 12 | OK |
| Topologie 7 faces / 15 arêtes / 10 sommets | = 12 | 12 | 12 | 12 | OK |
| Faces toutes planes (aucun congé) | = 12 | 12 | 12 | 12 | OK |
| Volumes strictement positifs | = 12 | 12 | 12 | 12 | OK |
| Panneaux appariés à une face de référence (bijection) | = 12 | 12 | 12 | 12 | OK |
| Face intérieure parallèle trouvée | = 12 | 12 | 12 | 12 | OK |
| Face extérieure : écart au plan de référence (mm) | ≤ 1,00e-06 | 1,01e-10 | 1,01e-10 | 1,01e-10 | OK |
| Face extérieure : écart des sommets au contour d'origine (mm) | ≤ 1,00e-06 | 0 | 0 | 3,32e-16 | OK |
| Face extérieure : écart d'aire (mm²) | ≤ 1,00e-04 | 1,38e-08 | 3,32e-08 | 1,38e-08 | OK |
| Épaisseur : écart min à 30 mm (mm) | ≤ 1,00e-06 | 5,68e-14 | 4,26e-13 | 5,68e-14 | OK |
| Épaisseur : écart max à 30 mm (mm) | ≤ 1,00e-06 | 5,68e-14 | 6,19e-11 | 5,68e-14 | OK |
| Distance min face extérieure - face intérieure : écart à ep (mm) | ≤ 1,00e-06 | 5,53e-11 | 1,16e-10 | 5,53e-11 | OK |
| Matière côté intérieur : sondes (ep/2 dedans, 1 mm dehors) | = 12 | 12 | 12 | 12 | OK |
| Centre de masse entre 0 et ep sous le plan extérieur | = 12 | 12 | 12 | 12 | OK |
| Panneau inclus dans le polyèdre : |V(panneau ∩ réf) - V(panneau)| max (mm³) | ≤ 1,00e-03 | 0 | 0 | 2,33e-10 | OK |
| Jonctions identifiées (arêtes communes) | = 30 | 30 | 30 | 30 | OK |
| Jonctions : coïncidence des faces de biseau (mm) | ≤ 1,00e-06 | 7,11e-11 | 1,09e-10 | 7,11e-11 | OK |
| Jonctions : normales opposées, écart (°) | ≤ 1,00e-05 | 9,76e-14 | 4,26e-14 | 9,76e-14 | OK |
| Jonctions : écart d'aire des faces de biseau (mm²) | ≤ 1,00e-04 | 8,58e-09 | 1,91e-08 | 8,58e-09 | OK |
| Biseau : angle panneau (face ext./biseau) - demi-dièdre de référence (°) | ≤ 1,00e-05 | 2,57e-12 | 2,92e-11 | 2,57e-12 | OK |
| Biseau : symétrie entre les deux panneaux (°) | ≤ 1,00e-05 | 5,12e-12 | 5,85e-11 | 5,12e-12 | OK |
| Biseau : écart à la bissectrice théorique (°) | ≤ 1,00e-05 | 4,47e-11 | 7,11e-11 | 4,48e-11 | OK |
| Sommets du polyèdre retrouvés | = 20 | 20 | 20 | 20 | OK |
| Sommets avec exactement 3 panneaux | = 20 | 20 | 20 | 20 | OK |
| Sommets intérieurs : dispersion entre les 3 panneaux (mm) | ≤ 1,00e-06 | 7,11e-11 | 1,09e-10 | 7,11e-11 | OK |
| Sommets intérieurs : écart au polyèdre décalé de -ep (mm) | ≤ 1,00e-06 | 1,24e-10 | 1,27e-10 | 1,24e-10 | OK |
| Intersection volumique maximale entre 2 panneaux (mm³), 66 paires | ≤ 1,00e-03 | 0 | 0 | 0 | OK |
| |V(fusion) - ΣV(panneaux)| (mm³) | ≤ 0,01 | 1,04e-06 | 2,92e-06 | 1,04e-06 | OK |
| |V(réf) - ΣV(panneaux) - V(cavité décalée)| (mm³) | ≤ 0,01 | 1,55e-07 | 1,47e-06 | 1,55e-07 | OK |
| Volume commun cavité ∩ panneaux (mm³) | ≤ 1,00e-03 | 0 | 0 | 0 | OK |
| |V(réf - panneaux) - V(cavité)| (mm³) | ≤ 0,01 | 1,51e-06 | 1,50e-06 | 1,51e-06 | OK |
| Encombrement : écart maximal des 6 bornes (mm) | ≤ 1,00e-06 | 0 | 0 | 0 | OK |

Bilan de volume (STEP réimporté) : V(réf) = 20299121,664 mm³ ; ΣV(panneaux) = 9780172,974 mm³ ; V(cavité décalée de 30 mm) = 10518948,690 mm³.

Encombrement : référence 340,7558 × 293,0000 × 358,2919 mm ; assemblage 340,7558 × 293,0000 × 358,2919 mm.

**Verdict global : tous les contrôles sont satisfaits**

## 6. Les 30 jonctions (STEP réimporté)

| Arête de réf. | Panneaux | Longueur (mm) | Dièdre (°) | Angle depuis la face A / B (°) | Angle depuis la coupe droite (°) | Largeur du biseau (mm) | Coïncidence (mm) |
|---|---|---|---|---|---|---|---|
| E00 | 03 / 01 | 167,519 | 107,7000 | 53,8500 / 53,8500 | 36,1500 | 37,153 | 7,21e-11 |
| E01 | 03 / 05 | 99,864 | 111,8939 | 55,9469 / 55,9469 | 34,0531 | 36,209 | 3,16e-11 |
| E02 | 03 / 04 | 154,116 | 129,9261 | 64,9630 / 64,9630 | 25,0370 | 33,111 | 1,88e-11 |
| E03 | 03 / 12 | 154,116 | 129,9261 | 64,9630 / 64,9630 | 25,0370 | 33,111 | 2,79e-11 |
| E04 | 03 / 11 | 99,864 | 111,8939 | 55,9469 / 55,9469 | 34,0531 | 36,209 | 2,12e-11 |
| E05 | 01 / 11 | 167,519 | 107,7000 | 53,8500 / 53,8500 | 36,1500 | 37,153 | 5,67e-11 |
| E06 | 01 / 09 | 167,519 | 107,7000 | 53,8500 / 53,8500 | 36,1500 | 37,153 | 6,40e-11 |
| E07 | 01 / 10 | 167,519 | 107,7000 | 53,8500 / 53,8500 | 36,1500 | 37,153 | 1,08e-10 |
| E08 | 01 / 05 | 167,519 | 107,7000 | 53,8500 / 53,8500 | 36,1500 | 37,153 | 1,08e-10 |
| E09 | 04 / 05 | 154,116 | 129,9261 | 64,9630 / 64,9630 | 25,0370 | 33,111 | 3,09e-11 |
| E10 | 04 / 07 | 99,864 | 111,8939 | 55,9469 / 55,9469 | 34,0531 | 36,209 | 3,46e-11 |
| E11 | 04 / 02 | 167,519 | 107,7000 | 53,8500 / 53,8500 | 36,1500 | 37,153 | 7,16e-11 |
| E12 | 04 / 12 | 99,864 | 111,8939 | 55,9469 / 55,9469 | 34,0531 | 36,209 | 3,16e-11 |
| E13 | 02 / 06 | 167,519 | 107,7000 | 53,8500 / 53,8500 | 36,1500 | 37,153 | 5,45e-11 |
| E14 | 02 / 12 | 167,519 | 107,7000 | 53,8500 / 53,8500 | 36,1500 | 37,153 | 6,10e-11 |
| E15 | 02 / 07 | 167,519 | 107,7000 | 53,8500 / 53,8500 | 36,1500 | 37,153 | 1,09e-10 |
| E16 | 02 / 08 | 167,519 | 107,7000 | 53,8500 / 53,8500 | 36,1500 | 37,153 | 1,07e-10 |
| E17 | 05 / 10 | 99,864 | 111,8939 | 55,9469 / 55,9469 | 34,0531 | 36,209 | 8,00e-12 |
| E18 | 05 / 07 | 154,116 | 129,9261 | 64,9630 / 64,9630 | 25,0370 | 33,111 | 2,24e-11 |
| E19 | 06 / 09 | 154,116 | 129,9261 | 64,9630 / 64,9630 | 25,0370 | 33,111 | 2,36e-11 |
| E20 | 06 / 11 | 154,116 | 129,9261 | 64,9630 / 64,9630 | 25,0370 | 33,111 | 3,74e-11 |
| E21 | 06 / 12 | 99,864 | 111,8939 | 55,9469 / 55,9469 | 34,0531 | 36,209 | 3,74e-11 |
| E22 | 06 / 08 | 99,864 | 111,8939 | 55,9469 / 55,9469 | 34,0531 | 36,209 | 3,00e-11 |
| E23 | 07 / 10 | 154,116 | 129,9261 | 64,9630 / 64,9630 | 25,0370 | 33,111 | 2,83e-11 |
| E24 | 07 / 08 | 99,864 | 111,8939 | 55,9469 / 55,9469 | 34,0531 | 36,209 | 2,00e-11 |
| E25 | 08 / 10 | 154,116 | 129,9261 | 64,9630 / 64,9630 | 25,0370 | 33,111 | 2,00e-11 |
| E26 | 08 / 09 | 154,116 | 129,9261 | 64,9630 / 64,9630 | 25,0370 | 33,111 | 1,60e-11 |
| E27 | 09 / 11 | 99,864 | 111,8939 | 55,9469 / 55,9469 | 34,0531 | 36,209 | 1,41e-11 |
| E28 | 09 / 10 | 99,864 | 111,8939 | 55,9469 / 55,9469 | 34,0531 | 36,209 | 2,24e-11 |
| E29 | 11 / 12 | 154,116 | 129,9261 | 64,9630 / 64,9630 | 25,0370 | 33,111 | 2,83e-11 |

## 7. Noms des objets

- FCStd : Panneau_01_regulier_F01, Panneau_02_regulier_F03, Panneau_03_irregulier_F00, Panneau_04_irregulier_F02, Panneau_05_irregulier_F04, Panneau_06_irregulier_F05, Panneau_07_irregulier_F06, Panneau_08_irregulier_F07, Panneau_09_irregulier_F08, Panneau_10_irregulier_F09, Panneau_11_irregulier_F10, Panneau_12_irregulier_F11
- STEP réimporté : Panneau_01_regulier_F01, Panneau_02_regulier_F03, Panneau_03_irregulier_F00, Panneau_04_irregulier_F02, Panneau_05_irregulier_F04, Panneau_06_irregulier_F05, Panneau_07_irregulier_F06, Panneau_08_irregulier_F07, Panneau_09_irregulier_F08, Panneau_10_irregulier_F09, Panneau_11_irregulier_F10, Panneau_12_irregulier_F11

## 8. Limites

- Les 30 mm sont une épaisseur nominale : aucune tolérance, aucun jeu de collage, aucun assemblage mécanique (tenons, lamelles, rainures) n'est modélisé.
- Les angles de biseau sont calculés sur la géométrie exacte ; l'affichage d'une machine peut utiliser une autre référence (voir les conventions du §3). Il faut contrôler la convention de la machine avec une chute avant de couper.
- Les contrôles volumiques reposent sur les opérations booléennes d'OpenCASCADE ; leurs seuils (§5) sont de l'ordre du bruit numérique de ces opérations, pas une tolérance de fabrication.
- Ce script ne vérifie pas visuellement le modèle ; l'ouverture dans l'interface graphique de FreeCAD est un contrôle distinct.
- Les anciens fichiers `beolab19_*panneaux*` du dossier Téléchargements n'ont pas été utilisés ni modifiés.
