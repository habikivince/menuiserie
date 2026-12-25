# -*- coding: utf-8 -*-
"""Contrôles géométriques des quatre modèles : solides, interférences, vides, trajet de montage, directions bloquées, jeu, cotes au hasard."""
import os, random, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import FreeCAD as App, Part
from FreeCAD import Vector as V
import construire_kawai as KW, construire_kanawa as KN, construire_queues as Q

err = []
def dis(ok, *t):
    if not ok: err.append(' '.join(str(x) for x in t)); print('   ÉCHEC', *t)
def vol(a, b): return a.common(b).Volume
def solide(s): return s.isValid() and len(s.Solids) == 1 and s.Solids[0].isClosed() and s.Volume > 0
def casse(d): return [o.Name for o in d.Objects if 'Invalid' in o.State or o.getStatusString() not in ('Valid', 'Touched')]


def en_place(d):
    """formes telles que le document les montre : placements des pièces compris"""
    n = d.Name; r = []
    if d.getObject('Cle_solide'): L = [(d.Piece_A, d.Piece), (d.Piece_B, d.Piece), (d.Cle, d.Cle_solide)]
    elif d.getObject('Planche_A'): L = [(d.Piece_A, d.Planche_A), (d.Piece_B, d.Planche_B)]
    else: L = [(d.Piece_A, d.Piece), (d.Piece_B, d.Piece)]
    for p, o in L: s = o.Shape.copy(); s.Placement = p.Placement.multiply(o.Shape.Placement); r.append(s)
    return r


def enveloppe(d):
    C = d.Cotes; f = lambda a: float(getattr(C, a))
    if d.getObject('Cle_solide'):
        g = float(d.Calculs.gauche); return Part.makeBox(2 * g, f('largeur'), f('hauteur'), V(-g, -f('largeur') / 2, 0))
    if d.getObject('Planche_A'):
        T, W = f('epaisseur'), f('largeur'); return Part.makeBox(f('long_a'), T, W).fuse(Part.makeBox(T, f('long_b'), W))


def trajet(d, pas=5):
    pire = 0
    for e in list(range(0, 101, pas)) + [36, 37, 42, 49, 51, 52]:
        d.Affichage.Eclatement = e; d.recompute(); S = en_place(d)
        for i in range(len(S)):
            for j in range(i): pire = max(pire, vol(S[i], S[j]))
    d.Affichage.Eclatement = 0; d.recompute(); return pire


def libres(fixe, mobile, dirs, pas=.4):
    """directions où la pièce mobile avance de « pas » sans entrer dans les autres"""
    r = []
    for n, v in dirs: m = mobile.copy(); m.translate(V(*v).normalize() * pas); r += [n] if vol(m, fixe) < 1e-4 else []
    return r


AX = [('+x', (1, 0, 0)), ('-x', (-1, 0, 0)), ('+y', (0, 1, 0)), ('-y', (0, -1, 0)), ('+z', (0, 0, 1)), ('-z', (0, 0, -1))]


def kawai():
    d = KW.construire(); print('KAWAI')
    for i, mo in enumerate(KW.MODELES):
        d.Reglages.Modele = i
        for p in range(3):
            d.Affichage.Position = p; d.recompute(); dis(not casse(d), mo['nom'], casse(d)); a, b = en_place(d); c = float(d.Cotes.cote); u = a.fuse(b).removeSplitter()
            dis(solide(a) and solide(b), mo['nom'], p, 'solide'); dis(vol(a, b) < 1e-6, 'interférence', vol(a, b)); dis(len(u.Faces) == (6 if p == 0 else 8), 'vide ou marche', len(u.Faces))
            dis(abs(u.Volume - (2 * float(d.Cotes.longueur) - c) * c * c) < 1e-3, 'volume'); dis(trajet(d) < 1e-6, 'trajet', p)
            if i == 0:
                l = libres(a, b, AX + [('+n', (1, 1, 1)), ('-n', (-1, -1, -1))]); print('  position', p, 'libre :', l); dis(l == ['+n'], 'directions', l)
    d.Reglages.Modele = 0; d.Affichage.Position = 0
    for j in (.2, .5): d.Cotes.set('B10', str(j)); d.recompute(); dis(float(d.Cotes.jeu) == j, 'case du jeu'); a, b = en_place(d); g = a.distToShape(b)[0]; print('  jeu %.2f : écart mesuré %.4f, solide %s' % (j, g, solide(a))); dis(abs(g - j) < 1e-6 and solide(a), 'jeu', g)
    d.Cotes.set('B10', '0'); random.seed(1)
    for k in range(25):
        c = random.uniform(8, 200); d.Cotes.set('C6', '%.3f' % c); d.Cotes.set('C7', '%.3f' % (c * random.uniform(1.3, 6))); d.recompute(); a, b = en_place(d); dis(not casse(d) and solide(a) and vol(a, b) < 1e-5 * c ** 3 and len(a.fuse(b).removeSplitter().Faces) == 6, 'cotes au hasard', c)
    App.closeDocument(d.Name)


def kanawa():
    d = KN.construire(); print('KANAWA')
    def etat(nom, detail=False):
        dis(not casse(d), nom, casse(d)); a, b, c = en_place(d); E = enveloppe(d); C = d.Cotes; f = lambda x: float(getattr(C, x))
        dis(solide(a) and solide(b) and solide(c), nom, 'solide'); dis(max(vol(a, b), vol(a, c), vol(b, c)) < 1e-4, nom, 'interférence', vol(a, b), vol(a, c), vol(b, c))
        # vide attendu : la surprofondeur des mortaises et le jeu
        s = float(d.Option.fond); j = f('jeu'); K = d.Calculs
        if j == 0:
            n = int(K.n_bar); x0, x1 = f('enture') / 2 + f('languette'), float(K.mort); ym = (float(K.pente) * (x0 - float(K.axe)) + float(K.y_mort)) / 2
            att = 2 * s * ((float(K.ext) - ym) * f('hauteur') + n * f('barrette') * (f('largeur') / 2 - float(K.ext))); v = E.Volume - a.fuse(b).fuse(c.common(E)).Volume; dis(abs(v - att) < 1e-3 * max(1, att), nom, 'vide', v, 'attendu', att)
        if detail: return v, att, a, b, c
    for i, mo in enumerate(KN.MODELES):
        d.Reglages.Modele = i; d.recompute(); v, att, a, b, c = etat(mo['nom'], True); t = trajet(d); dis(t < 1e-4, mo['nom'], 'trajet', t)
        sans = libres(a, b, AX); avec = libres(a.fuse(c), b, AX); print('  %-58s vide %.1f (attendu %.1f)  B sans clé : %s, avec la clé : %s' % (mo['nom'], v, att, sans, avec)); z = [] if int(d.Calculs.n_bar) else ['+z', '-z']; dis(avec == z, mo['nom'], 'la clé ne bloque pas', avec); dis(sans == ['+x'] + z, 'sans clé', sans)
    d.Reglages.Modele = 0; d.Cotes.set('B20', '0.3'); d.recompute(); dis(float(d.Cotes.jeu) == .3, 'case du jeu'); a, b, c = en_place(d); print('  jeu 0,3 : interférence %.5f, solides %s' % (vol(a, b), solide(a))); dis(vol(a, b) < 1e-6 and solide(a), 'jeu'); d.Cotes.set('B20', '0'); random.seed(2); n = 0
    for k in range(60):
        W = random.uniform(40, 200); H = W * random.uniform(1, 2.6); L = W * random.uniform(2, 4); e = L / random.uniform(9, 25); nb = random.randint(1, 3); b = H / (2 * nb + 1) * random.uniform(.6, 1.2); f = W * random.uniform(.08, .18); t = W * random.uniform(.08, .18); c = f * random.uniform(1.02, 1.8)
        for r, x in zip(range(6, 16), (W, H, L, e, c, f, t, b, nb, 2 * H / (2 * nb + 1))): d.Cotes.set('C%d' % r, '%.3f' % x)
        d.Option.set('C4', str(random.randint(0, 1))); d.Option.set('C5', str(random.randint(0, 1))); d.Option.set('C6', '%.2f' % random.choice([0, .5, 2])); d.recompute(); etat('hasard %d' % k); n += 1
        if k % 6 == 0: dis(trajet(d, 25) < 1e-4, 'trajet au hasard', k)
    print('  %d jeux de cotes au hasard' % n); App.closeDocument(d.Name)


def queues(construit, modeles, nom):
    d = construit(); print(nom)
    def etat(n):
        dis(not casse(d), n, casse(d)); a, b = en_place(d); E = enveloppe(d); v = E.Volume - a.Volume - b.Volume
        dis(solide(a) and solide(b), n, 'solide', len(a.Solids), len(b.Solids)); dis(vol(a, b) < 1e-4, n, 'interférence', vol(a, b)); dis(abs(v) < 1e-3, n, 'vide', v); return a, b
    D = AX + [('ouverture', (1, -1, 0)), ('fermeture', (-1, 1, 0)), ('x+y', (1, 1, 0)), ('-x-y', (-1, -1, 0)), ('x-y+z', (1, -1, 1)), ('x-y-z', (1, -1, -1))]
    for i, mo in enumerate(modeles):
        d.Reglages.Modele = i; d.recompute(); a, b = etat(mo['nom']); t = trajet(d, 10); dis(t < 1e-4, mo['nom'], 'trajet', t); l = libres(b, a, D); print('  %-58s A libre : %s' % (mo['nom'], l)); dis(l == ['ouverture'], mo['nom'], 'directions', l)
    r = [q for q in range(6, 40) if (d.Cotes.getContents('A%d' % q) or '').startswith("'Jeu entre")][0]
    for i in range(len(modeles)):
        d.Reglages.Modele = i; d.Cotes.set('B%d' % r, '0.2'); d.recompute(); a, b = en_place(d); g = [Part.Vertex(f.CenterOfMass).distToShape(b)[0] for f in a.Faces if .001 < abs(f.normalAt(.5, .5).z) < .9999]
        print('  jeu 0,2 : écart des joues %.4f à %.4f' % (min(g), max(g))); dis(solide(a) and vol(a, b) < 1e-6 and max(abs(x - .2) for x in g) < 1e-4, modeles[i]['nom'], 'jeu')
    d.Cotes.set('B%d' % r, '0'); d.Reglages.Modele = 0; d.Reglages.Trace_libre = True; random.seed(3)
    for k in range(30):
        T = random.uniform(8, 40); W = T * random.uniform(3, 10); n = random.randint(1, 9); d.Cotes.set('C6', '%.3f' % W); d.Cotes.set('C7', '%.3f' % T); d.Cotes.set('C8', '%.2f' % (T * 5)); d.Cotes.set('C9', '%.2f' % (T * 5))
        z = sorted(random.uniform(.08, .92) * W for _ in range(2 * n)); 
        z = [.08 * W + (i + .5 + .25 * random.uniform(-1, 1)) * .84 * W / (2 * n) for i in range(2 * n)]; pmax = .84 * W / (2 * n) * .5 / (4 * T)
        for i in range(9):
            q = (0, 0, 0, 0)
            if i < n: s1, s2 = random.uniform(-pmax, pmax), random.uniform(-pmax, pmax); q = (z[2 * i], z[2 * i] + s1 * T, z[2 * i + 1], z[2 * i + 1] + s2 * T)
            for j in range(4): d.Trace.set('%s%d' % ('GHIJ'[j], 6 + i), '%.4f' % q[j])
        d.recompute(); etat('tracé au hasard %d (%d queues)' % (k, n))
    print('  30 tracés au hasard'); App.closeDocument(d.Name)


def fichiers_step():
    """relit chaque STEP et compare ses solides à ceux du modèle"""
    import batir
    racine = os.environ.get('SORTIE', os.path.join(batir.ICI, '..')); n = 0; print('STEP')
    for quoi, (f, modeles, nom) in batir.LOT.items():
        d = f()
        for i, base in enumerate(batir.NOMS[quoi]):
            d.Reglages.Modele = i; d.recompute()
            for p, suf in enumerate(('_droite', '_equerre_a_plat', '_equerre_debout') if quoi == 'kawai' else ('',)):
                g = os.path.join(racine, nom, 'STEP', base + suf + '.step')
                if p and i: continue
                if not os.path.exists(g): dis(False, 'STEP absent', g); continue
                if quoi == 'kawai': d.Affichage.Position = p; d.recompute()
                lu = Part.read(g).Solids; mo = [q for x in en_place(d) for q in x.Solids]; n += 1; dis(len(lu) == len(mo), base, 'solides', len(lu)); reste = list(lu)
                for m in mo:      # chaque solide du modèle a son jumeau dans le fichier : même volume, même place
                    k = min(range(len(reste)), key=lambda q: (reste[q].CenterOfMass - m.CenterOfMass).Length); q = reste.pop(k); dis((q.CenterOfMass - m.CenterOfMass).Length < 1e-4 and abs(q.Volume - m.Volume) < 1e-6 * m.Volume and q.isValid(), base, 'solide différent')
        App.closeDocument(d.Name)
    print('  %d fichiers relus' % n)


def tout():
    t = time.time(); kawai(); kanawa(); queues(Q.nejire, Q.NEJIRE, 'NEJIRE'); queues(Q.sunrise, Q.SUNRISE, 'SUNRISE'); fichiers_step()
    print('\n%s, %d échec(s), %.0f s' % ('TOUT EST BON' if not err else 'À REVOIR', len(err), time.time() - t))
    for e in err[:40]: print(' -', e)
