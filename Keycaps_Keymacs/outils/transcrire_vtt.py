# -*- coding: utf-8 -*-
"""Transforme les sous-titres automatiques YouTube (.vtt, cues glissantes avec doublons) en texte horodaté propre.
Usage : python3 -I transcrire_vtt.py <dossier_video> <dossier_sortie>
Sortie : NN.txt (une ligne par bloc : [m:ss] texte) + chapitres éventuels lus dans le .info.json."""
import sys, os, re, glob, json, html
src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
def ts(t):
    h, m, s = t.split(':'); return int(h) * 3600 + int(m) * 60 + float(s)
for vtt in sorted(glob.glob(os.path.join(src, '*.vtt'))):
    nn = os.path.basename(vtt)[:2]
    txt = open(vtt, encoding='utf-8').read().replace('\r', '')
    blocs = re.split(r'\n\n+', txt)
    dernier = ''
    lignes = []   # (t, texte)
    for b in blocs:
        l = b.strip().split('\n')
        if not l or '-->' not in l[0] and (len(l) < 2 or '-->' not in l[1]):
            continue
        i = 0 if '-->' in l[0] else 1
        m = re.match(r'(\d+:\d+:\d+\.\d+) --> (\d+:\d+:\d+\.\d+)', l[i])
        if not m: continue
        t0 = ts(m.group(1))
        for ligne in l[i + 1:]:
            ligne = html.unescape(re.sub(r'<[^>]+>', '', ligne)).strip()
            if not ligne or ligne == dernier: continue
            # les cues YouTube répètent la ligne précédente : on ne garde que le nouveau
            if lignes and ligne == lignes[-1][1]: continue
            lignes.append((t0, ligne)); dernier = ligne
    # fusion en blocs d'environ 8 s
    res, cur_t, cur = [], None, []
    for t, s in lignes:
        if cur_t is None: cur_t = t
        if t - cur_t > 8 and cur:
            res.append((cur_t, ' '.join(cur))); cur_t, cur = t, []
        cur.append(s)
    if cur: res.append((cur_t, ' '.join(cur)))
    with open(os.path.join(out, nn + '.txt'), 'w', encoding='utf-8') as f:
        for t, s in res:
            f.write('[%d:%02d] %s\n' % (int(t) // 60, int(t) % 60, s))
    print(nn, len(res), 'blocs', sum(len(s) for _, s in res), 'caractères')
for ij in sorted(glob.glob(os.path.join(src, '0[1-7]*.info.json'))):
    d = json.load(open(ij, encoding='utf-8'))
    ch = d.get('chapters')
    print(os.path.basename(ij)[:2], d.get('duration'), 's', 'chapitres:', [(c['title'], int(c['start_time'])) for c in ch] if ch else None,
          '| résolution', d.get('width'), 'x', d.get('height'), '| upload', d.get('upload_date'))
