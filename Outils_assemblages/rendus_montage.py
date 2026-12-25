# -*- coding: utf-8 -*-
"""Légendes, planche des quatre temps du kanawa et assemblage des GIF."""
import glob, os, sys
from PIL import Image, ImageDraw, ImageFont
ICI = os.path.dirname(os.path.abspath(__file__)); S = os.environ.get('SORTIE', os.path.join(ICI, '..')); TMP = os.environ.get('IMAGES', os.path.join(ICI, 'rendu', 'gif'))


def P(t, gras=False):
    """police DejaVu, cherchée aux endroits habituels"""
    n = 'DejaVuSans%s.ttf' % ('-Bold' if gras else '')
    for d in ('', '/usr/share/fonts/TTF/', '/usr/share/fonts/truetype/dejavu/', '/usr/share/fonts/dejavu/'):
        try: return ImageFont.truetype(d + n, t)
        except OSError: pass
    return ImageFont.load_default(t)


def temps():
    d = os.path.join(S, 'Kanawa_Tsugi', 'apercus'); I = [Image.open(os.path.join(d, '_temps_%d.jpg' % i)) for i in (1, 2, 3, 4)]; w, h = I[0].size; o = Image.new('RGB', (2 * w + 8, 2 * h + 8), (255, 255, 255)); t = ['Approcher les deux pièces', 'Les coucher côte à côte', 'Les pousser dans l\'axe', 'Enfoncer la clé']
    for i, im in enumerate(I):
        x, y = (i % 2) * (w + 8), (i // 2) * (h + 8); o.paste(im, (x, y)); g = ImageDraw.Draw(o); k = w / 800; g.ellipse([x + 18 * k, y + 16 * k, x + 58 * k, y + 56 * k], fill=(92, 58, 34)); g.text((x + 38 * k, y + 36 * k), str(i + 1), font=P(int(24 * k), True), fill=(255, 255, 255), anchor='mm'); g.text((x + 70 * k, y + 36 * k), t[i], font=P(int(23 * k)), fill=(50, 40, 32), anchor='lm')
    o.save(os.path.join(d, '2_montage.jpg'), quality=90); [os.remove(os.path.join(d, '_temps_%d.jpg' % i)) for i in (1, 2, 3, 4)]


def gif(nom, dossier, fichier, garde=9, ms=70, couleurs=128, taille=(480, 315)):
    I = []
    for p in (0, 1, 2):
        f = sorted(glob.glob(os.path.join(TMP, '%s_%d_*.png' % (nom, p)))); J = [Image.open(x).convert('RGB').resize(taille, Image.Resampling.LANCZOS) for x in f]
        if J: I += J + [J[-1]] * garde + J[::-1][1:] + [J[0]] * 2
    m = Image.new('RGB', (I[0].width, I[0].height * 4)); [m.paste(I[k], (0, j * I[0].height)) for j, k in enumerate((0, len(I) // 4, len(I) // 3, len(I) // 2))]; pal = m.quantize(couleurs, method=Image.Quantize.MEDIANCUT); Q = [i.quantize(palette=pal, dither=Image.Dither.NONE) for i in I]
    d = os.path.join(S, dossier, 'apercus'); os.makedirs(d, exist_ok=True); f = os.path.join(d, fichier); Q[0].save(f, save_all=True, append_images=Q[1:], duration=ms, loop=0, optimize=False, disposal=1); print(fichier, len(I), 'images', round(os.path.getsize(f) / 1e6, 2), 'Mo')


if __name__ == '__main__':
    q = sys.argv[1:] or ['temps', 'kawai', 'kanawa', 'nejire', 'sunrise']
    if 'temps' in q: temps()
    for n, d in (('kawai', 'Kawai_Tsugite'), ('kanawa', 'Kanawa_Tsugi'), ('nejire', 'Nejire_Kumi_Tsugi'), ('sunrise', 'Sunrise_Dovetail')):
        if n in q: gif(n, d, 'montage.gif')
