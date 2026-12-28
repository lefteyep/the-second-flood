"""python pview.py out.jpg FILE.glb 0,1,2 pose|- [yaw] [front] [dist=4.6]: like yview, but shows the packed game file itself with its own head.
python yview.py out.jpg glbdir level,level pose|- [yaw] : finished game GLB seen from the game camera (50 degrees), large and at game size, with the current head"""
import sys, os, math, numpy as np; sys.path.append('/mnt/project-files/footmen/modelle/methode'); sys.path.insert(0, '/home/claude/y')
import bpy, yrig, yrsa, rend, kit
from mathutils import Vector
from PIL import Image
out, D, LV, PO = sys.argv[1:5]; yaw = float(sys.argv[5]) if len(sys.argv) > 5 else 30; big = 'front' in sys.argv; tiles = []
heads = []
if PO != '-': yrig.posed(heads, PO)
T_ = np.minimum(3, np.array(kit.hexc('#2c55b0'))[:3]*2.6)
for lv in LV.split(','):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=D); s = bpy.context.scene; ms = [x for x in s.objects if x.type == 'MESH' and x.name.split('.')[0] in (f'LOD{lv}',)]; assert len(ms) == 1, [x.name for x in s.objects]
    for o in ms:
        me = o.data
        if PO != '-':
            A = np.asarray(yrig.pose(PO).skin())[:, :3]; n = len(me.vertices); W = np.zeros((n, 32)); ix = [int(g.name[1:]) for g in o.vertex_groups]
            for v in me.vertices:
                for g in v.groups: W[v.index, ix[g.group]] = g.weight
            P = np.empty(n*3, 'f'); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3); R = np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1.]]); P = P@R.T.T if 0 else np.c_[-P[:, 1], P[:, 0], P[:, 2]]; Tm = np.einsum('nb,bij->nij', W, A); P = np.einsum('nij,nj->ni', Tm[..., :3], P)+Tm[..., 3]; me.vertices.foreach_set('co', np.c_[P[:, 1], -P[:, 0], P[:, 2]].astype('f').ravel()); me.update()
            try: a = me.attributes.get('custom_normal'); me.attributes.remove(a) if a else None
            except Exception as e: print(e)
    for x in list(s.objects):
        if x not in ms: bpy.data.objects.remove(x)
    for o in ms:
        o.parent = None; o.modifiers.clear(); o.matrix_world.identity(); o.rotation_mode = 'XYZ'; o.rotation_euler = (0, 0, math.pi/2); nt = o.data.materials[0].node_tree; b = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]; l = b.inputs['Base Color'].links[0]; ti = [n for n in nt.nodes if n.type == 'TEX_IMAGE' and n.image and n.image == getattr(l.from_node, 'image', None)] or [n for n in nt.nodes if n.type == 'TEX_IMAGE']; ti[0].image.alpha_mode = 'CHANNEL_PACKED'; x = nt.nodes.new('ShaderNodeMixRGB'); x.blend_type = 'MULTIPLY'; fs = l.from_socket; nt.links.new(ti[0].outputs['Alpha'], x.inputs[0]); nt.links.new(fs, x.inputs[1]); x.inputs[2].default_value = (*T_, 1); nt.links.new(x.outputs[0], b.inputs['Base Color']); b.inputs['Alpha'].default_value = 1; [nt.links.remove(q) for q in list(b.inputs['Alpha'].links)]
    if heads: rend.build([h.copy() for h in heads])
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.50, .52, .60, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .8
    def sun(e, r, c): d = bpy.data.lights.new('s', 'SUN'); d.energy = e; d.color = c; d.angle = .03; rend.fixn(d); q = bpy.data.objects.new('s', d); q.rotation_euler = [math.radians(a) for a in r]; s.collection.objects.link(q)
    sun(4.2, (48, 0, yaw+90+130), (1, .86, .68)); sun(1.2, (50, 0, yaw+90-40), (.7, .82, 1))
    gm = bpy.data.meshes.new('f'); gm.from_pydata([(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [], [(0, 1, 2, 3)]); g = bpy.data.objects.new('f', gm); s.collection.objects.link(g); fm = bpy.data.materials.new('f'); fm.use_nodes = True; fm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.16, .145, .12, 1); gm.materials.append(fm)
    c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(c); s.camera = c; el = math.radians(8 if big else 50); a = math.radians(yaw); d = Vector((math.cos(a)*math.cos(el), math.sin(a)*math.cos(el), math.sin(el))); c.data.angle = math.radians(24); C = Vector((0, 0, .95)); DI = [float(q[5:]) for q in sys.argv if q.startswith('dist=')]; c.location = C+d*(DI[0] if DI else 4.6 if big or PO == '-' else 5.4); c.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    s.render.engine = 'CYCLES'; s.cycles.samples = 24; s.cycles.use_denoising = True; s.cycles.max_bounces = 3; s.view_settings.view_transform = 'AgX'; s.render.resolution_x, s.render.resolution_y = (800, 900); f = f'/tmp/yv_{os.path.basename(out)}_{lv}.png'; s.render.filepath = f; bpy.ops.render.render(write_still=True); tiles.append(Image.open(f).convert('RGB'))
X = Image.new('RGB', (800*len(tiles), 900)); [X.paste(t, (800*i, 0)) for i, t in enumerate(tiles)]; X.save(out, quality=92)
