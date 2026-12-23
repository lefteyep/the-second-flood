"""kit.view: quick Cycles pictures of raw meshes (clay or material colours) and the studio used by preview.py"""
import bpy, addon_utils, numpy as np, math
from .core import *

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); addon_utils.enable('cycles'); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; return s
def to_bpy(m, name='m', col=None, smooth_=True):
    me = bpy.data.meshes.new(name); me.vertices.add(len(m.V)); me.vertices.foreach_set('co', m.V.astype(np.float32).ravel()); nf = len(m.F)
    me.loops.add(nf * 3); me.loops.foreach_set('vertex_index', m.F.astype(np.int32).ravel()); me.polygons.add(nf); me.polygons.foreach_set('loop_start', np.arange(nf, dtype=np.int32) * 3)
    me.polygons.foreach_set('use_smooth', np.full(nf, smooth_)); me.update(calc_edges=True)
    if col is not None:
        a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[col, np.ones(len(col))].astype(np.float32).ravel())
    if m.UV is not None:
        u = me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', m.UV.astype(np.float32).ravel())
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def srgb2lin(c): c = np.asarray(c, float); return np.where(c < .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def lin2srgb(c): c = np.clip(c, 0, None); return np.where(c < .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)

def studio(s, center=(0, 0, 1), size=2.2, bg=.2, floor=True, spp=24, strength=1.):
    w = bpy.data.worlds.new('w'); s.world = w; nt = w.node_tree; w.use_nodes = True; nt = w.node_tree; n = nt.nodes; n.clear()
    out = n.new('ShaderNodeOutputWorld'); mix = n.new('ShaderNodeMixShader'); lp = n.new('ShaderNodeLightPath'); b1 = n.new('ShaderNodeBackground'); b2 = n.new('ShaderNodeBackground')
    # environment: sky gradient with soft boxes so that metal has something to reflect
    tc = n.new('ShaderNodeTexCoord'); sep = n.new('ShaderNodeSeparateXYZ'); ramp = n.new('ShaderNodeValToRGB'); mp = n.new('ShaderNodeMapRange'); mp.inputs[1].default_value = -1; nt.links.new(tc.outputs['Generated'], sep.inputs[0]); nt.links.new(sep.outputs['Z'], mp.inputs[0]); nt.links.new(mp.outputs[0], ramp.inputs[0])
    e = ramp.color_ramp.elements; e[0].position = .30; e[0].color = (.05, .045, .04, 1); e[1].position = 1; e[1].color = (.85, .95, 1.1, 1); x = e.new(.5); x.color = (.16, .17, .19, 1); x = e.new(.62); x.color = (.42, .46, .52, 1)
    nt.links.new(ramp.outputs[0], b1.inputs[0]); b1.inputs[1].default_value = .9 * strength; b2.inputs[0].default_value = (bg, bg, bg * 1.01, 1)
    nt.links.new(lp.outputs['Is Camera Ray'], mix.inputs[0]); nt.links.new(b1.outputs[0], mix.inputs[1]); nt.links.new(b2.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], out.inputs[0])
    c = np.asarray(center, float)
    def area(pos, power, sz, col):
        l = bpy.data.lights.new('a', 'AREA'); l.energy = power * size ** 2 / 4 * strength; l.size = sz * size; l.color = col; o = bpy.data.objects.new('a', l); s.collection.objects.link(o); o.location = c + np.asarray(pos) * size
        d = -np.asarray(pos, float); o.rotation_euler = __import__('mathutils').Vector(d).to_track_quat('-Z', 'Y').to_euler()
    area((-1.0, -1.1, 1.5), 260, .7, (1, .95, .87)); area((1.4, -.7, .6), 60, 1.2, (.75, .85, 1)); area((.7, 1.4, 1.2), 200, .7, (.85, .92, 1)); area((-1.2, 1.2, .8), 90, .7, (1, .95, .9))
    if floor:
        me = bpy.data.meshes.new('f'); r = 60; me.from_pydata([(-r, -r, 0), (r, -r, 0), (r, r, 0), (-r, r, 0)], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new('f', me); s.collection.objects.link(o); m = flat_mat((.5 * bg / .2,) * 3, .95); me.materials.append(m); o.visible_glossy = False
    s.cycles.samples = spp; s.cycles.use_denoising = True; s.cycles.max_bounces = 4; s.cycles.use_adaptive_sampling = True
    try: s.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception: pass
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'
def flat_mat(col, rough=.6, metal=0., vcol=False, name='x'):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if vcol: a = m.node_tree.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; m.node_tree.links.new(a.outputs[0], b.inputs['Base Color'])
    return m
def camera(s, target, yaw=0, pitch=-5, dist=8, height=2.2, res=(700, 900), ortho=False, fov=None):
    "yaw 0 = looking at the figure's front, + = from its left side"
    c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); s.collection.objects.link(o); s.camera = o; y, p = math.radians(yaw), math.radians(pitch); f = np.array([-math.sin(y) * math.cos(p), math.cos(y) * math.cos(p), math.sin(p)])
    o.location = np.asarray(target, float) - f * dist; o.rotation_euler = __import__('mathutils').Vector(f).to_track_quat('-Z', 'Y').to_euler(); c.clip_end = 500; c.sensor_fit = 'VERTICAL'
    c.angle = math.radians(fov) if fov else 2 * math.atan(height / 2 / dist)
    if ortho: c.type = 'ORTHO'; c.ortho_scale = height
    s.render.resolution_x, s.render.resolution_y = res; return o
def render(s, path): s.render.filepath = path; s.render.image_settings.file_format = 'JPEG' if path.endswith('jpg') else 'PNG'; s.render.image_settings.quality = 92; bpy.ops.render.render(write_still=True)

def clay(meshes, path, yaws=(0, 40, 90, 180), target=(0, 0, .95), height=2.1, res=(420, 700), pitch=-4, spp=12, cols=None, dist=8):
    "fast look at raw geometry: one picture with several views (figures are rotated copies side by side)"
    s = reset(); studio(s, (0, 0, target[2]), max(height, .5), spp=spp, floor=False); m = meshes if isinstance(meshes, Mesh) else join(meshes); w = height * res[0] / res[1]; n = len(yaws)
    pal = np.array(cols) if cols is not None else np.array([[.62, .5, .42]] * 1 + [[.5, .52, .55], [.25, .16, .1], [.15, .25, .6], [.75, .7, .55], [.6, .45, .15], [.2, .2, .2], [.7, .15, .12], [.4, .5, .25]])
    col = pal[np.clip(m.at.get('mat', np.zeros(len(m.V), int)), 0, 99) % len(pal)]; mt = flat_mat((1, 1, 1), .5, vcol=True)
    t = np.asarray(target, float)
    for i, y in enumerate(yaws):
        q = m.xf(R=rot(Z, -y), t=(0, 0, 0)); q.V += A((i - (n - 1) / 2) * w, 0, 0) - rot(Z, -y) @ A(t[0], t[1], 0); o = to_bpy(q, col=col); o.data.materials.append(mt)
    camera(s, (0, 0, t[2]), 0, pitch, dist, height, (res[0] * n, res[1]), ortho=True); render(s, path)
