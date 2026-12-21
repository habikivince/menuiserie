# -*- coding: utf-8 -*-
# Aides TechDraw pour les plans d'execution du banc Ishitani (vues, cotes rattachees a la geometrie, textes).
import time, FreeCAD as App, FreeCADGui as Gui, TechDraw
V = App.Vector
TPL = '/usr/share/freecad/Mod/TechDraw/Templates/ISO/localized/fr/A3_Landscape_FR_m52.svg'

def attendre(views, tmax=90):
    t = time.time()
    while time.time() - t < tmax:
        Gui.updateGui()
        if all(len(x.getVisibleVertexes()) > 0 for x in views): return True
        time.sleep(.2)
    raise RuntimeError('vue non calculee : ' + ', '.join(x.Name for x in views))

def page(D, nom, champs):
    p = D.addObject('TechDraw::DrawPage', nom); t = D.addObject('TechDraw::DrawSVGTemplate', 'Gabarit_' + nom)
    t.Template = TPL; p.Template = t
    et = dict(t.EditableTexts)
    for k in et: et[k] = ''
    et.update(champs); t.EditableTexts = et
    return p

def vue(D, p, nom, sources, direction, xdir, echelle, x, y, label=None, cachees=False):
    v = D.addObject('TechDraw::DrawViewPart', nom); p.addView(v)
    v.Source = sources; v.Direction = direction; v.XDirection = xdir
    v.ScaleType = 'Custom'; v.Scale = echelle; v.X = x; v.Y = y; v.HardHidden = cachees
    v.Caption = ''; v.Label = label or nom
    try: v.ViewObject.KeepLabel = bool(label)
    except Exception: pass
    try: v.ViewObject.ArcCenterMarks = False
    except Exception: pass
    return v

def centre_reel(v):
    """centre (coordonnees TechDraw non mises a l'echelle) de la geometrie reellement dessinee par la vue"""
    pts = []
    for i in range(2000):
        try: pts.append(v.getVertexByIndex(i).Point)
        except Exception: break
    xs = [q.x for q in pts]; ys = [q.y for q in pts]
    return (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, (max(xs) - min(xs)), (max(ys) - min(ys))

def _base(v):
    d = V(v.Direction); d.normalize(); xd = V(v.XDirection); xd.normalize(); up = d.cross(xd)
    return xd, up

def proj(v, p):
    """coordonnees TechDraw (non mises a l'echelle, centrees sur la boite englobante projetee) d'un point 3D"""
    xd, up = _base(v)
    pts = [s for o in v.Source for s in o.Shape.Vertexes]
    us = [q.Point.dot(xd) for q in pts]; ws = [q.Point.dot(up) for q in pts]
    cu, cw = (min(us) + max(us)) / 2, (min(ws) + max(ws)) / 2
    return p.dot(xd) - cu, p.dot(up) - cw

def isommet(v, p, tol=0.05):
    u, w = proj(v, p); best, bi = 1e9, None
    n = len(v.getVisibleVertexes()) + len(v.getHiddenVertexes())
    for i in range(n + 50):
        try: q = v.getVertexByIndex(i).Point
        except Exception: break
        d = ((q.x - u) ** 2 + (q.y - w) ** 2) ** .5
        if d < best: best, bi = d, i
    if best > tol: raise RuntimeError('%s : aucun sommet en %s (ecart %.3f)' % (v.Name, p, best))
    return 'Vertex%d' % bi

def cote(D, v, p1, p2, typ='DistanceX', dx=0., dy=0., fmt='%.1w', nom=None, txt=None):
    """cote entre deux sommets 3D ; dx, dy : position du texte en mm de feuille par rapport au milieu des deux points"""
    d = D.addObject('TechDraw::DrawViewDimension', nom or 'Cote')
    d.Type = typ; d.References2D = [(v, isommet(v, p1)), (v, isommet(v, p2))]
    d.FormatSpec = txt if txt else fmt
    (u1, w1), (u2, w2) = proj(v, p1), proj(v, p2); s = v.Scale
    d.X = (u1 + u2) / 2 * s + dx; d.Y = (w1 + w2) / 2 * s + dy
    for o in v.InList:
        if o.isDerivedFrom('TechDraw::DrawPage'): o.addView(d); break
    return d

def iarete(v, test):
    for i in range(400):
        try: e = v.getEdgeByIndex(i)
        except Exception: break
        if test(e): return 'Edge%d' % i
    raise RuntimeError(v.Name + ' : arete introuvable')

def cote_arete(D, v, test, typ, x, y, fmt='%.1w', txt=None):
    d = D.addObject('TechDraw::DrawViewDimension', 'Cote'); d.Type = typ
    d.References2D = [(v, iarete(v, test))]; d.FormatSpec = txt if txt else fmt; d.X = x; d.Y = y
    for o in v.InList:
        if o.isDerivedFrom('TechDraw::DrawPage'): o.addView(d); break
    return d

def texte(D, p, nom, lignes, x, y, taille=3.5, police='osifont'):
    a = D.addObject('TechDraw::DrawViewAnnotation', nom); p.addView(a)
    a.Text = lignes; a.TextSize = taille; a.X = x; a.Y = y
    try: a.Font = police
    except Exception: pass
    return a

def titre(D, p, v, txt, dy=8, taille=4.5):
    a = texte(D, p, 'Titre_' + v.Name, [txt], 0, 0, taille)
    a.TextStyle = 'Bold'
    return a
