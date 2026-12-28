"""python clipshot.py out.jpg PANEL clip:frac,... yaw : unpainted parts in the real movements, from 50 degrees"""
import sys, json, math, numpy as np; sys.path.append('/mnt/project-files/footmen/modelle/methode'); import bpy, yrsa, yrig, rend
from mathutils import Vector; from PIL import Image
out, yrig.PANEL, L, yaw = sys.argv[1], float(sys.argv[2]), sys.argv[3].split(','), float(sys.argv[4]); S = '/mnt/project-files/footmen/modelle/bewegungen/yrsa/skripte/out/yrsa.'; B = json.load(open(S+'json')); D = np.fromfile(S+'bin', '<f4').reshape(-1, 32, 3, 4).astype(float); R = np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0.]]); C = {c['name']: c for c in B['clips']}
P = yrsa.make(.3, hands='game', cloak_on=True); W = [yrig.weights(p) for p in P]; t = []
for k in L:
    n, f = k.split(':'); M = D[C[n]['start']+int(float(f)*(C[n]['frames']-1))]; bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; Q = []
    for p, w in zip(P, W): q = p.copy(); T = np.einsum('nb,bij->nij', w, M); q.v = (np.einsum('nij,nj->ni', T[..., :3], p.v@R.T)+T[..., 3])@R; Q.append(q)
    rend.build(Q); w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[1].default_value = 1.2; w.node_tree.nodes['Background'].inputs[0].default_value = (.5, .52, .6, 1); d = bpy.data.lights.new('s', 'SUN'); d.energy = 4; rend.fixn(d); q = bpy.data.objects.new('s', d); q.rotation_euler = (math.radians(45), 0, math.radians(yaw+90-50)); s.collection.objects.link(q)
    c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(c); s.camera = c; a, e = math.radians(yaw), math.radians(50); d = Vector((math.cos(a)*math.cos(e), math.sin(a)*math.cos(e), math.sin(e))); hp = M[1]; o = (hp[:, :3]@np.array([0, 1., 0])+hp[:, 3])@R; c.data.angle = math.radians(24); c.location = Vector(o)+d*4.2; c.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    s.render.engine = 'CYCLES'; s.cycles.samples = 12; s.cycles.use_denoising = True; s.cycles.max_bounces = 2; s.render.resolution_x, s.render.resolution_y = 520, 600; f = out+n+'.png'; s.render.filepath = f; bpy.ops.render.render(write_still=True); t.append(Image.open(f).convert('RGB'))
X = Image.new('RGB', (520*len(t), 600)); [X.paste(i, (520*k, 0)) for k, i in enumerate(t)]; X.save(out)
