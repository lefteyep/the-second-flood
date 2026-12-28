"""Bilder in Blender (Cycles): python3 rend.py <stufe|ruine> <ansicht,ansicht> <aus> [fein|spiel] [flach]"""
import bpy, sys, numpy as np, math, os, time
from mathutils import Matrix
import halle, tex
from tex import N, SS
import cv2
def alles(st): 
    if st == 'ruine': import ruine; return ruine.bau()
    return halle.bau(int(st))
def bilder(fein, team):
    """fertige Farben fuer Blender (Teamfarbe eingerechnet)"""
    C = cv2.imread('out/atlas_c.png')[..., ::-1].astype(np.float32)/255; X = cv2.imread('out/atlas_x.png').astype(np.float32)/255; T = np.where(X[..., 0] < .475, X[..., 0]/.45, 0); G = np.where(X[..., 0] > .5, (X[..., 0]-.5)*2, 0); lin = np.where(C <= .04045, C/12.92, ((C+.055)/1.055)**2.4)
    lin = lin*(1-T[..., None])+lin*np.array(team, np.float32)*T[..., None]
    def im(n, a, farbe): i = bpy.data.images.new(n, N, N, float_buffer=True, is_data=not farbe); b = np.ones((N, N, 4), np.float32); b[..., :3] = a if a.ndim == 3 else a[..., None]; i.colorspace_settings.name = 'Non-Color'; i.pixels.foreach_set(b[::-1].ravel()); return i
    NN = cv2.imread('out/atlas_n.png')[..., ::-1].astype(np.float32)/255
    return im('c', lin, 0), im('g', G, 0), im('mr', np.stack([X[..., 1], X[..., 2], 0*G], -1), 0), im('n', NN, 0)
def szene(d, fein, team, flach=False, ao=None):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; P = d['P']; V = np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1); me = bpy.data.meshes.new('h'); F = d['F'] if fein else d['I'][int(os.environ.get('LOD', 0))]; k = F.shape[1]
    me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel().astype(np.int32)); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, k, dtype=np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); me.update(calc_edges=True)
    uv = me.uv_layers.new(name='uv'); U = d['U'].copy()/N; U[:, 1] = 1-U[:, 1]; uv.data.foreach_set('uv', U[F.ravel()].astype(np.float32).ravel()); at = me.color_attributes.new('ton', 'FLOAT_COLOR', 'POINT'); c = np.ones((len(V), 4), np.float32); c[:, :3] = (d['T']*(1 if ao is None else ao))[:, None]; at.data.foreach_set('color', c.ravel())
    if not fein: me.normals_split_custom_set_from_vertices(np.stack([d['N'][:, 0], -d['N'][:, 2], d['N'][:, 1]], 1).astype(np.float32).tolist())
    o = bpy.data.objects.new('h', me); s.collection.objects.link(o); m = bpy.data.materials.new('m'); m.use_nodes = True; nt = m.node_tree; b = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]; ic, ig, imr, inn = bilder(fein, team); L = nt.links.new
    def T(i): n = nt.nodes.new('ShaderNodeTexImage'); n.image = i; return n
    c = T(ic); v = nt.nodes.new('ShaderNodeVertexColor'); v.layer_name = 'ton'; mx = nt.nodes.new('ShaderNodeVectorMath'); mx.operation = 'MULTIPLY'; L(c.outputs[0], mx.inputs[0]); L(v.outputs[0], mx.inputs[1]); L(mx.outputs[0], b.inputs['Base Color']); g = T(ig); L(g.outputs[0], b.inputs['Emission Strength']); b.inputs['Emission Color'].default_value = (1., .54, .19, 1); m.cycles.emission_sampling = 'NONE'
    if flach: b.inputs['Roughness'].default_value = 1; b.inputs['Specular IOR Level'].default_value = 0
    else:
        mr = T(imr); sp = nt.nodes.new('ShaderNodeSeparateColor'); L(mr.outputs[0], sp.inputs[0]); mm = nt.nodes.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; mm.inputs[1].default_value = .55; L(sp.outputs[0], mm.inputs[0]); L(mm.outputs[0], b.inputs['Metallic']); L(sp.outputs[1], b.inputs['Roughness'])
        if not fein: nn = T(inn); nm = nt.nodes.new('ShaderNodeNormalMap'); nm.uv_map = 'uv'; L(nn.outputs[0], nm.inputs['Color']); L(nm.outputs[0], b.inputs['Normal'])
    me.materials.append(m); return s, o
def wache(s, d, x=1.30, z=3.75, dreh=0):
    """Silentwing-Krieger neben dem Tor als Massstab (wache.py legt ihn ab)"""
    with bpy.data.libraries.load('out/wache.blend') as (q, zu): zu.objects = ['wache']
    o = zu.objects[0]; s.collection.objects.link(o); P = d['P']; k = (np.abs(P[:, 0]-x) < .35) & (np.abs(P[:, 2]-z) < .35) & (P[:, 1] < 1.0); y = float(P[k, 1].max()) if k.any() else 0.; print('Wache steht auf', round(y, 2)); o.location = (x, -z, y); o.rotation_euler = (0, 0, dreh)
def licht(s, flach, boden=True):
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; b = [n for n in w.node_tree.nodes if n.type == 'BACKGROUND'][0]; b.inputs[0].default_value = (1, 1, 1, 1) if flach else (.80, .88, 1., 1); b.inputs[1].default_value = 1.1 if flach else .75
    if not flach:
        for e, a, c in ((2.6, (.75, -.55, .0), (1, .95, .88)), (.7, (.9, .8, .0), (.85, .92, 1))): l = bpy.data.lights.new('s', 'SUN'); l.energy = e; l.color = c; l.angle = .15; o = bpy.data.objects.new('s', l); s.collection.objects.link(o); o.rotation_euler = a; l.use_nodes = False
    s.render.engine = 'CYCLES'; s.cycles.samples = int(os.environ.get('SPP', 24)); s.cycles.use_denoising = True; s.cycles.max_bounces = 3; s.render.film_transparent = True; s.view_settings.view_transform = 'Standard'; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'; s.render.use_persistent_data = True
def kamera(s, name, W=900, H=1000, mitte=6.3, ortho=None):
    A = dict(schraeg=(-33, 6, 40, 30), vorn50=(17, 48, 36, 30), hinten50=(197, 48, 36, 30), seite50=(90, 50, 30, 30), oben=(0, 89.9, 30, 30), spiel=(28, 50, 30, 30), vorn=(0, 3, 34, 30), seite=(90, 3, 34, 30), hinten=(180, 3, 34, 30), links50=(-90, 50, 30, 30), kronenah=(20, 40, 13, 30), stammnah=(-45, 14, 13, 30), tornah=(20, 12, 16, 30), wandnah=(62, 10, 13, 30), dachnah=(35, 35, 15, 30), hintenschraeg=(150, 25, 34, 30))[name]
    a, e, d, fov = A; a, e = math.radians(a), math.radians(e); m = np.array([0, {"kronenah": 13.0, "stammnah": 2.6, "tornah": 3.2, 'wandnah': 3.0, 'dachnah': 7.5}.get(name, mitte), 0]); r = np.array([math.sin(a)*math.cos(e), math.sin(e), math.cos(a)*math.cos(e)]); p = m+r*d; B = lambda v: np.array([v[0], -v[2], v[1]]); z = B(r); x = np.cross([0, 0, 1], z); x = x/np.linalg.norm(x) if np.linalg.norm(x) > 1e-6 else np.array([1., 0, 0]); y = np.cross(z, x)
    c = bpy.data.objects.get('k') or bpy.data.objects.new('k', bpy.data.cameras.new('k')); 
    if c.name not in s.collection.objects: s.collection.objects.link(c)
    s.camera = c; c.matrix_world = Matrix.Translation(B(p)) @ Matrix(np.stack([x, y, z], 1).tolist()).to_4x4(); c.data.sensor_fit = 'VERTICAL'; c.data.angle = math.radians(fov*.86); s.render.resolution_x, s.render.resolution_y = W, H; return x, y, z
if __name__ == '__main__':
    st, an, aus = sys.argv[1:4]; fein = 'spiel' not in sys.argv; flach = 'flach' in sys.argv; t = time.time(); m, s_ = alles(st)
    if fein: H = np.load('out/atlas.npz')['H'].astype(np.float32); d = m.fein(H, float(os.environ.get('ZIEL', .03))); print('feines Modell', len(d['F'])*2, 'Dreiecke')
    else: d = m.spiel(); print('Spielnetz', [len(i) for i in d['I']], 'Punkte', len(d['P']))
    import ao; a = ao.schatten(d['P'], d['N'] if not fein else None, d) if 'ohneao' not in sys.argv else None
    s, o = szene(d, fein, (.10, .20, .155), flach, a); ('ohnewache' in sys.argv or st == 'ruine') or wache(s, d); licht(s, flach); print('gebaut', round(time.time()-t, 1)); ims = []
    for n in an.split(','): kamera(s, n); s.render.filepath = f'/tmp/_{st}{n}.png'; bpy.ops.render.render(write_still=True); q = cv2.imread(s.render.filepath, -1).astype(np.float32); al = q[..., 3:]/255; ims.append(q[..., :3]*al+119*(1-al))
    cv2.imwrite(aus, np.concatenate(ims, 1)); print('Zeit', round(time.time()-t, 1))
