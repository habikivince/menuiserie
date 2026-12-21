# -*- coding: utf-8 -*-
"""Contrôles géométriques du banc (headless). Écrit controles_banc.json dans le dossier du banc (sortie propre à ce script).
Chaque contrôle compare une valeur MESURÉE sur le modèle à une valeur ANALYTIQUE calculée à partir des paramètres."""
import os, json, itertools, math
import FreeCAD as App
import Part
from FreeCAD import Vector

BASE = '/home/vincent/Menuiserie/Banc_Ishitani'
exec(open(BASE + '/outils/generer_banc.py', encoding='utf-8').read())
THR = 0.5            # mm3 : seuil d'interférence
OUT = {}


def shapes(doc):
    return {k: s for k, (p, s) in part_shapes(doc).items()}


def analytique(doc):
    g = lambda a: getp(doc, a)
    L, W, H, T, Tp = g('L_banc'), g('W_banc'), g('H_banc'), g('e_assise'), g('e_pied')
    R, s, f = g('R_arc'), g('fleche_arc'), g('pied_plat')
    seg = R * R * math.acos((R - s) / R) - (R - s) * math.sqrt(2 * R * s - s * s)
    mort = g('l_tenon') * g('ep_tenon') * g('h_tenon')
    n, p = int(round(g('n_queues'))), g('p_queue')
    pin_tot = (n + 1) * (g('pin_haut') + g('pin_bas')) / 2.0      # largeur cumulée des n+1 broches identiques (valeur moyenne)
    m = g('marge_onglet')
    lam = g('onglet_a_la_queue')
    a_, b_ = (g('pin_max') - g('pin_bas')) / 2.0, (g('pin_max') - g('pin_haut')) / 2.0     # décalage du flanc de la broche de rive (bas / haut)
    zone = Tp * T * W
    # bois du pied dans la zone = tout sauf broches et zones d'onglet, + moitié-pied de chaque zone d'onglet ;
    # zone d'onglet = marge (Tp*T*m, moitié au pied) + prolongement jusqu'au flanc (trapèze de largeur a_ -> b_ sur la hauteur T,
    # dont le pied garde le triangle inférieur-extérieur : intégrale de d(u)*(1-u/T) = T*(2a+b)/6).
    leg_zone = zone - T * Tp * pin_tot - Tp * T * m - lam * Tp * T * (a_ + 2 * b_) / 3.0
    vol_assise = L * W * T - 2 * leg_zone
    vol_pied = Tp * W * (H - T) + leg_zone - Tp * seg - mort
    vol_trav = g('L_trav') * g('e_trav') * g('h_trav') + 2 * g('l_tenon') * g('ep_tenon') * g('h_tenon')
    return {'B01': vol_assise, 'B02': vol_pied, 'B03': vol_pied, 'B04': vol_trav, 'segment_arc_mm2': seg}


def run(doc, tag):
    sh = shapes(doc)
    r = {}
    r['validite'] = {k: {'valide': s.isValid(), 'solides': len(s.Solids), 'volume_mm3': round(s.Volume, 1)} for k, s in sh.items()}
    ana = analytique(doc)
    r['volumes_vs_analytique'] = {k: {'mesure': round(sh[k].Volume, 1), 'analytique': round(ana[k], 1),
                                      'ecart_mm3': round(sh[k].Volume - ana[k], 2)} for k in ('B01', 'B02', 'B03', 'B04')}
    # interférences : assemblage sans chevauchement
    bad = []
    for a, b in itertools.combinations(sorted(sh), 2):
        if not sh[a].BoundBox.intersect(sh[b].BoundBox):
            continue
        v = sh[a].common(sh[b]).Volume
        if v > THR:
            bad.append((a, b, round(v, 2)))
    r['interferences_mm3'] = bad
    # assemblage fermé : assise + pieds = volume de la boîte moins évidements (aucun vide dans la zone d'angle)
    g = lambda a: getp(doc, a)
    L, W, H, T, Tp = g('L_banc'), g('W_banc'), g('H_banc'), g('e_assise'), g('e_pied')
    att = L * W * T + 2 * Tp * W * (H - T) - 2 * Tp * ana['segment_arc_mm2'] - 2 * g('l_tenon') * g('ep_tenon') * g('h_tenon')
    som = sh['B01'].Volume + sh['B02'].Volume + sh['B03'].Volume
    r['assise_pieds_sans_vide'] = {'somme_volumes': round(som, 1), 'attendu_boite_moins_evidements': round(att, 1),
                                   'ecart_mm3': round(som - att, 2)}
    # une seule pièce après fusion de tout (tout se touche)
    fu = sh['B01'].fuse([sh['B02'], sh['B03'], sh['B04']])
    r['fusion_totale'] = {'solides': len(fu.Solids), 'volume': round(fu.Volume, 1),
                          'somme_volumes_pieces': round(sum(s.Volume for s in sh.values()), 1)}
    # verrouillage vertical des queues : décaler le pied gauche de -1 mm (vers le bas) -> interférence avec l'assise ?
    pg = sh['B02'].copy(); pg.translate(Vector(0, 0, -1.0))
    r['verrouillage_vertical_queues'] = {'interference_si_pied_descend_1mm_mm3': round(pg.common(sh['B01']).Volume, 1),
                                         'sens_queues': g('sens_queues'),
                                         'verrouille': pg.common(sh['B01']).Volume > THR}
    # broches de l'assise : bouts d'about sur les faces extérieures des pieds (plans x = 0 et x = L) ; elles doivent être
    # toutes identiques, la broche de rive touchant la marge d'onglet là où elle est la plus large
    nb = int(round(g('n_queues'))) + 1
    ph, pb, mm_ = g('pin_haut'), g('pin_bas'), g('marge_onglet')
    aire = T * (ph + pb) / 2.0
    res = {}
    for nom_c, xc in (('gauche', 0.0), ('droite', L)):
        fs_ = [f for f in sh['B01'].Faces if abs(f.BoundBox.XMin - xc) < 1e-6 and abs(f.BoundBox.XMax - xc) < 1e-6]
        fs_.sort(key=lambda f: f.BoundBox.YMin)
        res[nom_c] = {'nombre': len(fs_), 'attendu': nb,
                      'ecart_max_aire_mm2': round(max([abs(f.Area - aire) for f in fs_] or [0.0]), 6),
                      'aire_attendue_mm2': round(aire, 4),
                      'y_min_premiere_mm': round(fs_[0].BoundBox.YMin, 4) if fs_ else None,
                      'y_max_derniere_mm': round(fs_[-1].BoundBox.YMax, 4) if fs_ else None,
                      'marge_attendue_mm': round(mm_, 4), 'W_moins_marge_mm': round(W - mm_, 4),
                      'prolongement_onglet_max_attendu_mm': round(g('onglet_a_la_queue') * abs(ph - pb) / 2.0, 4)}
    r['broches_identiques'] = res
    # onglet jusqu'à la queue (correction du 29/10/2026) : dans la zone de prolongement de l'onglet (de la face avant / arrière jusqu'à
    # y = marge + prolongement max), le pied ne doit avoir AUCUN bois du côté extérieur-supérieur de la diagonale (plus de languette).
    lam = g('onglet_a_la_queue')
    ext = mm_ + max(abs(g('pin_max') - g('pin_bas')), abs(g('pin_max') - g('pin_haut'))) / 2.0
    zz = H - T

    def prisme(pts_xz, y0, y1):
        w = Part.makePolygon([Vector(x, y0, z) for (x, z) in pts_xz] + [Vector(pts_xz[0][0], y0, pts_xz[0][1])])
        return Part.Face(w).extrude(Vector(0, y1 - y0, 0))
    tri_g = [(Tp, zz), (Tp, H), (0.0, H)]                      # côté extérieur-supérieur de la diagonale, pied gauche
    tri_d = [(L - Tp, zz), (L - Tp, H), (L, H)]               # idem pied droit
    reste = {}
    for nom_p, rep_, tri in (('gauche', 'B02', tri_g), ('droit', 'B03', tri_d)):
        v = 0.0
        for (y0, y1) in ((0.0, ext), (W - ext, W)):
            v += sh[rep_].common(prisme(tri, y0, y1)).Volume
        reste[nom_p] = round(v, 3)
    r['onglet_jusqu_a_la_queue'] = {'onglet_a_la_queue': lam, 'bois_du_pied_au_dela_de_la_diagonale_mm3': reste,
                                    'attendu': 'aucun (0) si onglet_a_la_queue = 1 ; languette de bois du pied si 0'}
    # encombrement
    bb = Part.makeCompound(list(sh.values())).BoundBox
    r['encombrement'] = {'X': round(bb.XLength, 3), 'Y': round(bb.YLength, 3), 'Z': round(bb.ZLength, 3)}
    # jeux de la traverse : tenon dans mortaise, dessus de traverse contre dessous d'assise
    trav = sh['B04']
    r['traverse'] = {'dessus_z': round(trav.BoundBox.ZMax, 3), 'dessous_assise_z': round(H - T, 3),
                     'distance_au_dessous_assise': round(trav.distToShape(sh['B01'])[0], 4),
                     'distance_tenon_pied_G': round(trav.distToShape(sh['B02'])[0], 4),
                     'retrait_avant_mm': round(trav.BoundBox.YMin, 3)}
    return r


# ---- cas nominal
doc = build('controle_banc')
OUT['nominal'] = run(doc, 'nominal')

# ---- cas paramétrique : longueur 1500, hauteur 450, assise 30 (le modèle doit rester valide, sans interférence)
doc2 = build('controle_banc_2')
set_param(doc2, 'L_banc', 1500.0)
set_param(doc2, 'H_banc', 450.0)
set_param(doc2, 'e_assise', 30.0)
OUT['parametrique_1500_450_30'] = run(doc2, 'param')

# ---- cas sens_queues = -1 (marques larges en haut, aspect de la vidéo)
doc3 = build('controle_banc_3')
set_param(doc3, 'sens_queues', -1.0)
OUT['sens_queues_moins1'] = run(doc3, 'sens-1')

# ---- cas 6 queues (7 broches identiques)
doc4 = build('controle_banc_4', overrides={'n_queues': 6.0})
OUT['six_queues'] = run(doc4, 'n6')

# ---- onglet_a_la_queue = 0 : doit redonner EXACTEMENT la version précédente (archivée en v3), avec sa languette de bois
doc5 = build('controle_banc_5', overrides={'onglet_a_la_queue': 0.0})
OUT['ancienne_version_onglet_a_la_queue_0'] = run(doc5, 'lam0')
REF_V3 = {'B01': 10781568.0, 'B02': 3304231.8, 'B03': 3304231.8, 'B04': 2572776.0}      # volumes de la version précédente (controles_banc.json du 29/10 11:48)
OUT['ancienne_version_onglet_a_la_queue_0']['comparaison_v3'] = {
    k: {'v3': REF_V3[k], 'maintenant': round(v['volume_mm3'], 1), 'ecart_mm3': round(v['volume_mm3'] - REF_V3[k], 2)}
    for k, v in OUT['ancienne_version_onglet_a_la_queue_0']['validite'].items()}


def ok(r):
    v = all(x['valide'] and x['solides'] == 1 for x in r['validite'].values())
    i = not r['interferences_mm3']
    vol = all(abs(x['ecart_mm3']) < 1.0 for x in r['volumes_vs_analytique'].values())
    sv = abs(r['assise_pieds_sans_vide']['ecart_mm3']) < 1.0
    fu = r['fusion_totale']['solides'] == 1
    og = (r['onglet_jusqu_a_la_queue']['onglet_a_la_queue'] < 0.5 or
          all(v < 0.5 for v in r['onglet_jusqu_a_la_queue']['bois_du_pied_au_dela_de_la_diagonale_mm3'].values()))
    bi = all(x['nombre'] == x['attendu'] and x['ecart_max_aire_mm2'] < 0.01
             and abs(x['y_min_premiere_mm'] - x['marge_attendue_mm']) < 1e-3
             and abs(x['y_max_derniere_mm'] - x['W_moins_marge_mm']) < 1e-3 for x in r['broches_identiques'].values())
    return {'valide': v, 'sans_interference': i, 'volumes_ok': vol, 'zone_angle_sans_vide': sv, 'fusion_1_solide': fu,
            'broches_identiques_contre_onglets': bi, 'onglet_jusqu_a_la_queue_sans_languette': og}

OUT['synthese'] = {k: ok(v) for k, v in OUT.items() if k != 'synthese'}
OUT['synthese']['ancienne_version_onglet_a_la_queue_0']['identique_a_v3_au_mm3'] = all(
    abs(x['ecart_mm3']) < 0.5 for x in OUT['ancienne_version_onglet_a_la_queue_0']['comparaison_v3'].values())
OUT['synthese']['ancienne_version_onglet_a_la_queue_0']['languette_presente_attendue'] = all(
    v > 1.0 for v in OUT['ancienne_version_onglet_a_la_queue_0']['onglet_jusqu_a_la_queue']['bois_du_pied_au_dela_de_la_diagonale_mm3'].values())
json.dump(OUT, open(BASE + '/controles_banc.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps(OUT, ensure_ascii=False, indent=1))
