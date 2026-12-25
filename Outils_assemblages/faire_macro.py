# -*- coding: utf-8 -*-
"""Assemble « Habiller_assemblage.FCMacro » à partir de bois.py, habillage.py et macro_fin.py : la macro tient en un seul fichier."""
import os, re
ICI = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else os.getcwd()
def texte_macro():
    l = lambda n: open(os.path.join(ICI, n), encoding='utf-8').read()
    b, h, f = l('bois.py'), l('habillage.py'), l('macro_fin.py')
    corps = lambda s: s[s.index('"""', s.index('"""') + 3) + 3:]
    b = corps(b).replace('import numpy as np\n', '', 1); h = re.sub(r'(?s)^.*?\nMARGE', '\nMARGE', corps(h), count=1)
    t = '''# -*- coding: utf-8 -*-
"""Habiller l'assemblage : calcule le bois des pièces du modèle ouvert et le pose dessus.

Les modèles préréglés sont déjà habillés. Cette macro sert après une cote modifiée, ou pour changer d'essence
dans la feuille « Bois ». Menu Macro > Macros > Exécuter, modèle ouvert ; compter quelques secondes.
La couleur est calculée en chaque point du volume : le fil et les cernes passent d'une face à l'autre. Aucune photo.
"""
import math, os
import numpy as np
'''
    return t + '\n# ---------------------------------------------------------------- bois calculé en volume' + b.rstrip() + '\n\n\n# ---------------------------------------------------------------- peau texturée d\'une pièce à faces planes' + h.rstrip() + '\n' + f
if __name__ == '__main__':
    import sys
    open(sys.argv[1] if len(sys.argv) > 1 else 'Habiller_assemblage.FCMacro', 'w', encoding='utf-8').write(texte_macro())
