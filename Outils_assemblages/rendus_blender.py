# -*- coding: utf-8 -*-
"""Rendus Blender (Cycles, processeur) des assemblages, à partir des fichiers de rendus_export.py."""
import json, math, os, sys, time
import numpy as np, bpy, mathutils
from mathutils import Matrix, Vector
ICI = os.path.dirname(os.path.abspath(__file__)); R = os.environ.get('RENDU', os.path.join(ICI, 'rendu')); E = .01        # 1 unité Blender = 100 mm


def neuf(L, H, ech, fond=(.80, .79, .77)):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = ech; s.cycles.use_denoising = True; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .02
    s.cycles.max_bounces = 5; s.cycles.diffuse_bounces = 3; s.cycles.glossy_bounces = 2; s.render.resolution_x, s.render.resolution_y = L, H; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .25
    s.render.use_persistent_data = True; w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (*fond, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55
    m = bpy.data.materials.new('sol'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.62, .605, .58, 1); b.inputs['Roughness'].default_value = .85
    me = bpy.data.meshes.new('sol'); g = 60.; n = 24; v = [(-g, -g, 0), (g, -g, 0)]; f = []      # sol raccordé au mur par un arrondi
    P = [(-g, 0.)] + [(14 + 8 * math.sin(a), 8 - 8 * math.cos(a)) for a in [math.pi / 2 * i / n for i in range(n + 1)]] + [(22, 60)]
    v = [(x, y, z) for y, z in P for x in (-g, g)]; f = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(P) - 1)]; me.from_pydata(v, [], f); me.materials.append(m); o = bpy.data.objects.new('sol', me); s.collection.objects.link(o)
    for p in me.polygons: p.use_smooth = True
    return s


def lampe(s, pos, vise, taille, watts, coul=(1, 1, 1)):
    l = bpy.data.lights.new('l', 'AREA'); l.size = taille; l.energy = watts; l.color = coul; o = bpy.data.objects.new('l', l); o.location = pos; o.rotation_euler = (Vector(vise) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler(); s.collection.objects.link(o)


def camera(s, pos, vise, focale=70, ortho=None):
    c = bpy.data.cameras.new('c'); c.lens = focale; o = bpy.data.objects.new('c', c); o.location = pos; o.rotation_euler = (Vector(vise) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler(); s.collection.objects.link(o); s.camera = o
    if ortho: c.type = 'ORTHO'; c.ortho_scale = ortho
    return o


_mat = {}
def matiere(nom, relief=.35, arete=.45):
    if nom in _mat and _mat[nom] in bpy.data.materials: return bpy.data.materials[_mat[nom]]
    m = bpy.data.materials.new(nom); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; im = t.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(os.path.join(R, nom + '.jpg')); im.interpolation = 'Cubic'
    t.links.new(im.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .52; b.inputs['Specular IOR Level'].default_value = .35
    bv = t.nodes.new('ShaderNodeBevel'); bv.samples = 4; bv.inputs[0].default_value = arete * E; bu = t.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = relief; bu.inputs['Distance'].default_value = .0008; t.links.new(im.outputs[0], bu.inputs['Height']); t.links.new(bv.outputs[0], bu.inputs['Normal']); t.links.new(bu.outputs[0], b.inputs['Normal'])
    _mat[nom] = m.name; return m


def piece(s, nom, M):
    """M : matrice 4 x 4 en mm (place dans l'assemblage puis dans la scène)"""
    d = np.load(os.path.join(R, nom + '.npz')); me = bpy.data.meshes.get(nom)
    if me is None:
        me = bpy.data.meshes.new(nom); me.from_pydata((d['p'] * E).tolist(), [], d['t'].tolist()); uv = me.uv_layers.new(name='uv'); idx = np.zeros(len(me.loops), int); me.loops.foreach_get('vertex_index', idx); uv.data.foreach_set('uv', d['uv'][idx].ravel()); me.materials.append(matiere(nom)); me.update()
    o = bpy.data.objects.new(nom, me); W = Matrix(M).copy(); W.translation = W.translation * E; o.matrix_world = W; s.collection.objects.link(o); return o


_J = {}
def donnees(quoi):
    if quoi not in _J: _J[quoi] = json.load(open(os.path.join(R, quoi + '.json')))
    return _J[quoi]


def assemblage(s, quoi, k, ecl=0, pos=0, base=Matrix(), pieces=None, places=None):
    """pose l'assemblage ; base : matrice en mm appliquée à l'ensemble ; renvoie les objets"""
    J = donnees(quoi)[str(k)]['places']; r = {}
    p = J['%d_%d' % (pos, ecl)]
    for c, M in p.items():
        if pieces and c not in pieces: continue
        r[c] = piece(s, '%s_%d_%s' % (quoi, k, c), base @ Matrix(M))
    return r


def poser_au_sol(objs, z=0.):
    """descend un groupe d'objets jusqu'au sol"""
    bpy.context.view_layer.update(); m = min((o.matrix_world @ v.co).z for o in objs for v in o.data.vertices)
    for o in objs: w = o.matrix_world.copy(); w.translation.z += z - m; o.matrix_world = w
    bpy.context.view_layer.update()


def boite(objs):
    bpy.context.view_layer.update(); P = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]; a = Vector([min(p[i] for p in P) for i in range(3)]); b = Vector([max(p[i] for p in P) for i in range(3)]); return a, b


def cadrer(s, objs, direction, focale=70, marge=1.06, decal=(0, 0)):
    """place la caméra dans une direction donnée pour que tous les objets tiennent dans l'image"""
    bpy.context.view_layer.update(); P = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]; a, b = boite(objs); c = (a + b) / 2; d = Vector(direction).normalized(); cam = camera(s, c + d * 10, c, focale); s.render.film_transparent = False
    q = d.to_track_quat('Z', 'Y'); q = (-d).to_track_quat('-Z', 'Y'); X, Y = q @ Vector((1, 0, 0)), q @ Vector((0, 1, 0)); asp = s.render.resolution_x / s.render.resolution_y; tx = 18 / focale; ty = tx / asp
    for _ in range(30):      # recentrage puis recul, jusqu'à ce que le cadre soit juste
        D = [(p - cam.location) for p in P]; z = [max(1e-3, -v.dot(d)) for v in D]; u = [v.dot(X) / w / tx for v, w in zip(D, z)]; v_ = [v.dot(Y) / w / ty for v, w in zip(D, z)]
        dist = (cam.location - c).dot(d); cam.location += X * ((max(u) + min(u)) / 2 - decal[0]) * tx * dist * .9 + Y * ((max(v_) + min(v_)) / 2 - decal[1]) * ty * dist * .9
        f = max((max(u) - min(u)) / 2, (max(v_) - min(v_)) / 2) * marge; cam.location += d * dist * (f - 1) * .8
    cam.rotation_euler = q.to_euler(); return cam


def eclairer(s, objs, force=1.):
    a, b = boite(objs); c = (a + b) / 2; r = max((b - a).length, .5); k = force * r * r
    lampe(s, c + Vector((-1.3, -1.1, 1.9)) * r, c, 1.3 * r, 62 * k, (1, .965, .91)); lampe(s, c + Vector((1.7, -1.2, 1.0)) * r, c, 1.6 * r, 15 * k, (.90, .95, 1)); lampe(s, c + Vector((.3, 1.6, 1.7)) * r, c, 1.2 * r, 22 * k)


def rendre(s, fichier, qualite=90):
    s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = qualite; s.render.filepath = fichier; t = time.time(); bpy.ops.render.render(write_still=True); print(os.path.basename(fichier), '%.0f s' % (time.time() - t), flush=True)
