# -*- coding: utf-8 -*-
"""
Aperçus PNG avec les photos de merisier -> Banc_Ishitani/apercus/textures/*.png (sorties de CE script ; chaque exécution les régénère).
Interface graphique de FreeCAD, document « Banc_Ishitani » ouvert et actif :
    exec(open('/home/vincent/Menuiserie/Banc_Ishitani/outils/apercus_textures_banc.py', encoding='utf-8').read())
Applique les textures (afficher_textures_banc.py), enregistre 5 vues puis laisse les textures affichées (TEXTURES_RESTENT = False pour
les retirer). ATTENTION : ne pas enregistrer le .FCStd tant que les textures sont affichées (les pièces d'origine sont masquées).
"""
import os
import FreeCAD as App
import FreeCADGui as Gui
from FreeCAD import Vector
from pivy import coin

BASE = '/home/vincent/Menuiserie/Banc_Ishitani'
TEXTURES_RESTENT = True
exec(open(BASE + '/outils/afficher_textures_banc.py', encoding='utf-8').read())
App.setActiveDocument('Banc_Ishitani')
Gui.ActiveDocument = Gui.getDocument('Banc_Ishitani')
doc = App.getDocument('Banc_Ishitani')
doc.recompute()
os.makedirs(BASE + '/apercus/textures', exist_ok=True)
g = lambda a: float(doc.getObject('Params').get(doc.getObject('Params').getCellFromAlias(a)).Value) if hasattr(doc.getObject('Params').get(doc.getObject('Params').getCellFromAlias(a)), 'Value') else float(doc.getObject('Params').get(doc.getObject('Params').getCellFromAlias(a)))
L, W, H, T = g('L_banc'), g('W_banc'), g('H_banc'), g('e_assise')
appliquer_textures(doc)
view = Gui.ActiveDocument.ActiveView
FICHIERS = []


def vue(nom, direction, centre, hauteur, up=(0, 0, 1), w=1500, h=950):
    cam = view.getCameraNode()
    d = Vector(*direction)
    d.normalize()
    c = Vector(*centre)
    cam.position.setValue(c.x + d.x * 3000, c.y + d.y * 3000, c.z + d.z * 3000)
    cam.pointAt(coin.SbVec3f(c.x, c.y, c.z), coin.SbVec3f(*up))
    try:
        cam.nearDistance.setValue(500)
        cam.farDistance.setValue(6000)
    except Exception:
        pass
    cam.height.setValue(hauteur)
    Gui.updateGui()
    p = '%s/apercus/textures/%s.png' % (BASE, nom)
    view.saveImage(p, w, h, 'White')
    FICHIERS.append(p)


vue('Banc_texture_ensemble', (-0.55, -0.75, 0.45), (L / 2, W / 2, H / 2), 1000)
vue('Banc_texture_angle_avant', (-1.0, -0.55, 0.35), (0, W / 2, H - 120), 330)
vue('Banc_texture_angle_arriere_bout', (-0.6, 1.0, 0.55), (0, W - 60, H - 40), 250)
vue('Banc_texture_dessous', (-0.6, -0.9, -0.7), (L / 2, W / 2, H / 2), 1000)
vue('Banc_texture_face_exterieure_pied', (-1.0, 0.0, 0.0), (0, W / 2, H / 2), 470)
if not TEXTURES_RESTENT:
    retirer_textures(doc)
print('\n'.join(FICHIERS))
