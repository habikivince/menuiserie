# -*- coding: utf-8 -*-
"""Test de parametrisation : modifie des parametres de la feuille Params dans une copie en memoire du modele,
recalcule et ecrit les boites englobantes monde (JSON) pour comparaison avec le spec (heavycnc_spec.py).
Le fichier .FCStd n'est PAS modifie (aucun enregistrement)."""
import os, sys, json, time
import FreeCAD as App

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.abspath(os.path.join(HERE, ".."))
SCENARIOS = {
    "defaut": {},
    "Pos_X_900": {"Pos_X": 900},
    "Pos_Y_300": {"Pos_Y": 300},
    "Pos_Z_0": {"Pos_Z": 0},
    "H_pied_900": {"H_pied": 900},
    "L_cadre_1800": {"L_cadre": 1800},
    "combine": {"Pos_X": 100, "Pos_Y": 1000, "Pos_Z": 200, "H_pied": 1100},
}


def run(path=None, out=None):
    path = path or os.path.join(BASE, "HeavyCNC_TopsCNC.FCStd")
    out = out or os.path.join(BASE, "_analyse", "test_param_heavycnc.json")
    doc = App.openDocument(path)
    sh = doc.getObject("Params")
    cells = {}
    for i in range(2, 200):
        a = sh.getContents("A%d" % i)
        if not a:
            break
        cells[a.lstrip("'")] = "B%d" % i
    res = {}
    for name, over in SCENARIOS.items():
        old = {}
        for k, v in over.items():
            old[k] = sh.getContents(cells[k])
            sh.set(cells[k], str(v))
        t0 = time.time()
        doc.recompute()
        d = {}
        for o in doc.Objects:
            if o.Name.startswith("M_"):
                s = o.Shape.copy()
                s.Placement = o.getGlobalPlacement()
                bb = s.BoundBox
                d[o.Name[2:]] = [round(v, 3) for v in (bb.XMin, bb.YMin, bb.ZMin, bb.XMax, bb.YMax, bb.ZMax)] + [round(s.Volume, 1)]
        bad = [o.Name for o in doc.Objects if "Invalid" in o.State]
        res[name] = dict(over=over, bbox=d, invalides=bad, dt=round(time.time() - t0, 1))
        print(name, "recompute %.1fs" % (time.time() - t0), "invalides:", bad[:5])
        for k, v in old.items():
            sh.set(cells[k], v)
    doc.recompute()
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=0)
    App.closeDocument(doc.Name)
    return res
