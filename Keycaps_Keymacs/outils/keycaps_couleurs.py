# -*- coding: utf-8 -*-
"""
Couleurs des keycaps et lecture de la feuille « Touches » du fichier FreeCAD.
Module sans dépendance graphique : il est chargé par generer_keycaps.py, par apercus_keycaps_headless.py et par les macros.
  hexcol(v)            nom de couleur (black, noir, red, rouge, yellow, jaune, …) ou « #RRGGBB » -> « #RRGGBB » (gris si inconnu)
  rgb(h)               « #RRGGBB » -> (r, v, b) entre 0 et 1
  lire_touches(doc)    (entetes, lignes) lus dans la feuille Touches (une ligne par touche, mêmes colonnes que le CSV du configurateur)
  lire_params(doc)     [(alias, valeur, statut, description)] lus dans la feuille Params
  appliquer(doc)       applique les couleurs de la feuille Touches aux formes (interface graphique) ; renvoie un compte rendu
"""
import re

NOMS = {
    'black': '#2B2B30', 'noir': '#2B2B30', 'red': '#E8604C', 'rouge': '#E8604C', 'yellow': '#F1DC6E', 'jaune': '#F1DC6E',
    'white': '#F2F2F2', 'blanc': '#F2F2F2', 'blue': '#4A8FE0', 'bleu': '#4A8FE0', 'navy': '#0C2060', 'marine': '#0C2060',
    'orange': '#FF8020', 'pink': '#FF3878', 'rose': '#FF3878', 'green': '#80D020', 'vert': '#80D020', 'grey': '#808080',
    'gray': '#808080', 'gris': '#808080', 'purple': '#8E5BC4', 'violet': '#8E5BC4',
}


def hexcol(v):
    v = (v or '').strip().strip("'")
    if re.fullmatch(r'#[0-9a-fA-F]{6}', v):
        return v.upper()
    if re.fullmatch(r'[0-9a-fA-F]{6}', v):
        return '#' + v.upper()
    return NOMS.get(v.lower(), '#808080')


def couleur_connue(v):
    v = (v or '').strip().strip("'")
    return bool(re.fullmatch(r'#?[0-9a-fA-F]{6}', v)) or v.lower() in NOMS


def rgb(h):
    h = hexcol(h).lstrip('#')
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def col_lettre(n):
    """1 -> A, 26 -> Z, 27 -> AA …"""
    s = ''
    while n > 0:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


def contenu(sh, adr):
    try:
        c = sh.getContents(adr)
    except Exception:
        return ''
    c = c or ''
    if c.startswith("'"):
        c = c[1:]
    return c


def lire_touches(doc):
    """(entetes, lignes) : entetes = noms de colonnes (ligne 1, à partir de la colonne B), lignes = liste de dict (une par touche)."""
    sh = doc.getObject('Touches')
    if sh is None:
        raise RuntimeError("feuille « Touches » introuvable dans le document")
    entetes = []
    j = 2
    while True:
        h = contenu(sh, '%s1' % col_lettre(j))
        if not h:
            break
        entetes.append(h)
        j += 1
    lignes = []
    i = 2
    while contenu(sh, 'A%d' % i):
        lignes.append({h: contenu(sh, '%s%d' % (col_lettre(2 + k), i)) for k, h in enumerate(entetes)})
        i += 1
    return entetes, lignes


def lire_params(doc):
    sh = doc.getObject('Params')
    if sh is None:
        raise RuntimeError("feuille « Params » introuvable dans le document")
    out = []
    i = 2
    while contenu(sh, 'A%d' % i):
        out.append((contenu(sh, 'A%d' % i), contenu(sh, 'B%d' % i), contenu(sh, 'C%d' % i), contenu(sh, 'D%d' % i)))
        i += 1
    return out


def appliquer(doc, verbose=True):
    """Applique les couleurs de la feuille Touches : corps = colonne « color », chaque légende = « legendK_font_color ».
    À exécuter dans FreeCAD avec l'interface graphique ouverte (les couleurs sont une propriété d'affichage)."""
    entetes, lignes = lire_touches(doc)
    inconnues, nc, nl, manquants = [], 0, 0, []
    for i, r in enumerate(lignes):
        c = doc.getObject('K%02d_corps' % i)
        if c is None:
            manquants.append('K%02d_corps' % i)
            continue
        if not couleur_connue(r.get('color')):
            inconnues.append('K%02d corps « %s »' % (i, r.get('color')))
        c.Visibility = True
        c.ViewObject.ShapeColor = rgb(r.get('color'))
        nc += 1
        for k in range(1, 5):
            o = doc.getObject('K%02d_leg%d' % (i, k))
            if o is None:
                continue
            v = r.get('legend%d_font_color' % k)
            if not couleur_connue(v):
                inconnues.append('K%02d légende %d « %s »' % (i, k, v))
            o.Visibility = True
            o.ViewObject.ShapeColor = rgb(v)
            nl += 1
        p = doc.getObject('K%02d' % i)
        if p is not None:
            p.Visibility = True
    msg = 'couleurs appliquées : %d corps, %d légendes' % (nc, nl)
    if inconnues:
        msg += ' ; couleurs non reconnues (gris appliqué) : ' + ', '.join(inconnues)
    if manquants:
        msg += ' ; pièces introuvables (relancer « mise à jour ») : ' + ', '.join(manquants[:5])
    if verbose:
        print(msg)
    return msg
