"""python blattpose.py out.jpg spiel.glb [exp] : finished game file in the sheet's pose, soft studio light and scale, right beside the sheet"""
import sys, math, bpy, numpy as np
from mathutils import Vector; from PIL import Image
out, glb = sys.argv[1:3]; EX = float(sys.argv[3]) if len(sys.argv) > 3 else 0.; K = .00209
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=glb); s = bpy.context.scene
m = sorted([o for o in s.objects if o.type == 'MESH' and len(o.vertex_groups)], key=lambda o: -len(o.data.vertices))[0]
for o in s.objects: o.hide_render = o is not m
m.parent = None; m.matrix_world.identity(); [m.modifiers.remove(x) for x in list(m.modifiers)]
# the game's own colouring: base * mix(1, team, mask)
mt = m.data.materials[0]; nt = mt.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); L = nt.links.new
im = b.inputs['Base Color'].links[0].from_node
while im.type != 'TEX_IMAGE': im = next(l.from_node for i in im.inputs for l in i.links)
im.image.alpha_mode = 'CHANNEL_PACKED'; x = nt.nodes.new('ShaderNodeMixRGB'); x.blend_type = 'MULTIPLY'; L(im.outputs['Alpha'], x.inputs[0]); L(im.outputs['Color'], x.inputs[1]); x.inputs[2].default_value = (.0369*1.32, .1010*1.32, .3014*1.32, 1); L(x.outputs[0], b.inputs['Base Color'])
ml = b.inputs['Metallic'].links[0].from_socket; h = nt.nodes.new('ShaderNodeMath'); h.operation = 'MULTIPLY'; h.inputs[1].default_value = .5; L(ml, h.inputs[0]); L(h.outputs[0], b.inputs['Metallic'])
y = nt.nodes.new('ShaderNodeMixRGB'); y.blend_type = 'MULTIPLY'; L(ml, y.inputs[0]); L(x.outputs[0], y.inputs[1]); y.inputs[2].default_value = (.66, .66, .66, 1); L(y.outputs[0], b.inputs['Base Color'])
for l in list(b.inputs['Alpha'].links): nt.links.remove(l)
b.inputs['Alpha'].default_value = 1; b.inputs['Emission Strength'].default_value = 0
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; q = w.node_tree.nodes['Background'].inputs; q[0].default_value = (.62, .65, .70, 1); q[1].default_value = .30; s.render.film_transparent = True
def lamp(a, el, e, size, col):
    o = bpy.data.objects.new('l', bpy.data.lights.new('l', 'AREA')); o.data.energy = e; o.data.size = size; o.data.color = col; d = Vector((math.sin(a)*math.cos(el), -math.cos(a)*math.cos(el), math.sin(el))); o.location = Vector((0, 0, 1))+d*4; o.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); s.collection.objects.link(o); return o
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(c); s.camera = c; c.data.type = 'ORTHO'; H = 915; WD = 470; c.data.ortho_scale = H*K; s.render.resolution_x, s.render.resolution_y = WD*2, H*2
s.render.engine = 'CYCLES'; s.cycles.samples = 24; s.cycles.use_denoising = True; s.cycles.max_bounces = 3; s.view_settings.view_transform = 'Standard'; s.view_settings.exposure = EX; T = []
S = Image.open('/mnt/project-files/footmen/bilder/v3/menschen-yrsa-modellblatt.png').convert('RGB')
for i, a in enumerate((0, math.pi)):
    ls = [lamp(a-.5, .95, 210, 1.6, (1, .95, .88)), lamp(a+.9, .35, 50, 3, (.85, .92, 1)), lamp(a+2.6, .7, 60, 1.5, (.9, .95, 1))]
    c.location = (5*math.sin(a), -5*math.cos(a), (H/2-10)*K); c.rotation_euler = (math.pi/2, 0, a); s.render.filepath = f'{out}{i}.png'; bpy.ops.render.render(write_still=True); [bpy.data.objects.remove(l) for l in ls]
    r = Image.open(s.render.filepath).convert('RGBA'); g = Image.new('RGB', r.size, (101, 101, 101)); g.paste(r, (0, 0), r); T.append(g)
f = lambda b: S.crop(b).resize(((b[2]-b[0])*2, (b[3]-b[1])*2), 3); cl = Image.new('RGB', (700, H*2), (101, 101, 101)); cl.paste(f((1325, 215, 1670, 905)), (5, 270))
t = [f((20, 5, 490, 920)), T[0], cl, T[1]]; X = Image.new('RGB', (sum(i.width for i in t)+60, H*2), (40, 40, 40)); x = 0
for i in t: X.paste(i, (x, 0)); x += i.width+20
X.resize((X.width*2//3, X.height*2//3), 3).save(out, quality=93)
