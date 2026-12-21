# Beolab 19 — 12 panneaux de 30 mm à biseaux intérieurs

Reconstruction du polyèdre de référence du Beolab 19 (12 faces pentagonales, sans congés) en 12 panneaux de 30 mm d'épaisseur. La matière est vers l'intérieur, la face extérieure de chaque panneau reste sur le plan exact de la face d'origine, et chaque arête commune reçoit un biseau complémentaire (plan bissecteur du dièdre).

## Fichiers

| Fichier | Contenu |
|---|---|
| `beolab19_12_panneaux_biseautes_30mm.step` | 12 solides distincts (Panneau_01 à Panneau_12), biseaux compris |
| `beolab19_12_panneaux_biseautes_30mm.FCStd` | Document FreeCAD : 12 objets `Part::Feature` nommés `Panneau_01` … `Panneau_12` |
| `beolab19_panneaux.py` | Script complet et réexécutable : construit, exporte et vérifie |
| `rapport_verification.md` | Résultats numériques des 34 contrôles (modèle en mémoire, STEP réimporté, FCStd rouvert), tableau des 30 jonctions |
| `resultats_verification.json` | Mêmes résultats, bruts |
| `README.md` | Ce fichier |

Référence utilisée : `~/Téléchargements/beolab_19_sans_conges.step`. Aucun ancien fichier n'a été modifié.

## Les panneaux

- `Panneau_01` et `Panneau_02` : les deux pentagones réguliers (faces F01 et F03 de la référence, normales ±Y).
- `Panneau_03` à `Panneau_12` : les 10 pentagones irréguliers identiques.
- Chaque objet porte les propriétés `FaceReference` (face de référence), `BiseauxCoupeDroite` (angles de biseau de chaque côté, dans l'ordre du contour de la face) et `Epaisseur`.
- Le détail par panneau (côtés extérieurs et intérieurs, angles par côté, voisins) est au §4 du rapport.

## Angles de biseau

Les angles sont calculés sur la géométrie exacte, par arête ; les trois familles d'arêtes ont des angles différents.

| Arêtes | Dièdre intérieur | Angle depuis la face | Angle depuis la coupe droite | Largeur de la face de biseau |
|---|---|---|---|---|
| 167,519 mm (×10) | 107,700° | 53,850° | **36,150°** | 37,15 mm |
| 99,864 mm (×10) | 111,894° | 55,947° | **34,053°** | 36,21 mm |
| 154,116 mm (×10) | 129,926° | 64,963° | **25,037°** | 33,11 mm |

Références utilisées :

- **Angle depuis la face** : angle dans la matière entre la face extérieure et la face de biseau (= dièdre / 2). C'est l'angle aigu côté face extérieure.
- **Angle depuis la coupe droite** : 90° − angle depuis la face. C'est l'inclinaison de la lame par rapport à la verticale quand le panneau est posé à plat, si la machine utilise cette convention. Les valeurs 36,150° / 34,053° / 25,037° annoncées précédemment correspondent à cette convention.
- La coupe retire de la matière côté face intérieure : la face extérieure reste la plus grande.

Les deux panneaux d'une même arête ont le même angle (symétrie vérifiée). Avant de couper, contrôle sur une chute que la lecture de ta machine suit bien la convention « depuis la coupe droite ».

## Régénérer le résultat

Le script lit le STEP de référence dans `~/Téléchargements/` et écrit dans `~/Documents/beolab19_panneaux_biseaux_30mm/`.

```fish
freecadcmd ~/Documents/beolab19_panneaux_biseaux_30mm/beolab19_panneaux.py
```

Variables d'environnement facultatives (syntaxe fish) :

```fish
env BEOLAB_STEP_REF=$HOME/Téléchargements/beolab_19_sans_conges.step \
    BEOLAB_OUT=$HOME/Documents/autre_dossier \
    BEOLAB_EPAISSEUR=30 \
    freecadcmd ~/Documents/beolab19_panneaux_biseaux_30mm/beolab19_panneaux.py
```

Si `freecadcmd` n'est pas dans le PATH, le script peut aussi être lancé depuis FreeCAD (Macro → Exécuter la macro, ou `exec(open("…/beolab19_panneaux.py").read())` dans la console Python). Le script s'arrête avec une erreur si la référence n'a pas 12 faces planes ou si un biseau est incohérent, et le verdict global est écrit en fin de rapport.

## Limites

- Les 30 mm sont une épaisseur nominale : pas de jeu de collage, pas de tolérance de coupe, pas d'assemblage mécanique (tenons, lamelles, rainures).
- Les seuils des contrôles volumiques (`rapport_verification.md`, §5) sont de l'ordre du bruit numérique d'OpenCASCADE, pas une tolérance de fabrication.
- Le FCStd a été rouvert dans l'interface FreeCAD : 12 objets valides chargés. L'aperçu 3D n'a pas pu être contrôlé visuellement (capture d'écran vide) ; la validité repose sur les contrôles numériques, pas sur un rendu.
- Le modèle avec congés (`beolab_19_avec_conges.step`) n'a pas été utilisé : le STEP sans congés ne présentait aucune ambiguïté. Il est dans un autre repère (encombrement 346,079 × 357,965 × 304,149 mm) et je n'ai pas comparé les deux formes.
- Les contrôles négatifs (panneau décalé de 0,05 mm, panneau en extrusion droite sans biseau) ont été exécutés une fois à la main pour vérifier que les contrôles détectent bien un défaut ; ils ne sont pas dans le script.
