"""python pv.py out.jpg q yaw,yaw.. [z= h= el= tx= ty= res= spp=] [only=a,b] [hands=game] [noweapon] : quick look at the shape"""
import sys, os, time; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import iva, bpy, rend, numpy as np; from PIL import Image
o = sys.argv; kv = dict(a.split('=', 1) for a in o if '=' in a); t = time.time()
P = iva.make(float(o[2]), kv['only'].split(',') if 'only' in kv else None, kv.get('hands', 'sheet'), 'noweapon' not in o); print('made', round(time.time()-t, 1), sum(len(p.v) for p in P), flush=True)
if 'head' in o: import kopf; kopf.FINE = 'fine' not in kv or kv['fine'] != '0'; kopf.GAME = not kopf.FINE; P += kopf.parts()
if 'pose' in kv: import irig; irig.posed(P, kv['pose'])
for p in P: assert np.isfinite(p.v).all(), p.name; p.team = 0*p.team
bpy.ops.wm.read_factory_settings(use_empty=True); rend.build(P); rend.studio(.30); clay = 'clay' in o
if clay:
    m = bpy.data.materials.new('clay'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.42, .40, .38, 1); b.inputs['Roughness'].default_value = .6; bpy.context.view_layer.material_override = m
T = []; g = lambda k, d: float(kv.get(k, d)); r = tuple(int(x) for x in kv.get('res', '520x730').split('x'))
for y in o[3].split(','): f = f'/tmp/pv{os.getpid()}.jpg'; rend.shot(f, float(y), g('z', .98), g('h', 2.12), g('el', 3), r, int(kv.get('spp', 12)), (g('tx', 0), g('ty', 0))); T.append(Image.open(f).convert('RGB'))
X = Image.new('RGB', (sum(t.width for t in T), r[1])); x = 0
for t in T: X.paste(t, (x, 0)); x += t.width
X.save(o[1], quality=90)
