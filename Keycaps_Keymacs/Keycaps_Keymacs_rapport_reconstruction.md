# Keycaps Keymacs pour Kyria ergo-L : rapport de reconstruction FreeCAD (version 3)

Établi le 30/10/2026. Dossier : `Menuiserie/Keycaps_Keymacs/`. La version précédente du rapport est archivée dans `_archive/`.

## 1. Ce qui a été demandé et ce qui est livré

Demande initiale : reproduire dans FreeCAD, d'après les quatre vidéos Keymacs « Double Shot PU Keycaps (Long Version) » (parties 1 à 4), les keycaps d'un Kyria en ergo-L, **keycaps seules** (ni carte, ni boîtier, ni interrupteurs), à partir de ton export du configurateur `kyria_ergol_v10.csv`.

Demandes suivantes : (a) rendre le fichier **paramétrable**, avec une couleur **par touche** et une couleur **par caractère** ; (b) tenir compte des **8 archives de profils XDA et DSA** que tu as envoyées.

Livré : le modèle des 48 touches (un corps et **un insert par légende**, 72 inserts), les STEP, **sept** plans A3, la nomenclature, les paramètres avec leur statut, les contrôles, les aperçus, trois macros FreeCAD et deux profils de référence (XDA, DSA) fabriqués dans des fichiers séparés.

**Point important à lire avant tout** : les quatre vidéos montrent le *procédé* de fabrication, mais **aucune ne donne une cote ni un profil de touche**. La forme du modèle par défaut (hauteurs, dessus, parois, inclinaisons) est donc une reconstruction par hypothèses, étiquetées. Les profils XDA et DSA, eux, sont **mesurés sur des modèles tiers** : ils ne disent pas quelle est la forme réelle des touches Keymacs (voir section 8).

## 2. Sources et statuts

Statuts : **DONNÉE** (ton CSV), **SOURCE** (page ou texte publié, cité), **MESURÉ** (coupe d'un des modèles de référence que tu as fournis), **VIDÉO**, **HYPOTHÈSE** (valeur supposée), **CALCULÉ** (déduit du modèle).

| Élément | Statut | Origine |
|---|---|---|
| 48 touches 1U, positions x et z, rotations, rangées, couleurs du corps, légendes (texte, taille, décalage, alignement, couleur) | DONNÉE | `kyria_ergol_v10.csv` (md5 5c851fc9…, jamais modifié) |
| Pas entre touches 19,05 mm | DONNÉE | les x du CSV sont des multiples de 19,05 ; cohérent avec le ¾ de pouce de keycapspecs.com |
| Base 18,4 mm | SOURCE | fil Deskthority « Custom Polyurethane Keycaps by Keymacs », message de lispnick du 23/06/2022 : « the base of a 1U key is 18.4mm wide ». **Page lue en entier cette fois** (et non plus dans un résumé automatique) |
| Pied de la première série : MX | SOURCE | même fil, rapport d'avancement de lispnick : « The first batch was all MX mounts » (les vidéos montrent un moule Alps : description de la partie 3). Le modèle utilise donc un pied MX, ce qui est maintenant **sourcé** et non plus supposé |
| Procédé : base en aluminium → copie en polyuréthane → moules en silicone Smooth-Sil 945 → insert blanc puis surmoulage noir en Smooth-Cast 310 avec pigments UVO | SOURCE | textes de description publiés par Keymacs sous les quatre vidéos |
| Croix du pied 4,1 × 1,17 mm | SOURCE | keycapspecs.com ; **confirmée par mesure** : 4,10 × 1,16 mm sur le DSA de Anh Thang |
| Hauteurs, dessus, parois, cuvette, inclinaisons du profil par défaut | HYPOTHÈSE | ordres de grandeur d'un profil bas type Cherry (keycapspecs.com) |
| Profils XDA et DSA | MESURÉ | coupes des modèles que tu as fournis (section 8) |

Vidéos (chaîne Keymacs) : partie 1 `wJ7ulwLQ9nA`, partie 2 `prtZIGpR32Q`, partie 3 `ptXNKqklFtk`, partie 4 `sNc_EpDEOOk`. Elles n'ont ni sous-titres ni chapitres : le relevé du procédé s'appuie sur leur description publiée et sur des planches d'images. Rien n'y est lisible comme cote.

## 3. Le modèle

- **Repère d'une touche** : origine au centre de la base, au bas de la jupe ; X vers la droite, Y vers l'arrière, Z vers le haut.
- **Profil par défaut** : base 18,4 × 18,4 (R 1,2) ; dessus 14,0 × 11,0 (R 2,0) incliné ; flancs droits ; cuvette cylindrique d'axe X (R 45, 0,8) ; parois 1,6 ; plafond à 2,2 ; pied MX Ø 5,5 avec croix 4,1 × 1,17.
- **Quatre sculptures** (une par rangée du CSV, 12 touches chacune) : R2, R3, R4, Pouce.

| Sculpture | Hauteur max | Inclinaison du dessus | Volume du corps |
|---|---|---|---|
| R2 | 9,80 mm | 5° | 1 213,9 mm³ |
| R3 | 9,00 mm | 2° | 1 158,8 mm³ |
| R4 | 9,60 mm | −1° | 1 236,3 mm³ |
| Pouce | 9,00 mm | 0° | 1 180,7 mm³ |

- **Légendes** : le texte du CSV est tracé en vraies lettres (DejaVu Sans), creusé dans le corps et rempli par **un insert affleurant par légende** (jusqu'à 4 par touche), chacun avec sa couleur. C'est une simplification du procédé réel (insert coulé d'abord, puis surmoulage).
- **Mise en place** : x du CSV → x FreeCAD ; z du CSV → −y FreeCAD ; `y_rotation` positif = sens horaire vu de dessus.
- **Nouveaux paramètres de forme** (profil galbé) : `dish_sph` (cuvette cylindrique ou sphérique), `mid1_z/w/d` et `mid2_z/w/d` (deux sections intermédiaires pour suivre le galbe des flancs ; largeur 0 = désactivée). Le profil par défaut n'utilise aucun des deux : son volume est inchangé (R2 : 1 213,87 mm³).

## 4. Paramétrer les couleurs, les caractères et les cotes

Le fichier `Keycaps_Keymacs_Kyria_ergoL.FCStd` contient trois feuilles de calcul :

- **`Touches`** : une ligne par touche, mêmes colonnes que le CSV du configurateur. `color` = couleur du corps ; `legend1_font_color` à `legend4_font_color` = couleur de **chaque caractère** ; textes, tailles, décalages, `x`, `z`, `y_rotation`. Couleurs en `#RRGGBB` ou par nom (black, red, yellow, noir, rouge, jaune, blue, bleu, orange, pink, green, vert, grey, …) ; une couleur inconnue donne du gris et un avertissement.
- **`Params`** : les cotes du modèle (colonne B), leur statut (C) et leur source (D).
- **`Aide`** : mode d'emploi.

Trois macros (dossier `Macros/`) :

| Macro | Effet | Durée |
|---|---|---|
| `Keycaps_couleurs` | applique les couleurs de la feuille `Touches` (corps et chaque légende) | instantané |
| `Keycaps_mettre_a_jour` | régénère **toutes** les formes depuis les feuilles `Touches` et `Params`, réenregistre le fichier (ancien archivé), refait STEP, nomenclature, contrôles | ≈ 35 s |
| `Keycaps_profil` | régénère avec le profil XDA, DSA ou d'origine ; mode « variante » (fichiers suffixés, modèle principal intact) ou « principal » | ≈ 40 s |

Pour rendre les macros disponibles : *Macro > Macros…* puis, dans « Emplacement des macros utilisateur », choisir `…/Keycaps_Keymacs/Macros` ; ou, dans la console Python, `exec(open('/home/vincent/Menuiserie/Keycaps_Keymacs/Macros/Keycaps_couleurs.FCMacro', encoding='utf-8').read())`.

**Ce que « paramétrique » veut dire ici, sans fard** : une couleur est une propriété d'affichage de FreeCAD et ne peut pas être liée à une cellule ; la macro `Keycaps_couleurs` la recopie. Les formes ne sont pas des expressions liées en direct : changer une cellule de `Params` ou de `Touches` ne modifie rien tant qu'on n'a pas lancé `Keycaps_mettre_a_jour`. Testé de bout en bout : un essai (inclinaison R2 portée à 6°, couleurs de K03 et K08 changées) a été appliqué puis annulé, le modèle est revenu à l'état de référence.

## 5. Contrôles du profil par défaut (`controles_keycaps.json`, calcul exact OpenCascade)

- 48 touches, 30 noires, 9 rouges, 9 jaunes ; **72 inserts** (K41 et K47 sont vierges ; K20 n'a que sa légende 2).
- Tous les corps sont des solides valides et uniques ; tous les inserts sont valides et ne recouvrent pas le corps ; résultat global : vrai.
- **Aucune interférence** entre corps de touches.
- **Distance minimale entre voisines : 0,18 mm** (K16/K18 et K35/K47, centres à 18,58 mm dans ton CSV, base 18,4 mm). Si la base réelle dépassait 18,58 mm, ces touches se toucheraient.

## 6. Écarts et limites, sans fard

1. **Pas de cotes dans les vidéos** : la forme du profil par défaut est une hypothèse, hors base (SOURCE) et croix du pied (SOURCE, confirmée par mesure).
2. **Profil Keymacs réel inconnu** : le fil Deskthority ne le nomme jamais ; le profil Cherry n'y est évoqué que comme option future. XDA et DSA sont des profils uniformes tiers, pas des mesures de touches Keymacs.
3. **Pied** : MX (première série selon lispnick) ; Ø 5,5 (défaut) ou 5,6 (mesuré sur le DSA) et profondeur de croix 4,5 (défaut) ou 4,7 (mesurée sur le DSA) ne viennent d'aucune touche Keymacs.
4. **Police** : DejaVu Sans à la place d'Arial/Helvetica ; **pictogrammes** lecture/pause (K39) et manette (K40) simplifiés ; légende 1 de K20 ignorée (corps 0,5).
5. **Légendes réduites** pour tenir sur le dessus : avec le profil par défaut K00 86 %, K01 92 %, K19 96 %, K23 67 %, K44 88 % ; sur le DSA, dessus plus étroit : K00 77 %, K01 82 %, K19 86 %, K23 60 %, K44 79 % (décision du générateur, pas une donnée du CSV).
6. **Insert de légende simplifié** (affleurant, une couleur par légende) au lieu des deux coulées successives.
7. **Paramétrage** : voir la section 4 (les formes ne sont pas liées en direct).

## 7. Les profils de référence XDA et DSA

### 7.1 Ce que contiennent tes 8 archives

| Archive | Auteur, licence | Lu ? | Mesures retenues |
|---|---|---|---|
| `XDA_keycap_-_4846244` | freek2005, CC-BY (Thingiverse 4846244) | STL lu | base 18,38 à 18,46 mm (maximum vers z = 2 mm), hauteur 9,60, dessus 14,72 à z = 9,4, cuvette sphérique R ≈ 45, parois 1,5, plafond à z = 8,10 : **base du profil XDA** |
| `XDA-Keycaps-master` | spooknik, MIT (GitHub) | OBJ lu (unités déduites) | modèle « 1U » : 0,717 po de base = 18,21 mm, dessus 13,56, hauteur 8,74 (unité supposée : pouce, déduite de la base ; le README dit mesuré au pied à coulisse sur des XDA Canvas). Montre que deux modèles XDA diffèrent de ≈ 0,9 mm en hauteur : **non retenu comme profil** |
| `xda_np_style_keycap_-_5213217` | maybeuseful, CC-BY | STL lu | maillage retourné (dessus à z = 0), base 18 mm, hauteur 11 : non retenu (l'auteur dit ne pas avoir pu l'imprimer) |
| `dsa-keycap-master` | Anh Thang, MIT (GitHub) | STL et STEP lus | base 18,20 (README : 19 × 1 − 0,8), hauteur 7,91, dessus 12,66 à z = 7,7, cuvette sphérique R ≈ 37, plafond à z = 5,7, **pied MX : tube Ø 5,6, croix 4,10 × 1,16, profondeur 4,7, tube au ras de la jupe** : **base du profil DSA** |
| `dsa-keycap-for-cherry-mx-switches-1.snapshot.4` et `.41` | WiRa (Thingiverse) | STEP lu | les deux STEP sont identiques (md5 589c2d1d…) : base 18,32, hauteur 7,69, dessus ≈ 12,96, flèche de cuvette 0,54 ; recoupe Anh Thang à ≈ 0,2 mm |
| `DSA_Keycap_-_2542405` | Asquared0310, CC-BY-SA | non lu | fichier `.123dx` (Autodesk 123D), illisible ici |
| `dsa-profile-keycaps-mx-switch-compatible-1.snapshot.5` | — | non lu | un `.SLDPRT` (SolidWorks, nommé « SA profile ») et des images : non exploités |

Les fichiers `.f3d` (Fusion) des archives de WiRa et de freek2005 n'ont pas été ouverts non plus.

### 7.2 Comment les profils sont fabriqués

Aucune géométrie tierce n'est copiée : le générateur reconstruit la touche à partir de **valeurs** lues sur des coupes : largeurs exactes des coupes horizontales du maillage à chaque hauteur, flèche de cuvette, épaisseur de parois et de plafond. Fichiers : `profils/Keycaps_parametres_XDA.csv` et `_DSA.csv` (chaque ligne avec son statut et sa source). Les deux hauteurs de sections intermédiaires ont été choisies par un balayage (`outils/profils_ajuster_headless.py`) qui minimise l'écart de largeur avec la référence.

Résultat sur la coupe médiane (plan 7 des plans) : le modèle coïncide avec la référence à **0,07 mm près** (XDA) et **0,06 mm près** (DSA) sur la largeur extérieure à chaque hauteur, avec la même hauteur totale et la même cuvette.

| Profil | Base | Dessus (plan) | Hauteur | Cuvette | Parois / plafond | Résultat global | Distance minimale |
|---|---|---|---|---|---|---|---|
| Défaut (hypothèse) | 18,4 | 14,0 × 11,0 | 9,8 / 9,0 / 9,6 / 9,0 | cylindre R 45, 0,8 | 1,6 / 2,2 | vrai | 0,18 mm |
| XDA | 18,4 (jusqu'à 18,48) | 14,4 × 14,4 | 9,6 | sphère R 45, 0,78 | 1,5 / 1,5 | vrai | 0,010 mm (K17/K19) |
| DSA | 18,2 (jusqu'à 18,22) | 12,3 × 12,3 | 7,91 | sphère R 37, 0,66 | 1,8 / 2,2 | vrai | 0,232 mm |

Limites propres aux profils de référence :

- **XDA, insert de légende** limité à 0,5 mm : le toit de la cavité n'est qu'à 0,72 mm sous le fond de la cuvette. Avec 0,9 mm, la découpe des légendes traversait le toit et détachait des fragments (15 touches à plusieurs solides au premier essai).
- **XDA, distance minimale 0,010 mm** entre K17 et K19 : leurs bases sont presque en contact (la jupe atteint 18,48 mm vers z = 2 mm). C'est un contact pratique, à vérifier sur une touche réelle.
- **DSA, cavité** : la cavité de référence se rétrécit vers le plafond (demi-largeur 7,4 mm à la base, 5,2 mm au plafond) ; le modèle garde une paroi constante, donc une cavité un peu plus large (≈ 0,85 mm par côté au plafond).
- **Profils uniformes** : XDA et DSA n'ont ni hauteurs ni inclinaisons par rangée ; les quatre sculptures du modèle y sont donc identiques.

### 7.3 Ce que ces mesures permettent de dire, et ce qu'elles ne permettent pas

- La base de **18,4 mm** de lispnick est compatible avec le XDA mesuré (18,38 à 18,46 mm) et **pas avec le DSA** (18,20 ; 18,32 pour le modèle de WiRa). C'est un **indice**, pas une preuve : la page ne nomme pas le profil.
- Les noms de sculptures du configurateur (R2, R3, R4, Pouce) suggèrent des hauteurs différentes selon la rangée, ce que XDA et DSA n'ont pas : le profil par défaut reste donc le défaut, et XDA et DSA sont des **options**.
- La seule façon de trancher est de mesurer une touche Keymacs réelle (section 9).

## 8. Fichiers

Tous dans `Menuiserie/Keycaps_Keymacs/` :

- `Keycaps_Keymacs_Kyria_ergoL.FCStd` : modèle principal (feuilles `Params`, `Touches`, `Aide` ; 48 touches ; 120 pièces) ;
- `Keycaps_Keymacs_Kyria_ergoL_XDA.FCStd` et `_DSA.FCStd` : variantes complètes (48 touches), avec leurs `STEP/…_XDA.step` et `…_DSA.step`, `Keycaps_nomenclature_XDA.csv`, `Keycaps_parametres_XDA.csv`, `controles_keycaps_XDA.json` (et DSA) ;
- `STEP/` : assemblage des 48 touches et une touche maîtresse sans légende par sculpture, pour chaque profil ;
- `Plans/Keycaps_Keymacs_plans.pdf` (**7 pages A3** : disposition 1:1, touche cotée 5:1, 4 sculptures, nomenclature, paramètres avec statuts, contrôles et limites, **profils de référence**) et les pages en PNG ;
- `Keycaps_nomenclature.csv`, `Keycaps_parametres.csv`, `controles_keycaps.json` ;
- `Macros/` : `Keycaps_couleurs`, `Keycaps_mettre_a_jour`, `Keycaps_profil` ;
- `profils/` : `Keycaps_parametres_XDA.csv`, `Keycaps_parametres_DSA.csv` ;
- `entrees/` : `kyria_ergol_v10.csv` (ton original), `touches_courantes.csv` (état courant de la feuille `Touches`) ;
- `apercus/` : dessus, oblique, détail, éclaté, dessous, coupes (profil par défaut) et détail et coupes des profils XDA et DSA (suffixes `_XDA`, `_DSA`) ;
- `outils/` : `generer_keycaps.py` (source de vérité), `keycaps_couleurs.py`, `plans_keycaps.py`, `donnees_plans_keycaps.py`, `apercus_keycaps_headless.py`, `profils_coupes_headless.py`, `profils_ajuster_headless.py`, `layout_kyria.py`, `finaliser_fcstd_keycaps_gui.py` (**obsolète** : le générateur applique maintenant les couleurs lui-même) ;
- `_analyse/` : `profils_modele.json` (coupes du modèle), `profils_reference.json` (coupes des modèles de référence) ;
- `_archive/` : anciennes versions (rien n'a été écrasé sans copie).

## 9. Régénérer

1. Couleurs : modifier la feuille `Touches`, puis macro `Keycaps_couleurs`.
2. Textes, positions, cotes : modifier `Touches` ou `Params`, puis macro `Keycaps_mettre_a_jour`.
3. Autre profil : macro `Keycaps_profil` (variante recommandée), ou en console `g = {'PROFIL': 'XDA', 'OUT_TAG': '_XDA', 'CSV_IN_OVERRIDE': '…/entrees/touches_courantes.csv'}` puis `exec(open('…/outils/generer_keycaps.py', encoding='utf-8').read(), g)`.
4. Plans : `donnees_plans_keycaps.py` (dans FreeCAD), `profils_coupes_headless.py` (coupes du modèle), puis `python3 plans_keycaps.py <dossier> <sortie>`.

## 10. Ce qu'il faudrait pour passer de l'hypothèse à la mesure

Une seule touche Keymacs réelle et un pied à coulisse suffisent :

- largeur et profondeur de la base ; largeur et profondeur du dessus ; hauteur totale ;
- hauteur de la touche selon la rangée (R2, R3, R4, pouce), à comparer aux profils uniformes XDA et DSA ;
- type de pied de **tes** touches (MX ou Alps) ;
- si possible l'inclinaison du dessus et la profondeur de la cuvette.

## Sources

- Vidéos Keymacs : [partie 1](https://www.youtube.com/watch?v=wJ7ulwLQ9nA), [partie 2](https://www.youtube.com/watch?v=prtZIGpR32Q), [partie 3](https://www.youtube.com/watch?v=ptXNKqklFtk), [partie 4](https://www.youtube.com/watch?v=sNc_EpDEOOk) (textes de description fournis avec les fichiers téléchargés).
- Deskthority, fil [Custom Polyurethane Keycaps by Keymacs](https://deskthority.net/viewtopic.php?p=505017) : base de 18,4 mm, pas de 19,05 mm, pied MX de la première série (lispnick) ; page lue le 30/10/2026.
- keycapspecs.com : dimensions du pied MX et ordres de grandeur de hauteur des profils.
- Modèles de référence fournis par Vincent : freek2005, XDA keycap (Thingiverse 4846244, CC-BY) ; spooknik, XDA-Keycaps (GitHub, MIT) ; maybeuseful, xda/np style keycap (Thingiverse 5213217, CC-BY) ; Anh Thang, dsa-keycap (GitHub, MIT) ; WiRa, DSA Keycap for Cherry MX Switches (Thingiverse) ; Asquared0310, DSA Keycap (Thingiverse 2542405, CC-BY-SA, non lu).
