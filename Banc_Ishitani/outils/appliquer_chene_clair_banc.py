# -*- coding: utf-8 -*-
"""
Chene clair (meme bois que le manche octogonal) sur le banc Ishitani, dans une COPIE : Banc_Ishitani_chene_clair.FCStd.
Banc_Ishitani.FCStd (merisier) n'est ni modifie ni enregistre.
Textures enregistrees DANS la copie (objet VRML « Banc_chene_clair ») : rien a relancer a l'ouverture.
A relancer apres un changement de cotes. Console Python de FreeCAD :
    exec(open('/home/vincent/Menuiserie/Banc_Ishitani/outils/appliquer_chene_clair_banc.py', encoding='utf-8').read())
    creer_copie_chene_clair()      # ouvre le banc, l'enregistre sous la copie, applique le chene
    vue_normale() ; vue_texturee()
Affichage seulement : STEP et plans ne portent pas les textures.
"""
import os
import FreeCAD as App
D = os.path.expanduser('~/Menuiserie/Banc_Ishitani')
TEX = os.path.join(D, 'textures_chene_clair')
SOURCE, COPIE = os.path.join(D, 'Banc_Ishitani.FCStd'), os.path.join(D, 'Banc_Ishitani_chene_clair.FCStd')
# image de fil par piece : (largeur en travers du fil, longueur le long du fil) en mm, = taille reelle de l'image
FIL = {'B01': (330., 1440.), 'B02': (330., 450.), 'B03': (330., 450.), 'B04': (110., 1400.)}
BOUT_MM = 110.
SEUIL_BOUT = 0.6           # comme afficher_textures_banc.py (onglets a 45 deg comptes en bois de bout)
NOM = 'Banc_chene_clair'

def _pieces(doc):
    out = {}
    for o in doc.Objects:
        if o.TypeId == 'App::Part' and hasattr(o, 'Repere'):
            fin = [c for c in o.Group if c.Label.endswith('(forme)')][-1]
            out[o.Repere] = (o, fin)
    return out

def _forme(o):
    s = o.Shape.copy()
    try: s.Placement = o.getGlobalPlacement()
    except Exception: pass
    return s

def _paquets(doc):
    V = App.Vector; G = {}
    for rep, (part, fin) in sorted(_pieces(doc).items()):
        sh = _forme(fin); bb = sh.BoundBox
        dims = [bb.XLength, bb.YLength, bb.ZLength]; ia = dims.index(max(dims))
        axe = [V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)][ia]; mn = [bb.XMin, bb.YMin, bb.ZMin]
        lw, ll = FIL[rep]
        for f in sh.Faces:
            pts, tris = f.tessellate(0.15)
            if not tris: continue
            nors = []
            for p in pts:
                try: nors.append(f.normalAt(*f.Surface.parameter(p)))
                except Exception: nors.append(None)
            for a, b, c in tris:
                g = (pts[b] - pts[a]).cross(pts[c] - pts[a])
                if g.Length < 1e-12: continue
                g.normalize()
                N = [nors[i] if nors[i] is not None and abs(nors[i].dot(g)) > .5 else g for i in (a, b, c)]
                P = [pts[a], pts[b], pts[c]]
                if N[0].dot(g) < 0: P[1], P[2] = P[2], P[1]; N[1], N[2] = N[2], N[1]
                if abs(g.dot(axe)) >= SEUIL_BOUT:
                    k = rep + '_bout'
                    ref = V(0, 1, 0) if abs(g.y) < .9 else V(1, 0, 0)
                    e1 = ref - g * ref.dot(g); e1.normalize(); e2 = g.cross(e1)
                    uv = [(p.dot(e1) / BOUT_MM, p.dot(e2) / BOUT_MM) for p in P]
                else:
                    k = rep + '_fil'
                    cdir = g.cross(axe); cdir.normalize()
                    # le travers : distance au bord de la piece dans la direction de la face (pas de modulo : l'image couvre la piece)
                    o = min(V(x, y, z).dot(cdir) for x in (bb.XMin, bb.XMax) for y in (bb.YMin, bb.YMax) for z in (bb.ZMin, bb.ZMax))
                    uv = [((p.dot(cdir) - o) / lw, (p.dot(axe) - mn[ia]) / ll) for p in P]
                t = G.setdefault(k, ([], [], [])); t[0].extend(P); t[1].extend(N); t[2].extend(uv)
    return G

def appliquer_textures(doc=None):
    doc = doc or App.ActiveDocument
    if os.path.abspath(doc.FileName) == os.path.abspath(SOURCE):
        raise RuntimeError('Document merisier ouvert : utiliser creer_copie_chene_clair() pour travailler sur la copie')
    S = ['#VRML V2.0 utf8']
    for k, (P, N, UV) in _paquets(doc).items():
        img = os.path.join(TEX, k + '.jpg')
        S.append('Shape { appearance Appearance { material Material { diffuseColor .85 .85 .85 emissiveColor .20 .20 .20 ambientIntensity 0.4 specularColor 0.06 0.06 0.05 shininess 0.15 }')
        S.append(' texture ImageTexture { url "%s" } }' % img)
        S.append(' geometry IndexedFaceSet { solid FALSE normalPerVertex TRUE')
        S.append(' coord Coordinate { point [' + ','.join('%.3f %.3f %.3f' % tuple(p) for p in P) + '] }')
        S.append(' normal Normal { vector [' + ','.join('%.4f %.4f %.4f' % tuple(p) for p in N) + '] }')
        S.append(' texCoord TextureCoordinate { point [' + ','.join('%.5f %.5f' % p for p in UV) + '] }')
        S.append(' coordIndex [' + ','.join('%d,%d,%d,-1' % (i, i + 1, i + 2) for i in range(0, len(P), 3)) + '] } }')
    # .wrl hors du dossier parent des images : sinon FreeCAD ne les recharge pas a la reouverture
    wrl = os.path.join(D, 'outils', 'vrml', 'banc_chene_clair.wrl'); os.makedirs(os.path.dirname(wrl), exist_ok=True)
    with open(wrl, 'w') as fh: fh.write('\n'.join(S))
    if doc.getObject(NOM): doc.removeObject(NOM)
    o = doc.addObject('App::VRMLObject', NOM); o.Label = 'Banc chêne clair (affichage)'; o.VrmlFile = wrl
    doc.recompute(); vue_texturee(doc); return o

def vue_texturee(doc=None):
    doc = doc or App.ActiveDocument
    for part, fin in _pieces(doc).values(): part.ViewObject.Visibility = False
    doc.getObject(NOM).ViewObject.Visibility = True

def vue_normale(doc=None):
    doc = doc or App.ActiveDocument
    doc.getObject(NOM).ViewObject.Visibility = False
    for part, fin in _pieces(doc).values(): part.ViewObject.Visibility = True

def creer_copie_chene_clair():
    for d in App.listDocuments().values():
        if d.FileName and os.path.abspath(d.FileName) == os.path.abspath(SOURCE):
            if any(o.isTouched() for o in d.Objects) or d.isTouched():
                raise RuntimeError('Banc_Ishitani est ouvert avec des modifications non enregistrees : rien n est fait')
            App.closeDocument(d.Name)
    doc = App.openDocument(SOURCE)
    doc.saveAs(COPIE)                       # a partir d'ici, on travaille sur la copie
    appliquer_textures(doc); doc.save(); return doc
