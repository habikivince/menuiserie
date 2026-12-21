#!/usr/bin/env python3
"""Télécharge les images des produits Drop / Massdrop listés dans le CSV.

Les pages drop.com/buy/<slug> n'existent plus : le script passe par la Wayback
Machine (web.archive.org) pour retrouver une copie de chaque fiche produit, en
extrait les images du produit (CDN massdrop-s3.imgix.net), puis les télécharge
(CDN en direct d'abord, copie archivée en secours).

Usage (identique sous fish et bash) :
    python3 telecharger_images_drop.py --only carbon          # test sur 1 produit
    python3 telecharger_images_drop.py --only carbon --liste-seulement
    python3 telecharger_images_drop.py                        # tout (keycaps + claviers)
    python3 telecharger_images_drop.py --types keycaps,clavier,accessoire

Reprise : un produit déjà traité (fichier .ok) est ignoré ; --force pour refaire.
Journal : journal_telechargement.csv (statut de chaque produit).
Bibliothèque standard uniquement (Python 3.8+).
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import sys
import time
from collections import Counter
from html import unescape
from urllib.error import HTTPError, URLError
from urllib.parse import quote, unquote, urlsplit
from urllib.request import Request, urlopen

UA = "Mozilla/5.0 (X11; Linux x86_64) archivage-perso/1.0 (usage personnel, 1 requete/s)"
CDX = "https://web.archive.org/cdx/search/cdx"
IMGIX_RE = re.compile(r"""(?:https?:)?//massdrop-s3\.imgix\.net/product-images/[^\s"'<>\\)]+""")
META_RE = re.compile(r"<meta\b[^>]*>", re.I)

DELAY = 1.0
_live_echecs = 0       # échecs consécutifs du CDN en direct
_live_actif = True


# --------------------------------------------------------------------------- réseau
def http_get(url, tries=4, timeout=45):
    """Retourne (code, octets). Réessaie sur 429/5xx/erreurs réseau."""
    pause = 3.0
    for essai in range(tries):
        time.sleep(DELAY)
        try:
            req = Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
            with urlopen(req, timeout=timeout) as r:
                return r.getcode(), r.read()
        except HTTPError as e:
            if e.code in (403, 404, 410):
                return e.code, b""
            if e.code == 429 or e.code >= 500:
                time.sleep(pause)
                pause *= 2
                continue
            return e.code, b""
        except (URLError, TimeoutError, ConnectionError, OSError):
            time.sleep(pause)
            pause *= 2
    return 0, b""


# --------------------------------------------------------------------------- analyse HTML
def normaliser(texte):
    return unescape(texte.replace("\\u002F", "/").replace("\\u0026", "&").replace("\\/", "/"))


def urls_images(html):
    """URLs imgix trouvées dans la page, dans l'ordre, sans doublon exact."""
    vues, res = set(), []
    for m in IMGIX_RE.finditer(normaliser(html)):
        u = m.group(0).rstrip(",;")
        if u.startswith("//"):
            u = "https:" + u
        if u not in vues:
            vues.add(u)
            res.append(u)
    return res


def dossier_produit(url):
    m = re.search(r"/product-images/([^/]+)/", url)
    return unquote(m.group(1)) if m else None


def og_image(html):
    for tag in META_RE.findall(html):
        if re.search(r"""(?:property|name)\s*=\s*["']og:image["']""", tag, re.I):
            m = re.search(r"""content\s*=\s*["']([^"']+)""", tag, re.I)
            if m:
                return normaliser(m.group(1))
    return None


def choisir_dossier(html, imgs, slug):
    """Dossier imgix du produit (les autres dossiers = produits associés)."""
    og = og_image(html)
    if og and dossier_produit(og):
        return dossier_produit(og)
    comptes = Counter(d for d in map(dossier_produit, imgs) if d)
    if not comptes:
        return None
    mots = set(slug.split("-"))

    def score(d):
        return (d == slug, len(mots & set(d.split("-"))), comptes[d])

    return max(comptes, key=score)


def sans_requete(url):
    return url.split("?", 1)[0]


# --------------------------------------------------------------------------- Wayback
def captures(slug, nb=4):
    """Captures HTML (timestamp, url) les plus récentes d'abord, hôtes drop/massdrop."""
    res = []
    for hote in ("drop.com", "www.massdrop.com", "massdrop.com"):
        for suffixe in ("", "/details"):
            cible = "%s/buy/%s%s" % (hote, slug, suffixe)
            q = (CDX + "?url=" + quote(cible, safe="/") +
                 "&output=json&fl=timestamp,original&filter=statuscode:200"
                 "&filter=mimetype:text/html&limit=-%d" % nb)
            code, data = http_get(q)
            if code != 200 or not data.strip():
                continue
            try:
                lignes = json.loads(data.decode("utf-8", "replace"))
            except ValueError:
                continue
            for ts, orig in lignes[1:]:
                res.append((ts, orig))
    res = sorted(set(res), reverse=True)
    return res


def page_archivee(ts, orig):
    code, data = http_get("https://web.archive.org/web/%sid_/%s" % (ts, orig))
    return data.decode("utf-8", "replace") if code == 200 else None


# --------------------------------------------------------------------------- images
def type_image(b):
    if b[:3] == b"\xff\xd8\xff":
        return ".jpg"
    if b[:8] == b"\x89PNG\r\n\x1a\n":
        return ".png"
    if b[:6] in (b"GIF87a", b"GIF89a"):
        return ".gif"
    if b[:4] == b"RIFF" and b[8:12] == b"WEBP":
        return ".webp"
    return None


def encoder(url):
    p = urlsplit(url)
    return "%s://%s%s%s" % (p.scheme, p.netloc, quote(unquote(p.path), safe="/%"),
                            ("?" + p.query) if p.query else "")


def telecharger_image(url_trouvee, ts):
    """Essaie CDN direct (original puis variante trouvée) puis copie archivée."""
    global _live_echecs, _live_actif
    base = sans_requete(url_trouvee)
    candidats = []
    if _live_actif:
        candidats += [encoder(base), encoder(url_trouvee)]
    candidats += ["https://web.archive.org/web/%sim_/%s" % (ts, encoder(url_trouvee)),
                  "https://web.archive.org/web/%sim_/%s" % (ts, encoder(base))]
    for i, c in enumerate(candidats):
        code, data = http_get(c, tries=2)
        ext = type_image(data) if code == 200 else None
        if ext:
            if "web.archive.org" not in c:
                _live_echecs = 0
            return data, ext, ("cdn" if "web.archive.org" not in c else "archive")
        if "web.archive.org" not in c:
            _live_echecs += 1
            if _live_echecs >= 6 and _live_actif:
                _live_actif = False
                print("   ! CDN imgix injoignable : bascule sur les copies d'archive seules")
    return None, None, None


def nom_fichier(i, url, ext):
    base = unquote(sans_requete(url).rsplit("/", 1)[-1])
    base = re.sub(r"[^A-Za-z0-9._-]+", "_", base).strip("._") or "image"
    racine = os.path.splitext(base)[0][:80]
    return "%02d_%s%s" % (i, racine, ext)


# --------------------------------------------------------------------------- produit
def traiter(slug, dest, nb_snapshots, liste_seulement):
    """Retourne (statut, nb_images, snapshot, remarque)."""
    caps = captures(slug)
    if not caps:
        return "aucune_capture", 0, "", "pas de copie dans la Wayback Machine"
    trouvees, utilises = {}, []
    for ts, orig in caps:
        if len(utilises) >= nb_snapshots:
            break
        html = page_archivee(ts, orig)
        if not html:
            continue
        imgs = urls_images(html)
        dossier = choisir_dossier(html, imgs, slug)
        propres = [u for u in imgs if dossier and dossier_produit(u) == dossier]
        nouveaux = 0
        for u in propres:
            cle = sans_requete(u)
            if cle not in trouvees:
                trouvees[cle] = (u, ts)
                nouveaux += 1
        if propres:
            utilises.append(ts)
    if not trouvees:
        return "aucune_image", 0, "", "copies trouvées (%d) mais sans image du produit" % len(caps)
    if liste_seulement:
        for cle, (u, ts) in trouvees.items():
            print("   %s  [%s]" % (u, ts))
        return "liste", len(trouvees), utilises[0], ""

    os.makedirs(dest, exist_ok=True)
    empreintes, ok, ko, sources = set(), 0, 0, Counter()
    for i, (cle, (u, ts)) in enumerate(trouvees.items(), 1):
        data, ext, src = telecharger_image(u, ts)
        if not data:
            ko += 1
            continue
        h = hashlib.sha1(data).hexdigest()
        if h in empreintes:
            continue
        empreintes.add(h)
        with open(os.path.join(dest, nom_fichier(i, u, ext)), "wb") as f:
            f.write(data)
        ok += 1
        sources[src] += 1
    statut = "ok" if ok and not ko else ("partiel" if ok else "echec_telechargement")
    rem = "%d trouvées, %d échecs ; sources: %s" % (len(trouvees), ko, dict(sources))
    return statut, ok, utilises[0], rem


# --------------------------------------------------------------------------- principal
def lire_produits(chemin, types):
    produits = []
    with open(chemin, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["type"] not in types:
                continue
            parts = [p for p in urlsplit(r["url"]).path.split("/") if p]
            if len(parts) >= 2 and parts[0] == "buy":
                produits.append((r["type"], parts[1], r["nom_reconstitue"]))
    return produits


def main():
    global DELAY
    ici = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--csv", default=os.path.join(ici, "drop_keycaps_claviers_complet.csv"))
    ap.add_argument("--out", default=os.path.join(ici, "images"))
    ap.add_argument("--types", default="keycaps,clavier")
    ap.add_argument("--only", nargs="+", help="ne traiter que ces slugs")
    ap.add_argument("--limit", type=int, help="ne traiter que les N premiers produits")
    ap.add_argument("--delay", type=float, default=1.0, help="pause entre requêtes (s)")
    ap.add_argument("--snapshots", type=int, default=2, help="nb de copies de page à fusionner")
    ap.add_argument("--force", action="store_true", help="refaire même si déjà traité")
    ap.add_argument("--liste-seulement", action="store_true", help="afficher les URLs d'images sans télécharger")
    a = ap.parse_args()
    DELAY = a.delay

    produits = lire_produits(a.csv, set(a.types.split(",")))
    if a.only:
        produits = [p for p in produits if p[1] in set(a.only)]
    if a.limit:
        produits = produits[: a.limit]
    if not produits:
        sys.exit("Aucun produit à traiter (vérifier --csv / --types / --only).")

    os.makedirs(a.out, exist_ok=True)
    jpath = os.path.join(a.out, "journal_telechargement.csv")
    neuf = not os.path.exists(jpath)
    with open(jpath, "a", newline="", encoding="utf-8") as jf:
        jw = csv.writer(jf)
        if neuf:
            jw.writerow(["date", "type", "slug", "nom", "statut", "nb_images", "capture", "remarque"])
        for n, (typ, slug, nom) in enumerate(produits, 1):
            dest = os.path.join(a.out, typ, slug)
            marque = os.path.join(dest, ".ok")
            if os.path.exists(marque) and not a.force and not a.liste_seulement:
                print("[%d/%d] %s : déjà fait" % (n, len(produits), slug))
                continue
            print("[%d/%d] %s" % (n, len(produits), slug))
            try:
                statut, nb, cap, rem = traiter(slug, dest, a.snapshots, a.liste_seulement)
            except Exception as e:  # une erreur sur un produit ne doit pas tout arrêter
                statut, nb, cap, rem = "erreur", 0, "", repr(e)
            print("   -> %s (%d image(s)) %s" % (statut, nb, rem))
            if statut in ("ok", "partiel"):
                open(marque, "w").close()
            if not a.liste_seulement:
                jw.writerow([time.strftime("%Y-%m-%d %H:%M:%S"), typ, slug, nom, statut, nb, cap, rem])
                jf.flush()


if __name__ == "__main__":
    main()
