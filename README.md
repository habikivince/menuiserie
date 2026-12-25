# Menuiserie — modèles FreeCAD de Vincent

Projets de menuiserie, d'outillage et de fabrication modélisés dans FreeCAD
(fichiers `.FCStd`, exports `.step`, plans, nomenclatures et scripts Python).

## Projets

### Assemblages japonais
| Dossier | Contenu |
|---|---|
| `Kawai_Tsugite/` | *Kawai tsugite* (河合継手) : deux pièces identiques qui s'assemblent bout à bout ou à angle droit, dans trois positions. Modèle paramétrique, quatre tailles, gabarit de traçage à plier autour de la barre, STEP et pièce à imprimer |
| `Kanawa_Tsugi/` | *Kanawa tsugi* (金輪継ぎ), enture de poutre à clé, cousine du trait de Jupiter. Modèle paramétrique de sept entures, du carré de 50 mm à la poutre de 120 × 300 mm, relevées dans des vidéos ou tirées de documents ; épures cotées et STEP |
| `Nejire_Kumi_Tsugi/` | Queues d'aronde tordues (*nejire kumi tsugi*, *nejiri arigata*). Modèle paramétrique, trois tracés relevés dans des vidéos et un tracé libre ; gabarits à l'échelle 1 et STEP |
| `Sunrise_Dovetail/` | Queues d'aronde en rayons de soleil de Theo Cook : ses quatre tracés publiés et son soleil inversé (« toughest »). Modèle paramétrique, gabarits à l'échelle 1 et STEP |
| `Outils_assemblages/` | Scripts communs à ces quatre dossiers : construction, contrôles, feuilles de traçage et rendus |

### Outils japonais
| Dossier | Contenu |
|---|---|
| `Dai_HiraKanna/` | Corps (*dai*) de rabot japonais *hira-kanna*, 300 × 90 × 36 mm, lame à 38° : modèle paramétrique, plan A3 coté et export STEP. Cotes établies d'après les *Kanna Notes* de Gregory Merritt, un plan japonais de *dai* 寸八, un schéma de daiku-dougu et des tableaux de cours *Making Dai* (documents non redistribués) |
| `Couteaux_Japonais/` | Lame de couteau *santoku* avec soie, sans manche (162 mm du talon à la pointe) : dos aminci vers la pointe, émoutures planes, biseau de 15° par face ; modèle FreeCAD, export STEP et script Python de génération. `Lame_Santoku_hamon.FCStd` ajoute un habillage visuel : grain de l'acier (*hada*) tiré d'une photo de lame japonaise et ligne de trempe (*hamon*) dessinée ; la géométrie est inchangée. `Santoku_avec_manches.FCStd` : la lame montée sur quatre manches japonais (chêne, cocobolo, bois de fer « Hadi », zebrano). Deux finitions au choix, `Lame_Santoku_jihada.FCStd` (grain mis en valeur) et `Lame_Santoku_kasumi.FCStd` (voile brumeux), chacune aussi en version `_film` avec un reflet de film d'eau ou d'huile ; ces deux lames sont montées sur les quatre manches dans `Santoku_jihada_manches.FCStd` et `Santoku_kasumi_manches.FCStd` |
| `Manche_Nomi_Ouchi/` | Manche de ciseau japonais à frapper (*nomi*), forme des manches Ouchi (大内) : bois tourné, virole conique, frette martelée et logement de la soie. Modèle paramétrique de 13 largeurs, de 3 à 54 mm, habillé au choix de cassia du Siam (*tagayasan*) ou de chêne clair ; textures calculées en 8192 × 8192 points, macro pour les refaire après une cote modifiée, un export STEP par largeur et aperçus. Cotes relevées sur les photos de deux jeux Ouchi ; la soie, transposée d'autres ciseaux, et le congé de l'épaulement, choix personnel, sont signalés comme tels |

### Mobilier et objets
| Dossier | Contenu |
|---|---|
| `Banc_Ishitani/` | Banc à pieds hexagonaux et queues d'aronde d'onglet, reconstruit d'après la vidéo d'ISHITANI *Making a Bench for Hexagonal Legs Dining Table* (https://www.youtube.com/watch?v=oFg3L0h7HyU) |
| `Pietement Intersection/` | Piétement à intersection |
| `BeoLab19/` | Coque polyédrique en panneaux de bois biseautés, inspirée de la forme de l'enceinte Bang & Olufsen BeoLab 19. `beolab19_pentagones_gabarits_30mm/` : les deux pentagones en contreplaqué de 30 mm, plans cotés et gabarits 1:1 (A4, A2 et DXF) |
| `Oloide_Cuivre/` | Oloïde (rayon 35 mm) en tôle de cuivre de 0,8 mm : coque creuse, volume plein, développé DXF, gabarit de découpe PDF 1:1 et script paramétrique, d'après la vidéo de なんでもつくる人、三木 (https://www.youtube.com/watch?v=GpLX3EP1UzI) |
| `Manche_Chene_Octogonal/`, `Manche_Hadi_Bois_de_fer/` | Manches d'outils (chêne octogonal, bois de fer) |
| `Plateau_3_joueurs/` | Plateau d'échecs à trois joueurs (plateau seul) |
| `Tonneau_chene/` | Barrique bordelaise de 225 L en chêne, chaque pièce étant un solide à part : 30 douelles, deux fonds goujonnés, 6 cercles rivetés, trou de bonde. Modèle paramétrique (cinq tonneaux préréglés de 114 à 600 L, ou cotes libres) habillé d'une texture de chêne, macro pour reposer la texture, export STEP et aperçus. Cotes tirées de fiches de tonneliers ; celles qui sont estimées sont signalées |

### Claviers et CNC
| Dossier | Contenu |
|---|---|
| `Keycaps_Keymacs/` | Jeux de touches pour clavier Kyria (profils DSA/XDA, disposition Ergo-L), d'après la série vidéo de Keymacs sur les touches double-injection |
| `Repose_Poignets/` | Repose-poignets en bois inspiré du Datamancer Infinity Ergodox Hardwood Wrist Rest |
| `Drop_Keycaps_Claviers/` | Script et catalogue CSV des jeux de touches Drop (les photos du catalogue ne sont pas incluses) |
| `TopsCNC/` | Étude de la CNC « TopsCNC Heavy Metal » (design de Topsie, https://createforcuriosity.com/fr/designs/topscnc-heavy-metal) : générateur paramétrique, nomenclature, plans, assemblage **sans** les pièces imprimées. Les STL originaux ne sont pas redistribués : récupérez-les sur la page de l'auteur et placez-les dans `TopsCNC/STL_createforcuriosity/` pour régénérer le modèle complet. |

## Ce qui n'est pas inclus
Les vidéos de référence, les images qui en sont extraites et les sauvegardes
automatiques de FreeCAD (`.FCBak`) ne sont pas publiées.

## Licence
Sauf mention contraire, les modèles, plans et scripts de ce dépôt sont publiés sous
licence **Creative Commons Attribution – Partage dans les mêmes conditions 4.0 International
(CC BY-SA 4.0)** : voir `LICENSE`.
La mention « All rights reserved », que FreeCAD inscrit par défaut dans les propriétés des fichiers
`.FCStd`, ne compte pas comme une mention contraire : ces fichiers sont bien sous CC BY-SA 4.0.
Cette licence ne couvre que mon propre travail de modélisation. Les objets reconstruits
d'après le travail d'autres créateurs restent leur création : les sources sont citées ci-dessus.
Les noms de marques sont cités à titre descriptif.
