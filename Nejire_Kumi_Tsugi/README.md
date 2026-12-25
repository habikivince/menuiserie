# Nejire kumi tsugi et nejiri arigata : modèle FreeCAD paramétrique

**[English summary](#english-summary)**

Queues d'aronde tordues : sur chaque face du coin, elles semblent impossibles à monter. Tous leurs plans sont en fait parallèles à la
diagonale du coin, et les deux planches se ferment ensemble, à 45°. Trois tracés sont relevés dans des vidéos ; un quatrième,
libre, accepte jusqu'à neuf queues.

![Nejire kumi tsugi](apercus/1_nejire_kumi_tsugi.jpg)

| Au septième et à rive d'onglet | Les deux planches | Montage |
|---|---|---|
| ![Deux autres tracés](apercus/2_septieme_et_onglet.jpg) | ![Les deux planches](apercus/3_les_deux_planches.jpg) | ![Montage](apercus/montage.gif) |

## Fichiers

| Fichier | Contenu |
|---|---|
| `Nejire_Kumi_Tsugi.FCStd` | Modèle paramétrique habillé de bois, sans module à installer (construit et testé avec FreeCAD 26.3) |
| `Nejire_Kumi_Tsugi_tracage.pdf` | Gabarits à l'échelle 1 à plier autour du bout des planches, avec les angles de chaque ligne |
| `STEP/` | Un fichier par tracé : planche A et planche B, deux solides nommés |
| `Habiller_assemblage.FCMacro` | Macro qui refait le bois après une cote modifiée ; une copie est rangée dans le modèle |
| `apercus/` | Rendus (Blender) et copie d'écran de FreeCAD |

Les scripts qui construisent et contrôlent le modèle sont dans [`Outils_assemblages`](../Outils_assemblages/). Le même principe, en
éventail, donne les [Sunrise de Theo Cook](../Sunrise_Dovetail/).

## Régler le modèle

![Fenêtre de FreeCAD](apercus/4_dans_FreeCAD.jpg)

| Où | Réglage |
|---|---|
| « Réglages » > Modele | Un des trois tracés |
| « Réglages » > Trace_libre | Vrai : les queues suivent les colonnes jaunes de la feuille « Tracé des queues » |
| Feuille « Tracé des queues » | Hauteur de chaque ligne à l'arête du bout et à l'épaulement ; 0 partout = queue absente |
| Feuille « Cotes », colonne « Ma valeur » | Remplace largeur, épaisseur, longueurs, onglet de rive ; 0 revient à la cote du modèle |
| Feuille « Cotes », Jeu | Espace entre deux faces en regard, pour une impression 3D ou une CNC |
| Feuille « Fiche de traçage » | Angles à régler sur la fausse équerre, hauteurs sur la face intérieure |
| « Affichage » > Eclatement | De 0 à 100 : les planches s'écartent dans la seule direction possible |

Après une cote modifiée, les pièces passent en couleur unie : lancer `Habiller_assemblage.FCMacro` (menu Macro) pour refaire le bois.

## Tracer

Une ligne tracée sur la face extérieure fait un V en passant l'arête du bout, puis file tout droit du bois de bout à la face
intérieure. Le gabarit PDF déplie ces trois faces à la suite : l'imprimer sans ajustement à la page, vérifier le témoin de 100 mm, le
plier sur les deux arêtes, puis reporter les lignes au couteau. Le blanc reste, le hachuré s'enlève.

## Ce que valent les cotes

| Tracé | Planches (mm) | Queues | Angle des lignes | Statut |
|---|---|---|---|---|
| Nejire kumi tsugi | 150 × 13,5 | 6 de 7 mm, entraxes 28 / 22 / 28 / 22 / 28 | 14° (76° avec l'arête) | rapports mesurés, largeur supposée |
| Nejiri arigata, Jake Gevorgian | 76,2 × 15,9 | 3, lignes à 9,5 / 25,5 / 33 du chant, à l'épaulement | 8,1° (1 pour 7) | mesuré |
| Rive d'onglet | 60 × 13 | 6, irrégulières, onglet de 4,4 mm | de 0 à 25° | rapports mesurés, largeur supposée |

- **Nejire kumi tsugi** : relevé sur une image où le coin est vu exactement à 45°, perspective corrigée. Les rapports sont sûrs à
  1 % près. Rien ne donne l'échelle : 150 mm est retenu parce que toutes les cotes tombent alors juste. Les schémas de Dorian Bracht
  donnent 70 à 75° pour ces lignes ; 76° est ce que montre la vidéo.
- **Nejiri arigata** : un réglet posé sur la planche donne 3 pouces de large. Deux vues calculées ensemble donnent ensuite 16,1 mm
  d'épaisseur, à 0,2 mm près, soit 5/8 de pouce, et une pente de 1 pour 6,9 ; l'auteur annonce 1 pour 7.
- **Rive d'onglet** : relevé sur la vue SketchUp montrée dans la vidéo. Deux queues finissent en pointe dans l'épaisseur du bois ; le
  modèle les arrête à 0,2 mm.

**Ce modèle n'a pas été fabriqué.** Contrôles faits sur les trois tracés et sur 30 tracés au hasard : solides fermés, aucune
interférence, aucun vide, montage possible jusqu'au bout, une seule direction libre sur les douze essayées, jeu mesuré égal au jeu demandé, STEP relus.

## Sources

- Vidéos : [nejire kumi tsugi](https://www.youtube.com/watch?v=kQ3UiaqSAUw), [Jake Gevorgian](https://www.youtube.com/watch?v=bPCK-OxE6TU), [rive d'onglet](https://www.youtube.com/watch?v=TMeyOF2MFvE) ; même assemblage chez Créolignum, [1](https://www.youtube.com/watch?v=GTHF06h3u0Q) et [2](https://www.youtube.com/watch?v=Mps3th2vTVw), proportions non reprises
- Dorian Bracht, [*Japanese Joints*](https://woodworkersinstitute.com/japanese-joints/), extrait de son livre *Japanese Joinery*, The Woodworkers Institute

## English summary

A parametric FreeCAD model of twisted Japanese dovetails (*nejire kumi tsugi*, *nejiri arigata*). On each face of the corner they
look impossible to assemble. In fact every joint plane is parallel to the diagonal of the corner, so the two boards close together at
45°. The model was built and tested with FreeCAD 26.3 and needs no add-on.

Open `Nejire_Kumi_Tsugi.FCStd`. The labels are in French:

| In the model | What it does |
|---|---|
| « Réglages » > Modele | One of three layouts taken from videos |
| « Réglages » > Trace_libre | True: your own layout, up to nine pins, from the yellow columns of the sheet « Tracé des queues » |
| Sheet « Cotes », column « Ma valeur » | Your own width, thickness or mitre height; 0 goes back to the preset |
| Sheet « Fiche de traçage » | Angles for the sliding bevel |
| « Affichage » > Eclatement | Exploded view from 0 to 100, along the only possible direction |

The PDF holds full-size templates to fold around the end of each board: outer face, end grain, inner face. Print it without scaling
and check the 100 mm bar first. White stays, hatched goes.

Ratios were measured on video frames. The width of the first and third layouts is assumed, because no ruler is visible. The joint has
not been made from this model yet.
