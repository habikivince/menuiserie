# Générateur HeavyCNC — mode d'emploi

Les scripts de ce dossier reconstruisent tout le modèle, les plans et les tableaux à partir d'une seule spécification.

| Script | Rôle | Où l'exécuter |
|---|---|---|
| `heavycnc_spec.py` | spécification paramétrique (liste PARAMS avec statut de chaque valeur, 96 composants, STL non placés). Python pur. | partout |
| `heavycnc_gen.py` | construit `HeavyCNC_TopsCNC.FCStd` (feuille Params, groupes, Parts, STL → solides, rangée d'exposition) | `freecadcmd` : `import heavycnc_gen as G; G.main(save=True, overwrite=False)` (ne remplace un fichier existant que si `overwrite=True`) |
| `heavycnc_gui.py` | couleurs par matière, visibilités, vue isométrique, enregistrement | console Python de FreeCAD (GUI) : définir `HC_PATH` puis exécuter |
| `heavycnc_test_param.py` | modifie 7 jeux de paramètres dans une copie en mémoire, recalcule et écrit `_analyse/test_param_heavycnc.json` | `freecadcmd` : `import heavycnc_test_param as T; T.run()` |
| `plans.py`, `plan_lib.py`, `rend2.py`, `asm_mesh.py` | plans A3 (PDF) : `python3 -I plans.py sortie.pdf [dossier_png] [pages,csv]` | Python 3 avec numpy, matplotlib, Pillow, shapely, trimesh, manifold3d |
| `bom.py`, `gen_docs.py` | nomenclature / paramètres (CSV), relevé et rapport : `python3 -I gen_docs.py dossier_sortie fichier_interferences` | idem |
| `check_interf.py` | recherche d'interférences volumiques entre composants | idem |

Les STL sont lus dans `../STL_createforcuriosity/`. Les volumes des STL pour les plans proviennent de `../_analyse/controle_bbox_heavycnc.json` (écrit par `heavycnc_gen.py`).

Pour changer une cote : modifier la valeur dans la feuille **Params** de FreeCAD (modèle), ou dans `PARAMS` de `heavycnc_spec.py` (régénération complète et plans).

## Sections des profilés (depuis le 01/12/2026)

Les profilés utilisent les **sections réelles** type I fente 6 placées dans `../_profils/sections/` :
`section_3030.brep`, `section_3060.brep`, `section_6060.brep`, `section_30120.brep` (plan XY, centrées, largeur sur X, hauteur sur Y)
et `sections_points.json` (mêmes contours discrétisés, pour les plans et le contrôle d'interférences).
Elles ont été extraites des STEP fabricants du même dossier (Motedis 30x30L / 30x60L / 60x60L I-Type Slot 6, item Profile 6 120x30 light 0.0.419.08).
Si un fichier `.brep` manque, le générateur revient à la section simplifiée (`section_face_simplifiee`).
Pour changer de variante (ex. profilé standard au lieu d'allégé) : remplacer le `.brep` correspondant, puis régénérer.
