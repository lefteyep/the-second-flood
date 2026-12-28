"""python tonbild.py out.jpg spiel.glb : the finished game file in plain clay (no colours, relief kept), front, side and face close up, beside the sheet"""
import sys, math, bpy, numpy as np
from mathutils import Vector; from PIL import Image
out, glb = sys.argv[1:3]; EX = float(sys.argv[3]) if len(sys.argv) > 3 else 0.; K = .00209
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=glb); s = bpy.context.scene
m = sorted([o for o in s.objects if o.type == 'MESH' and len(o.vertex_groups)], key=lambda o: -len(o.data.vertices))[0]
for o in s.objects: o.hide_render = o is not m
m.parent = None; m.matrix_world.identity(); [m.modifiers.remove(x) for x in list(m.modifiers)]
mt = m.data.materials[0]; nt = mt.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
for k in ('Base Color', 'Metallic', 'Roughness', 'Alpha', 'Emission Color'):
    for l in list(b.inputs[k].links): nt.links.remove(l)
b.inputs['Base Color'].default_value = (.42, .40, .38, 1); b.inputs['Metallic'].default_value = 0; b.inputs['Roughness'].default_value = .62; b.inputs['Alpha'].default_value = 1; b.inputs['Emission Strength'].default_value = 0
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; q = w.node_tree.nodes['Background'].inputs; q[0].default_value = (.62, .65, .70, 1); q[1].default_value = .30; s.render.film_transparent = True
def lamp(a, el, e, size, col):
    o = bpy.data.objects.new('l', bpy.data.lights.new('l', 'AREA')); o.data.energy = e; o.data.size = size; o.data.color = col; d = Vector((math.sin(a)*math.cos(el), -math.cos(a)*math.cos(el), math.sin(el))); o.location = Vector((0, 0, 1))+d*4; o.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); s.collection.objects.link(o); return o
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(c); s.camera = c; c.data.type = 'ORTHO'; H = 915; WD = 470; c.data.ortho_scale = H*K; s.render.resolution_x, s.render.resolution_y = WD*2, H*2
s.render.engine = 'CYCLES'; s.cycles.samples = 24; s.cycles.use_denoising = True; s.cycles.max_bounces = 3; s.view_settings.view_transform = 'Standard'; s.view_settings.exposure = EX; T = []
S = Image.open('/mnt/project-files/footmen/bilder/v3/menschen-yrsa-modellblatt.png').convert('RGB')
# azimuth, scale of the picture in sheet pixels (width, height), centre (x sideways, z up) in metres. In the file she stands facing -Y
for i, (a, WD, H, z) in enumerate(((0, 470, 915, .936), (math.pi/2, 470, 915, .936), (0, 130, 150, 1.735), (math.pi/2, 130, 150, 1.735))):
    ls = [lamp(a-.75, .8, 230, 1.0, (1, .97, .93)), lamp(a+1.0, .3, 35, 3, (.9, .95, 1)), lamp(a+2.7, .8, 110, 1.2, (.95, .97, 1))]
    s.render.resolution_y = 1220; s.render.resolution_x = 1220*WD//H; c.data.ortho_scale = max(H, WD)*K
    c.location = (5*math.sin(a), -5*math.cos(a), z); c.rotation_euler = (math.pi/2, 0, a); s.render.filepath = f'{out}{i}.png'; bpy.ops.render.render(write_still=True); [bpy.data.objects.remove(l) for l in ls]
    r = Image.open(s.render.filepath).convert('RGBA'); g = Image.new('RGB', r.size, (70, 72, 75)); g.paste(r, (0, 0), r); T.append(g)
def f(x, z, WD, H): cy = 910-z/K; return S.crop((int(x-WD/2), int(cy-H/2), int(x+WD/2), int(cy+H/2))).resize((1220*WD//H, 1220), 3)
t = [f(261, .936, 470, 915), T[0], f(618, .936, 300, 915), T[1]]; u = [f(261, 1.735, 130, 150), T[2], f(616, 1.735, 130, 150), T[3]]
for n, t in (('', t), ('-gesicht', u)):
    X = Image.new('RGB', (sum(i.width for i in t)+20*(len(t)-1), 1220), (40, 40, 40)); x = 0
    for i in t: X.paste(i, (x, 0)); x += i.width+20
    X.save(out.replace('.jpg', n+'.jpg'), quality=93)
