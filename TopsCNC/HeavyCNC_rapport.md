# Rapport — modèle FreeCAD paramétrique de la HeavyCNC « Heavy Metal »

Date : 15/11/2026, mis à jour le 01/12/2026 (sections réelles des profilés, fichiers dans `_profils/`). Outils : FreeCAD 1.1.4 sur ta machine, piloté par freecad-mcp à travers Claude Desktop (pont vers l'ordinateur) ; analyse des STL et des images de la vidéo, calculs et plans dans l'espace de travail.

## 1. Livrables (dossier `TopsCNC/`)

| Fichier | Contenu |
|---|---|
| `HeavyCNC_TopsCNC.FCStd` | modèle paramétrique : feuille **Params**, 7 groupes (cadre, axes Y gauche / droit, colonnes gauche / droite, axe X, axe Z), 96 composants (un `App::Part` par composant, avec propriétés Repère / Groupe / Matière / Statut / Référence / Note), 17 pièces imprimées en rangée d'exposition (14 STL non placés + 3 exemplaires supplémentaires), couleurs par matière |
| `HeavyCNC_TopsCNC_assemblage.step` | assemblage complet : 95 solides (volume = somme des volumes du FCStd, 36,8 dm³) |
| `HeavyCNC_TopsCNC_sans_imprimees.step` | profilés, rails, patins, vis, moteurs, broche : 70 solides |
| `HeavyCNC_plans_A3.pdf` | 11 feuilles A3 cotées : ensemble, face, côté + dessus, cadre, axe Y, portique, axe Z, profilés (sections 1:1), planche des 30 pièces imprimées, feuille Params, nomenclature |
| `HeavyCNC_nomenclature.csv`, `HeavyCNC_params.csv` | nomenclature (quantités modèle / liste source, statuts) et paramètres (valeur, formule, statut, description), séparateur « ; », UTF-8 |
| `_analyse/releve_heavycnc.md` | relevé sourcé (sources, statuts, points non établis) |
| `_analyse/controle_bbox_heavycnc.json`, `test_param_heavycnc.json` | contrôles numériques |
| `HeavyCNC_rapport.md` | ce rapport |
| `_apercus/` | 5 captures du modèle FreeCAD (isométrique, face, dessus, côté, gros plan de l'axe Z) ; `_apercus/plans/` : les 11 feuilles de plans en PNG |
| `_generateur/` | scripts de génération (spec, générateur FreeCAD, test de paramétrage, finalisation GUI, plans, nomenclature, relevé) et `LISEZMOI_generateur.md` |

## 2. Ce qui est modélisé

| Groupe FreeCAD | Composants | Contenu |
|---|---|---|
| Cadre | 24 | 4 pieds 6060×1000, 4 traverses 3030×1500, 2 traverses hautes 3060×1620 à plat, 5 lattes 3030×1620, 4 semelles WheelFoot et 4 roulettes (volumes indicatifs), plateau MDF (masqué) |
| Axe Y G | 16 | paire de 2 profilés 3060×1620 debout, 2 rails HGR20×1500 + 4 patins HGH20CA, vis SFU1605×1500 + boîtier d'écrou, Y_kart + DSG16H_to_YAxis_Kart, support moteur XY + couvercle, moteur NEMA23, bride d'about 6 mm |
| Colonne G | 3 | base 3060×240 à plat + 2 montants 3060×325 |
| Axe Y D | 16 | idem côté droit |
| Colonne D | 3 | idem côté droit |
| Axe X | 13 | 2 poutres 6060×1620, 2 rails HGR20×1500 + 4 patins, 2 connecteurs X_kart_to_ZAxis, vis SFU1605×1500 + écrou, bride d'about 5 mm |
| Axe Z | 21 | profilé 30×120×450, 2 rails HGR20×450 + 4 patins, vis SFU1605×450 + écrou, Z_kart + ZKart_end_dragchain, Z_Nema23_holder ×3, entretoise de palier, moteur NEMA23, End_Z_bearing_holder ×2, collier + broche 2,2 kW, fraise illustrative |

Statuts des composants : ESTIMÉ 13, HYPOTHÈSE 1, SOURCE 57, MESURÉ (STL) 25.
STL : 30 fichiers convertis en solides FreeCAD ; **16 STL distincts placés (25 pièces)** et 14 STL non placés (plus 3 exemplaires supplémentaires dans la rangée d'exposition).

## 3. Utilisation

- Ouvre `HeavyCNC_TopsCNC.FCStd` et la feuille **Params** : toute cote du modèle y est un alias (colonne B), les positions des composants sont des expressions de ces alias.
- **Pos_X, Pos_Y, Pos_Z** placent les axes dans leur course (0 = butée gauche / avant / basse). Valeurs actuelles : 626 / 629 / 119.
- **L_cadre, H_pied, H_roue, Gap_X, Y_rail_y0, X_rail_x0, Zp_L…** redimensionnent le cadre et les axes ; chaque paramètre porte son statut (SOURCE / CALCULÉ / ESTIMÉ / HYPOTHÈSE…).
- Le plateau MDF est masqué (`MDF`) ; les pièces auxiliaires `S_`, `B_`, `T_` sont masquées, les composants principaux sont les objets `M_<repère>`.
- Pour régénérer : `freecadcmd` avec `_generateur/heavycnc_gen.py` (fonction `main`), puis `heavycnc_gui.py` pour les couleurs et la vue.

## 4. Contrôles numériques effectués

- **Modèle FreeCAD = spécification indépendante** : sur 7 scénarios de paramètres (valeurs par défaut, Pos_X = 900, Pos_Y = 300, Pos_Z = 0, H_pied = 900, L_cadre = 1800, combinaison de 4 paramètres), les boîtes englobantes des 96 composants du FreeCAD recalculé coïncident avec celles de la spécification Python à **0,000 mm** ; 0 objet invalide dans chaque scénario.
- **STEP** : les deux fichiers relus dans FreeCAD sont valides (95 et 70 solides) ; le volume de l'assemblage est égal à la somme des volumes du FCStd (36 770 747 mm³).
- **Nomenclature** : quantités du modèle comparées à la liste de la source — profilés, rails, patins et vis identiques ; **moteurs 3 sur 4** (moteur X non modélisé) ; **6060×145 : 0 sur 2** (position non établie).
- **Cotes de catalogue** HGH20CA / HGR20 vérifiées dans le catalogue HIWIN.
- **Interférences** (contrôle volumique entre composants du modèle final) : voir `releve_heavycnc.md` §7.

## 5. Limites à connaître

- L'**article** createforcuriosity n'a pas pu être lu (robots.txt) ; la **vidéo n'a que de la musique** : aucune cote parlée.
- **Courses / surface utile non fournies** : valeurs du modèle calculées sur une hypothèse de butées (≈ 1252 × 1258 × 238 mm) — à vérifier sur la machine.
- **Conflit** rails Z de 450 mm ↔ support moteur Z (≈ 50 mm de recouvrement, non tranché).
- **Non placés** : moteur X et son support, capots moteur, entretoises de palier manquantes, couvercles de palier, chaîne porte-câbles ; équerres, plaques perforées, visserie et écrous en T non modélisés.
- Profilés : sections allégées (« L ») retenues faute de précision de l'auteur ; chez item, la variante standard est ≈ 33 à 39 % plus lourde.
- Roulettes (145 mm), Gap_X (30 mm), moteur (112 mm), broche et collier : HYPOTHÈSES / ESTIMÉS, modifiables dans Params.

## 6. Ce qui m'aiderait à finir

1. Les courses réelles (ou la surface utile annoncée dans l'article).
2. Le montage du moteur X (position du 3ᵉ XY_Nema23_holder, de l'entretoise et du capot) et la position de DSG16H_to_XKart.
3. La longueur réelle ou le décalage des rails Z.
4. Le tracé de la chaîne porte-câbles (longueurs), si tu veux la modéliser.
