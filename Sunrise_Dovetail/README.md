# Sunrise dovetail de Theo Cook : modèle FreeCAD paramétrique

**[English summary](#english-summary)**

Queues d'aronde en rayons de soleil, d'après Theo Cook. Les lignes partent d'un même point hors du bois et s'ouvrent vers
l'épaulement ; les deux planches se ferment ensemble, à 45°. Le modèle reprend les quatre tracés publiés par l'auteur et son soleil
inversé, celui de la vidéo « Toughest Japanese Dovetail ». Un tracé libre accepte jusqu'à neuf queues.

![Sunrise à quatre queues](apercus/1_quatre_queues.jpg)

| Les cinq tracés, à la même échelle | Soleil inversé | Montage |
|---|---|---|
| ![Les cinq tracés](apercus/2_les_cinq_traces.jpg) | ![Soleil inversé](apercus/3_soleil_inverse.jpg) | ![Montage](apercus/montage.gif) |

## Fichiers

| Fichier | Contenu |
|---|---|
| `Sunrise_Dovetail.FCStd` | Modèle paramétrique habillé de bois, sans module à installer (construit et testé avec FreeCAD 26.3) |
| `Sunrise_Dovetail_tracage.pdf` | Gabarits à l'échelle 1 à plier autour du bout des planches, avec les angles de chaque ligne |
| `STEP/` | Un fichier par tracé : planche A et planche B, deux solides nommés |
| `Habiller_assemblage.FCMacro` | Macro qui refait le bois après une cote modifiée ; une copie est rangée dans le modèle |
| `apercus/` | Rendus (Blender) et copie d'écran de FreeCAD |

Les scripts qui construisent et contrôlent le modèle sont dans [`Outils_assemblages`](../Outils_assemblages/). Le même principe, avec
des queues parallèles, donne le [nejire kumi tsugi](../Nejire_Kumi_Tsugi/).

## Régler le modèle

![Fenêtre de FreeCAD](apercus/4_dans_FreeCAD.jpg)

| Où | Réglage |
|---|---|
| « Réglages » > Modele | Un des cinq tracés |
| « Réglages » > Trace_libre | Vrai : les queues suivent les colonnes jaunes de la feuille « Tracé des queues » |
| Feuille « Tracé des queues » | Hauteur de chaque ligne à l'arête du bout et à l'épaulement ; 0 partout = queue absente |
| Feuille « Cotes », colonne « Ma valeur » | Remplace largeur, épaisseur, longueurs ; 0 revient à la cote du modèle |
| Feuille « Cotes », Arrêt des queues | Pour un soleil inversé : distance où finissent les queues, en épaisseurs depuis l'arête extérieure |
| Feuille « Cotes », Jeu | Espace entre deux faces en regard, pour une impression 3D ou une CNC |
| Feuille « Fiche de traçage » | Angles à régler sur la fausse équerre, hauteurs sur la face intérieure |
| « Affichage » > Eclatement | De 0 à 100 : les planches s'écartent dans la seule direction possible |

Après une cote modifiée, les pièces passent en couleur unie : lancer `Habiller_assemblage.FCMacro` (menu Macro) pour refaire le bois.

## Tracer

Theo Cook trace depuis une cale collée au bout de la planche : son épaisseur fixe la pente des lignes. Le tracé continue de s'ouvrir
sur la face intérieure, au-delà de l'épaulement. Il faut donc vérifier qu'il n'y sort pas de la planche : sur celle de 95 mm, il ne
reste que 1,7 mm de bois au chant.

Le gabarit PDF déplie la face extérieure, le bois de bout et la face intérieure à la suite : l'imprimer sans ajustement à la page,
vérifier le témoin de 100 mm, le plier sur les deux arêtes, puis reporter les lignes au couteau. Le blanc reste, le hachuré s'enlève.

## Ce que valent les cotes

| Tracé | Planches (mm) | Cale | Lignes à l'épaulement | Statut |
|---|---|---|---|---|
| Quatre queues | 95 × 28 | 12 | espacées de 7,7 mm | documenté |
| Deux queues | 64 × 28 | 19 | espacées de 11,5 mm | documenté |
| Trois queues | 64 × 28 | 10 | espacées de 6 mm | documenté |
| Neuf queues | 200 × 28 | 10 | 10, 8, 12, 15, 19, neuf fois 8, 19, 15, 12, 8, 10 | documenté |
| Soleil inversé, six queues | 109 × 19 | 20,5 | lignes fuyant vers un point à 50 mm du sommet de la cale | mesuré |

- **Quatre premiers tracés** : cotes de la figure 1 de l'article de Theo Cook. L'assemblage à deux queues est celui de sa vidéo.
- **Soleil inversé** : relevé sur le dessin que l'auteur montre dans la vidéo, redressé par le calcul. Au sommet de la cale, les
  lignes y découpent des segments de 8, 10, 12, 14, 16 et 18 mm. Le 8 est écrit sur le dessin et la progression tombe juste à un quart de
  millimètre près : c'est elle qui donne l'échelle. Largeur et épaisseur sont connues à 1 mm près.
- **Fin des queues du soleil inversé** : à 1,38 épaisseur de l'arête extérieure, relevé sur une photo de la planche. Au-delà, le modèle
  laisse tout le bois à l'autre planche. Dans la pièce filmée, cette planche semble creusée plus largement ; c'est invisible une fois monté.
- **Jeu** : Theo Cook l'obtient avec deux cales dont l'une a 0,3 mm de plus. Dans le modèle, il se règle directement.

**Ce modèle n'a pas été fabriqué.** Contrôles faits sur les cinq tracés et sur 30 tracés au hasard : solides fermés, aucune
interférence, aucun vide, montage possible jusqu'au bout, une seule direction libre sur les douze essayées, jeu mesuré égal au jeu demandé, STEP relus.

## Sources

- Theo Cook, [*Impossible dovetails*](https://www.woodreview.com.au/how-to/impossible-dovetails), Australian Wood Review : méthode de la cale et figure 1
- Vidéos : [*How to make a Japanese dovetail joint*](https://www.youtube.com/watch?v=0I4daFLnO5c) et [*Toughest Japanese Dovetail I've ever made!*](https://www.youtube.com/watch?v=aze8IcksD14)

## English summary

A parametric FreeCAD model of Theo Cook's sunrise dovetails. The lines spread from a single point outside the wood, and the two boards
close together at 45°. The model holds the four layouts he published and his inverted sun, from the video "Toughest Japanese
Dovetail I've ever made!". It was built and tested with FreeCAD 26.3 and needs no add-on.

Open `Sunrise_Dovetail.FCStd`. The labels are in French:

| In the model | What it does |
|---|---|
| « Réglages » > Modele | One of the five layouts |
| « Réglages » > Trace_libre | True: your own layout, up to nine pins, from the yellow columns of the sheet « Tracé des queues » |
| Sheet « Cotes », column « Ma valeur » | Your own width or thickness; 0 goes back to the preset |
| Sheet « Fiche de traçage » | Angles for the sliding bevel |
| « Affichage » > Eclatement | Exploded view from 0 to 100, along the only possible direction |

The PDF holds full-size templates to fold around the end of each board: outer face, end grain, inner face. Print it without scaling
and check the 100 mm bar first. White stays, hatched goes.

The first four layouts use the published figures. The inverted sun was measured on the drawing shown in the video, to about 1 mm.
The joint has not been made from this model yet.
