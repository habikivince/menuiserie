# -*- coding: utf-8 -*-
"""Peau texturée d'une pièce à faces planes : un atlas d'images calculé dans le volume du bois, et le fichier Open Inventor qui le pose."""
import math, os
import numpy as np
try: from bois import couleur
except ImportError: pass                                   # dans la macro, « couleur » est défini plus haut dans le même fichier

MARGE = 3                                                    # pixels de garde autour de chaque face


def _axes(face, fil):
    """repère (u, v, n) d'une face plane : u suit le fil quand la face le permet"""
    n = face.normalAt(*[(a + b) / 2 for a, b in (face.ParameterRange[:2], face.ParameterRange[2:])]); n = np.array([n.x, n.y, n.z]); n /= np.linalg.norm(n)
    f = np.eye(3)[fil]; u = f - n * (f @ n)
    if np.linalg.norm(u) < .35: u = np.eye(3)[(fil + 1) % 3]; u = u - n * (u @ n)
    if np.linalg.norm(u) < .35: u = np.eye(3)[(fil + 2) % 3]; u = u - n * (u @ n)
    u /= np.linalg.norm(u); return u, np.cross(n, u), n


def atlas(shape, essence, coeur=(0., -140.), graine=0, fil=0, px=6., large=2048):
    """renvoie (image RVB, liste de faces (points, triangles, uv, normale), arêtes)
    fil : 0, 1 ou 2 pour des fibres suivant x, y ou z ; px : points d'image par mm"""
    R = []
    for f in shape.Faces:
        u, v, n = _axes(f, fil); p, t = f.tessellate(.05); p = np.array([[q.x, q.y, q.z] for q in p]); a, b = p @ u, p @ v
        R.append(dict(u=u, v=v, n=n, p=p, t=t, a=a, b=b, a0=a.min(), b0=b.min(), d=(p @ n).mean(), L=int(math.ceil((a.max() - a.min()) * px)) + 2 * MARGE, H=int(math.ceil((b.max() - b.min()) * px)) + 2 * MARGE))
    large = max(large, max(r['L'] for r in R)); x = y = h = 0      # rangement par étagères, de la plus haute face à la plus basse
    for r in sorted(R, key=lambda r: -r['H']):
        if x + r['L'] > large: x = 0; y += h; h = 0
        r['x'], r['y'] = x, y; x += r['L']; h = max(h, r['H'])
    haut = y + h; im = np.zeros((haut, large, 3), np.uint8); ordre = [(0, 1, 2), (1, 0, 2), (2, 0, 1)][fil]
    for r in R:
        i, j = np.meshgrid(np.arange(r['L']), np.arange(r['H'])); a = r['a0'] + (i.ravel() + .5 - MARGE) / px; b = r['b0'] + (j.ravel() + .5 - MARGE) / px
        P = (a[:, None] * r['u'] + b[:, None] * r['v'] + r['d'] * r['n'])[:, ordre].astype(np.float32); bout = abs(r['n'][fil]); bout = 0. if bout < .05 else float(min(1, bout ** 1.3))
        im[r['y']:r['y'] + r['H'], r['x']:r['x'] + r['L']] = (couleur(essence, P, np.full(len(P), bout, np.float32), coeur, graine, .5 / px) + .5).astype(np.uint8).reshape(r['H'], r['L'], 3)
        r['uv'] = np.c_[(r['x'] + MARGE + (r['a'] - r['a0']) * px) / large, 1 - (r['y'] + MARGE + (r['b'] - r['b0']) * px) / haut]
    A = []
    for e in shape.Edges: q = e.discretize(2) if e.Curve.TypeId == 'Part::GeomLine' else e.discretize(12); A.append([(w.x, w.y, w.z) for w in q])
    return im, [(r['p'], r['t'], r['uv'], r['n']) for r in R], A


def inventor(faces, aretes, image, trait=(.20, .13, .08)):
    g = lambda v: ('%.4f' % v).rstrip('0').rstrip('.') if abs(v) > 5e-5 else '0'
    P, U, N, I, K = [], [], [], [], []
    for p, t, uv, n in faces:
        k = len(P); P += [' '.join(g(c) for c in q) for q in p]; U += ['%.6f %.6f' % tuple(q) for q in uv]; N.append(' '.join('%.5f' % c for c in n))
        for a, b, c in t: I.append('%d,%d,%d,-1' % (a + k, b + k, c + k)); K.append(str(len(N) - 1))
    T = ['#Inventor V2.1 ascii', 'Separator {', ' ShapeHints { vertexOrdering UNKNOWN_ORDERING shapeType UNKNOWN_SHAPE_TYPE }', ' Complexity { textureQuality 1 }',
         ' Material { ambientColor .3 .3 .3 diffuseColor .94 .94 .94 emissiveColor .10 .10 .10 specularColor .12 .12 .12 shininess .15 }',
         ' Separator { PolygonOffset { styles FILLED on TRUE factor 1.0 units 2.0 } VRMLImageTexture { url "%s" repeatS FALSE repeatT FALSE }' % image, '  Coordinate3 { point [' + ','.join(P) + '] }', '  Normal { vector [' + ','.join(N) + '] }',
         '  NormalBinding { value PER_FACE_INDEXED }', '  TextureCoordinate2 { point [' + ','.join(U) + '] }', '  TextureCoordinateBinding { value PER_VERTEX_INDEXED }',
         '  IndexedFaceSet { coordIndex [' + ','.join(I) + '] normalIndex [' + ','.join(K) + '] textureCoordIndex [' + ','.join(I) + '] } }']
    Q, J = [], []
    for a in aretes: J.append(','.join(str(len(Q) + i) for i in range(len(a))) + ',-1'); Q += [' '.join(g(c) for c in q) for q in a]
    T += [' Separator { LightModel { model BASE_COLOR } BaseColor { rgb %g %g %g } DrawStyle { style LINES lineWidth 1.4 }' % trait, '  Coordinate3 { point [' + ','.join(Q) + '] }', '  IndexedLineSet { coordIndex [' + ','.join(J) + '] } }', '}', '']
    return '\n'.join(T)


def enregistre(im, nom, qualite=88):
    try:
        from PIL import Image
        Image.fromarray(im).save(nom, quality=qualite, subsampling=0 if qualite > 92 else 1)
    except ImportError:                                      # FreeCAD sans Pillow : Qt sait aussi écrire un JPEG
        from PySide import QtGui
        im = np.ascontiguousarray(im); QtGui.QImage(im.data, im.shape[1], im.shape[0], 3 * im.shape[1], QtGui.QImage.Format_RGB888).save(nom, 'JPG', qualite)


def poser(shape, dossier, code, essence, coeur, graine, fil, px, qualite=88):
    """écrit <code>.jpg et <code>.iv dans le dossier"""
    os.makedirs(dossier, exist_ok=True); im, F, A = atlas(shape, essence, coeur, graine, fil, px); enregistre(im, os.path.join(dossier, code + '.jpg'), qualite)
    with open(os.path.join(dossier, code + '.iv'), 'w', encoding='ascii') as f: f.write(inventor(F, A, code + '.jpg'))
    return im.shape
