# -*- coding: utf-8 -*-
"""Construit les maillages (trimesh) de l'assemblage depuis heavycnc_spec (apercus / plans / controles)."""
import os, sys, numpy as np, trimesh
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import heavycnc_spec as S

HERE = os.path.dirname(os.path.abspath(__file__))
STLD = os.path.join(HERE, "stl") if os.path.isdir(os.path.join(HERE, "stl")) else os.path.join(HERE, "..", "STL_createforcuriosity")

def _T(R, t):
    M = np.eye(4); M[:3, :3] = np.array(R, float); M[:3, 3] = t
    return M

SECTIONS_JSON = os.path.join(HERE, "..", "_profils", "sections", "sections_points.json")
_SEC_PTS = None


def section_rings(key):
    """Contours de la section reelle (liste de boucles [(x, y)...], la premiere = exterieur) ou None si absente."""
    global _SEC_PTS
    if _SEC_PTS is None:
        import json as _j
        _SEC_PTS = _j.load(open(SECTIONS_JSON)) if os.path.exists(SECTIONS_JSON) else {}
    return _SEC_PTS.get(key)


def section_polygon(key):
    """shapely Polygon de la section reelle (trous compris) ou None."""
    r = section_rings(key)
    if not r:
        return None
    from shapely.geometry import Polygon as _Pg
    from shapely.ops import unary_union as _uu
    outer = max(r, key=lambda w: _Pg(w).area)
    holes = [w for w in r if w is not outer]
    return _Pg(outer, holes).buffer(0)

_stl_cache = {}
_prof_cache = {}
def stl_mesh(name):
    if name not in _stl_cache:
        _stl_cache[name] = trimesh.load(os.path.join(STLD, name + ".stl"), force="mesh")
    return _stl_cache[name].copy()

def comp_mesh(c, P, simple_holes=True):
    k = c["kind"]
    t = [S.ev(e, P) for e in c["t"]]
    if k == "prof":
        w, h = S.SECTIONS[c["sect"]]; L = S.ev(c["L"], P)
        poly = _prof_cache.setdefault(c["sect"], section_polygon(c["sect"]))
        if poly is not None:   # section reelle extrudee
            m = trimesh.creation.extrude_polygon(poly.simplify(0.05), L)
        else:
            m = trimesh.creation.box(extents=(w, h, L)); m.apply_translation((0, 0, L / 2))
        m.apply_transform(_T(c["R"], t)); return m
    if k == "box":
        d = [S.ev(e, P) for e in c["dims"]]
        m = trimesh.creation.box(extents=d); m.apply_translation([d[i] / 2 for i in range(3)])
        m.apply_translation(t); return m
    if k == "hbox":
        d = [S.ev(e, P) for e in c["dims"]]
        m = trimesh.creation.box(extents=d); m.apply_translation([d[i] / 2 for i in range(3)])
        m.apply_translation(t)
        # alesage : on le represente par un cylindre retire si possible
        try:
            ax = c["hole_axis"]; a, b = [S.ev(e, P) for e in c["hole_c"]]; D = S.ev(c["hole_D"], P)
            if ax == "y":
                cy = trimesh.creation.cylinder(radius=D / 2, height=d[1] + 2, sections=32)
                cy.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, (1, 0, 0)))
                cy.apply_translation((a, t[1] + d[1] / 2, b))
            else:
                cy = trimesh.creation.cylinder(radius=D / 2, height=d[2] + 2, sections=32)
                cy.apply_translation((a, b, t[2] + d[2] / 2))
            m = m.difference(cy, engine="manifold")
        except Exception:
            pass
        return m
    if k == "cyl":
        D = S.ev(c["D"], P); L = S.ev(c["L"], P)
        m = trimesh.creation.cylinder(radius=D / 2, height=L, sections=24); m.apply_translation((0, 0, L / 2))
        if c.get("Di"):
            Di = S.ev(c["Di"], P)
            ci = trimesh.creation.cylinder(radius=Di / 2, height=L + 2, sections=24); ci.apply_translation((0, 0, L / 2))
            try:
                m = m.difference(ci, engine="manifold")
            except Exception:
                pass
        m.apply_transform(_T(c["R"], t)); return m
    if k == "carriage":
        bmin, bd, cmin, cd = S.carriage_geom(c, P)
        m = trimesh.creation.box(extents=bd); m.apply_translation([bmin[i] + bd[i] / 2 for i in range(3)])
        try:
            ch = trimesh.creation.box(extents=cd); ch.apply_translation([cmin[i] + cd[i] / 2 for i in range(3)])
            m = m.difference(ch, engine="manifold")
        except Exception:
            pass
        return m
    if k == "stl":
        m = stl_mesh(c["stl"]); m.apply_transform(_T(c["R"], t)); return m
    raise ValueError(k)

def row_meshes(P, x0=0, y0=-450, pitch=260, cols=8):
    out = []
    for i, (name, lab, note) in enumerate(S.STL_NONPLACEES):
        m = stl_mesh(name); b = m.bounds
        gx = x0 + pitch * (i % cols); gy = y0 - pitch * (i // cols)
        m.apply_translation((gx - b[0][0], gy - b[0][1], -b[0][2]))
        out.append(("ROW_" + name, "imprime", m))
    return out

def assembly(over=None, with_row=True, exclude=()):
    P = S.eval_params(over); C = S.build()
    out = []
    for c in C:
        if c["id"] in exclude: continue
        out.append((c["id"], c["mat"], comp_mesh(c, P), c))
    if with_row:
        for i, mat, m in row_meshes(P):
            out.append((i, mat, m, None))
    return P, out

def to_objs(items, mats=None):
    objs, cols = [], []
    for k, (i, mat, m, c) in enumerate(items):
        if mats and mat not in mats: continue
        objs.append((i, i, np.array(m.vertices, float), np.array(m.faces)))
        cols.append(S.COLORS.get(mat, (0.7, 0.7, 0.7)))
    return objs, cols
