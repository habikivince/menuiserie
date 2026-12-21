# -*- coding: utf-8 -*-
"""
Export + vérification des livrables du banc : STEP (assemblage et pièces), nomenclature / liste de débit (CSV), liste des
paramètres avec leur statut (CSV), et contrôle par ré-import. Exécution : freecadcmd (execute_code_headless).
Écrit uniquement dans Banc_Ishitani/STEP/, Banc_Ishitani_nomenclature.csv, Banc_Ishitani_parametres.csv,
controles_banc_export.json (sorties de CE script ; les régénérations sont tracées).
"""
import os, json, csv, itertools
import FreeCAD as App
import Part

BASE = '/home/vincent/Menuiserie/Banc_Ishitani'
exec(open(BASE + '/outils/generer_banc.py', encoding='utf-8').read())

OUT = {'avertissements': []}
DENS = 5.8e-7        # kg/mm3 : merisier / cerisier (0,58 g/cm3, bois sec)
NOMS = {'B01': 'B01_assise', 'B02': 'B02_pied_gauche', 'B03': 'B03_pied_droit', 'B04': 'B04_traverse'}


def safe_path(p):
    if os.path.exists(p):
        OUT['avertissements'].append('régénéré (sortie de ce script) : ' + os.path.basename(p))
    return p


doc = build('livraison_banc')
sh = part_shapes(doc)
ref = {k: {'volume': s.Volume, 'bbox': [s.BoundBox.XLength, s.BoundBox.YLength, s.BoundBox.ZLength]} for k, (p, s) in sh.items()}
tot_v = sum(s.Volume for (_, s) in sh.values())
bb = Part.makeCompound([s for (_, s) in sh.values()]).BoundBox
asm_ref = {'volume_total': tot_v, 'bbox': [bb.XLength, bb.YLength, bb.ZLength], 'n': len(sh)}

# ---------- 1. STEP assemblage (un solide par pièce, nommé, en coordonnées d'assemblage)
os.makedirs(BASE + '/STEP/pieces', exist_ok=True)
import Import
tmp = App.newDocument('tmp_export_asm')
objs = []
for rep, (p, s) in sorted(sh.items()):
    f = tmp.addObject('Part::Feature', NOMS[rep]); f.Label = NOMS[rep]; f.Shape = s
    objs.append(f)
tmp.recompute()
asm_path = safe_path(BASE + '/STEP/Banc_Ishitani_assemblage.step')
Import.export(objs, asm_path)
App.closeDocument(tmp.Name)
OUT['step_assemblage'] = {'fichier': asm_path, 'octets': os.path.getsize(asm_path)}

# ---------- 2. STEP des pièces (repère du banc : les pièces sont déjà à leur place ; B03 est une pièce distincte)
OUT['step_pieces'] = {}
for rep, (p, s) in sorted(sh.items()):
    path = safe_path('%s/STEP/pieces/%s.step' % (BASE, NOMS[rep]))
    fin = [c for c in p.Group if c.Label.endswith('(forme)')][-1]
    fin.Shape.copy().exportStep(path)
    OUT['step_pieces'][rep] = {'fichier': path, 'octets': os.path.getsize(path)}

# ---------- 3. nomenclature + débit (séparateur « ; », UTF-8 avec BOM)
L, W, H, T, Tp = [getp(doc, a) for a in ('L_banc', 'W_banc', 'H_banc', 'e_assise', 'e_pied')]
ht, et, lt = getp(doc, 'h_trav'), getp(doc, 'e_trav'), getp(doc, 'l_tenon')
BRUT = {'B01': (L + 40, W + 10, T + 6, "plateau (1 ou 2 planches collées), 20 mm de réserve en longueur"),
        'B02': (H + 20, W + 10, Tp + 6, "2 planches collées (largeur ~ W/2 chacune), dégauchi-raboté"),
        'B03': (H + 20, W + 10, Tp + 6, "2 planches collées (largeur ~ W/2 chacune), dégauchi-raboté"),
        'B04': (L - 2 * Tp + 2 * lt + 20, ht + 6, et + 4, "1 planche")}
lignes = []
tot_m = 0.0
fmtn = lambda x: ('%.1f' % x).replace('.', ',')
for rep, des, qte, mat, rem in ELEMENTS:
    s = sh[rep][1]
    v = s.Volume
    m = v * DENS
    tot_m += m * qte
    b = s.BoundBox
    br = BRUT[rep]
    lignes.append([rep, des, qte, mat,
                   '%s x %s x %s' % (fmtn(b.XLength), fmtn(b.YLength), fmtn(b.ZLength)),
                   '%s x %s x %s' % (fmtn(br[0]), fmtn(br[1]), fmtn(br[2])), br[3],
                   '%.0f' % (v / 1000.0), '%.3f' % m, rem])
path = safe_path(BASE + '/Banc_Ishitani_nomenclature.csv')
with open(path, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f, delimiter=';')
    w.writerow(['Repère', 'Désignation', 'Qté', 'Essence', 'Encombrement fini L x l x ép (mm) [ESTIMÉ ±15 %]',
                'Brut conseillé (mm)', 'Remarque brut', 'Volume fini (cm3)', 'Masse unitaire (kg)', 'Remarque'])
    w.writerows(lignes)
    w.writerow([])
    w.writerow(['', 'Masse totale approx. (merisier 0,58 g/cm3, bois sec)', '', '', '', '', '', '', '%.2f' % tot_m, ''])
OUT['nomenclature'] = path
OUT['masse_totale_kg'] = round(tot_m, 2)

# ---------- 4. paramètres et statut (pour recaler le modèle sur une cote réelle)
path = safe_path(BASE + '/Banc_Ishitani_parametres.csv')
pm = doc.getObject('Params')
with open(path, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f, delimiter=';')
    w.writerow(['Alias (feuille Params)', 'Valeur', 'Statut / description'])
    for alias, val, desc in PARAMS:
        w.writerow([alias, ('%.4g' % getp(doc, alias)).replace('.', ','), desc])
OUT['parametres'] = path

# ---------- 5. VÉRIFICATION par ré-import
s = Part.read(asm_path)
bb2 = s.BoundBox
dv = abs(s.Volume - asm_ref['volume_total']) / asm_ref['volume_total'] * 100
db = max(abs(x - y) for x, y in zip([bb2.XLength, bb2.YLength, bb2.ZLength], asm_ref['bbox']))
OUT['verif_step_assemblage'] = {'solides': len(s.Solids), 'attendu': asm_ref['n'], 'volume_STEP': round(s.Volume, 1),
                                'volume_modele': round(asm_ref['volume_total'], 1), 'ecart_volume_pct': round(dv, 5),
                                'ecart_bbox_max_mm': round(db, 5), 'valide': s.isValid()}
OUT['verif_pieces'] = {}
for rep in sorted(NOMS):
    p_ = '%s/STEP/pieces/%s.step' % (BASE, NOMS[rep])
    s = Part.read(p_)
    r = ref[rep]
    b = s.BoundBox
    OUT['verif_pieces'][rep] = {'solides': len(s.Solids), 'valide': s.isValid(),
                                'ecart_volume_pct': round(abs(s.Volume - r['volume']) / r['volume'] * 100, 6),
                                'ecart_bbox_max_mm': round(max(abs(x - y) for x, y in zip([b.XLength, b.YLength, b.ZLength], r['bbox'])), 6)}
jp = BASE + '/controles_banc_export.json'
json.dump(OUT, open(jp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps(OUT, ensure_ascii=False, indent=1))
