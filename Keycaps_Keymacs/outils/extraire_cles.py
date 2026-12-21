# Extrait des images pleine taille a des instants precis + planches 3x3 (tuiles de 640 px) etiquetees.
# Usage : python3 -I extraire_cles.py <video> <dossier_sortie> <prefixe_planche> t1 t2 t3 ...   (t en secondes, decimales ok)
import sys, os, subprocess
from PIL import Image, ImageDraw, ImageFont
video, out, pref = sys.argv[1], sys.argv[2], sys.argv[3]
temps = [float(x) for x in sys.argv[4:]]
os.makedirs(out, exist_ok=True)
try:
    font = ImageFont.truetype("DejaVuSans-Bold.ttf", 22)
except Exception:
    font = ImageFont.load_default()
fichiers = []
for t in temps:
    nom = os.path.join(out, "t%05d.jpg" % round(t * 10))   # t0123.4 s -> t01234
    if not os.path.exists(nom):
        subprocess.run(["ffmpeg", "-v", "error", "-ss", "%.2f" % t, "-i", video, "-frames:v", "1",
                        "-vf", "scale=1920:-2", "-q:v", "2", nom], check=True)
    fichiers.append((t, nom))
TW, COLS, ROWS = 640, 3, 3
for s in range(0, len(fichiers), COLS * ROWS):
    chunk = fichiers[s:s + COLS * ROWS]
    ims = [Image.open(f).convert("RGB") for _, f in chunk]
    th = int(TW * ims[0].height / ims[0].width)
    sheet = Image.new("RGB", (COLS * TW, ROWS * th), (20, 20, 20))
    d = ImageDraw.Draw(sheet)
    for i, ((t, f), im) in enumerate(zip(chunk, ims)):
        x, y = (i % COLS) * TW, (i // COLS) * th
        sheet.paste(im.resize((TW, th)), (x, y))
        d.rectangle([x, y, x + 150, y + 28], fill=(0, 0, 0))
        d.text((x + 5, y + 3), "%d:%04.1f" % (int(t) // 60, t - 60 * (int(t) // 60)), fill=(255, 255, 0), font=font)
    p = os.path.join(out, "%s_%02d.jpg" % (pref, s // (COLS * ROWS) + 1))
    sheet.save(p, quality=88)
    print(p)
