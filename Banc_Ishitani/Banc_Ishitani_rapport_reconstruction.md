# Banc ISHITANI FURNITURE – rapport de reconstruction FreeCAD

Vidéo source : « Making a Bench for Hexagonal Legs Dining Table – mitered dovetail joint » (ISHITANI FURNITURE, merisier/cerisier), identifiant `oFg3L0h7HyU`, téléchargée par Vincent. Les images extraites (`images/`, `images/cles/`) servent uniquement de référence de travail personnelle.
Date du travail : 29/10/2026 (version corrigée trois fois le jour même après les remarques de Vincent : onglets/traverse, éléments de rive de l'assemblage, puis onglet prolongé jusqu'à la queue). Outils : FreeCAD 1.1.4 (via FreeCAD-MCP), scripts Python dans `outils/`.

> **À retenir** : la vidéo ne donne **aucune cote**. Toutes les dimensions sont **estimées (± 15 %)** et la géométrie des queues d'aronde est une **interprétation** des images. Le modèle est entièrement paramétrique : une seule cote réelle (longueur, hauteur d'assise ou épaisseur de planche) suffit à le recaler.

---

## 0. Corrections du 29/10 (retours de Vincent)

1. **Onglets** : ils étaient modélisés dans le **plan horizontal** (triangles vus de dessus), ce qui est faux. Un onglet de ce type se voit sur la **face avant et la face arrière** de l'angle : la coupe à 45° est dans le **plan vertical** (plan X-Z), comme un cadre à onglet vu de face. Sur la vidéo, la ligne d'onglet apparaît sur la face avant de l'angle (18:10) et le ruban adhésif jaune est collé en travers de l'onglet au montage (17:30).
   Géométrie actuelle, sur les deux marges avant et arrière de chaque extrémité (largeur `marge_onglet` = `e_pied` = 24 mm selon Y) : la diagonale à 45° va du **coin extérieur du dessus** (x = 0, z = H) au **coin intérieur du dessous de l'assise** (x = e_pied, z = H − e_assise). Le **pied** garde le triangle inférieur-extérieur (angle droit en bas à l'extérieur), l'**assise** garde l'autre triangle. Pied et assise restent des solides distincts, sans interférence ni vide (contrôles § 3). Le pied de droite est le symétrique.
2. **Traverse sous l'assise** : elle est maintenant **centrée en profondeur** (retrait de la face avant = (profondeur − épaisseur de traverse)/2 = **156 mm**, soit 156 mm de chaque côté), au lieu de 25 mm. Les mortaises des pieds suivent (centrées, y = 162 → 168 pour une mortaise de 6 mm).
3. **Textures** : tes deux photos de merisier (bois de fil et bois de bout) remplacent mes textures calculées (§ 6).
4. **Éléments de rive de l'assemblage** (précision de 12:34 : « les queues les plus externes sont des queues normales, exactement de mêmes dimensions que les autres, leur seule particularité est la coupe d'onglet juste à côté ») : les anciens éléments de rive étaient des **demi-éléments** (étroits, coupés par la marge d'onglet). Ils sont maintenant des éléments **normaux, identiques aux autres**.
   Lecture retenue : la face extérieure du pied montre **5 marques identiques** (les bouts des broches de l'assise, comme les 5 marques comptées à 19:20), la plus externe de chaque côté étant **collée à la marge d'onglet**, avec **4 queues** du pied entre elles. Chaque marque est le même trapèze (4 mm en haut, 12 mm en bas, 24 mm de haut, aire 192 mm²). Pas entre axes de broches : **67,5 mm** (au lieu de 56,4). Conséquence géométrique : le pas est calculé pour que la broche de rive touche la marge d'onglet là où elle est la plus large (en bas pour `sens_queues` = +1) ; en haut il reste entre la broche et l'onglet une languette de bois du pied de **4 mm** (= `e_assise` / `pente_queue`, paramètre `languette_rive`), nulle de l'autre côté.
5. **Onglet jusqu'à la queue, sans « petites bizarreries »** (retour de 12:58 : « la coupe d'onglet va jusqu'à la queue, il n'y a pas les petites bizarreries sur les deux pieds et sur l'assise »). Dans la version précédente, la languette de bois du pied (4 mm au plus, nulle au niveau où la broche de rive est la plus large) formait sur chacune des 3 pièces (2 pieds + assise), à chaque bout, une petite ailette mince et une fente à côté de l'onglet. Ma lecture : tu veux que l'onglet aille directement jusqu'à la queue de rive. **Correction** : la zone d'onglet n'est plus limitée par le plan vertical `y = marge_onglet`, mais par le **flanc incliné de la broche de rive** : la diagonale à 45° est prolongée jusqu'à ce flanc (prolongement de 0 à 4 mm selon le niveau : paramètres `prolong_onglet_bas`, `prolong_onglet_haut`). Les éléments de rive restent identiques aux autres (même trapèze, aire 192 mm²) ; il n'y a plus ni languette, ni ailette, ni fente. Volume déplacé : 1 536 mm³ par pied (la languette disparaît), repris par l'assise.
   Le paramètre **`onglet_a_la_queue`** (1 par défaut) bascule entre cette version (1) et la version précédente avec languette (0) ; le contrôle vérifie que la valeur 0 redonne **exactement** les volumes de la version précédente (écart 0,00 mm³).
   **Si ce n'est pas ce que tu voulais dire** (par exemple si les « bizarreries » désignent autre chose que cette ailette et cette fente), dis-le-moi : `_archives/v3_avec_languettes_de_rive/` conserve la version précédente.
   **À confirmer** : si tu voulais plutôt dire que ce sont des *queues* (et non les marques de broches) qui touchent l'onglet, il faut me le dire : le paramètre structurel `n_queues` et la formule de `p_queue` s'adaptent, mais la répartition change.

Les anciens fichiers sont conservés dans `_archives/v1_avant_correctif_onglets_traverse/` (avant correctif des onglets et de la traverse) , `_archives/v2_avant_broches_de_rive_identiques/` (avant la correction des éléments de rive) et `_archives/v3_avec_languettes_de_rive/` (avant le prolongement de l'onglet jusqu'à la queue) : FCStd, STEP, plans, aperçus, CSV, rapport et scripts.

---

## 1. Ce qui est modélisé

Repère : X = longueur, Y = profondeur (0 = face avant), Z = hauteur (0 = sol).

| Rep. | Pièce | Encombrement fini (mm) | Particularités modélisées |
|---|---|---|---|
| B01 | Assise | 1400 × 330 × 24 | 5 broches identiques (peigne) par extrémité, celles de rive collées aux onglets, et demi-onglets (plan vertical) prolongés jusqu'au flanc de la broche de rive |
| B02 | Pied gauche | 24 × 330 × 430 | 4 queues d'aronde, onglets à 45° avant/arrière (plan vertical) prolongés jusqu'à la queue de rive (sans languette), arc de décaissé en bas, mortaise de traverse (face intérieure) |
| B03 | Pied droit | 24 × 330 × 430 | symétrique de B02 |
| B04 | Traverse sous l'assise | 1388 × 18 × 105 | collée sous l'assise, **centrée en profondeur**, tenons borgnes dans les pieds |

Masse totale approximative : **11,6 kg** (merisier sec, 0,58 g/cm³).
Les joints de colle entre planches (pieds en 2 planches collées) ne sont pas modélisés : chaque pièce est un seul solide.

## 2. Statut de chaque information

**Lu sur les images (qualitatif)**
- Assemblage d'angle assise/pied à queues d'aronde avec **onglet à 45° visible sur la face avant** (images 18:10, 18:15, 19:20).
- 5 marques (bouts de broches) identiques le long de l'arête à la finition (19:20) ; traits de scie et poches évidées au ciseau près de l'arête (5:45).
- Assise retournée, peigne de broches à l'extrémité, pied qui vient s'y emboîter (17:00).
- Pied décaissé en arc en bas ; traverse sous l'assise ; pieds probablement plus épais ou égaux à l'assise sur la vue finale.

**Estimé (± 15 %, aucune cote dans la vidéo)** : `L_banc` 1400, `H_banc` 430, `W_banc` 330, `e_assise` 24, `e_pied` 24, `h_trav` 105, `e_trav` 18, `fleche_arc` 12, `pied_plat` 20, `pin_min` 4.

**Déduit** : `retrait_trav` = (`W_banc` − `e_trav`)/2 (traverse centrée, demande de Vincent), `marge_onglet` = `e_pied` (onglet à 45° exact).

**Hypothèses** (non visibles) : pente des queues 1:6 (`pente_queue`), tenons de traverse (`l_tenon` 18, `ep_tenon` 6, `epaul_tenon` 12), mortaises correspondantes.

**Interprété – à trancher par Vincent** :
- `sens_queues` = +1 (valeur par défaut) : queues larges vers le haut, broches étroites en haut (verrouillage vertical : le modèle vérifie qu'un pied descendu de 1 mm interfère avec l'assise). `sens_queues` = −1 : inverse, marques foncées larges en haut sur la face du pied, ce qui ressemble davantage à ce que l'on voit sur l'image 18:10 de la vidéo. **Les deux cas passent les contrôles** ; un seul changement de valeur dans la feuille `Params` bascule de l'un à l'autre. Les deux aperçus sont fournis (`apercus/Banc_apercu_face_exterieure_pied.png` pour +1 et `…_sens-1.png` pour −1) pour comparer avec la vidéo.
- `n_queues` = 4 queues, donc 5 broches identiques = 5 marques visibles à 19:20 (précision de Vincent sur les éléments de rive : § 0, point 4). Paramètre structurel : voir § 5.
- Forme exacte du peigne : pas entre axes de broches 67,5 mm, broches 4 → 12 mm (toutes identiques), queues 63,5 → 55,5 mm, prolongement de l'onglet jusqu'au flanc de la broche de rive 0 → 4 mm : cohérente avec les images, **pas mesurée**.

**Non modélisé (omissions volontaires)** : chanfrein du bord avant de l'assise, joints de colle, arrondis d'arêtes, finition, la table à pieds hexagonaux elle-même.

## 3. Contrôles réalisés (scripts `controles_banc.py`, `livrer_banc.py`)

Cinq configurations testées : nominale, longueur 1500 / hauteur 450 / assise 30, `sens_queues` = −1, six queues (donc 7 broches), et `onglet_a_la_queue` = 0 (version précédente, avec languette). Pour chacune :
- pièces valides, un solide chacune ;
- volumes mesurés = volumes analytiques calculés à partir des paramètres, avec le nouveau terme d'onglet (écart 0,00 mm³) ;
- aucune interférence entre pièces (seuil 0,5 mm³) ;
- zone d'angle sans vide (assise + pieds = boîte moins évidements) ;
- fusion de l'ensemble en un seul solide ;
- **broches identiques contre les onglets** (nouveau contrôle) : les bouts de broches sur les faces extérieures des deux pieds (plans x = 0 et x = L) sont au nombre de n+1, d'aire identique (192 mm² au nominal, 270 mm² pour assise 30 ; écart 0), la première commence à y = marge d'onglet (24 mm) et la dernière finit à y = W − marge (306 mm) ;
- **onglet jusqu'à la queue** (nouveau contrôle) : aucun bois du pied du côté extérieur-supérieur de la diagonale d'onglet, dans toute la zone de prolongement (0,000 mm³ aux deux pieds dans les quatre cas où `onglet_a_la_queue` = 1) ; avec 0, la languette réapparaît (1 536 mm³ par pied) et les volumes sont identiques à la version précédente ;
- traverse en contact avec le dessous de l'assise (distance 0) et avec les pieds par ses tenons ; **retrait avant mesuré = 156 mm** (centrée).

Cas nominal : volumes B01 10 784 640 mm³, B02 = B03 3 302 696 mm³, B04 2 572 776 mm³ ; encombrement 1400 × 330 × 430 mm. Les volumes analytiques tiennent compte du prolongement de l'onglet (terme `onglet_a_la_queue` × e_pied × e_assise × (a + 2b)/3, a et b = décalages du flanc en bas et en haut), écart 0,00 mm³ dans les cinq cas.
Export STEP vérifié par ré-import : 4 solides, volume total identique (écart 0 %), boîtes englobantes identiques, solides valides.
Le volume change très peu (1 536 mm³ sur 3,3 millions par pied) : **c'est surtout la forme qui a été corrigée**, d'où un contrôle visuel sur les aperçus (éclaté, angle vu de face, face extérieure du pied) et sur les feuilles 2 et 4 des plans, en plus du contrôle chiffré ci-dessus.

Ces contrôles prouvent la cohérence interne du modèle, **pas** sa fidélité à l'objet réel.

## 4. Livrables

- `Banc_Ishitani.FCStd` : modèle paramétrique (feuille `Params`, 4 `App::Part` avec propriétés `Repere` et `Matiere`), reconstruit depuis le générateur corrigé.
- `STEP/Banc_Ishitani_assemblage.step` et `STEP/pieces/B0x_*.step` (une pièce par fichier, en coordonnées d'assemblage).
- `Plans/Banc_Ishitani_plans.pdf` (7 feuilles A3) et `Plans/apercus/Banc_plan_N.png` :
  1 ensemble · 2 assemblage d'angle (vues, coupes A-A, B-B et **C-C par la marge d'onglet**, éclaté) · 3 pied B02 (coupe C-C) · 4 assise B01 · 5 traverse B04 (coupe D-D, traverse centrée) · 6 nomenclature, débit, ordre d'assemblage · 7 relevé vidéo (4 images clés).
- `Banc_Ishitani_nomenclature.csv` (désignation, quantité, encombrement fini, brut conseillé, volume, masse) et `Banc_Ishitani_parametres.csv` (chaque paramètre avec son statut).
- `controles_banc.json`, `controles_banc_export.json` (résultats des contrôles, y compris les broches identiques).
- `apercus/*.png` : rendus ombrés (ensemble, arrière, dessous, angle éclaté/assemblé, **angle vu de face avec l'onglet**, face extérieure du pied pour `sens_queues` = +1 et −1).
- `apercus/textures/*.png` : rendus avec les photos de merisier (angle avant, angle arrière, face extérieure du pied, dessous, ensemble), régénérés avec la dernière version du joint.
- `outils/` : `generer_banc.py` (modèle), `controles_banc.py`, `livrer_banc.py`, `plans_banc.py` + `plans_lib.py`, `rendu_banc.py`, `apercus_banc.py`, `afficher_textures_banc.py`, `apercus_textures_banc.py` (régénère `apercus/textures/*.png`, interface graphique de FreeCAD).
- `_archives/v1_avant_correctif_onglets_traverse/` et `_archives/v2_avant_broches_de_rive_identiques/` : les deux versions précédentes.

## 5. Recaler le modèle sur une cote réelle

1. Ouvrir `Banc_Ishitani.FCStd`, feuille `Params`, et remplacer **une** valeur par la cote mesurée sur le vrai banc : `L_banc` (longueur), `H_banc` (hauteur d'assise) ou `e_assise` (épaisseur). Recalculer (Ctrl+R) : les dimensions dérivées suivent (longueur de traverse, hauteur de la zone d'assemblage, largeur des broches côté bas, position centrée de la traverse…).
2. Les autres dimensions estimées sont indépendantes : ajuster ensuite `W_banc`, `e_pied`, `h_trav`… par proportion avec la cote mesurée. La traverse reste centrée tant que `retrait_trav` garde sa formule.
3. `sens_queues` se change dans la feuille (+1 ou −1). `p_queue` = (`W_banc` − 2 × `marge_onglet` − `pin_max`) / `n_queues` se recalcule seul (la broche de rive reste collée à l'onglet, dont la diagonale est prolongée jusqu'à son flanc).
4. `n_queues` (nombre de **queues** ; il y a n+1 broches) est **structurel** (il change le nombre de solides construits) : relancer la construction avec `build('Banc_Ishitani', overrides={'n_queues': 6.0})` (script `generer_banc.py`), puis réexporter avec `livrer_banc.py` et régénérer les plans avec `plans_banc.py`.
5. Après un recalage, relancer `controles_banc.py` (cas nominal) pour vérifier validité et absence d'interférence.

Les plans et la nomenclature se régénèrent avec les nouvelles valeurs (scripts dans `outils/`).

## 6. Affichage de textures (merisier, photos)

Les textures sont tes deux photos de merisier, rangées dans `../_textures/` : `merisier_bois_de_fil_photo.png` et `merisier_bois_de_bout_photo.png` (originaux), `…_tuile.png` (les mêmes images retournées en miroir 2 × 2 pour que les raccords soient invisibles).

`outils/afficher_textures_banc.py` plaque le **bois de fil** sur toutes les grandes faces et le **bois de bout** sur les faces coupées en travers des fibres (bout des pieds, arc de décaissé, bout de l'assise, bouts de queues, faces d'onglet). Les fibres suivent l'axe le plus long de chaque pièce (assise, traverse : X ; pieds : Z). Les arêtes sont tracées en brun foncé.
```
exec(open('/home/vincent/Menuiserie/Banc_Ishitani/outils/afficher_textures_banc.py', encoding='utf-8').read())
appliquer_textures()      # habillage photo
retirer_textures()        # retour à l'affichage normal (à faire avant d'enregistrer le .FCStd)
```
Limites : affichage uniquement (absent du STEP, des plans TechDraw/PDF et non enregistré dans le .FCStd, donc à relancer à chaque ouverture) ; pendant l'affichage texturé, les pièces d'origine sont masquées (pas de sélection à la souris) : **lancer `retirer_textures()` avant d'enregistrer le document**, sinon les pièces resteraient masquées à la réouverture ; la mise à l'échelle est approximative (une photo représente 300 mm en travers du fil, 330 mm dans le sens du fil, 100 mm pour le bout) et le retournement en miroir donne un léger effet « livre ouvert » sur les grandes faces (réaliste pour les pieds, qui sont en deux planches collées). Les photos sont des textures décoratives de merisier, pas des photos des pièces de la vidéo.

## 7. Suite possible

- Une cote réelle (longueur, hauteur d'assise ou épaisseur de planche) → recalage de tout le modèle.
- Trancher `sens_queues` (+1 ou −1) et le nombre de queues en comparant avec une photo de l'angle fini.
- Ajouter le chanfrein du bord avant de l'assise et les arrondis d'arêtes si tu veux un modèle plus fidèle visuellement.
