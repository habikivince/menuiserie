# -*- coding: utf-8 -*-
"""Planches contact horodatées (4 colonnes x 3 lignes, tuiles de 480 px) pour balayer une vidéo.
Usage : python3 -I planches_temps.py <video> <dossier_sortie> <prefixe> <t_debut_s> <t_fin_s> <pas_s>
Les images sont extraites à 960 px de large dans <dossier_sortie>/frames (cache) ; planches : <prefixe>_NN.jpg"""
import sys, os, subprocess
from PIL import Image, ImageDraw, ImageFont
video, out, pref = sys.argv[1], sys.argv[2], sys.argv[3]
t0, t1, pas = float(sys.argv[4]), float(sys.argv[5]), float(sys.argv[6])
os.makedirs(os.path.join(out, 'frames'), exist_ok=True)
temps = []
t = t0
while t <= t1 + 1e-6:
    temps.append(t); t += pas
fich = []
for t in temps:
    nom = os.path.join(out, 'frames', 't%05d.jpg' % round(t * 10))
    if not os.path.exists(nom):
        subprocess.run(['ffmpeg', '-v', 'error', '-ss', '%.2f' % t, '-i', video, '-frames:v', '1', '-vf', 'scale=960:-2', '-q:v', '3', nom], check=True)
    fich.append((t, nom))
COLS, ROWS, TW = 4, 3, 480
font = ImageFont.truetype('DejaVuSans-Bold.ttf', 20)
per = COLS * ROWS
for s in range(0, len(fich), per):
    ch = fich[s:s + per]
    th = 270
    sheet = Image.new('RGB', (COLS * TW, ROWS * th), (20, 20, 20))
    d = ImageDraw.Draw(sheet)
    for i, (t, f) in enumerate(ch):
        im = Image.open(f).convert('RGB').resize((TW, th))
        x, y = (i % COLS) * TW, (i // COLS) * th
        sheet.paste(im, (x, y))
        d.rectangle([x, y, x + 78, y + 24], fill=(0, 0, 0))
        d.text((x + 4, y + 1), '%d:%02d' % (int(t) // 60, int(t) % 60), fill=(255, 255, 0), font=font)
    p = os.path.join(out, '%s_%02d.jpg' % (pref, s // per + 1))
    sheet.save(p, quality=85); print(p)
