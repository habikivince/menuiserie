# -*- coding: utf-8 -*-
"""
Habillage « chene clair » du manche octogonal en chene.
Les textures sont enregistrees DANS le .FCStd (objet VRML « Manche_texture ») : rien a relancer a l'ouverture.
A relancer apres un changement de cotes. Console Python de FreeCAD, document ouvert :
    exec(open('/home/vincent/Menuiserie/Manche_Chene_Octogonal/outils/appliquer_chene_clair.py', encoding='utf-8').read())
    appliquer_textures() ; vue_normale() ; vue_texturee()
Affichage seulement : le STEP ne porte pas les textures.
"""
import os, math
import FreeCAD as App
DOSSIER = os.path.expanduser('~/Menuiserie/Manche_Chene_Octogonal')
TEX = os.path.join(DOSSIER, 'textures')
IMG = {'pans': 'chene_clair_pans', 'talon': 'chene_clair_bout_talon', 'lame': 'chene_clair_bout_lame'}
LONG_IMAGE, COTE_BOUT = 150., 30.      # mm representes : image des pans (le long du fil), images des bouts (carre)
SEUIL_BOUT = 0.5

def _jpeg(nom):
    from PIL import Image
    s, d = os.path.join(TEX, nom + '.png'), os.path.join(TEX, 'embarque', nom + '.jpg')
    os.makedirs(os.path.dirname(d), exist_ok=True)
    if not os.path.exists(d) or os.path.getmtime(d) < os.path.getmtime(s):
        Image.open(s).convert('RGB').save(d, quality=94, subsampling=0)
    return d

def _parametres(doc):
    sh, q = doc.Parametres, {}
    for r in range(2, 40):
        a = sh.getContents('B%d' % r).strip("'")
        if a: q[a] = float(getattr(sh.get('C%d' % r), 'Value', sh.get('C%d' % r)))
    return q

def _tour(y, z, q, k):
    """position [0,1] sur le contour, depuis le dessous (meme depart que generer_chene_clair.py)"""
    h, e = q['H_talon'] / 2, q['W_talon'] / 2; b, a = h * q['k_cote'], e * q['k_haut']
    y /= 1 + (q['W_avant'] / q['W_talon'] - 1) * k; z /= 1 + (q['H_avant'] / q['H_talon'] - 1) * k
    P = [(0, -h), (a, -h), (e, -b), (e, b), (a, h), (-a, h), (-e, b), (-e, -b), (-a, -h), (0, -h)]
    cum = [0.]
    for i in range(9): cum.append(cum[-1] + math.dist(P[i], P[i + 1]))
    for i in range(9):
        (ax, ay), (bx, by) = P[i], P[i + 1]
        c1, c2 = ax * z - ay * y, y * by - z * bx
        if c1 >= -1e-9 and c2 >= -1e-9 and (ax * y + ay * z > 0 or bx * y + by * z > 0):
            return (cum[i] + c1 / (c1 + c2) * (cum[i + 1] - cum[i])) / cum[-1] if c1 + c2 > 1e-12 else cum[i] / cum[-1]
    return 0.

def _paquets(doc):
    q = _parametres(doc); L = q['L']; G = {}
    for f in doc.Manche.Shape.Faces:
        pts, tris = f.tessellate(0.03); nors = []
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
            m = (P[0] + P[1] + P[2]) * (1 / 3.)
            if abs(g.x) >= SEUIL_BOUT:
                k = 'lame' if m.x > L / 2 else 'talon'
                uv = [(p.y / COTE_BOUT + .5, p.z / COTE_BOUT + .5) for p in P]
            else:
                k = 'pans'; sg = _tour(m.y, m.z, q, m.x / L); uv = []
                for p in P:
                    s = _tour(p.y, p.z, q, p.x / L); s -= round(s - sg); uv.append((s, p.x / LONG_IMAGE))
            t = G.setdefault(k, ([], [], [])); t[0].extend(P); t[1].extend(N); t[2].extend(uv)
    return G

def appliquer_textures(doc=None):
    doc = doc or App.ActiveDocument
    S = ['#VRML V2.0 utf8']
    for k, (P, N, UV) in _paquets(doc).items():
        S.append('Shape { appearance Appearance { material Material { diffuseColor .85 .85 .85 emissiveColor .20 .20 .20 ambientIntensity 0.4 specularColor 0.06 0.06 0.05 shininess 0.15 }')
        S.append(' texture ImageTexture { url "%s" } }' % _jpeg(IMG[k]))
        S.append(' geometry IndexedFaceSet { solid FALSE normalPerVertex TRUE')
        S.append(' coord Coordinate { point [' + ','.join('%.4f %.4f %.4f' % tuple(p) for p in P) + '] }')
        S.append(' normal Normal { vector [' + ','.join('%.4f %.4f %.4f' % tuple(p) for p in N) + '] }')
        S.append(' texCoord TextureCoordinate { point [' + ','.join('%.5f %.5f' % p for p in UV) + '] }')
        S.append(' coordIndex [' + ','.join('%d,%d,%d,-1' % (i, i + 1, i + 2) for i in range(0, len(P), 3)) + '] } }')
    # le .wrl reste hors du dossier parent des images : sinon FreeCAD ne les recharge pas a la reouverture
    wrl = os.path.join(DOSSIER, 'outils', 'vrml', 'manche_texture.wrl'); os.makedirs(os.path.dirname(wrl), exist_ok=True)
    with open(wrl, 'w') as fh: fh.write('\n'.join(S))
    if doc.getObject('Manche_texture'): doc.removeObject('Manche_texture')
    o = doc.addObject('App::VRMLObject', 'Manche_texture'); o.Label = 'Manche chêne clair (affichage)'; o.VrmlFile = wrl
    if hasattr(o.ViewObject, 'Selectable'): o.ViewObject.Selectable = False      # pas de surbrillance verte au survol
    doc.recompute(); vue_texturee(doc); return o

def vue_texturee(doc=None):
    doc = doc or App.ActiveDocument
    doc.Manche.ViewObject.Visibility = False; doc.Manche_texture.ViewObject.Visibility = True

def vue_normale(doc=None):
    doc = doc or App.ActiveDocument
    doc.Manche_texture.ViewObject.Visibility = False; doc.Manche.ViewObject.Visibility = True
