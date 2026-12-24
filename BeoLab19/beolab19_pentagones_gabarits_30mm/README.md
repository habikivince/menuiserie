# Caisson à 12 panneaux : les deux pentagones et leurs gabarits

Polyèdre à 12 faces planes et arêtes vives, inspiré de la forme de l'enceinte BeoLab 19.
Deux formes de panneaux suffisent, en contreplaqué de 30 mm, sans aucun usinage.

![Caisson assemblé et éclaté](Apercu.png)

| | P1 régulier (×2) | P2 irrégulier (×10) |
|---|---|---|
| Côtés (mm) | 5 × 190,8 | 190,8 – 75,8 – 175,6 – 175,6 – 75,8 |
| Largeur × hauteur (mm) | 308,7 × 293,6 | 218,8 × 211,9 |
| Inclinaison de la lame | 37,5° partout | base 37,5°, petits côtés 34,6°, grands côtés 23,3° |

Ces cotes sont celles de la face extérieure, la plus grande. L'inclinaison se mesure depuis la
verticale. Caisson monté : 354 × 277 × 372 mm.

## Fichiers

| Fichier | Contenu |
|---|---|
| `BL19_panneaux_30mm.FCStd` | Modèle paramétrique (FreeCAD 26.3) : les 12 panneaux assemblés, P1, P2, les gabarits G1 et G2, deux plans cotés. L'épaisseur et la vue éclatée se règlent dans le tableau « Paramètres » |
| `Plans_et_gabarits_A4.pdf` | Vue d'ensemble, plans cotés, gabarits 1:1 à assembler (imprimer à 100 %) |
| `Gabarits_1-1_A2.pdf` | Les deux gabarits 1:1 sur une feuille A2 |
| `Gabarits.dxf` | Contours des deux gabarits, en millimètres |
| `Apercu.png` | Image de rendu |

Les gabarits suivent la face extérieure : ils restent justes quelle que soit l'épaisseur réelle du
contreplaqué. Dimensions relevées sur un fichier DWG de l'enceinte, non redistribué ici.

## Ne pas mélanger avec les autres versions

Les autres modèles du dossier `BeoLab19/` ont d'autres cotes. Dans ceux à arêtes vives, le côté commun
aux deux pentagones mesure 167,5 ou 187,6 mm, contre 190,8 mm ici : leurs panneaux ne s'assemblent
pas avec ceux-ci. `beolab19_panneaux_aretes_vives_obj_30mm` a les mêmes flancs, mais 292,9 mm de
profondeur au lieu de 276,6 mm.
