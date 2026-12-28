"""four views like the painted sheet, soft grey studio: python sheetview.py out.jpg Q height"""
import sys, time, os, math, numpy as np
import maelis, bpy, rend; from PIL import Image
out, q, R = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]); import nachform; maelis.STANDS = True; P = nachform.make(q, 'sheet', (np.array([0, -4., 1.2]), np.array([0, 0, 1.])), os.environ.get('GEMALT'), log=lambda *a: None)
print('faces', sum(len(p.f) for p in P))
bpy.ops.wm.read_factory_settings(use_empty=True); rend.build(P, team=(.0140*1.5, .0365*1.5, .0232*1.5)); rend.studio(.17)
w = bpy.context.scene.world.node_tree.nodes['Background'].inputs; w[0].default_value = (.5, .5, .5, 1); w[1].default_value = 1.
def light(yaw):
    from mathutils import Vector
    for o in [o for o in bpy.data.objects if o.type == 'LIGHT']: bpy.data.objects.remove(o)
    for az, el, size, e in ((-35, 50, 2.6, 330), (45, 25, 4, 120), (170, 45, 2, 140)):
        l = bpy.data.lights.new('l', 'AREA'); l.energy = e; l.size = size; rend.fixn(l); o = bpy.data.objects.new('l', l); bpy.context.scene.collection.objects.link(o); a = math.radians(yaw+az); e_ = math.radians(el); T = Vector((0, 0, 1.1)); p = T+Vector((math.cos(a)*math.cos(e_), math.sin(a)*math.cos(e_), math.sin(e_)))*5; o.location = p; o.rotation_euler = (T-p).to_track_quat('-Z', 'Y').to_euler()
rend.light = light; T = []
if os.environ.get('KURZ'):
    for i, yaw in enumerate((0, 140)): rend.shot(f'/tmp/w_{i}.jpg', yaw, 1.009, 2.169, 12, (int(R*.55), R))
    sys.exit()
for i, (yaw, el, w_) in enumerate(((0, 1, .52), (90, 1, .36), (180, 1, .52), (0, 45, .56))): f = f'/tmp/v_{i}.jpg'; rend.shot(f, yaw, 1.009 if el < 9 else .95, 2.169, el, (int(R*w_), R)); T.append(Image.open(f).copy())
rend.shot('/tmp/v_9.jpg', 0, 1.18, 2.5, 1, (int(R*.14), R), tgt=(0, -4.)); rend.shot('/tmp/v_8.jpg', 0, 2.03, .85, 1, (int(R*.30), R), tgt=(0, -4.)); T += [Image.open('/tmp/v_9.jpg').copy(), Image.open('/tmp/v_8.jpg').copy()]
X = Image.new('RGB', (sum(t.width for t in T), R)); x = 0
for t in T: X.paste(t, (x, 0)); x += t.width
s = Image.open('magierin.png').convert('RGB').crop((70, 0, 2160, 724)); s = s.resize((X.width, round(s.height*X.width/s.width)), 3); Y = Image.new('RGB', (X.width, X.height+s.height+10), (30, 30, 30)); Y.paste(s, (0, 0)); Y.paste(X, (0, s.height+10)); Y.save(out, quality=92); X.save(out.replace('.jpg', '-modell.jpg'), quality=92)
