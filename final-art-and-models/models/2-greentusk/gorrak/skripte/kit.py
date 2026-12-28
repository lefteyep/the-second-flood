# Figure workshop: sculpt in Blender, bake to a game mesh, move it with a skeleton, write files for Unreal.
# Run a figure:  blender -b --factory-startup --python Tools/art/fig_x.py -- [fast] [look] [clips]
# Axes while modelling: metres, X = forward, Y = the figure's LEFT, Z = up, feet at Z = 0. Right hand is at -Y.
import bpy, bmesh, math, os, sys, struct, time
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out')
ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
V = lambda *a: np.array(a, float)
T0 = time.time()
def log(*a): print(f'[{time.time() - T0:5.1f}s]', *a, flush=True)

def hexc(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c]

def rot(axis, deg):
    a = np.array(axis, float); a /= np.linalg.norm(a)
    t = math.radians(deg); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + math.sin(t) * K + (1 - math.cos(t)) * K @ K
def pitch(d): return rot((0, 1, 0), d)   # + leans forward / swings a hanging limb back
def roll(d): return rot((1, 0, 0), d)    # + tips to the figure's right (-Y)... a hanging limb moves to +Y
def yaw(d): return rot((0, 0, 1), d)     # + turns to the left
def between(a, b):                       # rotation that turns direction a into direction b
    a = np.array(a, float) / np.linalg.norm(a); b = np.array(b, float) / np.linalg.norm(b)
    c = np.cross(a, b); d = float(a @ b); n = np.linalg.norm(c)
    if n < 1e-7: return np.eye(3) if d > 0 else rot((0, 0, 1) if abs(a[2]) < .9 else (1, 0, 0), 180)
    return rot(c, math.degrees(math.atan2(n, d)))

# ------------------------------------------------------------------------------------------------ paint
SCALE = 1.0   # set kit.SCALE right after start() for things much larger than a man (beasts 1.8, buildings 4): paint, dirt and wear grow with it
# color/color2: two tones mixed by soft noise. team: 0..1 takes the team colour. edge: bright worn edges. grime: dark in corners.
# bump: (kind, scale, strength) with kind noise | fur | chain | planks | scales | hammered | cloth | skin | stone
PAINT = {
    'steel':   dict(fold=.6, color='#59616C', color2='#A2AAB5', rough=.40, metal=.80, edge=.95, grime=1.0, bump=('hammered', 26, .22)),
    'steel_dark': dict(color='#3E454F', color2='#6B7480', rough=.42, metal=.8, edge=.7, grime=.8, bump=('hammered', 26, .12)),
    'gold':    dict(color='#8F7443', color2='#CDB27A', rough=.40, metal=.85, edge=.8, grime=.8, bump=('hammered', 40, .08)),
    'iron':    dict(fold=.5, color='#43464C', color2='#767A82', rough=.50, metal=.70, edge=1.0, grime=1.0, bump=('hammered', 16, .45)),
    'team':    dict(fold=1.2, color='#5E5E5E', color2='#9A9A9A', rough=.85, metal=0, team=1, edge=.35, grime=.7, bump=('cloth', 90, .10)),
    'team_dark': dict(fold=1.2, color='#444444', color2='#666666', rough=.88, metal=0, team=1, edge=.3, grime=.7, bump=('cloth', 90, .10)),
    'cloth':   dict(color='#5C5143', color2='#75684F', rough=.9, metal=0, edge=.3, grime=.7, bump=('cloth', 80, .14)),
    'dark':    dict(color='#1C1A1B', color2='#2A2626', rough=.8, metal=0, edge=.3, grime=.5, bump=('noise', 40, .10)),
    'leather': dict(color='#38241A', color2='#61412C', rough=.62, metal=0, edge=.6, grime=.7, bump=('noise', 45, .18)),
    'leather_dark': dict(color='#2C1D15', color2='#432C1F', rough=.6, metal=0, edge=.6, grime=.7, bump=('noise', 45, .18)),
    'chain':   dict(color='#7C838C', color2='#A9B0B8', rough=.42, metal=.7, edge=.2, grime=.5, bump=None),
    'iron_edge': dict(color='#4E5158', color2='#8B8F96', rough=.38, metal=.85, edge=.9, grime=.6, bump=('hammered', 22, .2)),
    'gold_pale': dict(color='#A79A78', color2='#DDD2B2', rough=.42, metal=.6, edge=.7, grime=.8, bump=('hammered', 40, .08)),
    'chain_base': dict(color='#23262B', color2='#33373D', rough=.7, metal=.3, edge=0, grime=.6, bump=None),
    'black':   dict(color='#050506', color2='#0A0A0B', rough=.9, metal=0, edge=0, grime=0, bump=None),
    'skin':    dict(cav=16, color='#B9805F', color2='#D09A78', rough=.6, metal=0, edge=.25, grime=.55, bump=('skin', 60, .06)),
    'orc':     dict(fold=.55, cav=22, color='#565D36', color2='#737A4A', rough=.55, metal=0, edge=.30, grime=1.0, bump=('skin', 46, .30)),
    'orc_pale': dict(cav=22, fold=.5, color='#7C8C63', color2='#9DAA7E', rough=.6, metal=0, edge=.35, grime=.75, bump=('skin', 30, .18)),
    'bone':    dict(cav=8, color='#A8976F', color2='#D9CFB0', rough=.55, metal=0, edge=.5, grime=.85, bump=('noise', 24, .18)),
    'hair':    dict(color='#17110E', color2='#2E221B', rough=.6, metal=0, edge=.5, grime=.5, bump=('fur', 60, .5)),
    'hair_grey': dict(color='#8F8C86', color2='#CFCBC2', rough=.65, metal=0, edge=.4, grime=.6, bump=('fur', 60, .5)),
    'fur':     dict(color='#3E2E22', color2='#6A513B', rough=.9, metal=0, edge=.5, grime=.8, bump=('fur', 34, .8)),
    'wood':    dict(color='#4B3220', color2='#6E4C30', rough=.75, metal=0, edge=.55, grime=.8, bump=('planks', 9, .6)),
    'stone':   dict(color='#8B8880', color2='#B5B1A6', rough=.85, metal=0, edge=.6, grime=.8, bump=('stone', 9, .5)),
    'white':   dict(color='#CFC9BA', color2='#ECE8DC', rough=.7, metal=0, edge=.2, grime=.6, bump=('noise', 30, .1)),
    'eye':     dict(color='#8A6018', color2='#B98A30', rough=.15, metal=0, glow=.05, edge=0, grime=0, bump=None),
    'rune':    dict(color='#58B8FF', color2='#9ADBFF', rough=.3, metal=0, glow=1, edge=0, grime=0, bump=None),
    'fire':    dict(color='#FF6A1C', color2='#FFB347', rough=.5, metal=0, glow=1, edge=0, grime=0, bump=None),
}

def material(name):
    if name in bpy.data.materials: return bpy.data.materials[name]
    p = dict(team=0, glow=0, edge=.4, grime=.6, bump=None); p.update(PAINT[name])
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear(); L = nt.links.new
    def N(kind, **kw):
        n = nt.nodes.new('ShaderNode' + kind)
        for k, v in kw.items(): setattr(n, k, v)
        return n
    def math_(op, a, b=None, clamp=False):
        n = N('Math', operation=op, use_clamp=clamp)
        for i, x in enumerate((a, b)):
            if x is None: continue
            if isinstance(x, (int, float)): n.inputs[i].default_value = x
            else: L(x, n.inputs[i])
        return n.outputs[0]
    def mix(f, a, b, mode='MIX'):
        n = N('MixRGB', blend_type=mode); n.use_clamp = False
        for i, x in enumerate((f, a, b)):
            if isinstance(x, (int, float)): n.inputs[i].default_value = x
            elif isinstance(x, (list, tuple)): n.inputs[i].default_value = (*x[:3], 1)
            else: L(x, n.inputs[i])
        return n.outputs[0]
    pos = N('TexCoord').outputs['Object']
    def noise(scale, detail=3, stretch=None):
        n = N('TexNoise'); n.inputs['Scale'].default_value = scale / SCALE; n.inputs['Detail'].default_value = detail
        if stretch:
            mp = N('Mapping'); mp.inputs['Scale'].default_value = stretch; L(pos, mp.inputs[0]); L(mp.outputs[0], n.inputs['Vector'])
        else: L(pos, n.inputs['Vector'])
        return n.outputs[0]
    # the surface relief
    bsdf = N('BsdfPrincipled'); height = None
    if p['bump']:
        kind, sc, st = p['bump']
        if kind == 'fur': height = noise(sc, 4, (1, 1, .16))
        elif kind == 'cloth': height = noise(sc * .25, 5)
        elif kind == 'chain':
            w = N('TexVoronoi'); w.inputs['Scale'].default_value = sc / SCALE; L(pos, w.inputs['Vector'])
            height = math_('ABSOLUTE', math_('SUBTRACT', w.outputs['Distance'], .42))
        elif kind == 'planks':
            height = noise(sc, 6, (1, 1, .12))
        elif kind == 'scales':
            w = N('TexVoronoi'); w.inputs['Scale'].default_value = sc / SCALE; L(pos, w.inputs['Vector']); height = math_('SUBTRACT', 1, w.outputs['Distance'])
        elif kind == 'hammered':
            w = N('TexVoronoi', feature='SMOOTH_F1'); w.inputs['Scale'].default_value = sc / SCALE; L(pos, w.inputs['Vector']); height = w.outputs['Distance']
        elif kind == 'stone': height = noise(sc, 8)
        else: height = noise(sc, 4)
        b = N('Bump'); b.inputs['Strength'].default_value = min(1, st); b.inputs['Distance'].default_value = .012 * SCALE
        L(height, b.inputs['Height']); L(b.outputs[0], bsdf.inputs['Normal'])
    # painted colour: two tones, dark corners, light worn edges
    tone = N('ValToRGB'); tone.color_ramp.elements[0].position = .36; tone.color_ramp.elements[1].position = .64
    tone.color_ramp.elements[0].color = (*hexc(p['color']), 1); tone.color_ramp.elements[1].color = (*hexc(p['color2']), 1)
    L(noise(5.5, 5), tone.inputs[0]); col = tone.outputs[0]
    if height is not None and p['bump'][0] in ('fur', 'chain', 'planks', 'scales', 'skin', 'stone'):
        col = mix(1, col, mix(math_('MULTIPLY', math_('SUBTRACT', height, .30), 2.4, True), [.62] * 3, [1.15] * 3), 'MULTIPLY')
    if p.get('cav'):  # creases dark, crests light: muscles, faces, bone, fur
        pt = math_('SUBTRACT', N('NewGeometry').outputs['Pointiness'], .5); col = mix(math_('MULTIPLY', pt, -p['cav'], True), col, mix(1, col, [.38, .34, .30], 'MULTIPLY')); col = mix(math_('MULTIPLY', pt, p['cav'] * .7, True), col, mix(1, col, [1.45, 1.42, 1.30], 'MULTIPLY'))
    ao = N('AmbientOcclusion', samples=8); ao.inputs['Distance'].default_value = .16 * SCALE
    occ = math_('POWER', ao.outputs['AO'], 1.35)
    col = mix(math_('MULTIPLY', math_('SUBTRACT', 1, occ), p['grime'], True), col, mix(1, col, [.20, .17, .22], 'MULTIPLY'))
    if p.get('fold'):
        big = N('AmbientOcclusion', samples=8); big.inputs['Distance'].default_value = .45 * SCALE
        col = mix(math_('MULTIPLY', math_('SUBTRACT', 1, big.outputs['AO']), p['fold'], True), col, mix(1, col, [.30, .30, .36], 'MULTIPLY'))
    bev = N('Bevel', samples=8); bev.inputs['Radius'].default_value = .014 * SCALE
    dot = N('VectorMath', operation='DOT_PRODUCT'); L(bev.outputs[0], dot.inputs[0]); L(N('NewGeometry').outputs['Normal'], dot.inputs[1])
    edge = math_('MULTIPLY', math_('MULTIPLY', math_('SUBTRACT', 1, dot.outputs['Value']), 7, True), math_('POWER', occ, 2))
    wear = math_('MULTIPLY', edge, math_('MULTIPLY', math_('SUBTRACT', noise(16, 4), .30), 2.6, True), True)
    col = mix(math_('MULTIPLY', wear, p['edge'], True), col, mix(1, mix(1, col, [2.1] * 3, 'MULTIPLY'), [.05, .05, .045], 'ADD'))
    sz = N('SeparateXYZ'); L(N('NewGeometry').outputs['Normal'], sz.inputs[0])   # soft light from above painted in: warm on top, cool below
    col = mix(1, col, mix(math_('ADD', math_('MULTIPLY', sz.outputs[2], .5), .5, True), [.66, .69, .80], [1.16, 1.13, 1.05]), 'MULTIPLY')
    rough = math_('ADD', p['rough'], math_('MULTIPLY', math_('SUBTRACT', noise(9, 4), .5), .25), True)
    orm = N('CombineColor'); L(occ, orm.inputs[0]); L(rough, orm.inputs[1]); orm.inputs[2].default_value = p['metal']
    ex = N('CombineColor'); ex.inputs[0].default_value = p['team']; ex.inputs[1].default_value = p['glow']
    em = N('Emission'); out = N('OutputMaterial')
    for key, sock in (('color', col), ('orm', orm.outputs[0]), ('extra', ex.outputs[0])):
        r = N('NewGeometry' if False else 'MixRGB'); r.name = 'ch_' + key; r.inputs[0].default_value = 0; L(sock, r.inputs[1])
    bsdf.name, em.name, out.name = 'bsdf', 'emit', 'out'
    m['glow'] = p['glow']
    return m

def channel(ch):  # what the materials show during a bake
    for m in bpy.data.materials:
        if not m.node_tree or 'emit' not in m.node_tree.nodes: continue
        n = m.node_tree.nodes; L = m.node_tree.links.new
        if ch == 'normal': L(n['bsdf'].outputs[0], n['out'].inputs[0])
        else: L(n['ch_' + ch].outputs[0], n['emit'].inputs[0]); L(n['emit'].outputs[0], n['out'].inputs[0])

# ------------------------------------------------------------------------------------------------ parts
PARTS = []   # (object, weights) weights: bone name | list of bones (blended by distance) | function(points)->{bone: array}

def add(name, verts, faces, mat, bone, smooth=True, bevel=0, subdiv=0, thick=0, keep=1.0, detail=False):
    """keep: share of triangles this part gets compared with the others (a face deserves more than a boot).
    detail=True: exists only in the sculpt and is baked into the texture of the part below it (at most 2 cm proud). Costs no triangles:
    rivets, embroidery, scales, chain rings, engraving, emblems."""
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in verts], [], [tuple(map(int, f)) for f in faces]); me.validate(); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    me.materials.append(material(mat))
    if thick: md = o.modifiers.new('t', 'SOLIDIFY'); md.thickness = thick; md.offset = 0; md.use_even_offset = True
    if bevel: md = o.modifiers.new('b', 'BEVEL'); md.width = bevel; md.segments = 2; md.limit_method = 'ANGLE'; md.angle_limit = math.radians(28); md.harden_normals = False
    if subdiv: md = o.modifiers.new('s', 'SUBSURF'); md.levels = md.render_levels = subdiv
    if smooth:
        for p in me.polygons: p.use_smooth = True
        if not subdiv: me.set_sharp_from_angle(angle=math.radians(38))
    o['keep'] = 0 if detail else keep; o['detail'] = detail; o['thick'] = thick
    PARTS.append((o, bone)); return o

def mirrored(pts): return np.asarray(pts, float) * V(1, -1, 1)
def _tm(pts, at=(0, 0, 0), R=None):
    p = np.asarray(pts, float); return (p @ np.asarray(R).T if R is not None else p) + V(*at)

def loft(name, rings, mat, bone, caps=True, closed=True, **kw):
    """rings: list of equally long point lists, skinned one after the other."""
    n = len(rings[0]); v = [p for r in rings for p in r]; f = []
    for i in range(len(rings) - 1):
        for j in range(n if closed else n - 1): k = (j + 1) % n; f.append((i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j))
    if caps and closed: f += [tuple(range(n))[::-1], tuple(range((len(rings) - 1) * n, len(rings) * n))]
    return add(name, v, f, mat, bone, **kw)

def circle(n, rx, ry=None, power=1.0, start=0):
    t = np.arange(n) * 2 * np.pi / n + start; c, s = np.cos(t), np.sin(t)
    return np.stack([np.sign(c) * abs(c) ** power * rx, np.sign(s) * abs(s) ** power * (rx if ry is None else ry), 0 * t], 1)

def tube(name, path, radii, mat, bone, n=10, flat=1.0, **kw):
    """A round (or flattened) hose along a path: straps, horns, hafts, tusks, braids."""
    path = np.asarray(path, float); radii = np.broadcast_to(np.asarray(radii, float), (len(path),)); rings = []; up = None
    for i, p in enumerate(path):
        d = path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]; d /= np.linalg.norm(d)
        if up is None: up = V(0, 0, 1) if abs(d[2]) < .9 else V(1, 0, 0)
        s = np.cross(d, up); s /= np.linalg.norm(s); up = np.cross(s, d)
        rings.append([p + (math.cos(a) * s + math.sin(a) * up * flat) * radii[i] for a in np.arange(n) * 2 * np.pi / n])
    return loft(name, rings, mat, bone, **kw)

def lathe(name, profile, mat, bone, at=(0, 0, 0), R=None, n=24, squash=(1, 1), power=1.0, **kw):
    """profile: list of (radius, height); turned about the own Z axis."""
    rings = [_tm(circle(n, max(r, 1e-4) * squash[0], max(r, 1e-4) * squash[1], power) + V(0, 0, h), at, R) for r, h in profile]
    return loft(name, rings, mat, bone, caps=False, **kw)

def box(name, size, mat, bone, at=(0, 0, 0), R=None, taper=(1, 1), bevel=.006, **kw):
    x, y, z = np.array(size) / 2; v = []
    for s, k in ((-1, (1, 1)), (1, taper)): v += [(-x * k[0], -y * k[1], s * z), (x * k[0], -y * k[1], s * z), (x * k[0], y * k[1], s * z), (-x * k[0], y * k[1], s * z)]
    return add(name, _tm(v, at, R), [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat, bone, bevel=bevel, **kw)

def slab(name, outline, thick, mat, bone, at=(0, 0, 0), R=None, bulge=0, bevel=.004, **kw):
    """A flat outline (list of (x, y)) with thickness along its own Z: emblems, blades, plates. bulge lifts the middle."""
    o = np.asarray(outline, float); n = len(o); c = o.mean(0)
    v = [(x, y, -thick / 2) for x, y in o] + [(x, y, thick / 2) for x, y in o]; f = [tuple(range(n))[::-1]] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    if bulge: v += [(*c, thick / 2 + bulge)]; f += [(n + i, n + (i + 1) % n, 2 * n) for i in range(n)]
    else: f += [tuple(range(n, 2 * n))]
    return add(name, _tm(v, at, R), f, mat, bone, bevel=bevel, **kw)

def sheet(name, fn, nu, nv, mat, bone, thick=.012, **kw):
    """Cloth or plate given by fn(u, v) -> point, u and v in 0..1."""
    v = [fn(i / (nu - 1), j / (nv - 1)) for j in range(nv) for i in range(nu)]
    f = [(j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i) for j in range(nv - 1) for i in range(nu - 1)]
    return add(name, v, f, mat, bone, thick=thick, **kw)

def relief(name, outline, fn, mat, bone, lift=.012, sink=.004, step=.03, bevel=.003, **kw):
    """A sign that follows a curved surface. outline: (x, y) in metres; fn(x, y, off) gives the point off metres above the surface."""
    bm = bmesh.new(); f = bm.faces.new([bm.verts.new((x, y, 0)) for x, y in outline]); o = np.asarray(outline, float)
    bmesh.ops.triangulate(bm, faces=[f])
    for ax in (0, 1):
        for c in np.arange(o[:, ax].min() + step, o[:, ax].max(), step): bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(c if ax == 0 else 0, c if ax else 0, 0), plane_no=(1, 0, 0) if ax == 0 else (0, 1, 0))
    bm.verts.ensure_lookup_table(); bm.verts.index_update(); xy = [(v.co.x, v.co.y) for v in bm.verts]; n = len(xy); fs = [[v.index for v in f.verts] for f in bm.faces]; rim = [(e.verts[0].index, e.verts[1].index) for e in bm.edges if e.is_boundary]; bm.free()
    return add(name, [fn(x, y, lift) for x, y in xy] + [fn(x, y, -sink) for x, y in xy], fs + [(a, b, b + n, a + n) for a, b in rim], mat, bone, bevel=bevel, **kw)

def rivets(name, points, r, mat, bone, **kw):
    v, f = [], []; ph = [(0, 1)] + [(math.sin(a), math.cos(a)) for a in (.6, 1.2)]
    for p in points:
        b = len(v); v.append(V(*p) + V(0, 0, r))
        for s, c in ((.7, .7), (1, 0), (.7, -.7)): v += [V(*p) + r * V(s * math.cos(t), s * math.sin(t), c) for t in np.arange(6) * np.pi / 3]
        v.append(V(*p) - V(0, 0, r))
        f += [(b, b + 1 + i, b + 1 + (i + 1) % 6) for i in range(6)] + [(b + 19, b + 13 + (i + 1) % 6, b + 13 + i) for i in range(6)]
        for k in (1, 7): f += [(b + k + i, b + k + 6 + i, b + k + 6 + (i + 1) % 6, b + k + (i + 1) % 6) for i in range(6)]
    return add(name, v, f, mat, bone, **kw)

def frame_on(fn, u, v, e=.004):
    """Point and axes (along u, against v = up, outward) on a surface fn(u, v)."""
    p = np.asarray(fn(u, v)); a, b = min(u + e, 1), max(u - e, 0); x = np.asarray(fn(a, v)) - fn(b, v); a, b = min(v + e, 1), max(v - e, 0); y = np.asarray(fn(u, b)) - fn(u, a)
    x = x / max(np.linalg.norm(x), 1e-9); n = np.cross(x, y); n /= max(np.linalg.norm(n), 1e-9); return p, np.stack([x, np.cross(n, x), n], 1)

def cover(name, fn, rows, cols, shape, mat, bone, u=(0, 1), v=(0, 1), flip=1, lift=.0, grow=None, jitter=.0, **kw):
    """Repeats a small shape in offset rows over fn(u, v). shape: (verts, faces) with x along the row, y up, z outward, about 1 x 1 in size;
    it is scaled to the size of its cell. For scales, feathers, chain rings, quilting. Rows start at the bottom so that upper ones overlap."""
    V_, F_ = [], []; sv, sf = shape; sv = np.asarray(sv, float); rnd = np.random.default_rng(5)
    for r_ in range(rows):
        vv = v[1] - (r_ + .5) / rows * (v[1] - v[0])
        for c_ in range(cols):
            uu = u[0] + ((c_ + (.5 if r_ % 2 else 0) + .25) / cols) * (u[1] - u[0])
            if uu > u[1]: continue
            p, R = frame_on(fn, uu, vv); R = R * V(flip, 1, flip); du = (u[1] - u[0]) / cols; dv = (v[1] - v[0]) / rows
            w = np.linalg.norm(np.asarray(fn(min(uu + du / 2, 1), vv)) - fn(max(uu - du / 2, 0), vv)); h = np.linalg.norm(np.asarray(fn(uu, min(vv + dv / 2, 1))) - fn(uu, max(vv - dv / 2, 0)))
            s = sv * V(w, h, (w + h) / 2) * (1 + jitter * (rnd.random() - .5)); b = len(V_); V_ += list(s @ R.T + p + R[:, 2] * lift); F_ += [tuple(b + i for i in f) for f in sf]
    kw.setdefault('detail', True); return add(name, V_, F_, mat, bone, **kw)

def scale_shape(length=1.9, width=1.12, point=.55, ridge=.10, tilt=.22):
    """An overlapping steel feather: pointed below, with a ridge. Hangs down from its cell."""
    o = [(-width / 2, .5), (-width / 2, .5 - length * (1 - point)), (-width * .3, .5 - length * .82), (0, .5 - length), (width * .3, .5 - length * .82), (width / 2, .5 - length * (1 - point)), (width / 2, .5)]
    z = lambda x, y, up: .02 + tilt * (.5 - y) / length + (ridge * (1 - abs(x) / (width / 2)) if up else -.10)
    v = [(x, y, z(x, y, 1)) for x, y in o] + [(0, .5, z(0, .5, 1)), (0, .5 - length * .55, z(0, 0, 1) + tilt * .1)] + [(x, y, z(x, y, 0)) for x, y in o]
    return v, [(0, 1, 8, 7), (1, 2, 8), (2, 3, 8), (3, 4, 8), (4, 5, 8), (5, 6, 7, 8)] + [(i + 9, i + 10, i + 1, i) for i in range(6)]
def ring_shape(r=.52, t=.15, n=8):
    v = [((r + t * math.cos(b)) * math.cos(a), (r + t * math.cos(b)) * math.sin(a) * 1.05, .16 + t * math.sin(b) + .14 * math.sin(a)) for a in np.arange(n) * 2 * np.pi / n for b in np.arange(4) * np.pi / 2]
    return v, [(i * 4 + j, ((i + 1) % n) * 4 + j, ((i + 1) % n) * 4 + (j + 1) % 4, i * 4 + (j + 1) % 4) for i in range(n) for j in range(4)]
def stud_shape(r=.3, h=.25): return [(0, 0, h)] + [(r * math.cos(a), r * math.sin(a), 0) for a in np.arange(6) * np.pi / 3], [(0, i + 1, (i + 1) % 6 + 1) for i in range(6)]

class Clay:
    """Sculpting with soft blobs: bodies, heads, muscles, beasts, skulls. Everything melts together by k metres."""
    def __init__(s, h=.012): s.h, s.ops = h, []
    def _put(s, fn, lo, hi, k, cut, mirror):
        s.ops.append((fn, np.array(lo, float), np.array(hi, float), k, cut))
        if mirror:
            M = V(1, -1, 1); a, b = lo * M, hi * M
            s.ops.append((lambda p, f=fn: f(p * M), np.minimum(a, b), np.maximum(a, b), k, cut))
        return s
    def ball(s, c, r, R=None, k=.03, cut=False, mirror=False):
        c = V(*c); r = V(*(r if np.ndim(r) else (r, r, r))); Ri = np.eye(3) if R is None else np.asarray(R)
        def f(p):
            q = (p - c) @ Ri; a = np.linalg.norm(q / r, axis=-1); b = np.linalg.norm(q / r ** 2, axis=-1); return np.where(a < 1e-6, -r.min(), a * (a - 1) / np.maximum(b, 1e-9))
        m = np.abs(Ri) @ r; return s._put(f, c - m, c + m, k, cut, mirror)
    def limb(s, a, b, ra, rb, k=.03, cut=False, mirror=False):
        a, b = V(*a), V(*b); d = b - a; L2 = d @ d
        def f(p):
            t = np.clip(((p - a) @ d) / L2, 0, 1); return np.linalg.norm(p - a - t[..., None] * d, axis=-1) - (ra + (rb - ra) * t)
        m = max(ra, rb); return s._put(f, np.minimum(a, b) - m, np.maximum(a, b) + m, k, cut, mirror)
    def brick(s, c, size, R=None, rnd=.01, k=.01, cut=False, mirror=False):
        c = V(*c); hs = V(*size) / 2 - rnd; Ri = np.eye(3) if R is None else np.asarray(R)
        def f(p):
            q = np.abs((p - c) @ Ri) - hs; return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - rnd
        m = np.abs(Ri) @ (hs + rnd); return s._put(f, c - m, c + m, k, cut, mirror)
    def mesh(s, name, mat, bone, wobble=0, freq=9, keep=1.0):
        import openvdb
        pad = 4 * s.h + .02; add_ = [o for o in s.ops if not o[4]]
        lo = np.min([o[1] for o in add_], 0) - pad; hi = np.max([o[2] for o in add_], 0) + pad
        n = np.ceil((hi - lo) / s.h).astype(int) + 1; D = np.full(n, .5, np.float32); ax = [lo[i] + np.arange(n[i]) * s.h for i in range(3)]
        for fn, a, b, k, cut in s.ops:
            i0 = np.maximum(np.floor((a - k - 3 * s.h - lo) / s.h).astype(int), 0); i1 = np.minimum(np.ceil((b + k + 3 * s.h - lo) / s.h).astype(int) + 1, n)
            if (i1 <= i0).any(): continue
            sl = tuple(slice(x, y) for x, y in zip(i0, i1)); P = np.stack(np.meshgrid(*[ax[i][sl[i]] for i in range(3)], indexing='ij'), -1)
            d = fn(P).astype(np.float32); o = D[sl]
            if cut: d = -d; h = np.maximum(k - np.abs(o - d), 0) / k; D[sl] = np.maximum(o, d) + h * h * k / 4
            else: h = np.maximum(k - np.abs(o - d), 0) / k; D[sl] = np.minimum(o, d) - h * h * k / 4
        if wobble:
            G = np.stack(np.meshgrid(*ax, indexing='ij'), -1); w = 0
            for i, q in enumerate(((1, .3, .2), (-.3, 1, .4), (.2, -.5, 1))): w = w + np.sin((G @ V(*q)) * freq * (1 + .37 * i) + i * 2)
            D += (w * wobble / 3).astype(np.float32)
        g = openvdb.FloatGrid(.5); g.copyFromArray(D); pts, tris, quads = g.convertToPolygons(isovalue=0, adaptivity=0)
        return add(name, pts * s.h + lo, [tuple(q) for q in quads] + [tuple(t) for t in tris], mat, bone, keep=keep)

# ------------------------------------------------------------------------------------------------ skeleton
class Rig:
    """Bones have no rotation of their own at rest: every pose is a turn about the model axes at the bone's head."""
    def __init__(s, bones): s.names = list(bones); s.parent = {b: p for b, (p, _) in bones.items()}; s.head = {b: V(*h) for b, (_, h) in bones.items()}
    def tail(s, b):
        kids = [c for c in s.names if s.parent[c] == b]
        return s.head[kids[0]] if kids else s.head[b] + (s.head[b] - s.head[s.parent[b]]) * .6 if s.parent[b] else s.head[b] + V(0, 0, .1)

class Pose:
    def __init__(s, rig): s.rig = rig; s.R = {b: np.eye(3) for b in rig.names}; s.move = {b: V(0, 0, 0) for b in rig.names}
    def turn(s, b, *rs):
        for r in rs: s.R[b] = r @ s.R[b]
        return s
    def shift(s, b, x=0, y=0, z=0): s.move[b] = s.move[b] + V(x, y, z); return s
    def world(s, b):
        p = s.rig.parent[b]
        if p is None: return s.R[b], s.rig.head[b] + s.move[b]
        Rp, Tp = s.world(p); return Rp @ s.R[b], Tp + Rp @ (s.rig.head[b] - s.rig.head[p] + s.move[b])
    def point(s, b, rest):  # where a point that hangs on bone b is now
        R, T = s.world(b); return T + R @ (V(*rest) - s.rig.head[b])
    def reach(s, upper, lower, end, target, bend, keep=None):
        """Two-bone IK: the head of `end` goes to target; bend is the direction of elbow or knee. keep: world turn of `end`."""
        r = s.rig; Rp, _ = s.world(r.parent[upper]); _, A = s.world(upper); t = np.asarray(target, float)
        a = np.linalg.norm(r.head[lower] - r.head[upper]); b = np.linalg.norm(r.head[end] - r.head[lower]); d = t - A; L = np.clip(np.linalg.norm(d), abs(a - b) + 1e-3, a + b - 1e-3); d = d / np.linalg.norm(d)
        side = np.asarray(bend, float) - (np.asarray(bend, float) @ d) * d; side /= max(np.linalg.norm(side), 1e-6)
        ca = (a * a + L * L - b * b) / (2 * a * L); K = A + d * a * ca + side * a * math.sqrt(max(0, 1 - ca * ca)); E = A + d * L
        def frame(x, h): x = x / np.linalg.norm(x); y = h - (h @ x) * x; y /= max(np.linalg.norm(y), 1e-6); return np.stack([x, y, np.cross(x, y)], 1)
        ru, rl = r.head[lower] - r.head[upper], r.head[end] - r.head[lower]; rest = np.asarray(s.rig.head[lower] - (r.head[upper] + r.head[end]) / 2)
        if np.linalg.norm(np.cross(ru, rl)) < 1e-4: rest = np.asarray(bend, float)
        Wu = frame(K - A, side) @ frame(ru, rest).T; Wl = frame(E - K, side) @ frame(rl, rest).T
        s.R[upper] = Rp.T @ Wu; s.R[lower] = Wu.T @ Wl
        if keep is not None: s.R[end] = Wl.T @ keep
        return s
    def skin(s): # 3x4 per bone: posed = M @ rest
        out = []
        for b in s.rig.names: R, T = s.world(b); out.append(np.concatenate([R, (T - R @ s.rig.head[b])[:, None]], 1))
        return np.array(out)

def biped(height=1.8, shoulder=.21, hip=.1, arm=1.0, hunch=0.0, forward=0.0):
    """Standard two-legged skeleton. Returns a Rig; heads scale with height. hunch moves chest and head forward (orcs)."""
    k = height / 1.8; f = forward
    B = {'root': (None, (0, 0, 0)), 'hips': ('root', (0, 0, .96 * k)), 'spine': ('hips', (hunch * .15, 0, 1.08 * k)), 'chest': ('spine', (hunch * .5, 0, 1.25 * k)), 'head': ('chest', (hunch + f, 0, 1.52 * k)),
         'jaw': ('head', (hunch + f + .06 * k, 0, 1.58 * k)), 'capeA': ('chest', (hunch * .6 - .13 * k, 0, 1.40 * k)), 'capeB': ('capeA', (hunch * .3 - .20 * k, 0, 1.0 * k)), 'skirtF': ('hips', (.1 * k, 0, .92 * k)), 'skirtB': ('hips', (-.1 * k, 0, .92 * k))}
    for n, y in (('L', 1), ('R', -1)):
        sh = V(hunch * .75, y * shoulder, 1.42 * k); el = sh + V(-.02, y * .10, -.28) * k * arm; ha = el + V(.10, y * .05, -.24) * k * arm
        B['arm' + n] = ('chest', sh); B['fore' + n] = ('arm' + n, el); B['hand' + n] = ('fore' + n, ha); B['item' + n] = ('hand' + n, ha + V(.03, y * .02, -.06) * k)
        B['thigh' + n] = ('hips', (0, y * hip, .92 * k)); B['shin' + n] = ('thigh' + n, (.025 * k, y * (hip + .03), .50 * k)); B['foot' + n] = ('shin' + n, (-.02 * k, y * (hip + .05), .09 * k))
    return Rig(B)

# ------------------------------------------------------------------------------------------------ clips
# All figures share this table, so the game needs no list per figure. First and last frame of a loop are the same.
CLIPS = {'idle': (0, 32), 'walk': (32, 32), 'attack': (64, 24), 'attack2': (88, 24), 'cast': (112, 24), 'death': (136, 24), 'ready': (160, 32)}
FRAMES = 192
def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def keys(t, *kv):
    """keys(t, (0, a), (.3, b), (1, a)): soft interpolation of numbers or vectors."""
    for (t0, a), (t1, b) in zip(kv, kv[1:]):
        if t <= t1: e = ease((t - t0) / (t1 - t0)); return np.asarray(a, float) * (1 - e) + np.asarray(b, float) * e
    return np.asarray(kv[-1][1], float)

class Biped:
    """Movements of a two-legged fighter. Override stance() and strike() in the figure file for a weapon of its own.
    stance(p, sway): puts arms and weapon into the ready position. strike(p, t, second): the same for the blow; the hit is at t = .45."""
    stride, lift, bounce, crouch, sway, width = .34, .13, .035, .05, 1.0, 0.0
    def __init__(s, rig): s.rig = rig
    def legs(s, p, fl=None, fr=None, tl=0, tr=0):
        for n, off, tilt in (('L', fl, tl), ('R', fr, tr)):
            rest = s.rig.head['foot' + n]; y = 1 if n == 'L' else -1
            p.reach('thigh' + n, 'shin' + n, 'foot' + n, rest + V(0, y * s.width, 0) + (V(0, 0, 0) if off is None else V(*off)), V(1, y * .25, 0), pitch(tilt))
    def stance(s, p, sway): pass
    def strike(s, p, t, second): p.turn('armR', pitch(keys(t, (0, 0), (.28, -150), (.45, -35), (.6, -20), (1, 0))))
    def spell(s, p, t): p.turn('armL', pitch(keys(t, (0, 0), (.4, -140), (.7, -140), (1, 0)))); p.turn('armR', pitch(keys(t, (0, 0), (.4, -120), (.7, -120), (1, 0))))
    def rest(s, p, sway): s.stance(p, sway)   # relaxed, for standing around
    def idle(s, p, t):
        w = math.sin(2 * math.pi * t); p.shift('hips', z=-s.crouch * .6 - .008 * w * s.sway); p.turn('chest', pitch(1.6 * w * s.sway), yaw(1.5 * math.cos(2 * math.pi * t)))
        p.turn('head', yaw(-2.5 * math.cos(2 * math.pi * t)), pitch(-1.2 * w)); p.turn('capeA', pitch(2 * w)); p.turn('capeB', pitch(3 * math.sin(2 * math.pi * t - 1))); s.rest(p, w); s.legs(p, (.05, .02, 0), (-.06, -.02, 0))
    def ready(s, p, t):
        w = math.sin(4 * math.pi * t); p.shift('hips', z=-s.crouch * 1.5 - .012 * w); p.turn('spine', pitch(7)); p.turn('chest', yaw(8), pitch(1.5 * w)); p.turn('head', pitch(-7), yaw(-8)); p.turn('capeA', pitch(5 + 2 * w)); s.stance(p, w); s.legs(p, (.16, .04, 0), (-.18, -.05, 0), 0, 8)
    def walk(s, p, t):
        a = 2 * math.pi * t; S = s.stride
        def foot(ph):  # on the ground it moves back evenly, in the air it swings forward
            x = ph % 1
            if x < .55: q = x / .55; return V(S * (1 - 2 * q), 0, 0), 22 * max(0, q - .7) / .3 - 14 * max(0, .15 - q) / .15
            q = (x - .55) / .45; return V(S * (2 * ease(q) - 1), 0, s.lift * math.sin(math.pi * q)), 32 * math.sin(math.pi * min(1, q * 1.3)) - 14 * ease(q)
        (fl, tl), (fr, tr) = foot(t), foot(t + .5)
        p.shift('hips', z=-s.crouch - s.bounce * math.cos(2 * a), y=.018 * math.sin(a)); p.turn('hips', yaw(-7 * math.cos(a)), roll(2.5 * math.sin(a))); p.turn('spine', pitch(8)); p.turn('chest', yaw(13 * math.cos(a)), pitch(2)); p.turn('head', yaw(-6 * math.cos(a)), pitch(-8))
        s.stance(p, math.cos(a)); p.turn('armR', pitch(-13 * math.cos(a))); p.turn('armL', pitch(8 * math.cos(a)))
        p.turn('capeA', pitch(20 + 4 * math.cos(2 * a))); p.turn('capeB', pitch(14 + 9 * math.sin(2 * a))); p.turn('skirtF', pitch(-14 * abs(math.cos(a)) - 4)); p.turn('skirtB', pitch(16 * abs(math.cos(a)) + 5)); s.legs(p, fl, fr, tl, tr)
    def attack(s, p, t, second=False):
        d = -1 if second else 1; p.shift('hips', x=keys(t, (0, 0), (.28, -.06), (.45, .14), (.65, .12), (1, 0)), z=-s.crouch * 1.5 - keys(t, (0, 0), (.28, 0), (.45, .07), (1, 0)))
        p.turn('hips', yaw(d * keys(t, (0, 0), (.28, -14), (.45, 16), (1, 0)))); p.turn('spine', pitch(keys(t, (0, 5), (.28, -6), (.45, 20), (.6, 18), (1, 5)))); p.turn('chest', yaw(d * keys(t, (0, 0), (.28, -34), (.45, 32), (.62, 26), (1, 0)))); p.turn('head', yaw(d * -keys(t, (0, 0), (.28, -34), (.45, 34), (1, 0))), pitch(-keys(t, (0, 5), (.45, 14), (1, 5))))
        p.turn('capeA', pitch(keys(t, (0, 3), (.3, -2), (.55, 16), (1, 3)))); p.turn('capeB', pitch(keys(t, (0, 0), (.62, 14), (1, 0)))); s.stance(p, 0); s.strike(p, t, second)
        s.legs(p, (.16 + keys(t, (0, 0), (.25, 0), (.45, .12), (.8, .12), (1, 0)), .04, keys(t, (0, 0), (.33, .06), (.45, 0), (1, 0))), (-.18, -.05, 0), 0, keys(t, (0, 8), (.45, 30), (1, 8)))
    def attack2(s, p, t): s.attack(p, t, True)
    def cast(s, p, t): p.shift('hips', z=-s.crouch - keys(t, (0, 0), (.4, -.03), (.6, .05), (1, 0))); p.turn('chest', pitch(keys(t, (0, 0), (.4, -14), (.6, 8), (1, 0)))); p.turn('capeA', pitch(keys(t, (0, 0), (.5, 26), (1, 0)))); s.stance(p, 0); s.spell(p, t); s.legs(p, (.1, .03, 0), (-.1, -.03, 0))
    def death(s, p, t):
        f = ease(t / .62) ** 1.6; k = keys(t, (0, 0), (.25, 1), (1, 1)); s.stance(p, 0); s.legs(p, (.05, .02, 0), (-.06, -.02, 0)); hz = s.rig.head['hips'][2]
        p.shift('hips', x=-.12 * k - .22 * f, z=-.18 * k * (1 - f) - (hz - .17) * f); p.turn('hips', pitch(-88 * f), yaw(16 * f)); p.turn('chest', pitch(18 * k * (1 - f) - 6 * f)); p.turn('head', pitch(-22 * f + 14 * k * (1 - f)), yaw(24 * f))
        p.turn('armL', roll(58 * f)); p.turn('armR', roll(-66 * f), pitch(-25 * f)); p.turn('foreR', pitch(-20 * f)); p.turn('thighL', pitch(-14 * f - 14 * k * (1 - f))); p.turn('shinL', pitch(30 * f)); p.turn('thighR', roll(-12 * f)); p.turn('capeA', pitch(-6 * f))
    def frame(s, clip, t): p = Pose(s.rig); getattr(s, clip)(p, t); return p

def bake_clips(moves):
    M = np.zeros((FRAMES, len(moves.rig.names), 3, 4))
    for c, (start, n) in CLIPS.items():
        for i in range(n): M[start + i] = moves.frame(c, i / (n - 1)).skin()
    return M

# ------------------------------------------------------------------------------------------------ from parts to game mesh
def _weights(o, bone, rig):
    P = np.array([v.co for v in getattr(o, "data", o).vertices]); W = np.zeros((len(P), len(rig.names)))
    if isinstance(bone, str): W[:, rig.names.index(bone)] = 1
    elif callable(bone):
        for b, w in bone(P).items(): W[:, rig.names.index(b)] = w
    else:
        for b in bone:
            a, c = rig.head[b], rig.tail(b); d = c - a; t = np.clip((P - a) @ d / max(d @ d, 1e-9), 0, 1); W[:, rig.names.index(b)] = 1 / (np.linalg.norm(P - a - t[:, None] * d, axis=1) + .012) ** 5
    W /= W.sum(1, keepdims=True); return W

def _active(o, *others):
    bpy.ops.object.select_all(action='DESELECT')
    for x in (*others, o): x.select_set(True)
    bpy.context.view_layer.objects.active = o

def _tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)

# share of the texture by part name (start of the name): faces and hands sharper than soles
DENSITY = {'head': 2.0, 'eye': 2.0, 'tusk': 1.4, 'ear': 1.3, 'hand': 1.3, 'body': 1.15, 'sole': .5}
KRUMM = []
def unfold(L, cone=68, margin=float(__import__('os').environ.get('RAND','.0012')), scale=None):
    """Own unfolding: few large pieces instead of thousands of crumbs, and a thin gap between them. The texture is then really used."""
    import heapq
    me = L.data; bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); F = bm.faces; n = len(F); N = np.array([f.normal[:] for f in F]); A = np.array([f.calc_area() for f in F]) + 1e-10; isl = np.full(n, -1); lim = math.cos(math.radians(cone)); k = 0; nb = [[(o.index, e.index, e.calc_length()) for e in f.edges for o in e.link_faces if o is not f] for f in F]
    for s in np.argsort(-A):
        if isl[s] >= 0: continue
        S = N[s] * A[s]; heap = [(0, s)]; isl[s] = k; 
        for o, _, l in nb[s]: heapq.heappush(heap, (1 - N[o] @ N[s], o))
        while heap:
            _, i = heapq.heappop(heap)
            if isl[i] >= 0: continue
            m = S / (np.linalg.norm(S) + 1e-12)
            if N[i] @ m < lim: continue
            isl[i] = k; S = S + N[i] * A[i]
            for o, _, l in nb[i]:
                if isl[o] < 0: heapq.heappush(heap, (1 - N[o] @ m, o))
        k += 1
    ar = np.bincount(isl, A, k); cnt = np.bincount(isl, minlength=k)   # crumbs join the neighbour they share the longest border with
    for _ in range(3):
        for i in np.nonzero((cnt[isl] <= 3))[0]:
            w = {}
            for o, _, l in nb[i]:
                if isl[o] != isl[i] and N[o] @ N[i] > -.2: w[isl[o]] = w.get(isl[o], 0) + l
            if w: b = max(w, key=w.get); cnt[isl[i]] -= 1; isl[i] = b; cnt[b] += 1
    for e in bm.edges: e.seam = bool(len(e.link_faces) != 2 or isl[e.link_faces[0].index] != isl[e.link_faces[1].index])
    bm.to_mesh(me); bm.free(); print('# pieces', len(np.unique(isl)))
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.unwrap(method='ANGLE_BASED', margin=0); bpy.ops.object.mode_set(mode='OBJECT')
    m = len(me.loops); u = np.empty(m * 2, np.float32); me.uv_layers.active.data.foreach_get('uv', u); u = u.reshape(-1, 2).astype(float); ct = np.empty(n, np.int32); me.polygons.foreach_get('loop_total', ct); lf = np.repeat(np.arange(n), ct); lv = np.empty(m, np.int32); me.loops.foreach_get('vertex_index', lv)
    P = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3)[lv].astype(float); st = np.r_[0, np.cumsum(ct)[:-1]]; nx = np.arange(m) + 1; nx[st + ct - 1] = st; ua = abs(np.bincount(lf, u[:, 0] * u[nx, 1] - u[nx, 0] * u[:, 1])) / 2; il = isl[lf]; order = np.argsort(il, kind='stable'); cuts = np.nonzero(np.diff(il[order]))[0] + 1
    for ix in np.split(order, cuts):   # every piece in its true size; one that could not be unfolded is simply laid flat
        fs = np.unique(lf[ix]); a3 = A[fs].sum(); a2 = ua[fs].sum(); q = u[ix]; box = np.prod(np.ptp(q, 0))
        if not np.isfinite(q).all() or a2 < 1e-12 or a2 < .06 * box:
            nn = (N[fs] * A[fs][:, None]).sum(0); nn /= np.linalg.norm(nn) + 1e-12; a = np.cross(nn, (0, 0, 1.) if abs(nn[2]) < .9 else (1., 0, 0)); a /= np.linalg.norm(a); q = np.stack([P[ix] @ a, P[ix] @ np.cross(nn, a)], 1); g = 1.
        else: g = math.sqrt(a3 / a2)
        if g != 1. and len(fs) > 12:      # a piece that comes out crushed in places (nose, folded cloth) is cut into flatter pieces, each laid flat
            loc = ua[fs] * g * g / A[fs]; bad = A[fs][loc < .22].sum() / a3
            if bad > .04:
                inn = set(fs.tolist()); sub = {}; ns = 0; KRUMM.append((len(fs), round(float(bad), 2)))
                for s_ in fs[np.argsort(-A[fs])]:
                    if s_ in sub: continue
                    S = N[s_] * A[s_]; hp = [(0., int(s_))]
                    while hp:
                        _, i_ = heapq.heappop(hp)
                        if i_ in sub: continue
                        m_ = S / (np.linalg.norm(S) + 1e-12)
                        if N[i_] @ m_ < .72: continue
                        sub[i_] = ns; S = S + N[i_] * A[i_]
                        for o, _e, l_ in nb[i_]:
                            if o in inn and o not in sub: heapq.heappush(hp, (1 - N[o] @ m_, o))
                    ns += 1
                lab = np.array([sub[f_] for f_ in lf[ix]])
                for t_ in range(ns):
                    iy = ix[lab == t_]; f2_ = np.unique(lf[iy]); nn = (N[f2_] * A[f2_][:, None]).sum(0); nn /= np.linalg.norm(nn) + 1e-12; a_ = np.cross(nn, (0, 0, 1.) if abs(nn[2]) < .9 else (1., 0, 0)); a_ /= np.linalg.norm(a_); q_ = np.stack([P[iy] @ a_, P[iy] @ np.cross(nn, a_)], 1); u[iy] = (q_ - q_.mean(0) + [t_ * 1.37, 0]) * (1 if scale is None else scale[f2_[0]])
                continue
        u[ix] = (q - q.mean(0)) * g * (1 if scale is None else scale[fs[0]])
    print('# crushed pieces cut', len(KRUMM), sorted(KRUMM)[-8:])
    me.uv_layers.active.data.foreach_set('uv', u.astype(np.float32).ravel()); me.update()
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(margin_method='FRACTION', margin=margin, rotate=True, rotate_method='ANY', shape_method='CONCAVE', scale=True); bpy.ops.object.mode_set(mode='OBJECT')

def finish(name, rig, moves, tris=36000, size=2048, lods=(.45, .20, .07), fast=False, hide=True):
    """Joins all parts, reduces, unwraps, bakes and writes out/<name>.fig plus three PNG files. Then call look() for pictures."""
    os.makedirs(OUT, exist_ok=True); fast = fast or 'fast' in ARGS; dg = bpy.context.evaluated_depsgraph_get(); high, low = [], []; names = []
    if 'high' in ARGS: preview(name, rig, moves); sys.exit(0)
    todo = []
    for o, bone in PARTS:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); todo.append((o, bone, me, None if o['detail'] else o.data.copy() if o['thick'] else me.copy()))
    if hide: its = [(me, lm, bone, o['thick']) for o, bone, me, lm in todo if lm]; _tuck(its); _tuck_moving(its, rig, moves); _precull(its, rig)
    area = {o.name: sum(p.area for p in lm.polygons) + 1e-6 for o, _, _, lm in todo if lm}; total = sum(area[o.name] * o['keep'] for o, _, _, lm in todo if lm)
    WH, HP, DT = [], [], []
    for o, bone, me, lm in todo:
        h = bpy.data.objects.new(o.name + '_h', me); bpy.context.collection.objects.link(h); high.append(h); o.hide_render = True; o.hide_set(True)
        WH.append((me, _weights(me, bone, rig)))
        if o['detail']: DT.append(h); continue
        HP.append(h)
        want = max(12, tris * 1.12 * area[o.name] * o['keep'] / total); l = bpy.data.objects.new(o.name + '_l', lm); bpy.context.collection.objects.link(l)
        if o['thick']: want /= 2.3
        have = _tris(l)
        if have > want:
            md = l.modifiers.new('d', 'DECIMATE'); md.ratio = want / have; md.use_collapse_triangulate = True; _active(l); bpy.ops.object.modifier_apply(modifier='d')
        if o['thick']: md = l.modifiers.new('t', 'SOLIDIFY'); md.thickness = o['thick'] * 1.15; md.offset = 0; md.use_even_offset = True; _active(l); bpy.ops.object.modifier_apply(modifier='t')
        W = _weights(l, bone, rig)
        for i, b in enumerate(rig.names):
            idx = np.nonzero(W[:, i] > .02)[0]
            if len(idx):
                g = l.vertex_groups.new(name=b)
                for v in idx: g.add([int(v)], float(W[v, i]), 'REPLACE')
        at = l.data.attributes.new('part', 'INT', 'FACE'); at.data.foreach_set('value', np.full(len(l.data.polygons), len(low), np.int32)); low.append(l); names.append(o.name)
    log('parts', len(PARTS), 'high triangles', sum(map(_tris, high)))
    _active(low[0], *low); bpy.ops.object.join(); L = bpy.context.object; L.name = name
    if hide: _cull(L, rig)
    L.data.materials.clear()
    for p in L.data.polygons: p.use_smooth = True
    L.data.set_sharp_from_angle(angle=math.radians(180))
    _active(L); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.quads_convert_to_tris(); bpy.ops.object.mode_set(mode='OBJECT')
    pt = np.empty(len(L.data.polygons), np.int32); L.data.attributes['part'].data.foreach_get('value', pt)
    unfold(L, scale=np.array([DENSITY.get(max((q for q in DENSITY if x.startswith(q)), key=len, default=''), 1.0) for x in names])[pt])
    log('game mesh triangles', _tris(L))
    col, dcol = _plan([h.data for h in HP], [h.data for h in DT]); A = spread(moves).skin(); [_pose(me, w, A) for me, w in WH]; WL = np.zeros((len(L.data.vertices), len(rig.names))); ix = [rig.names.index(g.name) for g in L.vertex_groups]
    for v in L.data.vertices:
        for g in v.groups: WL[v.index, ix[g.group]] = g.weight
    WL /= np.maximum(WL.sum(1, keepdims=True), 1e-6); rest = _pose(L.data, WL, A)
    rounds = []; part = np.empty(len(L.data.polygons), np.int32); L.data.attributes['part'].data.foreach_get('value', part); part = np.array(col)[part]
    for c in sorted(set(col)):
        hs = [h for h, x in zip(HP, col) if x == c]; ds = []
        for h, x in zip(DT, dcol):
            x = x[:, c]
            if x.any(): m = h.data.copy(); _drop(m, np.nonzero(~x)[0]) if not x.all() else None; d = bpy.data.objects.new('d', m); bpy.context.collection.objects.link(d); ds.append(d)
        H_ = []
        for g in (hs, ds):
            if g: _active(g[0], *g); bpy.ops.object.join() if len(g) > 1 else None; H_.append(bpy.context.object)
        l = L.copy(); l.data = L.data.copy(); bpy.context.collection.objects.link(l); _drop(l.data, np.nonzero(part != c)[0]); l.hide_render = True; rounds.append((H_, l))
    for h in DT: bpy.data.objects.remove(h)
    log('rounds', len(rounds))
    img = _bake(name, L, rounds, size // 2 if fast else size, fast); L.data.vertices.foreach_set('co', rest.ravel()); L.data.update(); M = bake_clips(moves)
    levels = [L]
    for i, r in enumerate(lods):
        c = L.copy(); c.data = L.data.copy(); bpy.context.collection.objects.link(c); md = c.modifiers.new('d', 'DECIMATE'); md.ratio = r; md.use_collapse_triangulate = True; _active(c); bpy.ops.object.modifier_apply(modifier='d'); levels.append(c); c.hide_render = True
    _write(name, rig, levels, M); open(os.path.join(OUT, name + '.txt'), 'w').write(f'{name},{getattr(moves, "stride", 0) * 2 / .55:.3f},{max(v.co.z for v in L.data.vertices):.2f}'); log('written', name)
    for h, l in rounds: [bpy.data.objects.remove(x) for x in (*h, l)]
    return L, img, M

def _groups(names, W):
    """Which body part each vertex moves with. Only parts that move together may hide each other."""
    body = {'root', 'hips', 'spine', 'chest'}; key = ['body' if n in body else 'hand' + n[-1] if n[:4] in ('hand', 'item') and n[-1] in 'LR' else n for n in names]; ids = {x: i for i, x in enumerate(dict.fromkeys(key))}
    return np.array([ids[x] for x in key])[np.argmax(W, 1)]

_i = np.arange(48) + .5; _z = 1 - 2 * _i / 48; _a = _i * math.pi * (1 + 5 ** .5)
DIRS = [Vector((math.sqrt(1 - q * q) * math.cos(b), math.sqrt(1 - q * q) * math.sin(b), q)) for q, b in zip(_z, _a) if q > -.55]
def _seen(bvh, c, n, dirs=DIRS): return any(d.dot(n) > .08 and bvh.ray_cast(c, d, 4 * SCALE)[0] is None for d in dirs)

def _drop(me, dead):
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in dead], context='FACES'); bm.to_mesh(me); bm.free()

FIRM = ('iron', 'bronze', 'gold', 'steel', 'plate', 'bone', 'ivory', 'horn', 'wood', 'stone', 'slag', 'skull', 'tusk', 'black', 'dark', 'fire')
def _firm(me):
    """Metal, bone and wood never give way: only skin, trousers and other soft things sink in."""
    m = me.materials[0].name.split('.')[0] if me.materials and me.materials[0] else ''
    return PAINT.get(m, {}).get('metal', 0) > .3 or m.startswith(FIRM)

def _tuck(items):
    """Skin right under armour and cloth sinks in by up to 14 mm, so it does not come through when the body bends."""
    V_, F_ = [], []
    for hm, lm, bone, thick in items:
        if thick: n = len(V_); V_ += [v.co.copy() for v in hm.vertices]; F_ += [tuple(n + i for i in p.vertices) for p in hm.polygons]
    if not F_: return
    bvh = BVHTree.FromPolygons(V_, F_)
    for hm, lm, bone, thick in items:
        if thick or _firm(hm) or len(lm.polygons) < 600 or len(lm.vertices) != len(hm.vertices): continue
        n = len(lm.vertices); P = np.array([v.co for v in lm.vertices]); N_ = np.array([v.normal for v in lm.vertices]); d = np.zeros(n)
        for i, v in enumerate(lm.vertices):
            if bvh.ray_cast(v.co + v.normal * .0005, v.normal, .045 * SCALE)[0] is not None: d[i] = 1
        if not d.any(): continue
        E = np.array([e.vertices[:] for e in lm.edges]); c = np.maximum(np.bincount(E.ravel(), minlength=n), 1)
        for _ in range(3): d = .5 * d + .5 * (np.bincount(E[:, 0], d[E[:, 1]], n) + np.bincount(E[:, 1], d[E[:, 0]], n)) / c
        Q = (P - N_ * (d * .014 * SCALE)[:, None]).astype(np.float32).ravel()
        for m in (hm, lm): m.vertices.foreach_set('co', Q); m.update()

def _tuck_moving(items, rig, moves):
    """The same while the figure moves: skin that comes out through the armour next to it (calf over a greave, hip through guards) sinks in."""
    hard = [(np.array([v.co for v in hm.vertices]), _weights(hm, bone, rig), [tuple(p.vertices) for p in hm.polygons]) for hm, lm, bone, thick in items if thick]
    soft = [(hm, lm, _weights(lm, bone, rig)) for hm, lm, bone, thick in items if not thick and not _firm(hm) and not isinstance(bone, str) and len(lm.polygons) >= 600 and len(lm.vertices) == len(hm.vertices)]
    if not hard or not soft: return
    n = np.cumsum([0] + [len(h[0]) for h in hard]); RP = np.concatenate([h[0] for h in hard]); F_ = [tuple(int(a) + i for i in f) for a, h in zip(n, hard) for f in h[2]]; mid = np.array([RP[list(f)].mean(0) for f in F_])
    bent = lambda P, W, A: (lambda T: np.einsum('nij,nj->ni', T[..., :3], P) + T[..., 3])(np.einsum('nb,bij->nij', W, A)); most = 0
    base = [(np.array([v.co for v in lm.vertices]), np.array([v.normal for v in lm.vertices])) for _, lm, _ in soft]; deep = [np.zeros(len(b[0])) for b in base]
    for clip, t in (('walk', .12), ('walk', .37), ('walk', .62), ('walk', .87), ('attack', .28), ('attack', .5), ('attack2', .3), ('ready', 0)):
        A = moves.frame(clip, t).skin(); bvh = BVHTree.FromPolygons([Vector(p) for p in np.concatenate([bent(P, W, A) for P, W, _ in hard])], F_)
        for (P, N_), d, (_, lm, W) in zip(base, deep, soft):
            T = np.einsum('nb,bij->nij', W, A); Q = bent(P, W, A); D = np.einsum('nij,nj->ni', T[..., :3], N_); D /= np.maximum(np.linalg.norm(D, axis=1, keepdims=True), 1e-9)
            for i in range(len(P)):
                at, _, f, far = bvh.ray_cast(Vector(Q[i]), Vector(-D[i]), .045 * SCALE)
                if at is not None and far > d[i] and np.abs(mid[f] - P[i]).max() < .07 * SCALE: d[i] = far
    for (hm, lm, _), (P, N_), d in zip(soft, base, deep):
        if not d.any(): continue
        d = np.where(d > 0, np.minimum(d + .008 * SCALE, .040 * SCALE), 0); most = max(most, d.max()); E = np.array([e.vertices[:] for e in lm.edges]); c = np.maximum(np.bincount(E.ravel(), minlength=len(d)), 1); s = d.copy()
        for _ in range(4): q = s.copy(); np.maximum.at(q, E[:, 0], s[E[:, 1]]); np.maximum.at(q, E[:, 1], s[E[:, 0]]); s = q   # widen, then smooth: a soft hollow instead of single dents
        for _ in range(14): s = .4 * s + .6 * (np.bincount(E[:, 0], s[E[:, 1]], len(d)) + np.bincount(E[:, 1], s[E[:, 0]], len(d))) / c
        Q = (P - N_ * s[:, None]).astype(np.float32).ravel()
        for m in (hm, lm): m.vertices.foreach_set('co', Q); m.update()
    log('skin tucked for movement, deepest', round(most, 3))

def spread(moves):
    """Pose for the bake: limbs apart, things in the hands moved away, cloth lifted, so that no part is painted onto its neighbour.
    A figure class with other bones gives its own: def spread(self): return a Pose."""
    if hasattr(moves, 'spread'): return moves.spread()
    p = Pose(moves.rig); have = set(moves.rig.names)
    for b, t in (('armL', roll(22)), ('armR', roll(-22)), ('thighL', roll(5)), ('thighR', roll(-5)), ('capeA', pitch(30))):
        if b in have: p.turn(b, t)
    for b, y in (('itemL', .5), ('itemR', -.5)):
        if b in have: p.shift(b, y=y * SCALE)
    return p

def _pose(me, W, A):
    P = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3); T = np.einsum('nb,bij->nij', W, A)
    Q = np.einsum('nij,nj->ni', T[..., :3], P) + T[..., 3]; me.vertices.foreach_set('co', Q.astype(np.float32).ravel()); me.update(); return P

def _plan(parts, details, most=6):
    """Parts that touch go into different rounds of the bake, so each one only ever sees its own sculpt. Returns the round of each part
    and, for each detail mesh, the round of every face (that of the part it sits on)."""
    r = .05 * SCALE; box = []; trees = []; pts = []
    for me in parts:
        P = np.array([v.co for v in me.vertices]); box.append((P.min(0), P.max(0))); trees.append(BVHTree.FromPolygons([Vector(p) for p in P], [tuple(f.vertices) for f in me.polygons])); pts.append(P[::max(1, len(P) // 300)])
    lo = np.array([b[0] for b in box]); hi = np.array([b[1] for b in box]); n = len(parts); near = [set() for _ in parts]
    for i in range(n):
        for j in np.nonzero(((lo - r < hi[i]) & (hi + r > lo[i])).all(1))[0]:
            if i != j and j not in near[i] and any(trees[j].find_nearest(Vector(p), r)[0] is not None for p in pts[i]): near[i].add(int(j)); near[int(j)].add(i)
    col = [-1] * n
    for i in sorted(range(n), key=lambda i: -len(near[i])):
        used = [sum(col[j] == c for j in near[i]) for c in range(most)]; col[i] = used.index(min(used))
    out = []
    for me in details:
        up = list(range(len(me.vertices)))
        def root(a):
            while up[a] != a: up[a] = up[up[a]]; a = up[a]
            return a
        for e in me.edges: a, b = root(e.vertices[0]), root(e.vertices[1]); up[a] = b
        P = np.array([v.co for v in me.vertices]); lab = np.array([root(i) for i in range(len(up))]); host = {}
        for l in np.unique(lab):
            Q = P[lab == l]; ext = (Q.max(0) - Q.min(0)).max(); Q = Q[::max(1, len(Q) // (40 if ext > .07 * SCALE else 5))]; js = np.nonzero(((lo - r < Q.max(0)) & (hi + r > Q.min(0))).all(1))[0]
            if not len(js): host[l] = {0}; continue
            D = np.array([[x if x is not None else 1 for x in (trees[j].find_nearest(Vector(q), r * 2)[3] for q in Q)] for j in js]); host[l] = {col[js[i]] for i in (np.argmin(D, 0) if ext > .07 * SCALE else [np.argmin(D.sum(1))])}
        M = np.zeros((len(me.polygons), most), bool)
        for i, f in enumerate(me.polygons): M[i, list(host[lab[f.vertices[0]]])] = True
        out.append(M)
    return col, out

def _fill(a, ok):
    """Spreads the painted texels into the gaps between the islands (for blurred, distant views)."""
    if ok.all() or a.shape[0] < 2: return a
    w = ok[..., None].astype(np.float32); s = a * w; q = lambda x: x[::2, ::2] + x[1::2, ::2] + x[::2, 1::2] + x[1::2, 1::2]; w2 = q(w); c = _fill(q(s) / np.maximum(w2, 1e-6), w2[..., 0] > 0)
    return np.where(ok[..., None], a, np.repeat(np.repeat(c, 2, 0), 2, 1))

def _precull(items, rig):
    """Before the reduction: skin and lining deep under other parts go away, so they can neither poke through nor use up triangles.
    items: (sculpt mesh, mesh to be reduced, bone, thick). A strip of 3 cm next to everything visible stays, for the movements."""
    from mathutils.kdtree import KDTree
    parts = {}; info = []
    for hm, lm, bone, thick in items:
        P = np.array([v.co for v in hm.vertices]); g = _groups(rig.names, _weights(hm, bone, rig)); info.append(g)
        for p in hm.polygons:
            s = {int(g[i]) for i in p.vertices}
            if len(s) == 1: q = parts.setdefault(s.pop(), ([], [])); n = len(q[0]); q[0].extend(P[list(p.vertices)]); q[1].append(tuple(range(n, n + len(p.vertices))))
    trees = {g: BVHTree.FromPolygons([Vector(x) for x in q[0]], q[1]) for g, q in parts.items()}; gone = 0; dirs = DIRS[::2]
    for (hm, lm, bone, thick), g in zip(items, info):
        if thick or len(lm.polygons) < 150 or len(lm.vertices) != len(hm.vertices): continue
        vis, hid = [], []
        for p in lm.polygons:
            s = {int(g[i]) for i in p.vertices}
            (hid if len(s) == 1 and not _seen(trees[next(iter(s))], p.center + p.normal * .002 * SCALE, p.normal, dirs) else vis).append(p)
        if not hid or not vis: continue
        kd = KDTree(len(vis))
        for i, p in enumerate(vis): kd.insert(p.center, i)
        kd.balance(); dead = [p.index for p in hid if kd.find(p.center)[2] > .03 * SCALE]
        if dead: _drop(lm, dead); gone += len(dead)
    log('covered faces left out', gone)

def _cull(L, rig):
    """Faces nobody can ever see waste texture. A face goes only when its middle and all its corners are hidden."""
    W = np.zeros((len(L.data.vertices), len(L.vertex_groups))); names = [g.name for g in L.vertex_groups]
    for v in L.data.vertices:
        for g in v.groups: W[v.index, g.group] = g.weight
    own = _groups(names, W); groups = {}
    for p in L.data.polygons:
        s = {int(own[i]) for i in p.vertices}
        if len(s) == 1: groups.setdefault(s.pop(), []).append(p)
    co = [v.co for v in L.data.vertices]; dead = []
    for ps in groups.values():
        bvh = BVHTree.FromPolygons(co, [p.vertices for p in ps])
        for p in ps:
            if not any(_seen(bvh, c + p.normal * .003 * SCALE, p.normal) for c in (p.center, *[p.center.lerp(co[i], .85) for i in p.vertices])): dead.append(p.index)
    if dead: _drop(L.data, dead)
    log('hidden faces removed', len(dead))

def _bake(name, L, rounds, size, fast):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'; cy.max_bounces = 0; cy.use_adaptive_sampling = False   # many small steps: the graphics card is 2-3 times slower here
    cy.use_denoising = False; b = sc.render.bake; b.use_selected_to_active = True; b.cage_extrusion = .028 * SCALE; b.max_ray_distance = .07 * SCALE; b.margin = 0; b.use_clear = False; b.normal_g = 'NEG_Y'
    m = bpy.data.materials.new('game'); m.use_nodes = True; L.data.materials.append(m); L.hide_render = True; [(l.data.materials.clear(), l.data.materials.append(m)) for _, l in rounds]; nt = m.node_tree; tex = nt.nodes.new('ShaderNodeTexImage'); nt.nodes.active = tex; res = {}
    for ch, spp in (('color', 12), ('orm', 8), ('extra', 1), ('normal', 4)):
        i = bpy.data.images.new(f'{name}_{ch}', size, size, alpha=False, float_buffer=True); i.colorspace_settings.name = 'Non-Color'; tex.image = i; channel(ch); cy.samples = max(1, spp // 3) if fast else spp
        i.pixels.foreach_set(np.full(size * size * 4, -9, np.float32)); i.update()
        for h, l in rounds:
            for x, _ in rounds:
                if len(x) > 1: x[1].hide_render = x is not h
            l.hide_render = False; _active(l, *h); bpy.ops.object.bake(type='NORMAL' if ch == 'normal' else 'EMIT'); l.hide_render = True
        log(' ', ch); a = np.empty(size * size * 4, np.float32); i.pixels.foreach_get(a); a = a.reshape(size, size, 4); res[ch] = _fill(a, a[..., 0] > -5); bpy.data.images.remove(i)
    log('baked')
    srgb = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.maximum(x, 1e-8) ** (1 / 2.4) - .055)
    C = np.dstack([srgb(np.clip(res['color'][..., :3], 0, 1)), res['extra'][..., 0]]); O = np.dstack([res['orm'][..., :3], res['extra'][..., 1]]); N = res['normal'][..., :3]; N = np.dstack([N, np.ones(N.shape[:2])]); out = {}
    for k, a in (('C', C), ('O', O), ('N', N)):
        i = bpy.data.images.new(f'T_{name}_{k}', size, size, alpha=True); i.colorspace_settings.name = 'Non-Color'; i.alpha_mode = 'CHANNEL_PACKED'; i.pixels.foreach_set(np.clip(a, 0, 1).astype(np.float32).ravel()); i.filepath_raw = os.path.join(OUT, f'T_{name}_{k}.png'); i.file_format = 'PNG'; i.save(); out[k] = i
    return out

def _write(name, rig, levels, M):
    """File for the importer in Unreal: Y is mirrored (left-handed), lengths in centimetres."""
    nb = len(rig.names); f = open(os.path.join(OUT, name + '.fig'), 'wb'); f.write(struct.pack('<4sIII', b'FIG1', len(levels), nb, FRAMES)); S = np.diag([1, -1, 1.])
    for o in levels:
        me = o.data; me.calc_loop_triangles(); n = len(me.vertices); P = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3) * (100, -100, 100)
        W = np.zeros((n, nb)); names = [g.name for g in o.vertex_groups]; ix = [rig.names.index(x) for x in names]
        for v in me.vertices:
            for g in v.groups: W[v.index, ix[g.group]] = g.weight
        W[W.sum(1) <= 0, 0] = 1; top = np.argsort(-W, 1)[:, :3]; w = np.take_along_axis(W, top, 1); w /= w.sum(1, keepdims=True)
        tri = np.array([t.loops for t in me.loop_triangles], np.int32); loopv = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', loopv); uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); uv = np.stack([uv[:, 0], 1 - uv[:, 1]], 1)
        nr = np.empty(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get('vector', nr); nr = nr.reshape(-1, 3) * (1, -1, 1)
        f.write(struct.pack('<II', n, len(tri))); f.write(P.astype('<f4').tobytes()); f.write(top.astype('<f4').tobytes()); f.write(w.astype('<f4').tobytes()); f.write(loopv[tri].astype('<i4').tobytes()); f.write(uv[tri].astype('<f4').tobytes()); f.write(nr[tri].astype('<f4').tobytes())
    A = M.copy(); A[..., :3] = S @ M[..., :3] @ S; A[..., 3] = M[..., 3] * (100, -100, 100); f.write(A.astype('<f4').tobytes()); f.close()

# ------------------------------------------------------------------------------------------------ pictures for checking
def _stage(size, samples, back=(.36, .37, .39)):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences
    sc.cycles.device = 'CPU'; samples = min(samples, 16); sc.cycles.use_denoising = True   # the graphics card belongs to Unreal: both at once made its driver hang
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (*back, 1); bg.inputs[1].default_value = .8
    for e, r_, c in ((3.4, (38, 0, 55), (1, .93, .82)), (1.0, (60, 0, 200), (.6, .75, 1))):
        d = bpy.data.lights.new('s', 'SUN'); d.energy = e; d.color = c; d.angle = .06; x = bpy.data.objects.new('s', d); x.rotation_euler = [math.radians(a) for a in r_]; bpy.context.collection.objects.link(x)
    gm = bpy.data.meshes.new('floor'); gm.from_pydata([(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [], [(0, 1, 2, 3)]); bpy.context.collection.objects.link(bpy.data.objects.new('floor', gm)); fm = bpy.data.materials.new('floor'); fm.use_nodes = True; n = fm.node_tree.nodes['Principled BSDF']; n.inputs['Base Color'].default_value = (.30, .31, .33, 1); n.inputs['Roughness'].default_value = .95; gm.materials.append(fm)
    sc.render.resolution_x, sc.render.resolution_y = size; sc.render.resolution_percentage = 100; sc.view_settings.view_transform = 'Standard'; sc.cycles.samples = samples; sc.cycles.use_denoising = True

TEAM = '#2B518F'
def preview(name, rig, moves):
    """Tools/figure.sh fig_x high : the sculpt itself in its standing pose, front and back, in seconds. For working on the shape."""
    for m in bpy.data.materials:
        if 'bsdf' not in m.node_tree.nodes: continue
        nt = m.node_tree; b, n = nt.nodes['bsdf'], nt.nodes; g = nt.nodes.new('ShaderNodeMixRGB'); g.blend_type = 'MULTIPLY'; s = nt.nodes.new('ShaderNodeSeparateColor'); L = nt.links.new
        L(n['ch_extra'].outputs[0], s.inputs[0]); L(s.outputs[0], g.inputs[0]); L(n['ch_color'].outputs[0], g.inputs[1]); g.inputs[2].default_value = (*[min(3, x * 2.6) for x in hexc(TEAM)], 1); L(g.outputs[0], b.inputs['Base Color'])
        o = nt.nodes.new('ShaderNodeSeparateColor'); L(n['ch_orm'].outputs[0], o.inputs[0]); L(o.outputs[1], b.inputs['Roughness']); L(o.outputs[2], b.inputs['Metallic']); L(g.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .04 + 3 * m['glow']; L(b.outputs[0], n['out'].inputs[0])
    dg = bpy.context.evaluated_depsgraph_get(); top = 0; wide = 0
    M = {f: moves.frame(*f).skin() for f in (('idle', 0), ('ready', 0))}
    done = [(o, bpy.data.meshes.new_from_object(o.evaluated_get(dg)), b) for o, b in PARTS]
    for o, me, bone in done:
        o.hide_render = True; tmp = bpy.data.objects.new('w', me); W = _weights(tmp, bone, rig); P = np.array([v.co for v in me.vertices])
        for (clip, turn, at) in (('idle', 24, .5), ('ready', 90, -.5), ('idle', 200, -1.5)):
            A = np.einsum('nb,bij->nij', W, M[(clip, 0)]); Q = np.einsum('nij,nj->ni', A[..., :3], P) + A[..., 3]; Q = Q @ yaw(turn).T; c = me.copy(); c.vertices.foreach_set('co', Q.astype(np.float32).ravel()); c.update(); x = bpy.data.objects.new('p', c); x['at'] = at; bpy.context.collection.objects.link(x); top = max(top, Q[:, 2].max()); wide = max(wide, abs(Q[:, 1]).max() * 2)
    step = wide * .86
    for x in bpy.data.objects:
        if 'at' in x: x.location.y = (x['at'] + .5) * step
    _stage((1500, int(1500 * top * 1.16 / (step * 3.15))), 20); sc = bpy.context.scene; cd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cd); bpy.context.collection.objects.link(cam); sc.camera = cam; cd.angle = math.radians(16); d = step * 3.15 / 2 / math.tan(math.radians(8)); cam.location = (d, 0, top * .5 + d * .10); cam.rotation_euler = (Vector((0, 0, top * .5)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(OUT, name + '_high.png'); bpy.ops.render.render(write_still=True); log('preview ready')
    if 'face' in ARGS:
        hd = moves.frame('idle', 0).point('head', rig.head['head'] + V(0, 0, .11 * top / 1.9)); hd = Vector(yaw(24) @ hd) + Vector((0, step, 0)); cam.location = hd + Vector((d, -d * .12, d * .10)); cam.rotation_euler = (hd - cam.location).to_track_quat('-Z', 'Y').to_euler(); cd.angle = math.radians(16) * .27; sc.render.resolution_x, sc.render.resolution_y = 1100, 900; sc.render.filepath = os.path.join(OUT, name + '_face.png'); bpy.ops.render.render(write_still=True); log('face ready')

def look(L, img, M, rig, name, shots=None, size=(1600, 900), team=None):
    """Pictures in out/: <name>_blatt.png (close, three sides) and <name>_spiel.png (all clips from the game camera)."""
    sc = bpy.context.scene; m = L.data.materials[0]; nt = m.node_tree; nt.nodes.clear(); N = lambda k: nt.nodes.new('ShaderNode' + k); K = nt.links.new
    tc, to, tn = N('TexImage'), N('TexImage'), N('TexImage'); tc.image, to.image, tn.image = img['C'], img['O'], img['N']; g = N('Gamma'); g.inputs[1].default_value = 2.2; K(tc.outputs[0], g.inputs[0])
    t = N('MixRGB'); t.blend_type = 'MULTIPLY'; K(tc.outputs[1], t.inputs[0]); K(g.outputs[0], t.inputs[1]); t.inputs[2].default_value = (*[min(3, x * 2.6) for x in hexc(team or TEAM)], 1)
    s = N('SeparateColor'); K(to.outputs[0], s.inputs[0]); fl = N('SeparateColor'); K(tn.outputs[0], fl.inputs[0]); inv = N('Invert'); K(fl.outputs[1], inv.inputs[1]); cb = N('CombineColor'); K(fl.outputs[0], cb.inputs[0]); K(inv.outputs[0], cb.inputs[1]); K(fl.outputs[2], cb.inputs[2]); nm = N('NormalMap'); K(cb.outputs[0], nm.inputs[1])
    b = N('BsdfPrincipled'); K(t.outputs[0], b.inputs['Base Color']); K(s.outputs[1], b.inputs['Roughness']); K(s.outputs[2], b.inputs['Metallic']); K(nm.outputs[0], b.inputs['Normal']); K(t.outputs[0], b.inputs['Emission Color']); gl = N('Math'); gl.operation = 'MULTIPLY_ADD'; K(to.outputs[1], gl.inputs[0]); gl.inputs[1].default_value = 3; gl.inputs[2].default_value = .05; K(gl.outputs[0], b.inputs['Emission Strength']); o = N('OutputMaterial'); K(b.outputs[0], o.inputs[0])
    P = np.array([v.co for v in L.data.vertices]); W = np.zeros((len(P), len(rig.names))); ix = [rig.names.index(x.name) for x in L.vertex_groups]
    for v in L.data.vertices:
        for q in v.groups: W[v.index, ix[q.group]] = q.weight
    top = np.argsort(-W, 1)[:, :3]; w = np.take_along_axis(W, top, 1); w /= w.sum(1, keepdims=True); objs = []
    def posed(frame, at, turn):
        A = (M[frame][top] * w[..., None, None]).sum(1); Q = np.einsum('nij,nj->ni', A[..., :3], P) + A[..., 3]; Q = Q @ yaw(turn).T + V(*at); me = L.data.copy(); me.vertices.foreach_set('co', Q.astype(np.float32).ravel()); me.update(); o = bpy.data.objects.new('pose', me); bpy.context.collection.objects.link(o); objs.append(o)
    L.hide_render = True; L.hide_set(True); w_ = bpy.data.worlds.new('w'); sc.world = w_; w_.use_nodes = True; w_.node_tree.nodes['Background'].inputs[0].default_value = (.42, .5, .62, 1); w_.node_tree.nodes['Background'].inputs[1].default_value = .75
    def sun(e, r, c): d = bpy.data.lights.new('s', 'SUN'); d.energy = e; d.color = c; d.angle = .03; x = bpy.data.objects.new('s', d); x.rotation_euler = [math.radians(a) for a in r]; bpy.context.collection.objects.link(x)
    sun(3.6, (32, 0, -35), (1, .92, .8)); sun(.9, (55, 0, 150), (.6, .75, 1))
    gm = bpy.data.meshes.new('floor'); gm.from_pydata([(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [], [(0, 1, 2, 3)]); go = bpy.data.objects.new('floor', gm); bpy.context.collection.objects.link(go); fm = bpy.data.materials.new('floor'); fm.use_nodes = True; fm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.115, .108, .095, 1); fm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .95; gm.materials.append(fm)
    cd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cd); bpy.context.collection.objects.link(cam); sc.camera = cam; sc.render.resolution_x, sc.render.resolution_y = size; sc.render.resolution_percentage = 100; sc.view_settings.view_transform = 'Standard'; sc.cycles.samples = 24; sc.cycles.use_denoising = True
    H = P[:, 2].max(); wide = max(P[:, 1].max() - P[:, 1].min(), P[:, 0].max() - P[:, 0].min(), .6 * H)
    def shoot(tag, pos, at, fov):
        cam.location = pos; cam.rotation_euler = (Vector(at) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler(); cd.angle = math.radians(fov); sc.render.filepath = os.path.join(OUT, f'{name}_{tag}.png'); bpy.ops.render.render(write_still=True)
        for o in objs: bpy.data.objects.remove(o)
        objs.clear()
    for i, a in enumerate((25, 95, 180)): posed(163, (0, (1 - i) * wide * 1.15, 0), a)
    d = max(H * 1.35 / 2 / math.tan(math.radians(11.5)), wide * 3.5 / 2 / math.tan(math.radians(20))); shoot('blatt', (d, 0, H * .95), (0, 0, H * .52), 40)
    row = [3, 20, 34, 40, 46, 52, 66, 71, 74, 78, 95, 98, 118, 125, 141, 158]
    for i, fr in enumerate(row): posed(fr, ((1.5 - i // 8 * 1.0) * 0 + (0.5 - i // 8) * wide * 1.9, (3.5 - i % 8) * wide * 1.25, 0), 18)
    d = wide * 1.25 * 8 / 2 / math.tan(math.radians(20)) * 1.08; e = math.radians(56); shoot('spiel', (d * math.cos(e), 0, d * math.sin(e)), (0, 0, H * .3), 40); log('pictures ready')

def start(name):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.preferences.addons.get('cycles') or bpy.ops.preferences.addon_enable(module='cycles'); PARTS.clear(); log('figure', name)
