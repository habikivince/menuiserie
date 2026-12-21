# -*- coding: utf-8 -*-
"""Ecrit le releve sourcé et le rapport (Markdown, francais) + les CSV de la HeavyCNC depuis le spec."""
import sys, os, json
from collections import OrderedDict, Counter
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import heavycnc_spec as S, bom as B

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "out")
INTERF = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "out", "interf.txt")
os.makedirs(OUT, exist_ok=True)
P = S.eval_params(None)
C = S.build()
_REPP = [p for p in (os.path.join(HERE, "rep_fc.json"), os.path.join(HERE, "..", "_analyse", "controle_bbox_heavycnc.json")) if os.path.exists(p)]
REP = json.load(open(_REPP[0]))
fm = B.fm
STAT = B.STAT


def md_table(head, rows):
    out = ["| " + " | ".join(head) + " |", "|" + "|".join(["---"] * len(head)) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(x).replace("|", "/") for x in r) + " |")
    return "\n".join(out)


# ------------------------------------------------------------------ tableaux automatiques
params_tbl = md_table(["Alias", "Valeur", "Unité", "Statut", "Description"],
                      [(a, fm(P[a]), u, STAT.get(s, s), d) for a, v, u, s, d in S.PARAMS])
rows = B.bom_rows(P, C, REP)
bom_prof = md_table(["Désignation", "Dimensions", "Q. modèle", "Q. liste", "Statut"],
                    [(r[1], r[3], r[4], r[5], r[6]) for r in rows if r[0] in ("Profilés", "Guidage", "Entraînement", "Broche")])
bom_stl = md_table(["Pièce imprimée (STL)", "Volume", "Q. liste", "Q. modèle", "État dans le modèle"],
                   [(r[1], r[3], r[5], r[4], ("non placée (rangée d'exposition)" if not r[4] else "placée" + (" (%s sur %s)" % (r[4], r[5]) if isinstance(r[5], int) and r[4] < r[5] else ""))) for r in rows if r[0] == "Pièces imprimées"])
grp = OrderedDict()
for c in C:
    grp.setdefault(c["grp"], []).append(c)
GRP_DESC = {
    "Cadre": "4 pieds 6060×1000, 4 traverses 3030×1500, 2 traverses hautes 3060×1620 à plat, 5 lattes 3030×1620, 4 semelles WheelFoot et 4 roulettes (volumes indicatifs), plateau MDF (masqué)",
    "Axe Y G": "paire de 2 profilés 3060×1620 debout, 2 rails HGR20×1500 + 4 patins HGH20CA, vis SFU1605×1500 + boîtier d'écrou, Y_kart + DSG16H_to_YAxis_Kart, support moteur XY + couvercle, moteur NEMA23, bride d'about 6 mm",
    "Axe Y D": "idem côté droit",
    "Colonne G": "base 3060×240 à plat + 2 montants 3060×325",
    "Colonne D": "idem côté droit",
    "Axe X": "2 poutres 6060×1620, 2 rails HGR20×1500 + 4 patins, 2 connecteurs X_kart_to_ZAxis, vis SFU1605×1500 + écrou, bride d'about 5 mm",
    "Axe Z": "profilé 30×120×450, 2 rails HGR20×450 + 4 patins, vis SFU1605×450 + écrou, Z_kart + ZKart_end_dragchain, Z_Nema23_holder ×3, entretoise de palier, moteur NEMA23, End_Z_bearing_holder ×2, collier + broche 2,2 kW, fraise illustrative",
}
grp_tbl = md_table(["Groupe FreeCAD", "Composants", "Contenu"], [(g, len(v), GRP_DESC.get(g, "")) for g, v in grp.items()])
stat_count = Counter(c["status"] for c in C)

nstl_pl = len({c["stl"] for c in C if c["kind"] == "stl"})
ninst_pl = sum(1 for c in C if c["kind"] == "stl")
nstl_np = len({n for n, _, _ in S.STL_NONPLACEES} - {c["stl"] for c in C if c["kind"] == "stl"})

try:
    interf = open(INTERF, encoding="utf-8").read().strip()
    interf = "\n".join(l for l in interf.splitlines() if l.startswith("pairs checked") or l.strip()[:1].isdigit())
    interf = interf.replace("pairs checked in", "paires testées en").replace("with volume>20 mm3", "de volume > 20 mm³") + "\n(volumes en mm³ ; ov = recouvrement des boîtes englobantes en mm)"
except Exception:
    interf = "(contrôle non disponible)"

# ------------------------------------------------------------------ RELEVE
releve = f"""# Relevé — HeavyCNC « Heavy Metal » (TopsCNC / Create For Curiosity)

Date : 15/11/2026, mis à jour le 01/12/2026 (sections réelles des profilés). Relevé établi pour la reconstruction paramétrique FreeCAD de la machine.
Repère : X gauche→droite, Y avant (opérateur)→arrière, Z vers le haut, sol à Z = 0, origine au coin avant-gauche de l'empattement.

## 1. Sources et niveau de lecture

| Source | Contenu | Utilisation | Limite |
|---|---|---|---|
| **Vidéo** « TopsCNC HeavyMetal : Ma nouvelle CNC DIY Enorme, Imprimée en 3D », chaîne Create For Curiosity, publiée le 22/06/2021, 16 min 55 s, 1920×1080, 25 i/s (https://www.youtube.com/watch?v=USBe1YniGIM) | architecture de la machine, assemblage, vues de la machine terminée | lecture sur images (29 images clés extraites) pour l'architecture et les positions relatives | **bande son = musique seule** (transcription : « [Musique] » toutes les 25 s) : aucune cote n'est prononcée. Toute cote vient donc de la liste, des STL, du catalogue ou du calcul. |
| **Page « composants »** du design « TopsCNC Heavy Metal » (auteur Topsie, 18/04/2022) https://createforcuriosity.com/fr/designs/topscnc-heavy-metal | liste des profilés, rails, patins, vis, moteurs, plaques, visserie et **quantités des pièces imprimées** ; plastique ≈ 4 kg (≈ 5 kg avec chaînes) | statut **SOURCE** | surface utile / courses **non indiquées** ; licence non indiquée ; STL derrière connexion (fournis par Vincent). |
| **Article** « Présentation de la TopsCNC Heavy Metal » (18/04/2022) https://createforcuriosity.com/fr/articles/topscnc-heavy-metal | — | **NON LU** | la page est interdite aux robots (robots.txt) : je ne l'ai pas contournée. Si l'article donne courses, zone utile ou plans, je ne les ai pas. |
| **30 fichiers STL** de l'auteur (dossier `STL_createforcuriosity`) | géométrie exacte des 30 pièces imprimées | statut **MESURÉ (STL)** : encombrements, trous (entraxes patins 164,5 / 88 / 134,5 mm), plaques, brides | l'assemblage des pièces n'est pas dans les STL : positions déduites des trous et des cotes d'interface. |
| **Catalogue HIWIN série HG** (https://almotion.nl/wp-content/uploads/2020/01/HG_QH_serie.pdf) | patin HGH20CA : H 30, H1 4,6, W 44, L 77,5 ; rail HGR20 : largeur 20, hauteur 17,5 | statut **DONNÉE (catalogue)** | — |

Statuts utilisés : SOURCE (liste de composants), MESURÉ (STL), DONNÉE (catalogue), CALCULÉ (formule de la feuille Params), INTERPRÉTÉ (lu dans les images de la vidéo et cohérent avec les STL), ESTIMÉ (valeur plausible non vérifiée), HYPOTHÈSE (choix de modélisation à confirmer).

## 2. Architecture (INTERPRÉTÉ à partir de la vidéo et des STL)

- **Cadre / table** : 4 pieds 6060×1000, traverses basses 3030×1500, traverses hautes 3060×1620 à plat, 5 lattes 3030×1620 sous le plateau sacrificiel ; semelles imprimées « WheelFoot » ×4 sur roulettes.
- **Axe Y** : deux paires de profilés 3060×1620 debout (entraxe des rails 90 mm), un rail HGR20×1500 sur chaque profilé (2 rails, 4 patins HGH20CA par côté), vis à billes SFU1605×1500 entre les deux profilés, moteur NEMA23 en about avant.
- **Colonnes** : sur chaque chariot Y (pièce imprimée Y_kart), une base 3060×240 à plat portant deux montants 3060×325.
- **Axe X** : deux poutres 6060×1620 (haute et basse) entre les colonnes ; rail HGR20×1500 sur le dessus de la poutre haute et un sous la poutre basse (4 patins), vis SFU1605×1500 dans le vide entre les poutres.
- **Axe Z** : profilé 30×120×450 traversant les deux connecteurs X_kart_to_ZAxis ; 2 rails HGR20×450, 4 patins, vis SFU1605×450 ; Z_kart (imprimé) porte le collier de broche 2,2 kW refroidie par eau.
- **Motorisation** : 4 moteurs NEMA23 4,2 A / 3 Nm + drivers (X, Y gauche, Y droit, Z), Arduino/GRBL, variateur (VFD).

## 3. Cotes principales (valeurs actuelles du modèle)

| Grandeur | Valeur | Statut |
|---|---|---|
| Empattement (axes des pieds) | {fm(P['L_cadre'])} × {fm(P['L_cadre'])} mm | CALCULÉ |
| Encombrement hors tout | 1669 × 1722 × 1937 mm (X −15…1654, Y −68…1654, Z 0…1937) | CALCULÉ |
| Dessus des lattes | {fm(P['Z_table'])} mm | CALCULÉ (roulettes HYPOTHÈSE) |
| Course X (axe broche) | {fm(round(P['X_course']))} mm | CALCULÉ — hypothèse : butées = bout des patins |
| Course Y | {fm(P['Y_course'])} mm | CALCULÉ — idem |
| Course Z | {fm(P['Z_course'])} mm | CALCULÉ — réelle plus faible (supports moteur / palier) |
| Rails | HGR20 ×6 de 1500, ×2 de 450 | SOURCE |
| Patins | HGH20CA ×16 | SOURCE |
| Vis | SFU1605 ×3 de 1500, ×1 de 450 | SOURCE |
| Broche | 2,2 kW Ø80 × {fm(P['Br_L'])} mm | SOURCE (type) / ESTIMÉ (dimensions) |

## 4. Paramètres du modèle (feuille « Params »)

{params_tbl}

## 5. Composants achetés — liste de la source et modèle

{bom_prof}

Hors modèle (SOURCE mais non modélisés) : équerres alu 6060 ×8 et 3030 ×40, plaques perforées 60×120 ×10, 30×90 ×10 et d'angle 90° 120×120 ×4, drivers ×4, variateur de broche, carte Arduino/GRBL + convertisseur PWM 5→10 V, visserie (≈ M5×10 ×100, M5×18 ×400, M5×50 ×20, M6×16 ×50), écrous en T M5 ≈ 500, profilés 6060×145 ×2 (« jonction Y/X », position non établie).

## 6. Pièces imprimées (30 STL) — quantités de la source et modèle

{bom_stl}

Remarques : (a) la liste de la page donne 28 noms ; les STL `DSG16H_to_XKart` et `DSG16H_to_YAxis_Kart` ne figurent pas dans cette liste. (b) Cohérences relevées entre les quantités de la source (déductions INTERPRÉTÉES) : 7 clapets de support de chaîne = 3 supports X + 4 supports Y ; 3 supports moteur XY = 2 moteurs Y + 1 moteur X ; 4 capots / 4 entretoises = 4 moteurs; 3 couvercles de palier = 3 brides d'about (1 en X, 2 en Y).

## 7. Points non établis ou en conflit

1. **Article non lu** (robots.txt) — voir §1.
2. **Courses et zone utile** : non fournies ; valeurs du modèle CALCULÉES avec l'hypothèse « butées = bout des patins ».
3. **Rails Z de 450 mm / support moteur Z** : dans le repère du Z_Nema23_holder_part1, les rails (début à la base du profilé) chevauchent le support moteur sur ≈ 50 mm (≈ 14,8 cm³ par rail). Soit le rail est plus court ou décalé, soit le support est monté autrement : **conflit source / géométrie, non tranché**.
4. **Moteur X** : le montage (3ᵉ jeu XY_Nema23_holder, entretoise, capot) n'est pas établi : non placé. DSG16H_to_XKart (plaque 90×55×18) non placée.
5. **Capots moteur ×4, entretoises de palier ×3 manquantes, couvercles de palier ×3, chaîne porte-câbles complète** : non placés (STL en rangée d'exposition devant la machine).
6. **Hauteur des roulettes** (145 mm) : HYPOTHÈSE déduite de la cote Z = 145 du STL WheelFoot ; boîtes de roulette indicatives.
7. **Entraxe des poutres X (Gap_X = 30 mm)** : INTERPRÉTÉ ; les images donnent ≈ 30 à 45 mm (estimation vidéo ≈ 43–45).
8. **Moteurs NEMA23 (112 mm), broche (Ø80 × 230), collier de broche** : ESTIMÉS ; le collier n'est pas dans la liste.
9. **Profilés** : sections réelles type I fente 6 (Motedis 30x30L / 30x60L / 60x60L, item Profile 6 120x30 light), dans `_profils/` ; la variante exacte (standard / allégée) utilisée par l'auteur n'est pas précisée.
10. **Plateau MDF** 1380×1500×18 : HYPOTHÈSE, masqué par défaut.
11. **Interférences résiduelles** (contrôle sur le modèle final) :

```
{interf}
```

- `RAILZ_1/2 × ZMOT1` (14,8 cm³ chacun, 49,5 mm de hauteur de rail dans le support) : le conflit du point 3.
- `MOTY × NEMAY` (1,3 cm³ = 1 mm de recouvrement) : contact entre la bride moteur (position ESTIMÉE) et le cadre du support moteur XY.
- `COLL × BROCHE` (0,3 cm³) : artefact de facettes (cylindre polygonal de la broche dans l'alésage du collier).
- Aucune autre paire de composants ne se recoupe de plus de 20 mm³.
"""

# ------------------------------------------------------------------ RAPPORT
rapport = f"""# Rapport — modèle FreeCAD paramétrique de la HeavyCNC « Heavy Metal »

Date : 15/11/2026, mis à jour le 01/12/2026 (sections réelles des profilés, fichiers dans `_profils/`). Outils : FreeCAD 1.1.4 sur ta machine, piloté par freecad-mcp à travers Claude Desktop (pont vers l'ordinateur) ; analyse des STL et des images de la vidéo, calculs et plans dans l'espace de travail.

## 1. Livrables (dossier `TopsCNC/`)

| Fichier | Contenu |
|---|---|
| `HeavyCNC_TopsCNC.FCStd` | modèle paramétrique : feuille **Params**, 7 groupes (cadre, axes Y gauche / droit, colonnes gauche / droite, axe X, axe Z), 96 composants (un `App::Part` par composant, avec propriétés Repère / Groupe / Matière / Statut / Référence / Note), 17 pièces imprimées en rangée d'exposition (14 STL non placés + 3 exemplaires supplémentaires), couleurs par matière |
| `HeavyCNC_TopsCNC_assemblage.step` | assemblage complet : 95 solides (volume = somme des volumes du FCStd, 36,8 dm³) |
| `HeavyCNC_TopsCNC_sans_imprimees.step` | profilés, rails, patins, vis, moteurs, broche : 70 solides |
| `HeavyCNC_plans_A3.pdf` | 11 feuilles A3 cotées : ensemble, face, côté + dessus, cadre, axe Y, portique, axe Z, profilés (sections 1:1), planche des 30 pièces imprimées, feuille Params, nomenclature |
| `HeavyCNC_nomenclature.csv`, `HeavyCNC_params.csv` | nomenclature (quantités modèle / liste source, statuts) et paramètres (valeur, formule, statut, description), séparateur « ; », UTF-8 |
| `_analyse/releve_heavycnc.md` | relevé sourcé (sources, statuts, points non établis) |
| `_analyse/controle_bbox_heavycnc.json`, `test_param_heavycnc.json` | contrôles numériques |
| `HeavyCNC_rapport.md` | ce rapport |
| `_apercus/` | 5 captures du modèle FreeCAD (isométrique, face, dessus, côté, gros plan de l'axe Z) ; `_apercus/plans/` : les 11 feuilles de plans en PNG |
| `_generateur/` | scripts de génération (spec, générateur FreeCAD, test de paramétrage, finalisation GUI, plans, nomenclature, relevé) et `LISEZMOI_generateur.md` |

## 2. Ce qui est modélisé

{grp_tbl}

Statuts des composants : {', '.join('%s %d' % (STAT.get(k, k), v) for k, v in sorted(stat_count.items()))}.
STL : 30 fichiers convertis en solides FreeCAD ; **{nstl_pl} STL distincts placés ({ninst_pl} pièces)** et {nstl_np} STL non placés (plus 3 exemplaires supplémentaires dans la rangée d'exposition).

## 3. Utilisation

- Ouvre `HeavyCNC_TopsCNC.FCStd` et la feuille **Params** : toute cote du modèle y est un alias (colonne B), les positions des composants sont des expressions de ces alias.
- **Pos_X, Pos_Y, Pos_Z** placent les axes dans leur course (0 = butée gauche / avant / basse). Valeurs actuelles : {fm(P['Pos_X'])} / {fm(P['Pos_Y'])} / {fm(P['Pos_Z'])}.
- **L_cadre, H_pied, H_roue, Gap_X, Y_rail_y0, X_rail_x0, Zp_L…** redimensionnent le cadre et les axes ; chaque paramètre porte son statut (SOURCE / CALCULÉ / ESTIMÉ / HYPOTHÈSE…).
- Le plateau MDF est masqué (`MDF`) ; les pièces auxiliaires `S_`, `B_`, `T_` sont masquées, les composants principaux sont les objets `M_<repère>`.
- Pour régénérer : `freecadcmd` avec `_generateur/heavycnc_gen.py` (fonction `main`), puis `heavycnc_gui.py` pour les couleurs et la vue.

## 4. Contrôles numériques effectués

- **Modèle FreeCAD = spécification indépendante** : sur 7 scénarios de paramètres (valeurs par défaut, Pos_X = 900, Pos_Y = 300, Pos_Z = 0, H_pied = 900, L_cadre = 1800, combinaison de 4 paramètres), les boîtes englobantes des 96 composants du FreeCAD recalculé coïncident avec celles de la spécification Python à **0,000 mm** ; 0 objet invalide dans chaque scénario.
- **STEP** : les deux fichiers relus dans FreeCAD sont valides (95 et 70 solides) ; le volume de l'assemblage est égal à la somme des volumes du FCStd (36 770 747 mm³).
- **Nomenclature** : quantités du modèle comparées à la liste de la source — profilés, rails, patins et vis identiques ; **moteurs 3 sur 4** (moteur X non modélisé) ; **6060×145 : 0 sur 2** (position non établie).
- **Cotes de catalogue** HGH20CA / HGR20 vérifiées dans le catalogue HIWIN.
- **Interférences** (contrôle volumique entre composants du modèle final) : voir `releve_heavycnc.md` §7.

## 5. Limites à connaître

- L'**article** createforcuriosity n'a pas pu être lu (robots.txt) ; la **vidéo n'a que de la musique** : aucune cote parlée.
- **Courses / surface utile non fournies** : valeurs du modèle calculées sur une hypothèse de butées (≈ {fm(round(P['X_course']))} × {fm(P['Y_course'])} × {fm(round(P['Z_course']))} mm) — à vérifier sur la machine.
- **Conflit** rails Z de 450 mm ↔ support moteur Z (≈ 50 mm de recouvrement, non tranché).
- **Non placés** : moteur X et son support, capots moteur, entretoises de palier manquantes, couvercles de palier, chaîne porte-câbles ; équerres, plaques perforées, visserie et écrous en T non modélisés.
- Profilés : sections allégées (« L ») retenues faute de précision de l'auteur ; chez item, la variante standard est ≈ 33 à 39 % plus lourde.
- Roulettes (145 mm), Gap_X (30 mm), moteur (112 mm), broche et collier : HYPOTHÈSES / ESTIMÉS, modifiables dans Params.

## 6. Ce qui m'aiderait à finir

1. Les courses réelles (ou la surface utile annoncée dans l'article).
2. Le montage du moteur X (position du 3ᵉ XY_Nema23_holder, de l'entretoise et du capot) et la position de DSG16H_to_XKart.
3. La longueur réelle ou le décalage des rails Z.
4. Le tracé de la chaîne porte-câbles (longueurs), si tu veux la modéliser.
"""

with open(os.path.join(OUT, "releve_heavycnc.md"), "w", encoding="utf-8") as fh:
    fh.write(releve)
with open(os.path.join(OUT, "HeavyCNC_rapport.md"), "w", encoding="utf-8") as fh:
    fh.write(rapport)
B.write_csvs(OUT, P, C, REP)
print("ok", nstl_pl, ninst_pl, nstl_np, dict(stat_count))
