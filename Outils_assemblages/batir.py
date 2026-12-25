# -*- coding: utf-8 -*-
"""Reconstruit les quatre modèles d'assemblages. Variables d'environnement : SORTIE = dossier d'arrivée, QUOI = kawai,kanawa,nejire,sunrise

    freecad batir.py            avec la fenêtre : modèles .FCStd, bois et couleurs
    freecadcmd batir_step.py    sans la fenêtre : fichiers STEP et STL"""
import math, os, sys, time, traceback
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import FreeCAD as App, Part
from FreeCAD import Vector as V
import habillage, commun, construire_kawai as KW, construire_kanawa as KN, construire_queues as Q
from bois import ESSENCES
from faire_macro import texte_macro
H = {'MODULE': True, '__name__': 'habiller'}; MACRO = texte_macro(); exec(compile(MACRO, 'Habiller_assemblage.FCMacro', 'exec'), H)
NOMS = {'kawai': ['Kawai_40x150', 'Kawai_40x100', 'Kawai_60x200', 'Kawai_90x300'],
        'kanawa': ['Kanawa_poutre_120x150', 'Kanawa_poutre_120x300', 'Kanawa_poutre_105x210', 'Kanawa_carre_60', 'Kanawa_carre_50', 'Kanawa_carre_89', 'Kanawa_eprouvette_120x180'],
        'nejire': ['Nejire_kumi_tsugi_150', 'Nejiri_arigata_septieme_76', 'Nejiri_arigata_onglet_60'],
        'sunrise': ['Sunrise_95_quatre_queues', 'Sunrise_64_deux_queues', 'Sunrise_64_trois_queues', 'Sunrise_200_neuf_queues', 'Soleil_inverse_109']}
LOT = {'kawai': (KW.construire, KW.MODELES, 'Kawai_Tsugite'), 'kanawa': (KN.construire, KN.MODELES, 'Kanawa_Tsugi'), 'nejire': (Q.nejire, Q.NEJIRE, 'Nejire_Kumi_Tsugi'), 'sunrise': (Q.sunrise, Q.SUNRISE, 'Sunrise_Dovetail')}


def finir(doc):
    """couleurs, transparences et vue de départ"""
    import FreeCADGui as Gui
    def teinte(nom, e, k=1.):
        o = doc.getObject(nom)
        if not o: return
        c = ESSENCES[e]; rvb = tuple(float(min(1, (.62 * a + .38 * b) / 255 * k)) for a, b in zip(c['ini'], c['fin'])); g = o.ViewObject
        if hasattr(g, 'ShapeAppearance'): g.ShapeAppearance = (App.Material(DiffuseColor=rvb, AmbientColor=tuple(.4 * x for x in rvb), SpecularColor=(.1, .1, .1), Shininess=.1),)
        if hasattr(g, 'LineColor'): g.LineColor = (.20, .13, .08); g.LineWidth = 1.5
    m = doc.Bois
    for nom, c in (('Piece', 'B'), ('Planche_A', 'B'), ('Planche_B', 'C'), ('Cle_solide', 'D')):
        if doc.getObject(nom): teinte(nom, m.get(c + '6'))
    for o in doc.Construction.Group: o.ViewObject.Visibility = False
    for o in doc.Objects:
        if o.TypeId in ('App::Origin', 'App::Line', 'App::Plane', 'App::Point', 'App::LocalCoordinateSystem'): o.ViewObject.Visibility = False
    doc.recompute(); v = Gui.getDocument(doc.Name).ActiveView; v.setCameraType('Orthographic'); v.viewIsometric()
    if doc.getObject('Planche_A'):      # un coin se regarde de l'extérieur
        z = V(-1, -1.12, .72).normalize(); x = V(0, 0, 1).cross(z).normalize(); v.setCameraOrientation(App.Rotation(x, z.cross(x), z, 'ZXY').Q)
    v.fitAll()


def step(doc, quoi, dossier):
    os.makedirs(dossier, exist_ok=True)
    for i, nom in enumerate(NOMS[quoi]):
        doc.Reglages.Modele = i; doc.recompute()
        if quoi == 'kawai':
            for p, suf in enumerate(('droite', 'equerre_a_plat', 'equerre_debout')):
                if p and i: continue
                a, b = KW.formes(doc, p); commun.export_step([('Piece A', a), ('Piece B', b)], os.path.join(dossier, '%s_%s.step' % (nom, suf)))
        elif quoi == 'kanawa': a, b, c = KN.formes(doc); commun.export_step([('Piece A', a), ('Piece B', b), ('Cle', c)], os.path.join(dossier, nom + '.step'))
        else: a, b = Q.formes(doc); commun.export_step([('Planche A', a), ('Planche B', b)], os.path.join(dossier, nom + '.step'))
    doc.Reglages.Modele = 0; doc.recompute()


def un(quoi, sortie, bois=True, avec_step=True):
    bois = bois and App.GuiUp; f, modeles, nom = LOT[quoi]; t = time.time(); d = os.path.join(sortie, nom); os.makedirs(d, exist_ok=True)
    doc = f((lambda dd, k: H['ecrire_peaux'](dd, k, k)) if bois else None)
    commun.texte(doc, 'Macro_Habiller', 'Macro Habiller_assemblage (copie)', MACRO); open(os.path.join(d, 'Habiller_assemblage.FCMacro'), 'w', encoding='utf-8').write(MACRO)
    if App.GuiUp: finir(doc)
    if avec_step: step(doc, quoi, os.path.join(d, 'STEP'))
    if quoi == 'kawai' and avec_step:      # pièce à imprimer, jeu de l'article de gihyo.jp
        import MeshPart
        doc.Cotes.set('B10', '0.25'); doc.Reglages.Modele = 1; doc.recompute(); MeshPart.meshFromShape(Shape=doc.Piece.Shape, LinearDeflection=.05, AngularDeflection=.3).write(os.path.join(d, 'Kawai_40x100_a_imprimer_jeu_0.25.stl')); doc.Cotes.set('B10', '0'); doc.Reglages.Modele = 0; doc.recompute()
    f = os.path.join(d, nom + '.FCStd')
    if not App.GuiUp: print(nom, 'STEP écrits'); return doc      # le modèle enregistré est celui construit avec la fenêtre, qui porte les couleurs
    if os.path.exists(f): os.remove(f)
    doc.saveAs(f); print('%-18s %5.1f s  %6.1f Mo' % (nom, time.time() - t, os.path.getsize(f) / 1e6), flush=True); return doc


def tout():
    s = os.environ.get('SORTIE', os.path.join(ICI, '..')); q = os.environ.get('QUOI', 'kawai,kanawa,nejire,sunrise').split(',')
    for k in q: un(k, s, avec_step=not App.GuiUp)


if App.GuiUp:
    from PySide import QtCore
    def _go():
        try: tout()
        except Exception: traceback.print_exc()
        sys.stdout.flush()
        if os.environ.get('QUITTER'): os._exit(0)
    QtCore.QTimer.singleShot(1500, _go)
