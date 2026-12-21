# -*- coding: utf-8 -*-
"""
Affichage de TEXTURES PHOTO de merisier sur les pièces du banc, dans l'interface graphique de FreeCAD (v2).

  * bois de FIL (photo fournie par Vincent) sur toutes les faces dont la normale est à peu près perpendiculaire aux fibres ;
  * bois de BOUT (photo fournie par Vincent) sur les faces coupées en travers des fibres : bout des pieds, arc de décaissé,
    bout de l'assise, bouts de queues, faces d'onglet (45°) ;
  * l'axe des fibres de chaque pièce est son axe le plus long (assise et traverse : X ; pieds : Z) ;
  * chaque face est « dépliée » à l'échelle réelle (une photo représente 300 mm en travers du fil et 330 mm dans le sens du fil pour
    le bois de fil, ~100 mm pour le bois de bout), avec photos retournées en miroir pour que les raccords soient invisibles
    (d'où une légère symétrie « livre ouvert » visible sur les grandes faces).

LIMITES (à connaître) :
  * affichage SEULEMENT : le résultat est un habillage Coin3D ajouté à la vue 3D ; il n'est ni dans le STEP, ni dans les plans
    TechDraw/PDF, ni enregistré dans le .FCStd -> relancer ce script après chaque ouverture du fichier ;
  * pendant l'affichage texturé, les pièces d'origine sont masquées (on ne peut donc pas les sélectionner à la souris) ;
    retirer_textures() rétablit l'affichage normal ;
  * les photos sont des textures décoratives de merisier, pas des photos des pièces de la vidéo.

Usage (console Python de FreeCAD, document « Banc_Ishitani » ouvert) :
    exec(open('/home/vincent/Menuiserie/Banc_Ishitani/outils/afficher_textures_banc.py', encoding='utf-8').read())
    appliquer_textures()          # merisier fil + bout sur toutes les pièces
    retirer_textures()            # retour à l'affichage normal
"""
import FreeCAD as App
import FreeCADGui as Gui
import Part
from pivy import coin

TEX_DIR = '/home/vincent/Menuiserie/_textures/'
TEX = {'fil': TEX_DIR + 'merisier_bois_de_fil_tuile.png', 'bout': TEX_DIR + 'merisier_bois_de_bout_tuile.png'}
# dimensions réelles (mm) représentées par UNE photo : (largeur de la photo, hauteur de la photo). La tuile = 2 x 2 photos en miroir.
# bois de fil : fibres verticales dans la photo (hauteur = sens du fil) ; bois de bout : sans direction privilégiée.
ECHELLE_PHOTO = {'fil': (300.0, 330.0), 'bout': (100.0, 67.0)}   # fil : photo légèrement étirée dans le sens du fil (les miroirs se répètent moins souvent)
SEUIL_BOUT = 0.6          # |normale . axe des fibres| >= seuil  ->  bois de bout (inclut les onglets à 45°)
DECALAGE = {'B01': (0.0, 0.0), 'B02': (137.0, 41.0), 'B03': (311.0, 97.0), 'B04': (53.0, 211.0)}   # pour que les pièces ne soient pas identiques
COULEURS_UNIES = {'B01': (0.78, 0.47, 0.30), 'B02': (0.74, 0.43, 0.27), 'B03': (0.74, 0.43, 0.27), 'B04': (0.70, 0.40, 0.25)}
NOM_NOEUD = 'TEXBANC_AFFICHAGE'
DEFLEXION = 0.15          # mm, finesse de maillage des faces courbes
COULEUR_ARETES = (0.20, 0.10, 0.05)


def _formes_finales(doc):
    """{repère: objet « (forme) » final de chaque App::Part du banc}"""
    out = {}
    for o in doc.Objects:
        if o.TypeId == 'App::Part' and hasattr(o, 'Repere'):
            fin = [c for c in o.Group if c.Label.endswith('(forme)')][-1]
            out[o.Repere] = fin
    return out


def _forme_globale(obj):
    s = obj.Shape.copy()
    try:
        s.Placement = obj.getGlobalPlacement()
    except Exception:
        pass
    return s


def _axe_fibres(shape):
    bb = shape.BoundBox
    dims = [bb.XLength, bb.YLength, bb.ZLength]
    i = dims.index(max(dims))
    return [App.Vector(1, 0, 0), App.Vector(0, 1, 0), App.Vector(0, 0, 1)][i]


def _normales_sommets(face, pts, tris):
    """Normale sortante en chaque sommet (plan : constante ; surface courbe : au sommet ; secours : normale du triangle)."""
    n = len(pts)
    surf = face.Surface
    if isinstance(surf, Part.Plane):
        u0, u1, v0, v1 = face.ParameterRange
        nv = face.normalAt((u0 + u1) / 2.0, (v0 + v1) / 2.0)
        return [App.Vector(nv)] * n
    out = [None] * n
    for i, p in enumerate(pts):
        try:
            u, v = surf.parameter(p)
            out[i] = face.normalAt(u, v)
        except Exception:
            out[i] = None
    if any(o is None for o in out):
        a, b, c = tris[0]
        nv = (pts[b] - pts[a]).cross(pts[c] - pts[a])
        if nv.Length > 1e-12:
            nv.normalize()
        out = [o if o is not None else nv for o in out]
    return out


def _uv(p, n, classe, axe, dec):
    """Coordonnées de texture (u, v) du point p de la face de normale n."""
    if classe == 'fil':
        a = axe - n * axe.dot(n)
        a.normalize()
        c = n.cross(a)
        tu, tv = 2 * ECHELLE_PHOTO['fil'][0], 2 * ECHELLE_PHOTO['fil'][1]
        return ((p.dot(c) + dec[0]) / tu, (p.dot(a) + dec[1]) / tv)
    # bois de bout : repère quelconque dans le plan de la face
    ref = App.Vector(0, 1, 0) if abs(n.y) < 0.9 else App.Vector(1, 0, 0)
    e1 = ref - n * ref.dot(n)
    e1.normalize()
    e2 = n.cross(e1)
    tu, tv = 2 * ECHELLE_PHOTO['bout'][0], 2 * ECHELLE_PHOTO['bout'][1]
    return ((p.dot(e1) + dec[0]) / tu, (p.dot(e2) + dec[1]) / tv)


def _groupe_faces(shape, rep):
    """Triangles de la pièce répartis en deux groupes : 'fil' et 'bout' -> listes (sommets, normales, uv, indices)."""
    axe = _axe_fibres(shape)
    dec = DECALAGE.get(rep, (0.0, 0.0))
    G = {k: {'pts': [], 'nor': [], 'uv': [], 'idx': []} for k in ('fil', 'bout')}
    for face in shape.Faces:
        pts, tris = face.tessellate(DEFLEXION)
        if not tris:
            continue
        nors = _normales_sommets(face, pts, tris)
        moy = App.Vector(0, 0, 0)
        for nv in nors:
            moy += nv
        moy.normalize()
        classe = 'bout' if abs(moy.dot(axe)) >= SEUIL_BOUT else 'fil'
        g = G[classe]
        for (a, b, c) in tris:
            # sens trigonométrique vu de l'extérieur
            gn = (pts[b] - pts[a]).cross(pts[c] - pts[a])
            if gn.dot(moy) < 0:
                b, c = c, b
            base = len(g['pts'])
            for i in (a, b, c):
                p, nv = pts[i], nors[i]
                g['pts'].append((p.x, p.y, p.z))
                g['nor'].append((nv.x, nv.y, nv.z))
                g['uv'].append(_uv(p, nv, classe, axe, dec))
            g['idx'] += [base, base + 1, base + 2, -1]
    return G


def _noeud_faces(g, classe):
    sep = coin.SoSeparator()
    po = coin.SoPolygonOffset()
    po.factor.setValue(1.0)
    po.units.setValue(1.0)
    po.styles = coin.SoPolygonOffset.FILLED
    sep.addChild(po)
    tex = coin.SoTexture2()
    tex.filename = TEX[classe]
    tex.model = coin.SoTexture2.MODULATE
    tex.wrapS = coin.SoTexture2.REPEAT
    tex.wrapT = coin.SoTexture2.REPEAT
    sep.addChild(tex)
    co = coin.SoCoordinate3()
    co.point.setValues(0, len(g['pts']), g['pts'])
    sep.addChild(co)
    no = coin.SoNormal()
    no.vector.setValues(0, len(g['nor']), g['nor'])
    sep.addChild(no)
    tc = coin.SoTextureCoordinate2()
    tc.point.setValues(0, len(g['uv']), g['uv'])
    sep.addChild(tc)
    fs = coin.SoIndexedFaceSet()
    fs.coordIndex.setValues(0, len(g['idx']), g['idx'])
    sep.addChild(fs)
    return sep


def _noeud_aretes(shape):
    sep = coin.SoSeparator()
    lm = coin.SoLightModel()
    lm.model = coin.SoLightModel.BASE_COLOR
    sep.addChild(lm)
    bc = coin.SoBaseColor()
    bc.rgb.setValue(*COULEUR_ARETES)
    sep.addChild(bc)
    ds = coin.SoDrawStyle()
    ds.lineWidth.setValue(1.2)
    sep.addChild(ds)
    pts, nv = [], []
    for e in shape.Edges:
        try:
            d = e.discretize(Deflection=0.2)
        except Exception:
            continue
        if len(d) < 2:
            continue
        pts += [(p.x, p.y, p.z) for p in d]
        nv.append(len(d))
    co = coin.SoCoordinate3()
    co.point.setValues(0, len(pts), pts)
    sep.addChild(co)
    ls = coin.SoLineSet()
    ls.numVertices.setValues(0, len(nv), nv)
    sep.addChild(ls)
    return sep


def _racine():
    return Gui.ActiveDocument.ActiveView.getSceneGraph()


def _retirer_noeud():
    root = _racine()
    for i in range(root.getNumChildren() - 1, -1, -1):
        n = root.getChild(i)
        if n.getName().getString() == NOM_NOEUD:
            root.removeChild(i)


def appliquer_textures(doc=None, aretes=True):
    doc = doc or App.ActiveDocument
    _retirer_noeud()
    habillage = coin.SoSeparator()
    habillage.setName(NOM_NOEUD)
    hints = coin.SoShapeHints()
    hints.vertexOrdering = coin.SoShapeHints.COUNTERCLOCKWISE
    hints.shapeType = coin.SoShapeHints.UNKNOWN_SHAPE_TYPE
    habillage.addChild(hints)
    mat = coin.SoMaterial()
    mat.diffuseColor.setValue(1.0, 1.0, 1.0)
    mat.ambientColor.setValue(0.55, 0.55, 0.55)
    mat.specularColor.setValue(0.08, 0.08, 0.08)
    mat.shininess.setValue(0.1)
    habillage.addChild(mat)
    for rep, obj in sorted(_formes_finales(doc).items()):
        shape = _forme_globale(obj)
        G = _groupe_faces(shape, rep)
        for classe in ('fil', 'bout'):
            if G[classe]['idx']:
                habillage.addChild(_noeud_faces(G[classe], classe))
        if aretes:
            habillage.addChild(_noeud_aretes(shape))
        obj.ViewObject.Visibility = False
    _racine().addChild(habillage)
    Gui.SendMsgToActiveView('ViewFit')


def retirer_textures(doc=None):
    doc = doc or App.ActiveDocument
    _retirer_noeud()
    for rep, obj in _formes_finales(doc).items():
        obj.ViewObject.Visibility = True
        obj.ViewObject.ShapeColor = COULEURS_UNIES[rep]
