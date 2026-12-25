# -*- coding: utf-8 -*-
"""Aides partagées par les scripts de construction des assemblages japonais (FreeCAD 26.3)."""
import os
import FreeCAD as App, Part, Sketcher
V = App.Vector
LIC, LICU = 'Creative Commons Attribution-ShareAlike 4.0', 'https://creativecommons.org/licenses/by-sa/4.0/'
COL = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
ENT, SAI, ACT, TIT = (.86, .80, .70), (1., .97, .80), (.93, .96, .90), (.45, .30, .18)


def col(i): return COL[i] if i < 26 else COL[i // 26 - 1] + COL[i % 26]


def choix(n, cellules):
    """expression : la k-ième cellule quand n vaut k"""
    e = cellules[-1]
    for k in range(len(cellules) - 2, -1, -1): e = '(%s == %d ? %s : %s)' % (n, k, cellules[k], e)
    return e


def nouveau(nom):
    d = App.newDocument(nom); d.Label = nom; d.License = LIC; d.LicenseURL = LICU; return d


def feuille(doc, nom, label): s = doc.addObject('Spreadsheet::Sheet', nom); s.Label = label; return s


def T(s, c, t): s.set(c, "'" + t)


def titre(s, c, t): T(s, c, t); s.setStyle(c, 'bold'); s.setForeground(c, TIT)


def entete(s, r, textes, c0=0):
    for i, t in enumerate(textes): T(s, col(c0 + i) + str(r), t)
    p = '%s%d:%s%d' % (col(c0), r, col(c0 + len(textes) - 1), r); s.setStyle(p, 'bold'); s.setBackground(p, ENT)


def nombre(v): return repr(round(float(v), 4))


def enumeration(v, nom, groupe, aide, valeurs, defaut=0): v.addProperty('App::PropertyEnumeration', nom, groupe, aide); setattr(v, nom, list(valeurs)); setattr(v, nom, defaut)


def cotes(doc, titre_, params, modeles, communs, controles, note):
    """feuille « Cotes » : valeur active, « Ma valeur », statut, puis le tableau des modèles
    params = [(alias, libellé, unité, remarque)] ; modeles = [dict(nom, valeurs={alias: (valeur, statut)}, source)]"""
    s = feuille(doc, 'Cotes', 'Cotes'); n, m = len(params), len(modeles)
    titre(s, 'A1', titre_); T(s, 'A2', note)
    T(s, 'A3', 'Modèle actif'); T(s, 'C3', 'à choisir dans « Réglages », en haut de l\'arbre')
    entete(s, 5, ['Cote', 'Valeur active', 'Ma valeur (0 = celle du modèle)', 'Unité', 'Statut', 'Remarque'])
    r0 = 6; rc = r0 + n + 1; rk = rc + len(communs) + 2; rt = rk + len(controles) + 4; rs = rt + m + 3
    s.set('B3', '=' + choix('Reglages.Modele', ['A%d' % (rt + k) for k in range(m)]))
    for i, (al, lib, u, rem) in enumerate(params):
        r = r0 + i; c = col(1 + i); T(s, 'A%d' % r, lib); s.set('C%d' % r, '0'); T(s, 'D%d' % r, u); T(s, 'F%d' % r, rem)
        s.set('B%d' % r, '=C%d > 0 ? C%d : %s' % (r, r, choix('Reglages.Modele', ['%s%d' % (c, rt + k) for k in range(m)]))); s.setAlias('B%d' % r, al)
        s.set('E%d' % r, '=C%d > 0 ? <<ma valeur>> : %s' % (r, choix('Reglages.Modele', ['%s%d' % (c, rs + k) for k in range(m)])))
    s.setBackground('B%d:B%d' % (r0, r0 + n - 1), ACT); s.setBackground('C%d:C%d' % (r0, r0 + n - 1), SAI)
    if communs:
        entete(s, rc, ['Réglages communs', 'Valeur', '', 'Unité', 'Statut', 'Remarque'])
        for i, (al, lib, val, u, st, rem) in enumerate(communs):
            r = rc + 1 + i; T(s, 'A%d' % r, lib); s.set('B%d' % r, nombre(val)); s.setAlias('B%d' % r, al); T(s, 'D%d' % r, u); T(s, 'E%d' % r, st); T(s, 'F%d' % r, rem); s.setBackground('B%d' % r, SAI)
    entete(s, rk, ['Contrôles', 'Résultat'])
    for i, (lib, ex) in enumerate(controles): T(s, 'A%d' % (rk + 1 + i), lib); s.set('B%d' % (rk + 1 + i), '=' + ex)
    titre(s, 'A%d' % (rt - 2), 'Modèles préréglés : ces valeurs se modifient aussi')
    entete(s, rt - 1, ['Modèle'] + [p[1] for p in params] + ['Source'])
    entete(s, rs - 1, ['Statut des cotes'] + [p[1] for p in params])
    for k, mo in enumerate(modeles):
        T(s, 'A%d' % (rt + k), mo['nom']); T(s, 'A%d' % (rs + k), mo['nom']); T(s, '%s%d' % (col(1 + n), rt + k), mo['source'])
        for i, p in enumerate(params): v, st = mo['valeurs'][p[0]]; s.set('%s%d' % (col(1 + i), rt + k), nombre(v)); T(s, '%s%d' % (col(1 + i), rs + k), st)
    s.setBackground('B%d:%s%d' % (rt, col(n), rt + m - 1), SAI)
    s.setColumnWidth('A', 330); s.setColumnWidth('B', 150); s.setColumnWidth('C', 190); s.setColumnWidth('E', 130)
    for c in ['D', 'F'] + [col(i) for i in range(6, max(n, 10) + 2)]: s.setColumnWidth(c, 120 if c != 'D' else 110)
    der = col(max(n, 10))      # les remarques s'étalent sur plusieurs colonnes
    for r in list(range(r0 - 1, r0 + n)) + (list(range(rc, rc + 1 + len(communs))) if communs else []): s.mergeCells('F%d:%s%d' % (r, der, r))
    s.mergeCells('A2:%s2' % der)
    for r in range(rt - 1, rt + m): s.mergeCells('%s%d:%s%d' % (col(1 + n), r, col(9 + n), r))      # la source se lit en entier
    for r in (rt - 1, rs - 1): s.setRowHeight(str(r), 48)
    return s, dict(r0=r0, rt=rt, rs=rs)


def formules(doc, nom, label, note, lignes, unites=False):
    """feuille de calcul simple : [(alias, expression, commentaire)]"""
    s = feuille(doc, nom, label); titre(s, 'A1', note)
    for i, (al, ex, com) in enumerate(lignes):
        r = 3 + i
        if al is None: titre(s, 'A%d' % r, com); continue
        T(s, 'A%d' % r, com); s.set('B%d' % r, '=' + ex if ex is not None else '0'); s.setAlias('B%d' % r, al)
    s.setColumnWidth('A', 430); s.setColumnWidth('B', 150); return s


def polygone(doc, nom, label, sommets, placement=None):
    """esquisse fermée ; sommets = [(expr x, expr y, x, y)] : chaque sommet est coté depuis l'origine"""
    return polygones(doc, nom, label, [sommets], placement)


def polygones(doc, nom, label, contours, placement=None):
    k = doc.addObject('Sketcher::SketchObject', nom); k.Label = label
    if placement is not None: k.Placement = placement
    G, C, X = [], [], []; b = 0
    for ic, S in enumerate(contours):
        n = len(S)
        for i in range(n): G.append(Part.LineSegment(V(S[i][2], S[i][3], 0), V(S[(i + 1) % n][2], S[(i + 1) % n][3], 0)))
        for i in range(n): C.append(Sketcher.Constraint('Coincident', b + i, 2, b + (i + 1) % n, 1))
        for i, (ex, ey, x, y) in enumerate(S): X.append((b + i, '%s%d' % ('abcdefghij'[ic] if len(contours) > 1 else 's', i + 1), ex, ey, x, y))
        b += n
    k.addGeometry(G, False); k.addConstraint(C)
    for g, nm, ex, ey, x, y in X:
        for t, e, v in (('X', ex, x), ('Y', ey, y)):
            i = k.addConstraint(Sketcher.Constraint('Distance' + t, -1, 1, g, 1, v)); k.renameConstraint(i, nm + t.lower()); k.setVirtualSpace(i, True)
            if isinstance(e, str): k.setExpression('Constraints.' + nm + t.lower(), e)
    return k


def extrusion(doc, nom, label, base, direction, avant, arriere=0.):
    e = doc.addObject('Part::Extrusion', nom); e.Label = label; e.Base = base; e.DirMode = 'Custom'; e.Dir = V(*direction); e.Solid = True; base.Visibility = False
    for p, v in (('LengthFwd', avant), ('LengthRev', arriere)):
        if isinstance(v, str): setattr(e, p, 1.); e.setExpression(p, v)
        else: setattr(e, p, v)
    return e


def boite(doc, nom, label, pos, dim):
    b = doc.addObject('Part::Box', nom); b.Label = label
    for p, v in zip(('Length', 'Width', 'Height'), dim):
        if isinstance(v, str): b.setExpression(p, v)
        else: setattr(b, p, v)
    for p, v in zip('xyz', pos):
        if isinstance(v, str): b.setExpression('.Placement.Base.' + p, v)
        else: W = V(b.Placement.Base); setattr(W, p, v); b.Placement = App.Placement(W, b.Placement.Rotation)
    return b


def fusion(doc, nom, label, objs): f = doc.addObject('Part::MultiFuse', nom); f.Label = label; f.Shapes = objs; f.Refine = True; return f
def coupe(doc, nom, label, a, b): c = doc.addObject('Part::Cut', nom); c.Label = label; c.Base = a; c.Tool = b; c.Refine = True; return c
def commun(doc, nom, label, a, b): c = doc.addObject('Part::MultiCommon', nom); c.Label = label; c.Shapes = [a, b]; c.Refine = True; return c
def texte(doc, nom, label, t): n = doc.addObject('App::TextDocument', nom); n.Label = label; n.Text = t; return n
def piece(doc, nom, label, parent=None): p = doc.addObject('App::Part', nom); p.Label = label; parent.addObject(p) if parent else None; return p


def lien(doc, nom, label, cible):
    l = doc.addObject('App::Link', nom); l.Label = label; l.LinkedObject = cible; l.LinkTransform = False; return l


def affichage(doc, extra=()):
    a = doc.addObject('App::VarSet', 'Affichage'); a.Label = 'Affichage'
    a.addProperty('App::PropertyIntegerConstraint', 'Eclatement', 'Vue', '0 = assemblé, 100 = démonté ; les pièces suivent le vrai trajet de montage'); a.Eclatement = (0, 0, 100, 5)
    for nom, aide, vals in extra: enumeration(a, nom, 'Vue', aide, vals)
    enumeration(a, 'Rendu', 'Bois', 'Automatique : le bois texturé laisse la place aux solides unis si une cote ne correspond plus', ['Automatique', 'Solides seuls'])
    a.addProperty('App::PropertyString', 'Etat_texture', 'Bois', 'Indique si la texture correspond aux cotes du moment'); a.setEditorMode('Etat_texture', 1); return a


def peau(doc, part, code, label, num):
    """objet Open Inventor dont le fichier suit le numéro de modèle"""
    o = doc.addObject('App::VRMLObject', 'Peau_' + code); o.Label = label; part.addObject(o); rep = os.path.join(doc.TransientDir, o.Name); fs = sorted(os.listdir(rep), key=lambda f: (f.endswith('.iv'), f))
    o.VrmlFile = os.path.join(rep, 'p0.iv'); o.Urls = [os.path.join(rep, f) for f in fs]
    o.setExpression('VrmlFile', 'Reglages._self.Document.TransientDir + <</%s/p>> + str(%s) + <<.iv>>' % (o.Name, num)); return o


def export_step(objets, fichier):
    """objets = [(nom, forme)] ; un solide nommé par pièce"""
    import Import, os
    base = os.path.splitext(os.path.basename(fichier))[0]; d = App.newDocument(base, label=base, hidden=True)      # le nom du document devient celui de l'ensemble
    L = []
    for n, f in objets: o = d.addObject('Part::Feature', 'p'); o.Label = n; o.Shape = f; L.append(o)
    d.recompute(); Import.export(L, fichier); App.closeDocument(d.Name)


def feuille_bois(doc, modeles, cle=False):
    """feuille « Bois » : essence et place du coeur de l'arbre, pièce par pièce ; lue par la macro d'habillage"""
    from bois import ESSENCES
    s = feuille(doc, 'Bois', 'Bois'); m = len(modeles)
    titre(s, 'A1', 'Bois de chaque pièce : changer une essence, puis lancer la macro « Habiller_assemblage »'); T(s, 'A2', 'Essences : ' + ' ; '.join('%s = %s' % (k, v['nom']) for k, v in ESSENCES.items()))
    T(s, 'A3', 'Points par image, en millions'); s.set('B3', '2.6'); s.setBackground('B3', SAI)
    entete(s, 5, ['Modèle', 'Pièce A', 'Pièce B', 'Clé', 'Coeur A, y (mm)', 'Coeur A, z (mm)', 'Coeur B, y (mm)', 'Coeur B, z (mm)'])
    for k, mo in enumerate(modeles):
        r = 6 + k; T(s, 'A%d' % r, mo['nom'])
        for i, e in enumerate(list(mo['bois']) + ([] if cle else ['-'])): T(s, '%s%d' % ('BCD'[i], r), e)
        for c, v in zip('EFGH', [x for q in mo['coeurs'] for x in q]): s.set('%s%d' % (c, r), nombre(v))
    s.setBackground('B6:H%d' % (5 + m), SAI); s.setColumnWidth('A', 430)
    for c in 'BCDEFGH': s.setColumnWidth(c, 125)
    for r in (1, 2): s.mergeCells('A%d:H%d' % (r, r))
    return s
