# -*- coding: utf-8 -*-
"""Finalisation GUI du modele HeavyCNC : couleurs par matiere, masquage des objets auxiliaires
(sections, corps/outils des coupes), MDF masque par defaut, vue isometrique, enregistrement.
A executer DANS FreeCAD (GUI) : exec(open('.../_generateur/heavycnc_gui.py').read())"""
import os, sys
import FreeCAD as App
import FreeCADGui as Gui

HERE = "/home/vincent/Menuiserie/TopsCNC/_generateur"
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import heavycnc_spec as S


def finalize(path, save=True, hide_mdf=True):
    name = os.path.splitext(os.path.basename(path))[0]
    doc = App.listDocuments().get(name) or App.openDocument(path)
    gdoc = Gui.getDocument(doc.Name)
    comps = {c["id"]: c for c in S.build()}
    n_col = n_hid = 0
    for o in doc.Objects:
        vo = getattr(o, "ViewObject", None)
        if vo is None:
            continue
        nm = o.Name
        if o.TypeId in ("App::Part", "App::DocumentObjectGroup"):
            vo.Visibility = True          # un document cree en headless les ouvre masques
        elif nm.startswith("M_"):
            cid = nm[2:]
            mat = comps[cid]["mat"] if cid in comps else "imprime"
            r, g, b = S.COLORS.get(mat, (0.7, 0.7, 0.7))
            vo.ShapeColor = (r, g, b)
            vo.DisplayMode = "Shaded"     # sans aretes : les profiles a fentes noircissent la vue
            if mat == "MDF":
                vo.Transparency = 0
            vo.Visibility = not (hide_mdf and cid == "MDF")
            n_col += 1
        elif nm[:2] in ("S_", "B_", "T_"):
            vo.Visibility = False
            n_hid += 1
    Gui.ActiveDocument = gdoc
    try:
        v = gdoc.ActiveView
        v.viewIsometric()
        v.fitAll()
    except Exception as e:
        print("vue :", e)
    if save:
        doc.save()
    print("couleurs : %d objets, masques : %d, doc = %s" % (n_col, n_hid, doc.Name))
    return doc


if "HC_PATH" in globals():
    finalize(HC_PATH)
