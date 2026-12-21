# -*- coding: utf-8 -*-
"""
Habillage de textures du manche « Adrian Hadi » (bois de fer / faisan / amboine rouge).

Les textures sont portees par un objet VRML (« Manche_texture ») enregistre DANS le .FCStd :
elles s'affichent a l'ouverture, sans relancer ce script.
A relancer seulement apres un changement de cotes (l'habillage ne suit pas la feuille « Parametres » tout seul).

Console Python de FreeCAD, document ouvert :
    exec(open('/home/vincent/Menuiserie/Manche_Hadi_Bois_de_fer/outils/appliquer_textures_manche.py', encoding='utf-8').read())
    appliquer_textures()     # (re)construit l'habillage et masque les pieces
    vue_normale()            # montre les pieces (selectionnables), masque l'habillage
    vue_texturee()           # l'inverse

Le contour de l'octogone est deroule de facon continue d'un pan a l'autre ; fibres le long de X ;
bois de bout sur les faces d'extremite. Affichage seulement : ni le STEP ni les plans ne portent les textures.
"""
import os, math
import FreeCAD as App, FreeCADGui as Gui
DOSSIER = os.path.expanduser('~/Menuiserie/Manche_Hadi_Bois_de_fer')
TEX = os.path.join(DOSSIER, 'textures')
# image, largeur reelle (mm, en travers du fil), hauteur reelle (mm, le long du fil)
IMG = {'fer': ('bois_de_fer_fil_tuile', 90., 180.), 'fer_bout': ('bois_de_fer_bout_tuile', 45., 45.),
       'faisan': ('bois_de_faisan_fil_recale', 100., 100.), 'faisan_bout': ('bois_de_faisan_bout_tuile', 45., 45.),
       'amboine': ('amboine_rouge_fil_tuile', 90., 90.)}
# piece : (bois, decalage en travers, decalage le long du fil)
PIECES = {'Mitre_faisan': ('faisan', 4., 40.), 'Filet_1_amboine': ('amboine', 0., 0.), 'Filet_2_faisan': ('faisan', 9., 55.),
          'Filet_3_amboine': ('amboine', 37., 45.), 'Corps_bois_de_fer': ('fer', 0., 0.)}
SEUIL_BOUT = 0.75

def _jpeg(nom):
    """copie JPEG (plus legere) : c'est elle qui est embarquee dans le FCStd"""
    from PIL import Image
    s, d = os.path.join(TEX, nom + '.png'), os.path.join(TEX, 'embarque', nom + '.jpg')
    os.makedirs(os.path.dirname(d), exist_ok=True)
    if not os.path.exists(d) or os.path.getmtime(d) < os.path.getmtime(s):
        Image.open(s).convert('RGB').save(d, quality=93, subsampling=0)
    return d

def _contour(doc):
    """octogone au talon (y, z), et fonction d'echelle k(x)"""
    p = doc.Parametres
    H, E, L, r = float(p.haut_talon), float(p.ep_talon), float(p.longueur), float(p.rapport_bout)
    b, a, h, e = H * float(p.plat_haut) / 2, E * float(p.plat_ep) / 2, H / 2, E / 2
    # depart sous le manche (cote tranchant) : la couture du deroule y est cachee
    pts = [(0, -h), (a, -h), (e, -b), (e, b), (a, h), (-a, h), (-e, b), (-e, -b), (-a, -h), (0, -h)]
    cum = [0.]
    for i in range(len(pts) - 1):
        cum.append(cum[-1] + math.dist(pts[i], pts[i + 1]))
    return pts, cum

def _perim(y, z, pts, cum):
    """abscisse curviligne : projection radiale du point sur l'octogone"""
    for i in range(len(pts) - 1):
        (ax, ay), (bx, by) = pts[i], pts[i + 1]
        c1, c2 = ax * z - ay * y, y * by - z * bx
        if c1 >= -1e-9 and c2 >= -1e-9 and (ax * y + ay * z > 0 or bx * y + by * z > 0):
            # intersection du rayon (y,z) avec le segment : parametre t
            d = (by - ay) * y - (bx - ax) * z
            t = 0. if abs(d) < 1e-12 else (ax * z - ay * y) / d
            return cum[i] + max(0., min(1., t)) * (cum[i + 1] - cum[i])
    return 0.

def _triangles(shape):
    for f in shape.Faces:
        pts, tris = f.tessellate(0.05)
        nors = []
        for p in pts:
            try:
                u, v = f.Surface.parameter(p); n = f.normalAt(u, v)
            except Exception:
                n = None
            nors.append(n)
        for (a, b, c) in tris:
            g = (pts[b] - pts[a]).cross(pts[c] - pts[a])
            if g.Length < 1e-12: continue
            g.normalize()
            N = [nors[i] if nors[i] is not None and abs(nors[i].dot(g)) > .5 else g for i in (a, b, c)]
            if N[0].dot(g) < 0:
                a, b, c = a, c, b; N = [N[0], N[2], N[1]]
            yield [pts[a], pts[b], pts[c]], N

def _paquets(doc):
    pts, cum = _contour(doc); per = cum[-1]; G = {}
    for nom, (bois, du, dv) in PIECES.items():
        for P, N in _triangles(doc.getObject(nom).Shape):
            nm = N[0] + N[1] + N[2]
            if nm.Length > 1e-9: nm.normalize()
            if abs(nm.x) >= SEUIL_BOUT and bois + '_bout' in IMG:
                k = bois + '_bout'; w, h = IMG[k][1:]
                uv = [((p.z + 20) / w, (p.y + 20) / h) for p in P]
            else:
                k = bois; w, h = IMG[k][1:]
                g = (P[0] + P[1] + P[2]) * (1 / 3.)
                sg = _perim(g.y, g.z, pts, cum); S = []
                for p in P:
                    s = _perim(p.y, p.z, pts, cum)
                    if s - sg > per / 2: s -= per
                    elif sg - s > per / 2: s += per
                    S.append(s)
                uv = [((s + du) / w, (p.x + dv) / h) for s, p in zip(S, P)]
            q = G.setdefault((nom, k), {'p': [], 'n': [], 'uv': []})
            q['p'] += P; q['n'] += N; q['uv'] += uv
    return G

def _ecrire_vrml(doc, chemin):
    L = ['#VRML V2.0 utf8']
    for (nom, k), q in _paquets(doc).items():
        n = len(q['p'])
        L.append('Shape { appearance Appearance { material Material { diffuseColor 1 1 1 ambientIntensity 0.35 specularColor 0.16 0.14 0.12 shininess 0.30 }')
        L.append(' texture ImageTexture { url "%s" } }' % os.path.join(TEX, "embarque", IMG[k][0] + ".jpg"))
        L.append(' geometry IndexedFaceSet { solid FALSE normalPerVertex TRUE')
        L.append(' coord Coordinate { point [' + ','.join('%.4f %.4f %.4f' % tuple(p) for p in q['p']) + '] }')
        L.append(' normal Normal { vector [' + ','.join('%.4f %.4f %.4f' % tuple(p) for p in q['n']) + '] }')
        L.append(' texCoord TextureCoordinate { point [' + ','.join('%.5f %.5f' % p for p in q['uv']) + '] }')
        L.append(' coordIndex [' + ','.join('%d,%d,%d,-1' % (i, i + 1, i + 2) for i in range(0, n, 3)) + '] } }')
    open(chemin, 'w').write('\n'.join(L))

def appliquer_textures(doc=None):
    doc = doc or App.ActiveDocument
    for nom, _, _ in IMG.values(): _jpeg(nom)
    # le .wrl reste hors du dossier parent des images : sinon FreeCAD ne sait pas les recharger a la reouverture
    wrl = os.path.join(DOSSIER, 'outils', 'vrml', 'manche_texture.wrl'); os.makedirs(os.path.dirname(wrl), exist_ok=True)
    _ecrire_vrml(doc, wrl)
    if doc.getObject('Manche_texture'): doc.removeObject('Manche_texture')
    o = doc.addObject('App::VRMLObject', 'Manche_texture'); o.Label = 'Manche texturé (affichage)'
    o.VrmlFile = wrl
    doc.recompute(); vue_texturee(doc)
    return o

def vue_texturee(doc=None):
    doc = doc or App.ActiveDocument
    doc.Manche.ViewObject.Visibility = False; doc.Manche_texture.ViewObject.Visibility = True

def vue_normale(doc=None):
    doc = doc or App.ActiveDocument
    doc.Manche_texture.ViewObject.Visibility = False; doc.Manche.ViewObject.Visibility = True
