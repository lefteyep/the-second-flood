"""python pk.py out.jpg q yaw,.. [z= h= el= res= spp=] [body] : head only, or on the chest"""
import sys, os, time; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import iva, kopf, ek, numpy as np; from PIL import Image
o = sys.argv; kv = dict(a.split('=', 1) for a in o if '=' in a); t = time.time(); ek.Q = float(o[2]); kopf.GAME = True; P = kopf.parts(); print({p.name: len(p.v) for p in P}, round(time.time()-t, 1), flush=True)
if 'body' in o: P += iva.make(min(ek.Q, .4), ['body', 'bust', 'trim', 'collar', 'shoulder'], 'sheet', False)
import bpy, rend
for p in P: assert np.isfinite(p.v).all(), p.name; p.team = 0*p.team
bpy.ops.wm.read_factory_settings(use_empty=True); rend.build(P); rend.studio(.30); T = []; g = lambda k, d: float(kv.get(k, d)); r = tuple(int(x) for x in kv.get('res', '640x760').split('x'))
for y in o[3].split(','): f = f'/tmp/pk{os.getpid()}.jpg'; rend.shot(f, float(y), g('z', 1.70), g('h', .62), g('el', 2), r, int(kv.get('spp', 24)), (g('tx', 0), g('ty', 0))); T.append(Image.open(f).convert('RGB'))
X = Image.new('RGB', (sum(t.width for t in T), r[1])); x = 0
for t in T: X.paste(t, (x, 0)); x += t.width
X.save(o[1], quality=92)
