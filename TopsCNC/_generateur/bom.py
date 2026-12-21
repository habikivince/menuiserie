# -*- coding: utf-8 -*-
"""Nomenclature et tableau des parametres (CSV) depuis le spec (+ volumes du rapport FreeCAD)."""
import csv, json, sys, os
from collections import OrderedDict, defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import heavycnc_spec as S

STAT = {"SOURCE": "SOURCE", "STL": "MESURÉ (STL)", "CATALOGUE": "DONNÉE (catalogue)", "ESTIME": "ESTIMÉ", "INTERPRETE": "INTERPRÉTÉ",
        "HYPOTHESE": "HYPOTHÈSE", "CALCULE": "CALCULÉ", "PARAMETRE": "PARAMÈTRE"}

# quantites de la liste de composants createforcuriosity (captures + page)
LIST_PROF = {("6060", 1000): 4, ("3030", 1500): 4, ("3060", 1620): 6, ("3030", 1620): 5, ("6060", 1620): 2, ("3060", 240): 2,
             ("3060", 325): 4, ("30120", 450): 1}
LIST_RAIL = {1500: 6, 450: 2}
# quantites des pieces imprimees (page « composants » createforcuriosity ; « / » = non chiffre par l'auteur)
LIST_STL = {"drag_chain_rail_holder_claps": 7, "drag_chain_rail_holder_X": 3, "drag_chain_rail_holder_Y": 4, "dragchain": "variable",
            "dragchain_claps": "variable", "Dragchain_connector_X_to_Z": 1, "dragchain_support_x_to_y": 1, "End_bearing_holder_5mm_X": 1,
            "End_bearing_holder_6mm_Y": 2, "End_bearing_holder_part2": 3, "End_dragchain_female": 2, "End_dragchain_male": 2,
            "End_Z_bearing_holder_part1": 1, "End_Z_bearing_holder_part2": 1, "Nema23_cover_part1": 4, "Nema23_cover_part2": 4,
            "Nema23_Holder_Bearing_Spacer": 4, "Nema23_spacer_if_needed": "variable", "WheelFoot": 4, "X_kart_to_ZAxis_connector": 2,
            "XY_Nema23_holder_part1": 3, "XY_Nema23_holder_part2": 3, "Y_kart": 2, "Z_kart": 1, "Z_Nema23_holder_part1": 1,
            "Z_Nema23_holder_part2": 1, "Z_Nema23_holder_part3": 1, "ZKart_end_dragchain": 1}


def fm(v):
    v = float(v)
    return str(int(round(v))) if abs(v - round(v)) < 1e-6 else ("%.2f" % v).rstrip("0").rstrip(".")


def _clipn(notes, n):
    """garde des notes entieres (separees par '; ') dans n caracteres"""
    out = ""
    for t in notes:
        t = t.strip()
        if len(out) + len(t) + 2 > n:
            out += " …" if out else ""
            break
        out = out + ("; " if out else "") + t
    return out


def bom_rows(P, comps, rep=None):
    rows = []   # (rep_groupe, designation, matiere, dimensions, q_modele, q_liste, statut, ref/source, remarque, ids)
    # --- profiles
    g = OrderedDict()
    for c in comps:
        if c["kind"] == "prof":
            g.setdefault((c["sect"], S.ev(c["L"], P)), []).append(c)
    for (sect, L), cs in sorted(g.items(), key=lambda kv: (kv[0][0], -kv[0][1])):
        ql = LIST_PROF.get((sect, round(L)))
        rows.append(("Profilés", "Profilé alu %s fente 6" % sect, "Aluminium", "%s x %s" % (sect, fm(L)), len(cs), ql if ql is not None else "",
                     "SOURCE", "liste de composants", "section réelle : " + S.SECTION_REF.get(sect, "?") + " ; " + _clipn(sorted({c["note"] for c in cs if c["note"]}), 110),
                     " ".join(c["id"] for c in cs)))
    # --- rails
    rails = defaultdict(list)
    for c in comps:
        if c["id"].startswith("RAIL"):
            rails[round(S.ev(c["dims"][1], P) if c["id"].startswith("RAILY") else (S.ev(c["dims"][0], P) if c["id"].startswith("RAILX") else S.ev(c["dims"][2], P)))].append(c["id"])
    for L, ids in sorted(rails.items(), reverse=True):
        rows.append(("Guidage", "Rail HIWIN HGR20", "Acier", "HGR20 x %d" % L, len(ids), LIST_RAIL.get(L, ""), "SOURCE", "liste de composants", "", " ".join(ids)))
    cs = [c for c in comps if c["kind"] == "carriage"]
    rows.append(("Guidage", "Patin HIWIN HGH20CA", "Acier", "44 x 77,5 x 30", len(cs), 16, "SOURCE", "liste ; cotes catalogue HIWIN", "canal de rail découpé (jeu 0,2)", " ".join(c["id"] for c in cs)))
    # --- vis, ecrous, moteurs
    vis = defaultdict(list)
    for c in comps:
        if c["id"].startswith("VIS"):
            vis[round(S.ev(c["L"], P))].append(c["id"])
    for L, ids in sorted(vis.items(), reverse=True):
        rows.append(("Entraînement", "Vis à billes SFU1605", "Acier", "Ø16 x %d" % L, len(ids), {1500: 3, 450: 1}.get(L, ""), "SOURCE", "liste de composants", "début/fin ESTIMÉS", " ".join(ids)))
    ec = [c for c in comps if c["id"].startswith("EC")]
    rows.append(("Entraînement", "Écrou SFU1605 / boîtier DSG16H (simplifié)", "Acier", "boîtier 52x40x40 (Y) ; tube Ø28x40 (X, Z)", len(ec), "", "ESTIMÉ", "non listé séparément", "dimensions estimées", " ".join(c["id"] for c in ec)))
    mo = [c for c in comps if c["mat"] == "moteur"]
    rows.append(("Entraînement", "Moteur pas à pas NEMA23 4,2 A / 3 Nm", "Moteur", "56,4 x 56,4 x 112 (estimé)", len(mo), 4, "SOURCE", "liste de composants", "moteur X NON modélisé (montage non établi)", " ".join(c["id"] for c in mo)))
    rows.append(("Broche", "Broche 2,2 kW refroidie par eau", "Broche", "Ø80 x %s (estimé)" % fm(P["Br_L"]), 1, 1, "SOURCE", "liste de composants", "dimensions ESTIMÉES", "BROCHE"))
    rows.append(("Broche", "Collier de broche 2 demi-coquilles (hors liste)", "Aluminium", "150 x 105 x 84 (estimé)", 1, "", "ESTIMÉ", "hors liste", "trous M8 du Z_kart", "COLL"))
    rows.append(("Cadre", "Roulette pivotante (volume indicatif, hors liste)", "—", "80 x 80 x %s" % fm(P["H_roue"]), 4, "", "ESTIMÉ", "hors liste", "hauteur déduite du STL WheelFoot", "ROUE_*"))
    rows.append(("Cadre", "Plateau sacrificiel MDF (optionnel, masqué)", "MDF", "1380 x 1500 x %s" % fm(P["MDF_E"]), 1, "", "HYPOTHÈSE", "hors liste", "dimensions non fournies", "MDF"))
    # --- imprimees
    pl = defaultdict(list)
    for c in comps:
        if c["kind"] == "stl":
            pl[c["stl"]].append(c["id"])
    names = sorted(set(list(pl) + [n for n, _, _ in S.STL_NONPLACEES]))
    for n in names:
        v = (rep or {}).get("stl", {}).get(n, {}).get("vol_fc")
        ids = pl.get(n, [])
        rows.append(("Pièces imprimées", n.replace("_", " "), "Plastique (PETG/PLA)", ("%.1f cm³" % (v / 1000.0)) if v else "", len(ids), LIST_STL.get(n, "non listée"),
                     "MESURÉ (STL)" if ids else "NON PLACÉ", "STL createforcuriosity (30 fichiers)",
                     (("placé : " + " ".join(ids) + (" ; + 1 exemplaire en rangée d'exposition (non placé) : " + dict((a, c) for a, b, c in S.STL_NONPLACEES).get(n, "") if any(a == n for a, b, c in S.STL_NONPLACEES) else "")) if ids else dict((a, c) for a, b, c in S.STL_NONPLACEES).get(n, "")), " ".join(ids)))
    for lab, q, st, rem in S.BOM_EXTRA:
        if "modelise (2 BASE_)" in rem:
            continue
        rows.append(("Hors modèle", lab, "", "", 0, q, "SOURCE", "liste de composants", rem, ""))
    return rows


def params_rows(P):
    out = []
    for a, v, u, s, d in S.PARAMS:
        out.append((a, fm(P[a]), "" if v.replace(".", "").replace("-", "").isdigit() else v, u, STAT.get(s, s), d))
    return out


def write_csvs(outdir, P, comps, rep=None):
    rows = bom_rows(P, comps, rep)
    with open(os.path.join(outdir, "HeavyCNC_nomenclature.csv"), "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(["Groupe", "Désignation", "Matière", "Dimensions", "Qté modélisée", "Qté liste source", "Statut", "Source", "Remarques", "Repères"])
        for r in rows:
            w.writerow(r)
    with open(os.path.join(outdir, "HeavyCNC_params.csv"), "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(["Alias", "Valeur", "Formule", "Unité", "Statut", "Description"])
        for r in params_rows(P):
            w.writerow(r)
    return rows
