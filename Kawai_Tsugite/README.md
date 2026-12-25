# Kawai tsugite (河合継手) : modèle FreeCAD paramétrique

**[English summary](#english-summary)**

Deux pièces identiques qui s'assemblent de trois façons : bout à bout, en équerre à plat, en équerre debout. Tout le joint
découle du côté de la barre. Quatre tailles sont préréglées et la cote se change librement.

![Les trois positions](apercus/1_trois_positions.jpg)

| Vue éclatée | La pièce, sous trois angles | Montage |
|---|---|---|
| ![Vue éclatée](apercus/2_vue_eclatee.jpg) | ![La pièce](apercus/3_la_piece.jpg) | ![Montage](apercus/montage.gif) |

## Fichiers

| Fichier | Contenu |
|---|---|
| `Kawai_Tsugite.FCStd` | Modèle paramétrique habillé de bois, sans module à installer (construit et testé avec FreeCAD 26.3) |
| `Kawai_Tsugite_tracage.pdf` | Gabarit à plier autour de la barre, une page par taille : échelle 1 jusqu'à 60 mm de côté, 1/2 pour 90 mm |
| `STEP/` | Les deux pièces assemblées, pour chaque taille ; les trois positions pour la barre de 40 × 150 |
| `Kawai_40x100_a_imprimer_jeu_0.25.stl` | La pièce à imprimer en deux exemplaires, avec 0,25 mm de jeu |
| `Habiller_assemblage.FCMacro` | Macro qui refait le bois après une cote modifiée ; une copie est rangée dans le modèle |
| `apercus/` | Rendus (Blender) et copie d'écran de FreeCAD |

Les scripts qui construisent et contrôlent le modèle sont dans [`Outils_assemblages`](../Outils_assemblages/).

## Régler le modèle

![Fenêtre de FreeCAD](apercus/4_dans_FreeCAD.jpg)

| Où | Réglage |
|---|---|
| « Réglages » > Modele | 40 × 150, 40 × 100, 60 × 200 ou 90 × 300 mm |
| « Affichage » > Position | Droite, équerre à plat, équerre debout |
| « Affichage » > Eclatement | De 0 à 100 : les pièces glissent sur la diagonale du cube, comme au montage |
| Feuille « Cotes », colonne « Ma valeur » | Remplace le côté ou la longueur ; 0 revient à la cote du modèle |
| Feuille « Cotes », Jeu | Espace entre deux faces en regard, pour une impression 3D ou une CNC |
| Feuille « Fiche de traçage » | Repères et angles pour la taille choisie |
| Feuille « Bois » | Essence de chaque pièce ; lancer ensuite la macro |

Après une cote modifiée, les pièces passent en couleur unie : lancer `Habiller_assemblage.FCMacro` (menu Macro) pour refaire le bois.

## La géométrie en bref

- Le joint tient dans le cube qui termine la barre. Chaque pièce garde exactement la moitié de ce cube.
- Trois entailles de 60° alternent avec trois pleins de 60°, autour de la diagonale du cube. Toutes les joues sont parallèles à
  cette diagonale : c'est la seule direction de montage.
- La seconde pièce est la première, retournée d'un demi-tour. Trois axes conviennent, d'où les trois positions.
- Rien ne retient le joint dans le sens de la diagonale : sans colle ni broche, il se démonte à la main.

Pour tracer, il suffit du côté de la barre et de sa moitié : un trait d'équerre à un côté du bout, puis des lignes à 45° et à
1 pour 2 (26,57°). Le gabarit PDF donne les quatre faces et le bout : l'imprimer sans ajustement à la page, vérifier le témoin de
100 mm, puis le plier autour de la barre.

## Ce que valent les cotes

| Taille | Statut | Source |
|---|---|---|
| 40 × 150 | mesuré | Règle graduée visible dans la vidéo de Dorian Bracht, à 5 mm près |
| 40 × 100 | documenté | Article de gihyo.jp : cube de 40 mm, bloc de 100 mm |
| 60 × 200, 90 × 300 | choix | Même forme, agrandie |

La forme ne dépend que du côté : à taille égale, elle est exacte. **Ce modèle n'a pas été fabriqué.** Contrôles faits :

- solides fermés, sans interférence ni vide dans les trois positions ;
- montage possible du début à la fin de la course, et une seule direction libre sur les huit essayées ;
- jeu mesuré entre les solides égal au jeu demandé (0,2 et 0,5 mm) ;
- mêmes contrôles sur 25 côtés tirés au hasard, de 8 à 200 mm ; STEP relus.

## Sources

- Vidéos : [Dorian Bracht](https://www.youtube.com/watch?v=ST_lLB9IHwI), [Mitch Peacock](https://www.youtube.com/watch?v=sM81LKI6voA), [domidrewno](https://www.youtube.com/watch?v=_O1O1lz6zOo)
- Taille imprimée, jeu de 0,25 mm et origine du joint, conçu dans les années 1970-1980 par le professeur Naoto Kawai (河合直人) : [gihyo.jp](https://gihyo.jp/article/2024/09/3dp-jungle-08)

## English summary

A parametric FreeCAD model of the *kawai tsugite* (河合継手), a joint made of two identical parts that fit together in three
ways: end to end, or at a right angle in two planes. It was built and tested with FreeCAD 26.3 and needs no add-on.

Open `Kawai_Tsugite.FCStd`. The labels are in French:

| In the model | What it does |
|---|---|
| « Réglages » > Modele | Size: 40 × 150, 40 × 100, 60 × 200 or 90 × 300 mm |
| « Affichage » > Position | Droite = straight, Équerre à plat / debout = right angle, flat or upright |
| « Affichage » > Eclatement | Exploded view from 0 to 100, along the real assembly path |
| Sheet « Cotes », column « Ma valeur » | Your own size; 0 goes back to the preset |
| Sheet « Cotes », Jeu | Gap between facing surfaces, for 3D printing or CNC work |

The PDF holds a full-size template to wrap around the bar (half size for the 90 mm bar). Print it without scaling and check the
100 mm bar first. After you change a dimension, run `Habiller_assemblage.FCMacro` to rebuild the wood texture.

The joint slides together along the diagonal of the cube and nothing locks it in that direction, so it needs glue or a peg.
It has not been made from this model yet. The pictures are renders and FreeCAD screenshots, not photos.
