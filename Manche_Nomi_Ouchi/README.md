# Manche de nomi, forme Ouchi (大内) : modèle FreeCAD paramétrique

**[English summary](#english-summary)**

Manche de ciseau japonais à frapper, repris de ceux de la marque Ouchi : bois tourné (柄), virole conique
(口金), frette martelée (桂) et logement de la soie, carré de section constante puis pyramide à quatre pans. Les 13 largeurs
courantes, de 3 à 54 mm, sont préréglées et toutes les cotes se changent dans un tableau. Le bois porte au
choix une texture de cassia du Siam (tagayasan, 鉄刀木) ou de chêne clair, en 8192 × 8192 points.

![Cassia du Siam et chêne clair](apercus/1_deux_essences.jpg)

| Vue éclatée | Les 13 largeurs | Bois de bout |
|---|---|---|
| ![Vue éclatée](apercus/2_vue_eclatee.jpg) | ![Les 13 largeurs](apercus/3_les_13_largeurs.jpg) | ![Bois de bout](apercus/4_bois_de_bout.jpg) |

## Fichiers

| Fichier | Contenu |
|---|---|
| `Manche_Nomi_Ouchi.FCStd` | Modèle paramétrique avec ses deux textures, sans module à installer (construit et testé avec FreeCAD 26.3) |
| `Habiller_manche.FCMacro` | Macro qui refait la texture après une cote modifiée ; une copie est rangée dans le modèle |
| `STEP/` | Un fichier par largeur : bois, virole et frette, trois solides nommés |
| `textures/` | Les images des deux bois et le programme qui les calcule |
| `outils/construire_manche.py` | Script qui reconstruit le modèle et exporte les STEP |
| `apercus/` | Rendus (Blender) et copies d'écran de FreeCAD |

## Régler le manche

![Fenêtre de FreeCAD](apercus/5_dans_FreeCAD.jpg)

| Où | Réglage |
|---|---|
| « Réglages » > Largeur | 13 largeurs ; « Autre » prend la valeur de Largeur libre et interpole entre les lignes du tableau |
| « Réglages » > Definition | Ultra (8K), environ 0,5 Go de mémoire graphique par essence d'après le calcul, ou Légère (2K) si l'affichage est lent |
| « Affichage » > Essence | Cassia du Siam ou chêne clair |
| « Affichage » > Rendu | Automatique, ou Solides seuls pour travailler sans texture |
| « Affichage » > Eclatement, Montrer la soie | Vue éclatée de 0 à 100 ; la soie sert de contrôle et ne fait pas partie du manche |
| Feuille « Cotes », colonne « Ma valeur » | Remplace la cote du tableau ; 0 y revient |
| Feuille « Cotes », réglages communs | Position du ventre, congé de l'épaulement, épaisseur de virole, dépassement du bois, facettes, jeu du logement |

La texture suit toute seule les 13 largeurs. Après une cote modifiée ou une largeur libre, le bois passe en
couleur unie : lancer `Habiller_manche.FCMacro` (menu Macro) pour refaire la texture sur la nouvelle forme.

### Entrer la soie de son ciseau

Chaque soie est différente : la mesurer avant de percer, puis entrer ses cotes dans la feuille « Cotes », colonne
« Ma valeur ».

| Case | Cote de la soie |
|---|---|
| `C15` | Côté du carré |
| `C16` | Longueur du carré, sans la pointe |
| `C17` | Hauteur de la pointe ; 0 = la moitié du côté |

Ces valeurs restent en place quand on change de largeur. Pour garder les cotes de chaque ciseau, modifier plutôt le
tableau du bas, colonnes `L` (côté) et `M` (longueur), à la ligne de sa largeur. Si `B35` affiche « soie trop large pour
la virole », les angles du carré toucheraient la virole.

## Ce que valent les cotes

![Coupe cotée du manche de 24 mm](apercus/7_coupe.png)

Chaque cote porte un statut dans la feuille « Cotes » :

- **mesuré** : relevé sur les photos de deux jeux Ouchi de dix ciseaux (3 à 42 mm), l'un en cassia du Siam, l'autre
  en chêne blanc. L'échelle vient des 220 mm de longueur annoncés ; compter ± 0,5 mm. Les deux jeux sont moyennés ;
- **documenté** : valeur publiée ;
- **transposé** : rapport relevé sur un ciseau démonté d'une autre marque, ou de marque non identifiée ;
- **estimé** : valeur choisie faute de source ;
- **choix personnel** : forme voulue par l'auteur, qui n'est pas celle d'Ouchi.

| Largeur (mm) | Virole : Ø avant / arrière × longueur | Bois : Ø épaulement / ventre / talon | Frette : Ø × hauteur | Soie : côté × longueur du carré + pointe | Statut (hors soie) |
|---|---|---|---|---|---|
| 3 (1分) | 11,5 / 15,5 × 18 | 18,5 / 19 / 17,5 | 22 × 9 | 6,3 × 20,5 + 3,15 | mesuré |
| 6 (2分) | 11,5 / 15,5 × 18 | 18,5 / 19 / 17,5 | 22 × 9 | 6,3 × 20,5 + 3,15 | mesuré |
| 9 (3分) | 11,5 / 15,5 × 18 | 18,5 / 19 / 17,5 | 22 × 9 | 6,3 × 20,5 + 3,15 | mesuré |
| 12 (4分) | 12 / 16 × 18 | 18,5 / 19 / 17,5 | 22 × 9,5 | 6,6 × 21,5 + 3,3 | mesuré |
| 15 (5分) | 12,5 / 16,5 × 18,5 | 19 / 19,5 / 18 | 22,5 × 9,5 | 6,9 × 22,5 + 3,45 | mesuré |
| 18 (6分) | 12,5 / 17 × 19,5 | 19,5 / 20 / 18,5 | 23 × 10 | 6,9 × 22,5 + 3,45 | mesuré |
| 21 (7分) | 13 / 17,5 × 20 | 20 / 20,5 / 19 | 23,5 × 10 | 7,2 × 23,5 + 3,6 | interpolé |
| 24 (8分) | 13,5 / 18 × 20,5 | 20,5 / 21 / 19,5 | 24 × 10 | 7,4 × 24,5 + 3,7 | mesuré |
| 27 (9分) | 14 / 18,5 × 21 | 20,5 / 21 / 19,5 | 24,5 × 10,5 | 7,7 × 25 + 3,85 | interpolé |
| 30 (1寸) | 14,5 / 19 × 21,5 | 21 / 21,5 / 20 | 25 × 10,5 | 8 × 26 + 4 | mesuré |
| 36 (1寸2分) | 15 / 19,5 × 22 | 21,5 / 22 / 20,5 | 25,5 × 11 | 8,3 × 27 + 4,15 | mesuré |
| 45 (1寸5分) | 16 / 20,5 × 23 | 23 / 23,5 / 22 | 27 × 11,5 | 8,8 × 29 + 4,4 | extrapolé |
| 54 (1寸8分) | 17 / 22 × 24 | 24,5 / 25 / 23,5 | 28,5 × 12 | 9,4 × 30,5 + 4,7 | extrapolé |

- Longueur totale de 115 mm pour toutes les largeurs : mesurée entre 113 et 115 mm, et égale aux 3 sun 8 bu donnés par
  Tasai pour ses ciseaux d'établi. Un revendeur annonce 12 cm pour Ouchi.
- 21 et 27 mm sont interpolés, ces tailles manquant dans les deux jeux. **45 et 54 mm sont extrapolés** : aucun ciseau
  Ouchi de ces largeurs n'a été trouvé, et les tailles vendues à l'unité s'arrêtent à 48 mm chez Noborihamono.
- **La soie n'a pas pu être mesurée chez Ouchi.** Le côté du carré (0,55 × le diamètre du collet) et sa longueur
  (1,8 × ce diamètre) sont relevés sur les photos d'autres ciseaux démanchés. La pointe a ses pans à 45° : vue de côté
  comme en bout, elle dessine des triangles rectangles. Relever la soie du ciseau et reporter ses cotes avant de percer.
  À l'avant, il ne reste que 0,5 à 1 mm de bois entre l'angle du logement et la virole.
- **L'épaulement est un choix personnel** : un congé creux prolonge la pente du bois sous la virole, sans marche, et finit
  en arête vive sur le fût. Le bord arrière de la virole est aminci par l'intérieur à 0,1 mm pour arriver au ras. Les
  photos Ouchi montrent aussi une arête vive côté fût, sans permettre de dire si le passage est creux ou droit.
- Le bout du manche est à angle vif. Il dépasse la frette de 2 mm, comme après sa pose ; mettre « Dépassement du bois »
  à 0 pour retrouver le manche tel que livré.
- Le galbe est celui du jeu en cassia, plus fort près de la virole. Celui du jeu en chêne est plus proche du milieu :
  mettre « Position du ventre » à 0,5 pour le suivre.

Ce modèle n'a pas été fabriqué. Contrôles faits : solides valides et sans interférence pour les 13 largeurs, STEP relus,
texture posée exactement sur le solide.

## Textures

![Gros plan sur la texture de cassia du Siam, dans FreeCAD](apercus/6_gros_plan_cassia.jpg)

Les images sont calculées : aucune photo n'y est reprise. Lignes, pores et rayons sont définis dans le volume du bois,
puis déroulés ou coupés ; le dessin se poursuit donc d'une face à l'autre, jusque dans le bois de bout.

| Image | Points | Surface couverte |
|---|---|---|
| `*_fil.jpg` | 8192 × 8192 | un tour de manche (66 mm) × 100 mm de longueur, soit 124 × 82 points par mm |
| `*_bout.jpg` | 4096 × 4096 | coupe de 28 × 28 mm au talon |
| `*_avant.jpg` | 2048 × 2048 | coupe de 28 × 28 mm à l'épaulement |
| `*_tenon.jpg` | 4096 × 2048 | tenon caché par la virole, sur 25 mm |
| `*_logement.jpg` | 2048 × 2048 | parois du logement de la soie, sur 45 mm |
| `*_leger.jpg` | un quart de chaque côté | les mêmes, allégées |

Le cassia du Siam est réglé d'après des photos de planches et une coupe agrandie. Le chêne reprend les cernes, les
rayons et les couleurs de `Manche_Chene_Octogonal`. Pour recalculer les images (environ 8 minutes sur deux cœurs) :
`python3 textures/generer_textures.py`, avec gcc, numpy et OpenCV.

## Sources

- Jeux Ouchi mesurés : [cassia du Siam (鉄刀木)](https://shop.kurashige-tools.com/en-us/products/ouchi-bench-chisel-set-oirenomi-white-steel-bombay-blackwood-10pc-4th-gen) et [chêne blanc](https://shop.kurashige-tools.com/en-us/products/ouchi-bench-chisels-set-by-ouchi-4th-generation-white-oak-handle), Kurashige Tools
- Cotes générales d'un ciseau d'établi Ouchi, manche de 12 cm : [Daiku Dougu](https://daiku-dougu.jp/00-shirakaki.html)
- Manche de 3 sun 8 bu : [Tasai](http://www.soho-net.ne.jp/~tasai/nomi2.htm)
- Largeurs Ouchi vendues à l'unité : [Noborihamono](https://noborihamono.shop/shopbrand/ct58/)
- Soie carrée et sa longueur, épaisseur de la virole, pose de la frette, 2 mm de dépassement : [blog d'un charpentier](https://amou.hatenadiary.jp/entry/2018/11/21/163713)
- Côté du carré de la soie : [Tenmoku](https://tenmoku0701.myshopify.com/blogs/some-trivial-small-talk/komi-the-connection-between-the-blade-and-the-wooden-handle-of-the-japanese-chisel)
- Aspect du tagayasan : [Mokuzaikan](https://mokuzaikan.com/item/tagayasan/)

## English summary

This is a parametric FreeCAD model of a striking handle for Japanese bench chisels (*oire nomi*), shaped like those of
Ouchi (大内). It has a turned handle (柄), a conical ferrule (口金), a hammered hoop (桂) and a mortise for a square tang
that ends in a four-sided pyramid. There are 13 preset widths, from 3 to 54 mm, and two computed wood textures: tagayasan
(鉄刀木, Siamese cassia) and light oak. It was built and tested with FreeCAD 26.3 and needs no add-on. The `STEP/` folder
holds one file per width for other software.

Open `Manche_Nomi_Ouchi.FCStd`. The labels are in French:

| In the model | What it does |
|---|---|
| « Réglages » > Largeur | Chisel width; « Autre » uses the value in Largeur_libre |
| « Réglages » > Definition | Texture size: Ultra (8K), or Légère (2K) if the display is slow |
| « Affichage » > Essence | Wood: Cassia du Siam (tagayasan) or Chêne clair (light oak) |
| « Affichage » > Rendu | « Solides seuls » hides the texture |
| « Affichage » > Eclatement, Montrer_la_soie | Exploded view from 0 to 100; shows the tang |
| Sheet « Cotes », column « Ma valeur » | Your own value for a dimension; 0 goes back to the table |

After you change a dimension, the wood turns to a plain colour. Run `Habiller_manche.FCMacro` from the Macro menu to
rebuild the texture.

**Every tang is different, so measure yours before you drill.** Then enter its size in the sheet « Cotes »:

| Cell | Tang dimension |
|---|---|
| `C15` | Side of the square |
| `C16` | Length of the square part, without the tip |
| `C17` | Height of the pyramid; 0 = half the side |

These values stay in place when you switch to another width. To keep the sizes of each chisel, change the table at the
bottom instead: columns `L` (side) and `M` (length), on the row of that width. If `B35` reads « soie trop large pour la
virole », the corners of the square would hit the ferrule.

Where the dimensions come from:

- **Handle, ferrule and hoop:** measured on shop photos of two Ouchi sets, to about ± 0.5 mm. The 21 and 27 mm sizes are
  interpolated; 45 and 54 mm are extrapolated.
- **Tang:** taken from photos of other chisels, because no Ouchi tang could be measured.
- **Cove behind the ferrule:** a personal choice, like the thin rear edge of the ferrule that goes with it.
- **End of the handle:** it stands 2 mm above the hoop, as it does once the hoop has been set. Set `B26` to 0 to get the
  handle as delivered.

No handle has been made from this model yet. The pictures are renders and FreeCAD screenshots, not photos.
