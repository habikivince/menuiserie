# Kanawa tsugi (金輪継ぎ) : modèle FreeCAD paramétrique

**[English summary](#english-summary)**

Enture japonaise qui rallonge une poutre, cousine de notre trait de Jupiter : deux pièces identiques, couchées l'une contre l'autre,
qu'une clé en bois dur serre au milieu. Sept entures sont préréglées, d'un carré de 50 mm à une poutre de 120 × 300 mm. Cinq sont relevées dans des vidéos, une
vient de Fine Woodworking et une d'essais de traction japonais. Toutes les cotes se changent dans un tableau.

![Enture ouverte](apercus/1_enture_ouverte.jpg)

![Montage en quatre temps](apercus/2_montage.jpg)

| Les sept modèles, à la même échelle | Languettes et mortaises | Montage |
|---|---|---|
| ![Les sept modèles](apercus/3_les_sept_modeles.jpg) | ![Languettes et mortaises](apercus/4_languettes_et_mortaises.jpg) | ![Montage](apercus/montage.gif) |

## Fichiers

| Fichier | Contenu |
|---|---|
| `Kanawa_Tsugi.FCStd` | Modèle paramétrique habillé de bois, sans module à installer (construit et testé avec FreeCAD 26.3) |
| `Kanawa_Tsugi_tracage.pdf` | Épure cotée de chaque enture, avec les repères à reporter depuis le bout de la pièce |
| `STEP/` | Un fichier par enture : pièce A, pièce B et clé, trois solides nommés |
| `Habiller_assemblage.FCMacro` | Macro qui refait le bois après une cote modifiée ; une copie est rangée dans le modèle |
| `apercus/` | Rendus (Blender) et copies d'écran de FreeCAD |

Les scripts qui construisent et contrôlent le modèle sont dans [`Outils_assemblages`](../Outils_assemblages/).

## Régler le modèle

![Fenêtre de FreeCAD](apercus/5_dans_FreeCAD.jpg)

| Où | Réglage |
|---|---|
| « Réglages » > Modele | Une des sept entures |
| Feuille « Cotes », colonne « Ma valeur » | Remplace une cote du modèle ; 0 y revient |
| Feuille « Cotes », réglages communs | Dépassement de la clé, jeu |
| Feuille « Cotes », contrôles | Dit si l'enture se monte et si ses proportions sont usuelles |
| Feuille « Options de tracé » | Croisement de la coupe avec l'axe, équerre de la clé, surprofondeur des mortaises |
| Feuille « Fiche de traçage » | Angle de la coupe, repères le long de la pièce, section de la clé |
| « Affichage » > Eclatement | De 0 à 100, selon le vrai trajet : la clé sort, les pièces reculent, puis s'écartent |

Après une cote modifiée, les pièces passent en couleur unie : lancer `Habiller_assemblage.FCMacro` (menu Macro) pour refaire le bois.

## Comprendre l'enture

- **La coupe** est oblique, d'un épaulement à l'autre. Elle croise l'axe de la poutre à l'épaulement ou au bout de la languette.
- **Le cran** décale les deux moitiés de la coupe et ouvre au centre le logement de la clé.
- **La languette** longe la coupe sur toute la hauteur. Des **barrettes** la prolongent jusqu'à la face : vue en bout, elle dessine un T.
- **La clé** écarte les deux crans, donc pousse chaque pièce contre l'épaulement de l'autre. La pente serre les faces en même temps.

Deux règles ressortent du modèle :

- **La clé doit être au moins aussi large que la languette est longue.** Au montage, les pièces se couchent décalées de la longueur
  d'une languette, et ce décalage ne doit pas dépasser la largeur de la clé.
- **Sans barrette, rien n'arrête les pièces dans le sens de la clé.** C'est le cas de l'éprouvette C2-2 telle qu'elle est dessinée.

## Les sept entures

| Enture | Section (mm) | Longueur L | L / largeur | Cran | Clé | Languette (long. × ép.) | Barrettes | Pente |
|---|---|---|---|---|---|---|---|---|
| Fujimoto Koumuten, vidéo « 210 mm » | 120 × 150 | 420 | 3,5 | 15 | 25 × 15 | 15 × 15 | 1 de 30 | 2,05° |
| Fujimoto Koumuten, vidéo « 300 mm » | 120 × 300 | 470 | 3,9 | 25 | 25 × 25 | 15 × 15 | 2 de 35 | 3,04° |
| Takami Kawai, Suikoushya | 105 × 210 | 465 | 4,4 | 15 | 15 × 15 | 15 × 15 | 3 de 30 | 1,85° |
| Carré de 60 | 60 × 60 | 195 | 3,25 | 11,5 | 12 × 11,5 | 10,5 × 10,5 | 2 de 12 | 3,05° |
| Dylan Iwakuni | 50 × 50 | 125 | 2,5 | 10 | 11 × 10 | 10 × 10 | 1 de 10 | 3,95° |
| Andrew Hunter, Fine Woodworking | 88,9 × 88,9 | 330,2 | 3,7 | 15,9 | 15,9 × 15,9 | 15,9 × 15,9 | 1 de 15,9 | 2,76° |
| Éprouvette C2-2, base de données japonaise | 120 × 180 | 300 | 2,5 | 30 | 30 × 30 | 15 × 15 | aucune | 5,71° |

## Ce que valent les cotes

Chaque cote porte un statut dans la feuille « Cotes » :

- **mesuré** : relevé sur l'image, avec une échelle visible ou vérifiée ;
- **documenté** : valeur publiée ;
- **proportion** : rapport relevé sur l'image, sans échelle ; la taille de la section est supposée ;
- **transposé** ou **estimé** : valeur déduite ou choisie, faute de source.

Points à connaître :

- **Poutre de 150 mm** : une équerre graduée donne la hauteur à l'image. Deux images traitées séparément donnent 211 et 208 mm du
  centre à l'épaulement : les 210 mm du titre correspondent à la demi-longueur de l'enture.
- **Poutre de 300 mm** : longueur trouvée à 468 mm, à 6 mm près, arrondie à 470. Le côté de la clé le long de la poutre est estimé.
- **Languettes de ces deux poutres** : c'est la mortaise qui est mesurée, 16,5 mm de profondeur. La languette est prise à 15 mm, valeur
  usuelle, ce qui laisse 1,5 mm de vide à son bout. Les autres modèles n'ont pas cette surprofondeur, faute de relevé.
- **Poutre à trois barrettes, carrés de 60 et de 50** : aucune règle à l'image, la taille de la section est donc supposée. La hauteur
  s'y partage en parts à peu près égales, sept pour trois barrettes et cinq pour deux ; le modèle les prend égales.
- **Fine Woodworking** : longueur et épaisseur de languette ne figurent pas dans la partie libre de l'article ; elles reprennent la
  largeur du réglet de traçage, 5/8 de pouce.

Pour choisir ses propres cotes, la base de données japonaise des constructions traditionnelles donne une longueur de 2 à 3 fois la
largeur, un cran de 15 mm ou de L/20 à L/15, une languette d'environ 15 mm et une clé en bois dur. Dans ses essais de traction, la
résistance baisse quand le cran grandit : 61,2 kN pour 15 mm, 45,4 kN pour 30 mm et 38,4 kN pour 45 mm. Andrew Hunter prend une
longueur de 3 à 4 fois la largeur.

**Ce modèle n'a pas été fabriqué et n'est pas un calcul de structure.** Pour une poutre porteuse, faire vérifier l'enture par un
charpentier ou un bureau d'études. Contrôles faits sur les sept entures et sur 60 jeux de cotes au hasard : solides fermés, aucune
interférence, aucun vide hormis la surprofondeur voulue, montage possible jusqu'au bout, blocage par la clé, STEP relus.

## Sources

- Vidéos : [Fujimoto Koumuten, 210 mm](https://www.youtube.com/watch?v=7RFDNpXAz6I) et [300 mm](https://www.youtube.com/watch?v=TF9htiiAozQ), Suikoushya [1](https://www.youtube.com/watch?v=IPahRJ4Kgzc) et [2](https://www.youtube.com/watch?v=jm3Y00IuYns), [carré à deux barrettes](https://www.youtube.com/watch?v=7lDmEG0kGoE), [Dylan Iwakuni](https://www.youtube.com/watch?v=GkZr4v08rFI)
- Andrew Hunter, [*Get Started with Japanese Joinery*](https://finewoodworking.com/2019/09/26/open-the-door-to-japanese-joinery), Fine Woodworking, 2019
- Éprouvette, plages de cotes et essais de traction : [展開図ラボ](https://tenkaizulab.com/column/kanawa-tsugi/), d'après la base de données des constructions traditionnelles (伝統的構法データベース)

## English summary

A parametric FreeCAD model of the *kanawa tsugi* (金輪継ぎ), a keyed Japanese scarf joint made of two identical halves and a hardwood
key. Seven presets go from a 50 mm square to a 120 × 300 mm beam. It was built and tested with FreeCAD 26.3 and needs no add-on.

Open `Kanawa_Tsugi.FCStd`. The labels are in French:

| In the model | What it does |
|---|---|
| « Réglages » > Modele | One of the seven joints |
| Sheet « Cotes », column « Ma valeur » | Your own value for a dimension; 0 goes back to the preset |
| Sheet « Cotes », Contrôles | Tells you whether the joint can be assembled and whether its proportions are usual |
| Sheet « Fiche de traçage » | Layout marks from the end of the part, scarf angle, key section |
| « Affichage » > Eclatement | Exploded view from 0 to 100, along the real assembly path |

Two rules come out of the model. The key must be at least as wide as the tongue is long, or the parts cannot go together. And
without the stems that run from the tongue to the face, nothing stops the parts from sliding along the key.

Dimensions are marked as measured on video frames, published, proportional (ratios measured, size assumed), transferred or estimated.
The joint has not been made from this model yet, and **the model is not a structural calculation**: have any load-bearing joint checked.
