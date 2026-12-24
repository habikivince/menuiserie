# Tonneau en chêne : modèle FreeCAD paramétrique

Barrique bordelaise de 225 L dont chaque pièce est un solide à part : 30 douelles, deux fonds de
6 planches goujonnées, 6 cercles rivetés, un trou de bonde et sa bonde. Cinq tonneaux sont préréglés,
de 114 à 600 L, et toutes les cotes se règlent dans un tableau.

![Tonneau couché](apercus/1_tonneau_couche.jpg)

| Vue éclatée | Détail du jable | Dans FreeCAD |
|---|---|---|
| ![Vue éclatée](apercus/3_vue_eclatee.jpg) | ![Détail du jable](apercus/4_detail_jable.jpg) | ![Fenêtre de FreeCAD](apercus/6_dans_FreeCAD.png) |

## Fichiers

| Fichier | Contenu |
|---|---|
| `Tonneau_chene.FCStd` | Modèle paramétrique avec sa texture de chêne, sans module à installer (FreeCAD 1.1 ou plus récent, testé avec 1.1.3 et 26.3) |
| `Habiller_tonneau.FCMacro` | Macro qui repose la texture après un changement de cotes |
| `Tonneau_chene.step` | Barrique de 225 L assemblée, 69 solides nommés |
| `apercus/` | Rendus et copie d'écran |

Les textures de bois et d'acier sont calculées : aucune photo n'a été utilisée.

## Régler le tonneau

Dans la feuille « Paramètres » :

| Case | Réglage |
|---|---|
| `B2` | 1 bordelaise 225 L, 2 bourguignonne 228 L, 3 fût de 300 L, 4 demi-muid de 600 L, 5 feuillette de 114 L, 0 cotes libres |
| `C8` à `C32` | Cotes libres, utilisées quand `B2` vaut 0 |
| `B3` | Vue éclatée, de 0 à 100 % |
| `B4` | 0 debout, 1 couché |
| `B35` à `B53` | Réglages communs : jable, rivets, goujons, masses volumiques |

La feuille « Fiche de débit » donne pour chaque douelle ses largeurs au bouge et en tête, l'angle de
ses joints et le merrain brut. La feuille « Bilan » calcule la contenance, la surface intérieure, la
masse et le volume de merrain.

La texture est posée pour des cotes précises. Dès qu'une cote change, elle se masque et les solides
apparaissent en couleurs unies. Pour la remettre, exécuter `Habiller_tonneau.FCMacro` depuis le menu
Macro. Une copie de la macro est rangée dans le modèle.

## Ce que valent les cotes

Chaque cote porte un statut dans la feuille « Paramètres » :

- **documenté** : valeur publiée par un tonnelier, un fournisseur ou un ouvrage ;
- **transposé** : valeur publiée, mais pour un autre fût ;
- **estimé** : valeur choisie pour ce modèle, faute de source.

| | 225 L | 228 L | 300 L | 600 L | 114 L |
|---|---|---|---|---|---|
| Hauteur (mm) | 950 | 880 | 1020 | 1170 | 700 |
| Diamètre au bouge / en tête (mm) | 690 / 565 | 730 / 590 | 770 / 620 | 1020 / 860 | 580 / 490 |
| Épaisseur des douelles en tête (mm) | 27 | 27 | 27 | 41 | 27 |
| Nombre de douelles (estimé) | 30 | 31 | 32 | 40 | 25 |
| Nombre de cercles | 6 | 6 | 8 | 10 | 6 |
| Contenance calculée (L) | 232,7 | 239,4 | 315,1 | 639,5 | 116,1 |
| Écart avec le nominal | +3,4 % | +5,0 % | +5,0 % | +6,6 % | +1,8 % |
| Masse calculée / annoncée (kg) | 48,2 / 48 | 48,7 / 45 | 59,7 / 55 | 140,9 / 170 | 30,8 / 25 |

La contenance calculée dépasse un peu la contenance nominale. Les catalogues donnent des cotes
arrondies et ne publient pas la courbe exacte des douelles : le modèle prend un arc de cercle au
milieu, prolongé par deux parties droites. La masse suppose un chêne à 700 kg/m³.

Sont aussi estimés : l'épaisseur au bouge, la largeur des douelles, la profondeur du jable et sa
distance au bout, les cotes des goujons et la position des cercles de collet. Les fonds sont goujonnés
comme chez Saury ; Berthomieu les assemble à rainure et languette jusqu'à 300 L.

Ce modèle n'a pas été fabriqué ni relu par un tonnelier. Ce n'est pas un plan d'exécution.

## Sources

- Barrique de 225 L : [Tonnellerie Berthomieu, Bordeaux Transport](https://www.vitisphere.com//upload/salon_pdf/pdf_1719232256_7200.pdf)
- Fûts de 228 et 300 L, largeur des cercles, épaisseur des fonds : Tonnellerie Sylvain, pages [Bourgogne](https://www.tonnellerie-sylvain.fr/les-barriques/bourgogne/) et [Transport](https://www.tonnellerie-sylvain.fr/les-barriques/bordelaise-transport/)
- Fût de 600 L, trou de bonde, fonds goujonnés : [Tonnellerie Saury, tableau de gamme](https://www.vitisphere.com//upload/salon_pdf/pdf_1609142975_6951.pdf)
- Feuillette de 114 L : [Art du Tonneau, catalogue 2023](https://reservation.beaune-tourisme.fr/medias/images/prestataires/Catalogue-2023---Art-du-Tonneau.pdf)
- Feuillard de 2 mm : [TMD](https://www.tmdistribution.fr/feuillards-acier-galvanise-tonnelleries-en10346/)
- Nombre et largeur des douelles, perte au jointage : [sujet de BTS sur la Tonnellerie Santonne](https://cours.bts-electrotechnique.fr/s7-Themes/Theme-Jointage-Tri-Douelles.i1011.v118.pdf)
- Profondeur maximale du jable, nombre de pièces d'un fond : André Renard, [*La tonnellerie à la portée de tous*](https://gallica.bnf.fr/ark:/12148/bpt6k97943023/texteBrut), 1921
- Place des cercles de bouge : [arcoma.fr, page sur le tonnelier](https://www.arcoma.fr/fr/outils-d-antan/138-par-metiers/metiers-du-bois/tonnelier-boisselier-merandier/202-tonnelier-boisselier-merrandier-2-douelle-et-traversin-mise-en-forme-montage-du-tonneau)
- Largeur du jable, rivets, débord du cercle de talus (transposés) : [sujet « Un des Meilleurs Ouvriers de France » 2018, classe Tonnellerie](https://docplayer.fr/69456115-Groupe-v-classe-10-tonnellerie.html), un foudre ovale à douelles de 40 mm
- Rendement du merrain : [ITV France, itinéraires n° 6](https://www.vignevin.com/wp-content/uploads/2020/01/Itin6_elevagefutchene_part1.pdf), 2003
