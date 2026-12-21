# -*- coding: utf-8 -*-
# OBSOLÈTE (30/10/2026) : ce script date de la version 1 (anciens noms « _insert », une seule couleur de légende).
# Le générateur (generer_keycaps.py v4) applique maintenant lui-même les couleurs ; pour recolorer, utiliser
# Macros/Keycaps_couleurs.FCMacro. Conservé uniquement pour mémoire. Copie d'origine : _archive/rapport_v1/.
"""
Dernière étape de livraison du fichier FreeCAD des keycaps (À EXÉCUTER DANS FREECAD AVEC L'INTERFACE OUVERTE, après generer_keycaps.py) :
rend visibles les corps et les inserts de légende des 48 touches et leur donne leur couleur (corps = colonne « color » du CSV de Vincent,
légende = couleur de la légende 1 du CSV), car visibilité et couleur ne sont enregistrées dans le fichier que par l'interface graphique
(un fichier produit sans interface s'ouvre avec une vue vide).
Enregistre d'abord dans _archive/tmp_gui_save/ ; contrôler, puis copier par-dessus Keycaps_Keymacs_Kyria_ergoL.FCStd.
    exec(open('/home/vincent/Menuiserie/Keycaps_Keymacs/outils/finaliser_fcstd_keycaps_gui.py', encoding='utf-8').read())
"""
import os, csv
import FreeCAD as App
import FreeCADGui as Gui

BASE = '/home/vincent/Menuiserie/Keycaps_Keymacs'
COUL_CORPS = {'black': (0.17, 0.17, 0.19), 'red': (0.91, 0.38, 0.30), 'yellow': (0.95, 0.86, 0.43)}
rows = list(csv.DictReader(open(BASE + '/entrees/kyria_ergol_v10.csv', encoding='utf-8')))


def hexcol(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


d = App.openDocument(BASE + '/Keycaps_Keymacs_Kyria_ergoL.FCStd')
n_c = n_i = 0
for i, r in enumerate(rows):
    c = d.getObject('K%02d_corps' % i)
    c.Visibility = True
    c.ViewObject.ShapeColor = COUL_CORPS[r['color']]
    n_c += 1
    ins = d.getObject('K%02d_insert' % i)
    if ins is not None:
        ins.Visibility = True
        ins.ViewObject.ShapeColor = hexcol(r['legend1_font_color'])
        n_i += 1
    part = d.getObject('K%02d' % i)
    part.Visibility = True
tmp = BASE + '/_archive/tmp_gui_save/Keycaps_Keymacs_Kyria_ergoL.FCStd'
os.makedirs(os.path.dirname(tmp), exist_ok=True)
d.saveAs(tmp)
print('corps :', n_c, 'inserts :', n_i, '->', tmp)
