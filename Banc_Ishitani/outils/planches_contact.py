# Planches contact des images extraites (1 image / 10 s) : 4 colonnes x 3 lignes, temps annote.
# Usage : python3 -I planches_contact.py <dossier_images> <dossier_sortie> [pas_s=10]
import sys, glob, os
from PIL import Image, ImageDraw, ImageFont
src, dst = sys.argv[1], sys.argv[2]
pas = int(sys.argv[3]) if len(sys.argv) > 3 else 10
files = sorted(glob.glob(os.path.join(src, "f_*.jpg")))
COLS, ROWS, TW = 4, 3, 480
try:
    font = ImageFont.truetype("DejaVuSans-Bold.ttf", 18)
except Exception:
    font = ImageFont.load_default()
os.makedirs(dst, exist_ok=True)
per = COLS * ROWS
for s in range(0, len(files), per):
    chunk = files[s:s + per]
    th = int(TW * 9 / 16)
    sheet = Image.new("RGB", (COLS * TW, ROWS * th), (20, 20, 20))
    d = ImageDraw.Draw(sheet)
    for i, f in enumerate(chunk):
        idx = int(os.path.basename(f)[2:7]); t = idx * pas
        im = Image.open(f).convert("RGB").resize((TW, th))
        x, y = (i % COLS) * TW, (i // COLS) * th
        sheet.paste(im, (x, y))
        lab = "%02d:%02d  f_%05d" % (t // 60, t % 60, idx)
        d.rectangle([x, y, x + 190, y + 24], fill=(0, 0, 0))
        d.text((x + 4, y + 2), lab, fill=(255, 255, 0), font=font)
    out = os.path.join(dst, "apercu_%02d.jpg" % (s // per + 1))
    sheet.save(out, quality=85)
    print(out)
