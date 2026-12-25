# -*- coding: utf-8 -*-
"""Exporte les STEP et le STL des quatre assemblages, sans la fenêtre de FreeCAD (voir batir.py)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import batir
batir.tout()
