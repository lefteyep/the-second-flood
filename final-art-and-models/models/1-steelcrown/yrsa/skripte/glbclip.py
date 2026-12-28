"""python glbclip.py out.jpg glb clip:frac,... yaw : die fertige Spieldatei (Rohfassung) mit Kopf und Texturen in echten Bewegungen, 50 Grad"""
import sys, json, math, numpy as np, bpy
from mathutils import Vector; from PIL import Image
out, glb, L, yaw = sys.argv[1], sys.argv[2], sys.argv[3].split(','), math.radians(float(sys.argv[4]))
S = '/mnt/project-files/footmen/modelle/bewegungen/yrsa/skripte/out/yrsa.'; B = json.load(open(S+'json')); D = np.fromfile(S+'bin', '<f4').reshape(-1, 32, 3, 4).astype(float); C = {c['name']: c for c in B['clips']}
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=glb); s = bpy.context.scene
ms = sorted([o for o in s.objects if o.type == 'MESH' and len(o.vertex_groups)], key=lambda o: -len(o.data.vertices)); m = ms[0]
for o in s.objects: o.hide_render = o is not m
m.parent = None; m.matrix_world.identity(); [m.modifiers.remove(x) for x in list(m.modifiers)]
n = len(m.data.vertices); v = np.empty(n*3); m.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3); g = np.c_[v[:, 0], v[:, 2], -v[:, 1]]; print('hoehe', g[:, 1].min(), g[:, 1].max(), len(ms))
ix = [int(''.join(c for c in vg.name if c.isdigit())) for vg in m.vertex_groups]; W = np.zeros((n, 32))
for p in m.data.vertices:
    for q in p.groups: W[p.index, ix[q.group]] += q.weight
W /= W.sum(1, keepdims=True)
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background'].inputs; b[0].default_value = (.5, .52, .6, 1); b[1].default_value = 1.
u = bpy.data.objects.new('u', bpy.data.lights.new('u', 'SUN')); u.data.energy = 4; u.rotation_euler = (math.radians(45), 0, yaw+math.radians(40)); s.collection.objects.link(u)
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(c); s.camera = c; c.data.angle = math.radians(24)
s.render.engine = 'CYCLES'; s.cycles.samples = 12; s.cycles.use_denoising = True; s.cycles.max_bounces = 2; s.render.resolution_x, s.render.resolution_y = 520, 600; t = []
for k in L:
    a, f = k.split(':'); M = D[C[a]['start']+int(float(f)*(C[a]['frames']-1))]; T = np.einsum('nb,bij->nij', W, M); q = np.einsum('nij,nj->ni', T[..., :3], g)+T[..., 3]
    m.data.vertices.foreach_set('co', np.c_[q[:, 0], -q[:, 2], q[:, 1]].ravel()); m.data.update()
    h = M[1, :, :3]@np.array([0, 1., 0])+M[1, :, 3]; o = Vector((h[0], -h[2], h[1]+.15)); e = math.radians(50); d = Vector((math.sin(yaw)*math.cos(e), -math.cos(yaw)*math.cos(e), math.sin(e)))
    c.location = o+d*4.6; c.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); s.render.filepath = f'{out}{a}.png'; bpy.ops.render.render(write_still=True); t.append(Image.open(s.render.filepath).convert('RGB'))
X = Image.new('RGB', (520*len(t), 600)); [X.paste(i, (520*k, 0)) for k, i in enumerate(t)]; X.save(out)
