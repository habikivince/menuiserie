

# ---------------------------------------------------------------- pose sur le modèle ouvert
def pieces(doc):
    """[(code, objet solide, axe du fil)] selon l'assemblage"""
    if doc.getObject('Cle_solide'): return [('A', 'Piece', 0), ('B', 'Piece', 0), ('C', 'Cle_solide', 2)]
    if doc.getObject('Planche_A'): return [('A', 'Planche_A', 0), ('B', 'Planche_B', 1)]
    return [('A', 'Piece', 0), ('B', 'Piece', 0)]


def bois_de(doc, k, i):
    """essence et place du coeur de la pièce i, lues dans la feuille « Bois »"""
    s = doc.Bois; r = 6 + k; e = str(s.get('BCD'[i] + str(r))).strip().lower()
    if e not in ESSENCES: raise ValueError('essence inconnue dans la feuille « Bois » : %s (choix : %s)' % (e, ', '.join(ESSENCES)))
    if i == 2: return e, (0., -45.)
    return e, (float(s.get('EG'[i] + str(r))), float(s.get('FH'[i] + str(r))))


def ecrire_peaux(doc, k, n):
    """calcule le bois des pièces pour les cotes du moment ; k = modèle (choix du bois), n = numéro du fichier"""
    points = float(doc.Bois.get('B3')) * 1e6
    for i, (code, nom, fil) in enumerate(pieces(doc)):
        f = doc.getObject(nom).Shape; e, coeur = bois_de(doc, k, i); px = min(9., math.sqrt(points / f.Area))
        poser(f, os.path.join(doc.TransientDir, 'Peau_' + code), 'p%d' % n, e, coeur, 10 * k + i + 1, fil, px)


def habiller(doc):
    if doc is None or not doc.getObject('Peau_A') or not doc.getObject('Bois'): raise RuntimeError('Ouvrez d\'abord un des modèles d\'assemblage (Kawai, Kanawa, Nejire, Sunrise).')
    doc.recompute(); m = len(doc.Reglages.getEnumerationsOfProperty('Modele')); k = doc.Reglages.getEnumerationsOfProperty('Modele').index(doc.Reglages.Modele); n = int(float(doc.Calculs.num_peau))
    ecrire_peaux(doc, k, n)
    if n >= m: doc.Calculs.set('emp_perso', repr(float(doc.Calculs.empreinte)))
    for code, *_ in pieces(doc):
        o = doc.getObject('Peau_' + code); rep = os.path.join(doc.TransientDir, o.Name); o.Urls = [os.path.join(rep, f) for f in sorted(os.listdir(rep), key=lambda f: (f.endswith('.iv'), f))]; o.touch()
    doc.recompute(); return 'Bois refait pour « %s »%s.' % (doc.Reglages.Modele, '' if n < m else ', cotes sur mesure')


if __name__ == '__main__' and not globals().get('MODULE'):
    import FreeCAD as App
    try: message = habiller(App.ActiveDocument)
    except Exception as e: message = 'Habillage impossible : %s' % e
    App.Console.PrintMessage(message + '\n')
    if App.GuiUp:
        from PySide import QtWidgets
        QtWidgets.QMessageBox.information(None, 'Habiller l\'assemblage', message)
