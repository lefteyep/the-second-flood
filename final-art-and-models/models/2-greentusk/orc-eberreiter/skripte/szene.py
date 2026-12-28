"""Cycles pictures of the pieces. shot(list of M, path, view, ...)"""
import bpy, numpy as np, os
from mathutils import Vector, Matrix
def strand_tex(n=512, seed=3):
    r = np.random.default_rng(seed); from scipy.ndimage import gaussian_filter as g; a = r.normal(size=(n, n)); a = g(a, (40, 1.1), mode='wrap'); b = g(r.normal(size=(n, n)), (90, 3.5), mode='wrap'); a = a/a.std()*.5+b/b.std()*.5; return np.clip(.5+a*.2, 0, 1)
def reset(res=(1200, 800), samples=48, exposure=0.):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = samples; s.render.threads_mode = 'FIXED'; s.render.threads = 2; s.cycles.use_denoising = True; s.cycles.max_bounces = 5; s.render.resolution_x, s.render.resolution_y = res; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = exposure; s.render.image_settings.file_format = 'PNG'; return s
def mats():
    img = bpy.data.images.new('strand', 512, 512, float_buffer=False); t = strand_tex(); img.pixels.foreach_set(np.dstack([t, t, t, 0*t+1]).astype(np.float32).ravel()); img.colorspace_settings.name = 'Non-Color'; out = {}
    for name in ('hard', 'fur', 'skin'):
        m = bpy.data.materials.new(name); m.use_nodes = True; T = m.node_tree; b = T.nodes['Principled BSDF']; N = lambda k: T.nodes.new(k); l = T.links.new; a = N('ShaderNodeAttribute'); a.attribute_name = 'Col'; c = a.outputs['Color']; r = N('ShaderNodeAttribute'); r.attribute_name = 'RM'; sp = N('ShaderNodeSeparateColor'); l(r.outputs['Color'], sp.inputs[0]); l(sp.outputs[0], b.inputs['Roughness']); l(sp.outputs[1], b.inputs['Metallic'])
        if name == 'fur':
            uv = N('ShaderNodeUVMap'); tx = N('ShaderNodeTexImage'); tx.image = img; mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.0625*1.0, .35, 1); l(uv.outputs[0], mp.inputs[0]); l(mp.outputs[0], tx.inputs[0]); mr = N('ShaderNodeMapRange'); mr.inputs[3].default_value = .62; mr.inputs[4].default_value = 1.18; l(tx.outputs[0], mr.inputs[0]); mx = N('ShaderNodeVectorMath'); mx.operation = 'SCALE'; l(c, mx.inputs[0]); l(mr.outputs[0], mx.inputs['Scale']); c = mx.outputs[0]; bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = .7; bp.inputs['Distance'].default_value = .004; l(tx.outputs[0], bp.inputs['Height']); l(bp.outputs[0], b.inputs['Normal']); b.inputs['Specular IOR Level'].default_value = .35; b.inputs['Sheen Weight'].default_value = .12
        l(c, b.inputs['Base Color']); out[name] = m
    return out
def add(m, mt, name='o'):
    me = bpy.data.meshes.new(name); n, k = len(m.v), len(m.f); me.vertices.add(n); me.vertices.foreach_set('co', m.v.astype(np.float32).ravel()); me.loops.add(k*3); me.loops.foreach_set('vertex_index', m.f.astype(np.int32).ravel()); me.polygons.add(k); me.polygons.foreach_set('loop_start', np.arange(k, dtype=np.int32)*3); me.polygons.foreach_set('use_smooth', np.ones(k, bool)); me.update(calc_edges=True)
    lin = np.where(m.c <= .04045, m.c/12.92, ((np.clip(m.c, 0, 1)+.055)/1.055)**2.4) ; a = me.attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[lin, np.ones(n)].astype(np.float32).ravel()); a = me.attributes.new('RM', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[m.r, m.m, 0*m.r, 0*m.r+1].astype(np.float32).ravel())
    if m.kind == 'fur': u = me.uv_layers.new(name='UV'); u.data.foreach_set('uv', m.uv[m.f.ravel()].astype(np.float32).ravel())
    if m.n is not None: me.normals_split_custom_set_from_vertices(m.n.astype(np.float32))
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); me.materials.append(mt['fur' if m.kind == 'fur' else 'hard']); return o
def light(bg=(.5, .5, .5), sun=3.6, sky=.75, d=(.35, .55, .75), film=True):
    s = bpy.context.scene; w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.62, .68, .80, 1); w.node_tree.nodes['Background'].inputs[1].default_value = sky
    for v, e, c, a in ((d, sun, (1, .90, .76), 4), ((-.7, -.6, .5), sun*.45, (1, .74, .45), 10)): L = bpy.data.lights.new('s', 'SUN'); L.energy = e; L.color = c; L.angle = np.radians(a); o = bpy.data.objects.new('s', L); o.rotation_euler = Vector(v).to_track_quat('Z', 'Y').to_euler(); bpy.context.collection.objects.link(o)
    s.render.film_transparent = film
def cam(tgt, frm, ortho=None, fov=30):
    s = bpy.context.scene; c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); bpy.context.collection.objects.link(o); o.location = frm; o.rotation_euler = (Vector(frm)-Vector(tgt)).to_track_quat('Z', 'Y').to_euler(); s.camera = o
    if ortho: c.type = 'ORTHO'; c.ortho_scale = ortho
    else: c.angle = np.radians(fov)
    return o
def render(path): bpy.context.scene.render.filepath = path; bpy.ops.render.render(write_still=True)
