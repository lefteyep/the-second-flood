"""python iview.py out.jpg glbdir level,level pose|- [yaw=30] [el=50] [z=.95] [w=2.3 height of the picture in metres] [res=700x800] : finished game file as it is, sash in the race colour"""
import sys, math, os, numpy as np, iva; sys.path.append('/mnt/project-files/footmen/modelle/methode')
import bpy, irig, rend
from mathutils import Vector; from PIL import Image
out, D, LV, PO = sys.argv[1:5]; kv = dict(a.split('=') for a in sys.argv[5:]); g = lambda k, d: float(kv.get(k, d)); RES = tuple(int(x) for x in kv.get('res', '700x800').split('x')); tiles = []
for lv in LV.split(','):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{D}/Iva_{lv}.glb'); s = bpy.context.scene; o = [x for x in s.objects if x.type == 'MESH' and x.name.startswith('Iva')][0]; me = o.data
    if PO != '-':
        A = np.asarray(irig.pose(PO).skin())[:, :3]; n = len(me.vertices); W = np.zeros((n, 32)); ix = [int(q.name[1:]) for q in o.vertex_groups]
        for v in me.vertices:
            for q in v.groups: W[v.index, ix[q.group]] = q.weight
        P = np.empty(n*3, 'f'); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3); P = np.c_[-P[:, 1], P[:, 0], P[:, 2]]; T = np.einsum('nb,bij->nij', W, A); P = np.einsum('nij,nj->ni', T[..., :3], P)+T[..., 3]; me.vertices.foreach_set('co', np.c_[P[:, 1], -P[:, 0], P[:, 2]].astype('f').ravel()); a = me.attributes.get('custom_normal'); me.attributes.remove(a) if a else None; me.update()
    for x in list(s.objects):
        if x is not o: bpy.data.objects.remove(x)
    o.parent = None; o.modifiers.clear(); o.matrix_world.identity(); o.rotation_mode = 'XYZ'; o.rotation_euler = (0, 0, math.pi/2); b = [n for n in me.materials[0].node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]; b.inputs['Emission Strength'].default_value = 0
    yaw = g('yaw', 30); w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.50, .52, .60, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .8
    def sun(e, r, c): d = bpy.data.lights.new('s', 'SUN'); d.energy = e; d.color = c; d.angle = .03; rend.fixn(d); q = bpy.data.objects.new('s', d); q.rotation_euler = [math.radians(a) for a in r]; s.collection.objects.link(q)
    sun(4.2, (48, 0, yaw+90+130 if g('back', 0) else yaw+90-35), (1, .86, .68)); sun(1.2, (50, 0, yaw+90+60), (.7, .82, 1))
    gm = bpy.data.meshes.new('f'); gm.from_pydata([(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [], [(0, 1, 2, 3)]); f = bpy.data.objects.new('f', gm); s.collection.objects.link(f); fm = bpy.data.materials.new('f'); fm.use_nodes = True; fm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.16, .145, .12, 1); gm.materials.append(fm)
    c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(c); s.camera = c; el = math.radians(g('el', 50)); a = math.radians(yaw); d = Vector((math.cos(a)*math.cos(el), math.sin(a)*math.cos(el), math.sin(el))); c.data.sensor_fit = 'VERTICAL'; c.data.angle = math.radians(24); c.location = Vector((g('tx', 0), g('ty', 0), g('z', .95)))+d*(g('w', 2.3)/2/math.tan(math.radians(12))); c.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    s.render.engine = 'CYCLES'; s.cycles.samples = 20; s.cycles.use_denoising = True; s.cycles.max_bounces = 3; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.render.resolution_x, s.render.resolution_y = RES; f = f'/tmp/iv{os.getpid()}.png'; s.render.filepath = f; bpy.ops.render.render(write_still=True); tiles.append(Image.open(f).convert('RGB'))
X = Image.new('RGB', (RES[0]*len(tiles), RES[1])); [X.paste(t, (RES[0]*i, 0)) for i, t in enumerate(tiles)]; X.save(out, quality=92)
