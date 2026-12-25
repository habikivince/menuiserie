# Outils des assemblages japonais

Scripts communs à `Kawai_Tsugite`, `Kanawa_Tsugi`, `Nejire_Kumi_Tsugi` et `Sunrise_Dovetail`. Ils ne servent qu'à reconstruire ou à
contrôler les modèles : pour les utiliser, les fichiers `.FCStd` suffisent.

| Script | Rôle | Lancer avec |
|---|---|---|
| `batir.py` | Construit les quatre modèles, leur bois et leurs couleurs | `freecad batir.py` |
| `batir_step.py` | Exporte les STEP et le STL | `freecadcmd batir_step.py` |
| `lancer_controles.py` | Contrôle solides, interférences, vides, montage, directions bloquées, jeu, cotes au hasard et fichiers STEP. Finit par « TOUT EST BON » ou par la liste des échecs | `freecadcmd lancer_controles.py` |
| `plans_export.py`, puis `plans_pdf.py` | Feuilles de traçage PDF, tirées des solides | `freecadcmd plans_export.py`, puis `python plans_pdf.py` (module reportlab) |
| `rendus_export.py`, puis `rendus_scenes.py`, `rendus_gif.py` et `rendus_montage.py` | Aperçus et animations | `freecadcmd rendus_export.py`, puis Python avec les modules `bpy` (Blender 5.3) et Pillow |
| `construire_kawai.py`, `construire_kanawa.py`, `construire_queues.py`, `commun.py` | Géométrie, cotes et feuilles de chaque modèle | |
| `bois.py`, `habillage.py`, `macro_fin.py`, `faire_macro.py` | Bois calculé en volume et macro `Habiller_assemblage.FCMacro` | |

Les résultats vont dans les quatre dossiers voisins et remplacent les fichiers du même nom. La variable `SORTIE` les envoie ailleurs.
`batir.py`, `batir_step.py` et `rendus_export.py` lisent aussi `QUOI`, pour ne refaire qu'un modèle : `kawai`, `kanawa`, `nejire` ou
`sunrise`. En fish :

```fish
env SORTIE=/tmp/essai QUOI=kawai freecad batir.py
```

Le dossier `rendu/` créé au passage est un dossier de travail, à ne pas publier.
