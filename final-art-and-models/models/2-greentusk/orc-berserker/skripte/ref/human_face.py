# Human hero faces and shared helpers of the three Human heroes (Captain, StormMage, WarPriest).
# The face is one finely sampled surface: ground form from cross sections, then planes, sockets, lids, nose, lips, folds and skin tones.
# Close pictures of the three heads alone:  bash Tools/figure.sh human_face high   -> out/HumanFaces_face.png
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from body import *; from kit import _tm; import kit

kit.PAINT.update({
    'skin_f':   dict(cav=7, color='#C3967B', color2='#D3AA90', rough=.50, metal=0, edge=0, grime=.62, bump=('noise', 190, .05)),
    'skin_m':   dict(cav=9, color='#AF7D5F', color2='#C19073', rough=.55, metal=0, edge=0, grime=.70, bump=('noise', 150, .10)),
    'skin_old': dict(cav=11, color='#B78B72', color2='#C9A189', rough=.58, metal=0, edge=0, grime=.75, bump=('noise', 130, .12)),
    'sclera':   dict(color='#B9B2A8', color2='#CBC5BC', rough=.18, metal=0, edge=0, grime=.95, bump=None),
    'iris_blue': dict(color='#4F7FA6', color2='#86B2D0', rough=.12, metal=0, edge=0, grime=.6, glow=.03, bump=None),
    'iris_grey': dict(color='#5C7488', color2='#8DA5B4', rough=.12, metal=0, edge=0, grime=.6, glow=.03, bump=None),
    'iris_rim': dict(color='#1C2C3A', color2='#24384A', rough=.12, metal=0, edge=0, grime=.4, bump=None),
    'glint':    dict(color='#F4F7FA', color2='#FFFFFF', rough=.1, metal=0, glow=.12, edge=0, grime=0, bump=None),
    'lash':     dict(color='#1A110D', color2='#241812', rough=.8, metal=0, edge=0, grime=.3, bump=None),
    'hair_brown': dict(cav=9, color='#1C120D', color2='#33231A', rough=.52, metal=0, edge=.45, grime=.75, bump=('fur', 110, .35)),
    'hair_beard': dict(cav=9, color='#23170F', color2='#40291B', rough=.58, metal=0, edge=.45, grime=.75, bump=('fur', 110, .35)),
    'hair_white': dict(cav=9, color='#A8A49B', color2='#DCD8CE', rough=.58, metal=0, edge=.35, grime=.80, bump=('fur', 110, .30)),
    'hair_steel': dict(cav=9, color='#5E5D58', color2='#96938B', rough=.55, metal=0, edge=.35, grime=.80, bump=('fur', 110, .35)),
})

# ------------------------------------------------------------------------------------------------ small tools
def smooth_curve(q, x, y, w=.035):
    """Soft curve through knots (x rising)."""
    f = np.linspace(x[0] - .3, x[-1] + .3, 1200); g = np.interp(f, x, y); s = max(1, w / (f[1] - f[0])); k = np.exp(-.5 * (np.arange(-int(3 * s), int(3 * s) + 1) / s) ** 2); k /= k.sum()
    g = np.convolve(np.pad(g, len(k) // 2, mode='edge'), k, 'valid')[:len(f)]; return np.interp(q, f, g)
def near_line(Y, Z, pts):
    """Distance to a polyline in the picture plane, and the place along it 0..1."""
    pts = np.asarray(pts, float); best = np.full(Y.shape, 9.); where = np.zeros(Y.shape); n = len(pts) - 1
    for i in range(n):
        a, d = pts[i], pts[i + 1] - pts[i]; t = np.clip(((Y - a[0]) * d[0] + (Z - a[1]) * d[1]) / max(d @ d, 1e-12), 0, 1); r = np.hypot(Y - a[0] - t * d[0], Z - a[1] - t * d[1]); m = r < best
        best = np.where(m, r, best); where = np.where(m, (i + t) / n, where)
    return best, where

def wires(name, paths, r, mat, bone, n=5, taper=None, flat=1.0, **kw):
    """Many thin tubes in one part: strands of hair, engraving, embroidery. r: number or one per path. taper(q 0..1) -> factor."""
    Vs, Fs, b = [], [], 0; a = np.arange(n) * 2 * np.pi / n; r = np.broadcast_to(np.asarray(r, float), (len(paths),))
    for p, r_ in zip(paths, r):
        p = np.asarray(p, float); m = len(p)
        if m < 2: continue
        d = np.gradient(p, axis=0); d /= np.maximum(np.linalg.norm(d, axis=1), 1e-9)[:, None]; up = np.tile(V(.31, .17, .93), (m, 1)); s = np.cross(d, up); bad = np.linalg.norm(s, axis=1) < .15; s[bad] = np.cross(d[bad], V(1, 0, 0)); s /= np.linalg.norm(s, axis=1)[:, None]; u = np.cross(s, d)
        k = np.ones(m) if taper is None else np.array([taper(q) for q in np.linspace(0, 1, m)]); R = (r_ * k)[:, None, None]
        Vs.append((p[:, None] + R * (np.cos(a)[None, :, None] * s[:, None] + flat * np.sin(a)[None, :, None] * u[:, None])).reshape(-1, 3))
        for i in range(m - 1): Fs += [(b + i * n + j, b + i * n + (j + 1) % n, b + (i + 1) * n + (j + 1) % n, b + (i + 1) * n + j) for j in range(n)]
        Fs += [tuple(range(b, b + n))[::-1], tuple(range(b + (m - 1) * n, b + m * n))]; b += m * n
    kw.setdefault('detail', True); return add(name, np.concatenate(Vs), Fs, mat, bone, **kw)

# The three heroes are high-poly: every curved form is sampled about twice as finely as it is written down.
def sheet(name, fn, nu, nv, mat, bone, thick=.012, **kw): k = 1 if nu * nv > 2600 else 2; return kit.sheet(name, fn, k * (nu - 1) + 1, k * (nv - 1) + 1, mat, bone, thick=thick, **kw)
def tube(name, path, radii, mat, bone, n=10, flat=1.0, **kw):
    p = np.asarray(path, float); r = np.broadcast_to(np.asarray(radii, float), (len(p),))
    if len(p) > 3:  # soft curve through the points
        q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); out = []; rr = []
        for i in range(len(p) - 1):
            a, b, c, d = q[i:i + 4]
            for t in (0, .5): out.append(b + .5 * t * (c - a + t * (2 * a - 5 * b + 4 * c - d + t * (3 * (b - c) + d - a)))); rr.append(r[i] * (1 - t) + r[i + 1] * t)
        p, r = np.array(out + [p[-1]]), np.array(rr + [r[-1]])
    return kit.tube(name, p, r, mat, bone, n=max(n, 12), flat=flat, **kw)
def lathe(name, profile, mat, bone, n=24, **kw): return kit.lathe(name, profile, mat, bone, n=max(n, 20), **kw)

def trim(o, fn):
    """Removes the points of a part where fn(points) is False (skin under helmet and hair costs triangles)."""
    bm = bmesh.new(); bm.from_mesh(o.data); P = np.array([v.co for v in bm.verts]); keep = fn(P); bmesh.ops.delete(bm, geom=[v for v, k in zip(bm.verts, keep) if not k], context='VERTS'); bm.to_mesh(o.data); bm.free(); return o

def tinted(mat):
    """Lets the paint `mat` multiply its colour by the colour attribute 'tint' of the mesh."""
    m = material(mat); nt = m.node_tree
    if 'tint' in nt.nodes: return
    ch = nt.nodes['ch_color']; src = ch.inputs[1].links[0].from_socket; a = nt.nodes.new('ShaderNodeAttribute'); a.name = 'tint'; a.attribute_name = 'tint'; x = nt.nodes.new('ShaderNodeMixRGB'); x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1
    nt.links.new(src, x.inputs[1]); nt.links.new(a.outputs['Color'], x.inputs[2]); nt.links.new(x.outputs[0], ch.inputs[1])

# ------------------------------------------------------------------------------------------------ the face
BASE = dict(  # metres for a head 22.5 cm high; origin = middle of the head at the height of the eyes
    # height, front, half width, how far the row rises towards the ear (jaw line)
    rows=[(.098, .056, .050, 0), (.078, .073, .062, 0), (.052, .0825, .0690, 0), (.026, .0865, .0712, 0), (.004, .0850, .0712, 0), (-.020, .0835, .0704, .000), (-.045, .0830, .0682, .003), (-.066, .0825, .0640, .010), (-.084, .0805, .0580, .021), (-.097, .0775, .0505, .033), (-.1060, .0690, .0440, .042), (-.1105, .0500, .0390, .047), (-.1112, .0200, .0350, .049)],
    cheek=.0050, hollow=.0045, jaw=.0020, temple=.0040, brow=.0036, glabella=.0025, socket=.0105, muzzle=.0050, chin=.0060, chin_w=.0150, chin_z=-.0990,
    nose_h=1.0, nose_w=1.0, wing=1.0, hump=0.0, mouth_z=-.0680, mouth_w=.0245, lip_u=.0070, lip_l=.0088, lip_full=1.0, corner=-.0020,
    eye_y=.0315, eye_w=.0150, eye_u=.0054, eye_l=.0040, tilt=.09, crease=.0044, lid=.0016, eye_in=.0120, inner_drop=.0, fold=.0, bag=.0, wrinkle=.0, lips=(.74, .42, .40), blush=.35, shade=.35, stubble=0.0, iris='iris_blue')

def face(name, at, mat, p=None, size=1.0, keep=9, nu=300, nv=330):
    """Builds skin, eyes and lids. Returns on(y, z, lift): a point on the face (y to the left, z up, in head metres)."""
    q = dict(BASE); q.update(p or {}); at = V(*at); K = np.array(q['rows'], float)
    L = np.concatenate([[0], np.cumsum(np.hypot(np.diff(K[:, 0]), np.diff(K[:, 1])))]); L /= L[-1]; v = np.linspace(0, 1, nv); z0, D, W, up = [smooth_curve(v, L, K[:, i], .035) for i in range(4)]
    t = np.linspace(-1, 1, nu); t = 2.05 * (.72 * t + .28 * t ** 3); c, s = np.cos(t), np.sin(t); cx = np.sign(c) * abs(c) ** .88; sy = np.sign(s) * abs(s) ** .94
    X = D[:, None] * cx[None]; Y = W[:, None] * sy[None]; Z = z0[:, None] + up[:, None] * (1 - np.clip(c, -.3, 1))[None] ** 1.15; front = np.clip(c, 0, 1)[None] ** .5 * np.ones_like(X)
    def G(cy, cz, sy_, sz, a=0.0, both=True):
        out = 0
        for m in ((1, -1) if both and cy else (1,)):
            dy, dz = Y * m - cy, Z - cz; e, f = dy * math.cos(a) + dz * math.sin(a), -dy * math.sin(a) + dz * math.cos(a); out = out + np.exp(-(e / sy_) ** 2 - (f / sz) ** 2)
        return out
    A = np.abs(Y)
    def groove(pts, w): d, k = near_line(A, Z, pts); return np.exp(-(d / w) ** 2) * np.sin(np.pi * np.clip(k * .84 + .08, 0, 1)) ** .7
    # broad planes, pushed out along the ground form
    hn = q['cheek'] * G(.0525, -.0215, .021, .0145, -.30) - q['hollow'] * G(.0510, -.0540, .014, .019, .25) + q['jaw'] * G(.0540, -.0740, .016, .012, .5) - q['temple'] * G(.0650, .034, .013, .022)
    X = X + hn * np.cos(t)[None] ** 2; Y = Y + hn * np.sin(t)[None]; A = np.abs(Y)
    h = q['brow'] * G(.0270, .0185, .0200, .0066, .10) + q['glabella'] * G(0, .0170, .0120, .0100) - q['socket'] * G(.0310, .0005, .0165, .0105, .05) - .55 * q['socket'] * G(.0165, .0015, .0060, .0100)
    h = h + q['muzzle'] * G(0, -.0660, .0260, .0190) + q['chin'] * G(0, q['chin_z'], q['chin_w'], .0110) - .0036 * G(0, -.0862, .0165, .0046) - .0012 * G(0, .045, .02, .02)
    # nose: ridge, ball, wings, nostrils
    nq = (.0130 - Z) / .0600; top = np.interp(nq, (0, .12, .30, .55, .78, .90, .965, 1.04, 1.12), (.0, .0022, .0068, .0128, .0186, .0200, .0165, .0060, .0)); top = top + q['hump'] * np.exp(-((nq - .38) / .16) ** 2)
    wid = np.interp(nq, (0, .3, .55, .8, 1), (.0085, .0068, .0072, .0088, .0096)) * q['nose_w']; h = h + top * q['nose_h'] * np.exp(-(A / wid) ** 2.3)
    h = h + .0050 * np.exp(-(A / (.0155 * q['nose_w'])) ** 2) * np.interp(nq, (.05, .4, .85, 1.0, 1.1), (0, .5, 1, .6, 0)) + .0014 * G(0, -.0400, .0070, .0055)
    wy = .0128 * q['nose_w']; h = h + q['wing'] * (.0088 * G(wy, -.0430, .0046, .0056) - .0022 * groove([(wy + .0030, -.0350), (wy + .0062, -.0400), (wy + .0058, -.0465), (wy + .0010, -.0500)], .0013))
    nost = G(.0062 * q['nose_w'], -.0496, .0034, .0019); h = h - .0060 * nost
    h = h - .0011 * G(0, -.0570, .0026, .0050) + .0007 * G(.0050, -.0570, .0020, .0050)
    # lips
    Lw, zM = q['mouth_w'], q['mouth_z']; e = np.clip(A / Lw, 0, 1); arch = (1 - e ** 2.2); zm = zM + q['corner'] * e ** 2.2 + .0007 * np.cos(A / .0115 * np.pi) * arch
    zu = zm + (q['lip_u'] + .0011 * np.exp(-((A - .0056) / .0034) ** 2) - .0010 * np.exp(-(A / .0026) ** 2)) * arch ** .85; zl = zm - q['lip_l'] * arch ** .75
    ku = np.clip((Z - zm) / np.maximum(zu - zm, 1e-5), 0, 1); kl = np.clip((zm - Z) / np.maximum(zm - zl, 1e-5), 0, 1); inside = (A < Lw)
    red = np.where(inside, np.where(Z > zm, np.clip((1 - ku) * 5, 0, 1), np.clip((1 - kl) * 5, 0, 1)), 0) * np.clip((1 - e) * 8, 0, 1)
    full = q['lip_full'] * arch ** .6; h = h + inside * full * (.0034 * (4 * ku * (1 - ku)) ** .62 + .0046 * (4 * kl * (1 - kl)) ** .62)
    line = np.exp(-((Z - zm) / .0010) ** 2) * np.clip((1.06 - A / Lw) * 9, 0, 1); h = h - .0046 * line - .0024 * G(Lw + .0012, zM + q['corner'], .0040, .0042)
    # folds and wrinkles
    fold = groove([(.0165, -.0400), (.0225, -.0500), (.0290, -.0640), (.0310, -.0720)], .0024); h = h - q['fold'] * fold
    frown = groove([(.0052, .0110), (.0062, .0200), (.0075, .0265)], .0014); h = h - q['wrinkle'] * .9 * frown; lines = frown * .9
    for i, zz in enumerate((.040, .0495, .0585)): g_ = groove([(0, zz + .0010 * i), (.013, zz - .0014), (.028, zz + .0020), (.044, zz - .001)], .0014); h = h - q['wrinkle'] * g_; lines = lines + g_
    for i, a in enumerate((.35, .05, -.28)): g_ = groove([(.0490, .0010 - .002 * i), (.0550, .001 + .008 * a), (.0610, .000 + .019 * a)], .0010); h = h - q['wrinkle'] * .7 * g_; lines = lines + .7 * g_
    X = X + h * front
    # eyes: the lids lie on the ball, the opening is an almond
    ey, r = q['eye_y'], .0122; iz, iy = np.unravel_index(np.argmin((Y - ey) ** 2 + (Z - .0185) ** 2), Y.shape); xc = X[iz, iy] - q['eye_in'] - r; hw = q['eye_w']; opening = np.zeros_like(X); crease_ = np.zeros_like(X); pink = np.zeros_like(X); rims = {}
    lidline = lambda a_, sgn: (lambda e_: q['tilt'] * a_ + (np.maximum(1 - e_ ** 2, 0) ** .62 * q['eye_u'] * (1 - .16 * e_) - q['inner_drop'] * np.clip(-e_, 0, 1) if sgn > 0 else -np.maximum(1 - e_ ** 2, 0) ** .78 * q['eye_l'] * (1 + .22 * e_)))(a_ / hw)
    for m in (1, -1):
        a_ = Y * m - ey; R = r + q['lid']; ball_ = xc + np.sqrt(np.maximum(R * R - a_ ** 2 - Z ** 2, 0)); near = (a_ ** 2 + Z ** 2) < (R * .97) ** 2; k = .0036
        g_ = np.maximum(k - np.abs(X - ball_), 0) / k; X = np.where(near, np.maximum(X, ball_) + g_ * g_ * k / 4, X); a2 = np.clip(a_, -hw, hw); u_, l_ = lidline(a2, 1), lidline(a2, -1)
        cr = np.exp(-((Z - u_ - q['crease'] - .0010 * (a2 / hw)) / .0010) ** 2) * np.clip((1.12 - np.abs(a_) / hw) * 5, 0, 1); X = X - .0017 * cr; crease_ += cr
        X = X - q['bag'] * np.exp(-((Z - l_ + .0062 + .001 * (a2 / hw) ** 2) / .0011) ** 2) * np.clip((1.05 - np.abs(a_) / hw) * 4, 0, 1) + q['bag'] * .9 * np.exp(-((Z - l_ + .0036) / .0020) ** 2) * np.clip((1.0 - np.abs(a_) / hw) * 4, 0, 1)
        op = (Z < u_) & (Z > l_) & (np.abs(a_) < hw); X = np.where(op, xc + np.sqrt(np.maximum((r - .0022) ** 2 - a_ ** 2 - Z ** 2, 0)), X); opening += op; pink += np.exp(-((a_ + hw * .93) / .0024) ** 2 - ((Z - q['tilt'] * -hw) / .0022) ** 2)
    P = np.stack([X, Y, Z], -1)
    # skin tones
    T = np.ones(X.shape + (3,)); tone = lambda m_, col: T.__imul__(1 - np.clip(m_, 0, 1)[..., None] * (1 - np.array(col)))
    tone(q['blush'] * (G(.040, -.026, .019, .014) + .9 * G(0, -.040, .013, .010) + .3 * G(0, -.1, .02, .012)), (1.02, .74, .68)); tone(q['shade'] * (G(.031, .008, .018, .0085) + .8 * G(.0175, .003, .006, .008) + .5 * G(.030, -.0095, .015, .004)), (.60, .47, .46))
    tone(.45 * G(.050, -.056, .016, .020), (.82, .74, .72)); tone(crease_ * .55, (.55, .40, .36)); tone(fold * min(1, q['fold'] * 420), (.66, .52, .48)); tone(np.clip(lines, 0, 1) * min(1, q['wrinkle'] * 500), (.70, .56, .52))
    tone(red * .92, q['lips']); tone(line * .9, (.34, .20, .19)); tone(np.clip(nost * 1.2, 0, 1), (.28, .17, .15)); tone(pink * .7, (.95, .55, .50)); tone(.25 * G(0, .04, .03, .02), (1.10, 1.07, 1.03))
    if q['stubble']: tone(q['stubble'] * np.clip(np.exp(-((Z + .092) / .034) ** 2) * (1 - red) * np.clip((-.036 - Z) / .012 + np.clip((A - .040) / .02, 0, 1), 0, 1), 0, 1), (.50, .44, .42))
    lidedge = np.zeros_like(X)
    for m in (1, -1): a_ = Y * m - ey; a2 = np.clip(a_, -hw, hw); on_ = np.abs(a_) < hw * 1.02; lidedge += on_ * (np.exp(-((Z - lidline(a2, 1) - .0004) / .0009) ** 2) * .9 + np.exp(-((Z - lidline(a2, -1) + .0004) / .0008) ** 2) * .45)
    tone(lidedge, (.30, .20, .17)); T[opening > 0] = (.25, .15, .13)
    n = nu; F = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(nv - 1) for i in range(nu - 1)]
    tinted(mat); o = add(name, P.reshape(-1, 3) * size + at, F, mat, 'head', keep=keep); at_ = o.data.attributes.new('tint', 'FLOAT_COLOR', 'POINT')
    # merging of double points may change the order: colour by the nearest grid point
    from mathutils.kdtree import KDTree
    if len(o.data.vertices) == nu * nv: col = T.reshape(-1, 3)
    else:
        kd = KDTree(nu * nv); [kd.insert(x, i) for i, x in enumerate(P.reshape(-1, 3) * size + at)]; kd.balance(); col = T.reshape(-1, 3)[[kd.find(w_.co)[1] for w_ in o.data.vertices]]
    at_.data.foreach_set('color', np.concatenate([col, np.ones((len(col), 1))], 1).astype(np.float32).ravel()); o.data.set_sharp_from_angle(angle=math.pi)
    # eyeballs
    for m in (1, -1):
        C = at + V(xc, m * ey, 0) * size; look = yaw(-m * 1.5) @ pitch(1.0); r_ = r * size
        def cap(nm, rad, a0, mt, det=True, off=V(0, 0, 0), keep=2.0, rows=9): lathe(nm, [(rad * math.sin(a), rad * math.cos(a)) for a in np.linspace(.0, a0, rows)], mt, 'head', at=C + off, R=look @ np.array([[0, 0, 1], [0, 1, 0], [-1, 0, 0.]]), n=28, detail=det, keep=keep)
        cap(f'{name}eye{m}', r_, 1.45, 'sclera', False, keep=keep * 1.0); cap(f'{name}rim{m}', r_ * 1.018, .53, 'iris_rim'); cap(f'{name}iris{m}', r_ * 1.030, .455, q['iris']); cap(f'{name}pupil{m}', r_ * 1.042, .20, 'black'); cap(f'{name}glint{m}', r_ * 1.052, .075, 'glint', off=look @ V(0, .0026, .0030) * size)
    bvh = BVHTree.FromPolygons([Vector(x) for x in P.reshape(-1, 3)], F)
    def on(y, z, lift=0.0):
        hit = bvh.ray_cast(Vector((.3, y, z)), Vector((-1, 0, 0)))
        if hit[0] is None: return at + V(.02, y, z) * size
        nrm = hit[1] if hit[1].x > 0 else -hit[1]; return at + (V(*hit[0]) + V(*nrm) * lift) * size
    on.lidline, on.eye, on.at, on.size, on.q, on.bvh, on.pts = lidline, (ey, xc, r), at, size, q, bvh, P; return on

def lashes(name, on, thick=.0008, mat='lash'):
    """Dark line on the edge of the upper lid with a small sweep at the outer corner."""
    ey, xc, r = on.eye; hw = on.q['eye_w']; paths = []
    for m in (1, -1): paths.append([on.at + (V(xc + math.sqrt(max((r + on.q['lid'] + .0004) ** 2 - a * a - z * z, 1e-9)), m * (ey + a), z)) * on.size for a in np.linspace(-.80, 1.03, 16) * hw for z in [float(on.lidline(np.array(min(a, hw)), 1)) + .0001]])
    wires(name, paths, thick * on.size, mat, 'head', taper=lambda q: .5 + .7 * math.sin(math.pi * min(1, .25 + q * .7)))

def brows(name, on, line, mat, hairs=60, length=.009, r=.00042, thick=.0032, lift=.0006, seed=1):
    """Eyebrows of single hairs. line: points (y, z) from the nose outwards."""
    rnd = np.random.default_rng(seed); line = np.asarray(line, float); k = np.linspace(0, 1, len(line)); paths = []
    for m in (1, -1):
        for i in range(hairs):
            q = rnd.random(); y, z = np.interp(q, k, line[:, 0]), np.interp(q, k, line[:, 1]); q2 = min(1, q + .05); dy, dz = np.interp(q2, k, line[:, 0]) - y + 1e-5, np.interp(q2, k, line[:, 1]) - z; a = math.atan2(dz, dy) + (.75 * (1 - q) ** 1.5 - .12 + .22 * rnd.normal() * .5)
            z += (rnd.random() - .5) * thick * 2 * (1 - .75 * q ** 2) * (.55 + .45 * min(1, q * 6)); L = length * (.75 + .5 * rnd.random()); g = np.linspace(0, 1, 5); paths.append([on(m * (y + L * w * math.cos(a)), z + L * w * math.sin(a) - .1 * L * w * w, lift * (1 + 1.4 * math.sin(math.pi * w))) for w in g])
    wires(name, paths, r * on.size, mat, 'head', n=4, taper=lambda q: 1.1 - .8 * q)

def ears(name, at, mat, size=1.0, keep=4, out=.0):
    c = Clay(.0022 * size); S = lambda *a: V(*a) * size; y0 = .0735 + out
    for m in (1, -1):
        at_ = V(*at); M = lambda *a: at_ + V(a[0], m * a[1], a[2]) * size; pts = [(.006, y0, -.004), (.004, y0 + .006, .012), (-.004, y0 + .0115, .024), (-.016, y0 + .015, .0265), (-.025, y0 + .016, .018), (-.0265, y0 + .0145, .002), (-.020, y0 + .010, -.014), (-.010, y0 + .005, -.026), (-.002, y0 + .001, -.030)]
        c.ball(M(-.010, y0 + .001, .000), S(.016, .006, .022), k=.008 * size); [c.limb(M(*a), M(*b), .0032 * size, .0032 * size, k=.0035 * size) for a, b in zip(pts, pts[1:])]
        c.ball(M(-.004, y0 + .0035, -.027), S(.0062, .0042, .0062), k=.006 * size).limb(M(-.019, y0 + .0115, .013), M(-.013, y0 + .0085, -.010), .0024 * size, .0026 * size, k=.004 * size).ball(M(.0025, y0 + .004, -.004), S(.0032, .003, .005), k=.004 * size).ball(M(-.007, y0 + .0085, -.004), S(.0062, .0050, .0085), k=.004 * size, cut=True)
    o = c.mesh(name, mat, 'head', keep=keep)
    if mat.startswith('skin'): a = o.data.attributes.new('tint', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.tile(np.array([1.0, .86, .82, 1], np.float32), len(o.data.vertices)))
    return o

def neck(name, a, b, ra, rb, mat, bones=('chest', 'head'), keep=2):
    c = Clay(.004); a, b = V(*a), V(*b); c.limb(a, b, ra, rb, k=.02)
    for m in (1, -1): c.limb(a + V(ra * .72, m * .012, .0), b + V(-.030, m * rb * .92, .02), .011, .012, k=.022)
    c.ball(a * .45 + b * .55 + V(rb * .92, 0, 0), (.010, .010, .014), k=.02); o = c.mesh(name, mat, list(bones), keep=keep)
    a_ = o.data.attributes.new('tint', 'FLOAT_COLOR', 'POINT'); a_.data.foreach_set('color', np.tile(np.array([.92, .84, .82, 1], np.float32), len(o.data.vertices))); return o

def slick(name, at, mat, size=1.0, hairline=((0, .066), (.35, .070), (.62, .058), (.85, .040), (1.05, .016), (1.25, -.020)), nape=(-.088, -.045), n=460, seed=3, tail=False, thick=.0075, keep=3, strand=.00105):
    """Hair combed back from the forehead. hairline: (angle from the front in radians, height)."""
    at = V(*at); C = V(-.008, 0, .018); Rr = V(.0985, .0775, .0965) + thick; hl = np.asarray(hairline, float); rnd = np.random.default_rng(seed)
    def shell(d, lift=0.0): d = d / np.linalg.norm(d); return C + d * (Rr + lift)
    def start(phi):
        z = float(np.interp(abs(phi), hl[:, 0], hl[:, 1])); zz = np.clip((z - C[2]) / Rr[2], -1, 1); return V(math.cos(phi) * math.sqrt(1 - zz * zz), math.sin(phi) * math.sqrt(1 - zz * zz), zz)
    N_ = V(nape[0], 0, nape[1]) - C; N_ = N_ / Rr
    def path(phi, m=16, lift=0.0, wav=0.0, q0=0.0, q1=1.0):
        a = start(phi); a = a / np.linalg.norm(a); b = N_ + V(0, .45 * math.sin(phi) * (.3 if tail else 1), 0); b = b / np.linalg.norm(b); f_ = min(1, abs(phi) / 1.25); mid = V(-.12 - .25 * f_, math.sin(phi) * (.55 + .75 * f_), 1.35 - .95 * f_ ** 1.6); out = []
        for q in np.linspace(q0, q1, m): d = a * (1 - q) ** 2 + 2 * q * (1 - q) * mid + b * q * q; out.append(shell(d, lift * min(1, .25 + q * 5) + wav * math.sin(q * 9 + phi * 13)))
        return out
    M_ = 1.25; g = [path(phi, 18, -.0006) for phi in np.linspace(-M_, M_, 45)]; g = [[at + p * size for p in r] for r in g]
    o = loft(name, g, mat, 'head', caps=False, closed=False, keep=keep, thick=0)
    paths = []; rs = []
    for i in range(n):
        phi = (rnd.random() * 2 - 1) * M_; q0 = 0 if rnd.random() < .62 else rnd.random() * .5; paths.append([at + p * size for p in path(phi, 14, .0002 + .0016 * rnd.random(), .0006, q0, min(1, q0 + .55 + .5 * rnd.random()))]); rs.append(strand * size * (.7 + .9 * rnd.random()))
    lighter(mat)
    for k_ in (0, 1): wires(f'{name}str{k_}', [x for i, x in enumerate(paths) if (i % 5 < 2) == bool(k_)], [x for i, x in enumerate(rs) if (i % 5 < 2) == bool(k_)], mat + ('_l' if k_ else ''), 'head', n=5, taper=lambda q: .10 + 1.0 * math.sin(math.pi * min(1, .06 + q * .93)) ** .6)
    fuzz = []  # fine hairs break the hard hairline
    for i in range(110): phi = (rnd.random() * 2 - 1) * M_; p = path(phi, 6, .0012, 0, 0, .16); d = (p[0] - p[2]); fuzz.append([at + x * size for x in ([p[0] + d * (.25 + .5 * rnd.random()) - V(.002, 0, 0)] + p)])
    wires(name + 'fz', fuzz, .00055 * size, mat, 'head', n=4, taper=lambda q: .3 + .7 * q); return shell

def untint(o, c=(.95, .84, .80)): a = o.data.attributes.new('tint', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.tile(np.array([*c, 1], np.float32), len(o.data.vertices))); return o
def lighter(mat):
    if mat + '_l' not in kit.PAINT: p = dict(kit.PAINT[mat]); mixc = lambda h, k: '#' + ''.join('%02X' % min(255, int(int(h[i:i + 2], 16) * k + 12)) for i in (1, 3, 5)); p['color'], p['color2'] = mixc(p['color'], 1.20), mixc(p['color2'], 1.18); kit.PAINT[mat + '_l'] = p
def skull(name, at, mat, size=1.0): return untint(Clay(.005 * size).ball(V(*at) + V(-.018, 0, .012) * size, V(.084, .069, .085) * size, k=.02 * size).ball(V(*at) + V(-.030, 0, -.045) * size, V(.055, .056, .05) * size, k=.03 * size).mesh(name, mat, 'head', keep=.5))

BEARDW = lambda P: {'head': np.ones(len(P))}
def beard(name, on, mat, size, bone, end, locks=80, r=(.010, .002), wave=.004, n=8, seed=4, hairs=6, keep=5, strand=.00085, side=(.018, .002, -.034)):
    """Beard and moustache of overlapping locks. end(y, q) -> tip of the lock whose root sits at y (q 0 = lower layer at the jaw, 1 = upper edge)."""
    rnd = np.random.default_rng(seed); at = on.at; zm = on.q['mouth_z']; upper = np.array([(0, zm - .0165), (.012, zm - .0155), (.026, zm - .010), (.036, zm + .006), (.050, zm + .021), (.0615, zm + .044), (.0680, zm + .076)]); jaw = np.array([(0, -.104), (.016, -.103), (.030, -.098), (.043, -.088), (.053, -.074), (.062, -.050), (.0680, -.016)])
    c = Clay(.0030 * size); paths = []
    for i in range(locks):
        f = (i // 2 + .5) / (locks / 2); q = ((i // 2) * .618) % 1; m = 1 if i % 2 else -1; k = np.linspace(0, 1, 7); u = V(np.interp(f, k, upper[:, 0]), np.interp(f, k, upper[:, 1])); j = V(np.interp(f, k, jaw[:, 0]), np.interp(f, k, jaw[:, 1])); y, z = u * q + j * (1 - q)
        p0 = (on(m * y, z, -.003) - at) / size; e = V(*end(m * y, q)) + V(.004, .008, .012) * rnd.normal(size=3) * (1.0 if n > 6 else .25); out = V(max(.25, 1 - abs(y) * 9), m * min(1, abs(y) * 13), 0); L_ = np.linalg.norm(e - p0); p1 = p0 + out * min(.020, .30 * L_) + V(0, 0, -.30 * L_); a, b = rnd.random(2) * 6.28; pts = []
        for w in np.linspace(0, 1, n): pts.append(p0 * (1 - w) ** 2 + 2 * w * (1 - w) * p1 + e * w * w + V(.35 * math.sin(w * 7 + a), math.sin(w * 8 + b), 0) * wave * w ** .7)
        paths.append((pts, r[0] * (.8 + .4 * rnd.random()), r[1]))
    for i in range(60):  # sideburns and the back of the jaw
        m = 1 if i % 2 else -1; g = (i // 2 + .5) / 30; x = (.010, .026, .041)[(i // 2) % 3]; z = .014 - .088 * g; y = float(np.interp(z, (-.075, -.045, -.01, .03), (.0600, .0668, .0706, .0716))) - (.0, .0012, .0050)[(i // 2) % 3]; p0 = V(x, m * y, z); k = .45 + .55 * g; e = p0 + V(side[0], m * side[1], side[2]) * k * (.85 + .3 * rnd.random()); pts = [p0 * (1 - w) + e * w + V(0, m * .0045 * k * math.sin(math.pi * w), 0) + V(.3 * math.sin(w * 7 + i), .3 * math.sin(w * 8 + 2 * i), 0) * wave * w for w in np.linspace(0, 1, 6)]; paths.append((pts, r[0] * (.42 + .40 * g), r[1]))
    # moustache, sole patch
    for m in (1, -1):
        for g in range(4): pts = [(on(m * y, z + .0028 * (1.5 - g) * (1 - .3 * i), .0010) - at) / size + V(.0045 * math.sin(math.pi * min(1, .2 + i * .16)), 0, 0) for i, (y, z) in enumerate([(.0020, zm + .0125), (.0110, zm + .0125), (.0205, zm + .0080), (.0290, zm - .0030), (.0325, zm - .0170)])]; tail_ = V(.10 if n > 6 else .078, m * (.030 if n > 6 else .036), -.135 - .045 * (g % 2) if n > 6 else -.108); pts += [pts[-1] * .45 + tail_ * .55 + V(.006, 0, 0), tail_]; paths.append((pts, .0044, .0022))
    for g in range(5): y = (g - 2) * .0042; paths.append(([(on(y, zm - .0135, -.001) - at) / size, (on(y, zm - .022, .003) - at) / size, V(*end(y, 1)) * .34 + (on(y, zm - .022, .004) - at) / size * .66 + V(.010, y * .8, 0)], .0040, .0012))
    st, rs = [], []
    for pts, r0, r1 in paths:
        pts = np.asarray(pts); m_ = len(pts); rad = r1 + (r0 - r1) * np.array([(1 - w ** 1.6) * min(1, .55 + 2 * w) for w in np.linspace(0, 1, m_)])
        for i in range(m_ - 1): c.limb(at + pts[i] * size, at + pts[i + 1] * size, rad[i] * size, rad[i + 1] * size, k=.0028 * size)
        fine = np.linspace(0, 1, max(8, n + 3)); P = np.stack([np.interp(fine, np.linspace(0, 1, m_), pts[:, i]) for i in range(3)], 1); Rf = np.interp(fine, np.linspace(0, 1, m_), rad)
        for h in range(hairs):
            a = rnd.random() * 6.28; s = V(max(.15, math.cos(a)), math.sin(a), 0); s /= np.linalg.norm(s); sw = rnd.random() * 1.4 - .7; q0 = rnd.integers(0, 3); d = np.stack([s * math.cos(sw * w) + V(-s[1], s[0], 0) * math.sin(sw * w) for w in fine]); p_ = at + (P + d * (Rf * 1.02 + .0004)[:, None]) * size; st.append(p_[q0:]); rs.append(strand * size * (.7 + .8 * rnd.random()))
    c.mesh(name, mat, bone, keep=keep); lighter(mat); half = np.arange(len(st)) % 5 < 2; wires(name + 'stl', [x for x, h_ in zip(st, half) if h_], [x for x, h_ in zip(rs, half) if h_], mat + '_l', bone, n=4, taper=lambda q: .06 + 1.0 * math.sin(math.pi * min(1, .15 + q * .85))); wires(name + 'str', [x for x, h_ in zip(st, half) if not h_], [x for x, h_ in zip(rs, half) if not h_], mat, bone, n=4, taper=lambda q: .06 + 1.0 * math.sin(math.pi * min(1, .15 + q * .85)))

# ------------------------------------------------------------------------------------------------ plates, ornament, grips
def outward(fn):
    m = np.mean([fn(u, v) for u in (.1, .3, .5, .7, .9) for v in (.1, .5, .9)], 0); p, R = frame_on(fn, .5, .5); return 1 if R[:, 2] @ (p - m) >= 0 else -1
def lifted(fn, off, sign=None):
    s = outward(fn) if sign is None else sign
    def g(u, v, extra=0.0): u, v = min(max(u, 0), 1), min(max(v, 0), 1); p, R = frame_on(fn, u, v); return p + R[:, 2] * s * (off + extra)
    return g
def border(fn, inset=.02, n=26, sides='tblr', off=.0, sign=None):
    """Path along the edge of a surface (u, v), slightly inside. sides: t(op v=0) b(ottom) l(eft u=0) r(ight)."""
    a, b = inset, 1 - inset; g = lifted(fn, off, sign); sid = {'t': [(q, a) for q in np.linspace(a, b, n)], 'r': [(b, q) for q in np.linspace(a, b, n)], 'b': [(q, b) for q in np.linspace(b, a, n)], 'l': [(a, q) for q in np.linspace(b, a, n)]}
    if len(sides) == 4: return [[g(*x) for k in 'trbl' for x in sid[k]]]
    return [[g(*x) for x in sid[k]] for k in sides]
def plate(name, fn, nu, nv, mat, bone, thick=.009, edge=.0045, gold='gold', sides='tblr', inset=.02, keep=1.0, line=0, sign=None, solid=False):
    """A curved steel plate with a raised gold rim; line: second fine line further inside."""
    sheet(name, fn, nu, nv, mat, bone, thick=thick, keep=keep)
    if edge: wires(name + 'rim', border(fn, inset, max(nu, 20), sides, thick * .5, sign), edge, gold, bone, n=6, detail=not solid, **({'keep': .8} if solid else {}))
    if line: wires(name + 'line', border(fn, inset + line, max(nu, 20), sides, thick * .5, sign), edge * .36, gold, bone, n=4)
def curl(p, heading, length, turn, n=15, tight=1.7):
    """A tendril that rolls up at its end (degrees)."""
    q = np.linspace(0, 1, n); a = np.radians(heading + turn * q ** tight); d = np.stack([np.cos(a), np.sin(a)], 1) * length / (n - 1); return np.array(p, float) + np.concatenate([[[0, 0]], np.cumsum(d[:-1], 0)])
def vine(rows=3, side=0):
    """Ornament in a unit square: a waving stem with tendrils. side 0 = both sides, x and y in 0..1."""
    y = np.linspace(.02, .98, 12 * rows); wav = lambda y: .5 + .13 * np.sin(y * math.pi * rows); out = [np.stack([wav(y), y], 1)]
    for i in range(rows):
        for m in (1, -1): y0 = (i + (.25 if m > 0 else .6)) / rows; out.append(curl((float(wav(y0)), y0), 90 - m * 38, 1.15 / rows ** .55, -m * 330)); out.append(curl((float(wav(y0 + .10)), y0 + .10), 90 - m * 20, .5 / rows ** .55, m * 250))
    return out
def crest_motif():
    """Symmetric ornament: tendrils left and right of a middle spike, x -.5..5, y 0..1."""
    out = [np.array([(0, .0), (0, .95)])]
    for m in (1, -1): out += [curl((0, .10), 90 - m * 62, .95, -m * -330), curl((0, .36), 90 - m * 48, .72, m * 320), curl((0, .60), 90 - m * 34, .46, -m * 300), curl((m * .16, .20), 90 - m * 95, .40, -m * 270)]
    return out
def engrave(name, fn, motif, box, r, mat, bone, lift=.0, sign=None, **kw):
    """Lays the lines of a motif on a surface. box: u0, u1, v0, v1 for x 0..1 and y 0..1 (y up = towards v0 when v0 > v1)."""
    g = lifted(fn, lift * .78, sign); u0, u1, v0, v1 = box; wires(name, [[g(u0 + (u1 - u0) * x, v0 + (v1 - v0) * y) for x, y in p] for p in motif], r, mat, bone, n=5, taper=lambda q: .55 + .65 * math.sin(math.pi * min(1, .2 + q * .7)), **kw)
def lozenges(name, fn, items, mat, bone, lift=.0, high=.004, sign=None, **kw):
    """Raised diamonds: items (u, v, width, height) in metres."""
    g = lifted(fn, 0, sign); s = outward(fn) if sign is None else sign; Vs, Fs = [], []
    for u, v, w, h in items:
        p, R = frame_on(fn, u, v); n = R[:, 2] * s; b = len(Vs); c = p + n * lift
        for x, y, z in ((0, h / 2, 0), (w / 2, 0, 0), (0, -h / 2, 0), (-w / 2, 0, 0), (0, 0, high)): Vs.append(c + R[:, 0] * x + R[:, 1] * y + n * (z if z else -.002))
        Fs += [(b, b + 1, b + 4), (b + 1, b + 2, b + 4), (b + 2, b + 3, b + 4), (b + 3, b, b + 4), (b + 3, b + 2, b + 1, b)]
    kw.setdefault('detail', True); return add(name, Vs, Fs, mat, bone, smooth=False, **kw)
def disc(name, at, nrm, r, mat, gold, bone, star=8, keep=1.2):
    """Round boss with a gold ring and a star: joints of the armour."""
    R = between((0, 0, 1), nrm); at = V(*at); lathe(name, [(0, .010), (r * .5, .0095), (r * .86, .005), (r, -.002), (r, -.012)], mat, bone, at=at, R=R, n=18, keep=keep); wires(name + 'ring', [[at + R @ V(r * .93 * math.cos(a), r * .93 * math.sin(a), .003) for a in np.linspace(0, 2 * math.pi, 25)], [at + R @ V(r * .60 * math.cos(a), r * .60 * math.sin(a), .009) for a in np.linspace(0, 2 * math.pi, 21)]], [r * .13, r * .05], gold, bone, n=6)
    if star: wires(name + 'star', [[at + R @ V(q * r * .52 * math.cos(a), q * r * .52 * math.sin(a), .0105) for q in (.0, .35, .7, 1)] for a in np.arange(star) * 2 * math.pi / star], r * .10, gold, bone, n=4, taper=lambda q: 1.1 - q)
def extra_bone(rig, name, parent, head): rig.names.append(name); rig.parent[name] = parent; rig.head[name] = V(*head)
def wield(p, n, G, d, guard=None, bend=None, gsize=1.0, spin=0, hint=(-.10, .24, -.30)):
    """Closes hand n round the grip point G (world) of a shaft that runs along d; the forearm comes from the elbow side. guard: direction of the weapon's own Z."""
    r = p.rig; y = SIDES[n]; d = np.asarray(d, float) / np.linalg.norm(d); G = np.asarray(G, float); Rc, _ = p.world('chest'); A = p.world('arm' + n)[1]; z = A + Rc @ (V(*hint) * V(1, y, 1)) - G; z = z - (z @ d) * d; z /= max(np.linalg.norm(z), 1e-6)
    if spin: z = rot(d, spin) @ z
    R = np.stack([d, np.cross(z, d), z], 1); wrist = G - R @ (grip(r, n, gsize) - r.head['hand' + n]); p.reach('arm' + n, 'fore' + n, 'hand' + n, wrist, Rc @ (V(-.45, y, -.55) if bend is None else V(*bend)), R)
    if guard is not None: e = np.asarray(guard, float); e = e - (e @ d) * d; e /= max(np.linalg.norm(e), 1e-6); p.R['item' + n] = R.T @ np.stack([d, np.cross(e, d), e], 1)
    return R

def aim(f, n):  # turn of the hand with the book: fingers along f, palm towards n
    f = np.asarray(f, float) / np.linalg.norm(f); n = np.asarray(n, float); n = n - (n @ f) * f; n /= np.linalg.norm(n); A = np.stack([f, n, np.cross(f, n)], 1); B = np.stack([V(0, 0, -1), V(0, -1, 0), np.cross(V(0, 0, -1), V(0, -1, 0))], 1); return A @ B.T
def fallen(p, f, at, yw, pt, z=.07, up=0.0, free=None, gsize=1.0):
    """Death: weapon hand and free hand come to rest on the ground beside the body, the weapon lies flat. f: 0 standing .. 1 lying; at, yw, pt: weapon in the ready position (chest space); free: (at, fingers, palm) of the left hand there, or None when it held the weapon."""
    if f <= 0: return
    Rc = p.world('chest')[0]; W_ = Rc @ yaw(yw) @ pitch(pt); m = lambda a, b: np.asarray(a, float) * (1 - f) + np.asarray(b, float) * f
    flat = lambda v, h=0.0: V(v[0], v[1], h); down, out = flat(Rc @ V(0, 0, -1)), flat(Rc @ V(0, -1, 0)); down /= max(np.linalg.norm(down), .3); out /= max(np.linalg.norm(out), .3); S = p.world('armR')[1]
    G = flat(S + down * .43 + out * .24, z); d = down + out * .45 + V(0, 0, up); d /= max(np.linalg.norm(d), 1e-6); e = np.cross(V(0, 0, 1), d); wield(p, 'R', m(p.point('chest', at), G), m(W_ @ V(1, 0, 0), d), m(W_ @ V(0, 0, 1), e), Rc @ V(.15, -1, 0), gsize)
    S = p.world('armL')[1]; end = flat(S + down * .36 - out * .36, z + .01); R1 = Rc @ aim((0, .7, -1), (1, 0, 0)); w0, R0 = (p.point('chest', at), Rc) if free is None else (p.point('chest', free[0]), Rc @ aim(free[1], free[2])); u, _, vt = np.linalg.svd(m(R0, R1)); p.reach('armL', 'foreL', 'handL', m(w0, end), Rc @ V(.15, 1, 0), u @ vt)

# ------------------------------------------------------------------------------------------------ hero size, texture space of the face, pictures
class Grown:
    """Movements made for a figure of normal size, played by the grown hero."""
    def __init__(s, moves, k): s.m, s.k = moves, k; r = moves.rig; s.rig = object.__new__(Rig); s.rig.names, s.rig.parent = r.names, r.parent; s.rig.head = {b: h * k for b, h in r.head.items()}; s.stride = moves.stride * k
    def frame(s, clip, t):
        p = s.m.frame(clip, t); k = s.k
        class Q:
            def skin(_): M = p.skin(); M[..., 3] *= k; return M
            def point(_, b, rest): return p.point(b, V(*rest) / k) * k
        return Q()

def grow(moves, k):
    """All parts modelled at 1.85 m grow to hero size. Set kit.SCALE = k right after start()."""
    for i, (o, w) in enumerate(PARTS):
        P = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', P); o.data.vertices.foreach_set('co', P * k); o.data.update(); o['thick'] = o['thick'] * k
        for md in o.modifiers:
            if md.type == 'SOLIDIFY': md.thickness *= k
            if md.type == 'BEVEL': md.width *= k
        if callable(w): PARTS[i] = (o, lambda P, w=w: w(P / k))
    return Grown(moves, k)

def sharp_face(o_at, size, k, gain=2.6, half=(.080, .125)):
    """The face gets `gain` times finer texture, laid out as one piece so that no seam runs through it. at, size: as in face()."""
    kit.DENSITY.update({'yF': 1.5, 'oF': 1.5, 'tF': 1.5, 'oFbeard': 1.2, 'tFbeard': 1.2, 'openhand': 1.5, 'holdhand': 1.4, 'helmet': 1.2}); old = kit._plan
    def plan(*args):
        L = bpy.context.view_layer.objects.active; me = L.data; uv = me.uv_layers.active.data; hd = L.vertex_groups['head'].index; own = np.array([max(v.groups, key=lambda x: x.weight, default=None).group == hd if v.groups else False for v in me.vertices]); C = V(*o_at) * k; s = size * k; n = 0
        a, b = V(1e9, 1e9), V(-1e9, -1e9); per = []
        for p in me.polygons:   # present texture density
            if p.area > 1e-6 and not all(own[i] for i in p.vertices) and p.index % 5 == 0: q = np.array([uv[i].uv for i in p.loop_indices]); d1, d2 = q[1] - q[0], q[2] - q[0]; per.append(math.sqrt(abs(d1[0] * d2[1] - d1[1] * d2[0]) / 2 / p.area))
        per = float(np.median(per))
        for p in me.polygons:
            c = (V(*p.center) - C) / s; rad = V(c[0] + .02, c[1], 0); rad /= max(np.linalg.norm(rad), 1e-6)
            if all(own[i] for i in p.vertices) and c[0] > .022 and abs(c[1]) < half[0] and -half[1] < c[2] < .10 and V(*p.normal) @ rad > .12 and np.linalg.norm(c[:2] + V(.02, 0)) < .152:
                for i in p.loop_indices: w = (V(*me.vertices[me.loops[i].vertex_index].co) - C) / s; uv[i].uv = Vector((3 + math.atan2(w[1], w[0] + .02) * .085 * s * per * gain, w[2] * s * per * gain))
                n += 1
        log('face texture', n, 'triangles'); kit._active(L); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(margin_method='FRACTION', margin=.0012, rotate=True, rotate_method='ANY', shape_method='CONCAVE', scale=True); bpy.ops.object.mode_set(mode='OBJECT')
        return old(*args)
    kit._plan = plan

if 'cpu' in kit.ARGS:  # pictures without the graphics card, for when its memory is full
    _stage0 = kit._stage
    def _stage_cpu(size, samples, *a): _stage0(size, min(samples, 10), *a); bpy.context.scene.cycles.device = 'CPU'
    kit._stage = _stage_cpu

def show_paint():
    for m in bpy.data.materials:
        if not m.node_tree or 'bsdf' not in m.node_tree.nodes: continue
        nt = m.node_tree; b, n = nt.nodes['bsdf'], nt.nodes; g = nt.nodes.new('ShaderNodeMixRGB'); g.blend_type = 'MULTIPLY'; s = nt.nodes.new('ShaderNodeSeparateColor'); K = nt.links.new
        K(n['ch_extra'].outputs[0], s.inputs[0]); K(s.outputs[0], g.inputs[0]); K(n['ch_color'].outputs[0], g.inputs[1]); g.inputs[2].default_value = (*[min(3, x * 2.6) for x in hexc(kit.TEAM)], 1); K(g.outputs[0], b.inputs['Base Color'])
        o = nt.nodes.new('ShaderNodeSeparateColor'); K(n['ch_orm'].outputs[0], o.inputs[0]); K(o.outputs[1], b.inputs['Roughness']); K(o.outputs[2], b.inputs['Metallic']); K(g.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .04 + 3 * m['glow']; K(b.outputs[0], n['out'].inputs[0])

def acts(moves, name, frames=(('walk', 0), ('walk', .25), ('walk', .5), ('attack', .28), ('attack', .45), ('attack2', .28), ('attack2', .45), ('cast', .5), ('ready', 0), ('death', .55), ('death', 1), ('idle', .5)), step=2.7):
    """Movement sheet of the sculpt without its baked details: out/<Name>_acts.png. Argument 'acts'."""
    before = set(bpy.data.objects); show_paint(); dg = bpy.context.evaluated_depsgraph_get(); S_ = [moves.frame(*x).skin() for x in frames]
    for o, bone in PARTS:
        o.hide_render = True
        if o['detail']: continue
        if len(o.data.polygons) > 1500: md = o.modifiers.new('few', 'DECIMATE'); md.ratio = 1500 / len(o.data.polygons)  # light copies: twelve figures at once
        me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); tmp = bpy.data.objects.new('w', me); W = kit._weights(tmp, bone, moves.rig); P = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3)
        for i, A in enumerate(S_):
            T = np.einsum('nb,bij->nij', W, A); Q = np.einsum('nij,nj->ni', T[..., :3], P) + T[..., 3]; Q = Q @ yaw(35).T + V(-(i // 6) * 5.2, (i % 6 - 2.5) * step, 0); c = me.copy(); c.vertices.foreach_set('co', Q.astype(np.float32).ravel()); c.update(); bpy.context.collection.objects.link(bpy.data.objects.new('p', c))
    kit._stage((1650, 916), 10); sc = bpy.context.scene; sc.cycles.device = 'CPU'; cd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cd); bpy.context.collection.objects.link(cam); sc.camera = cam; cd.type = 'ORTHO'; cd.ortho_scale = step * 6.3; mid = Vector((-2.6, 0, 1.2)); cam.location = mid + Vector((30, 0, 17)); cam.rotation_euler = (mid - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(kit.OUT, name + '_acts.png'); bpy.ops.render.render(write_still=True); log('acts ready'); sys.exit(0)

def studio(file, shots, size=(1500, 1100), samples=24):
    """shots: list of (part name prefix or None, turn in degrees, centre, width in metres, screen column, row)."""
    before = set(bpy.data.objects); show_paint(); kit._stage(size, samples); sc = bpy.context.scene; cols = max(s[4] for s in shots) + 1; rows = max(s[5] for s in shots) + 1; cd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cd); bpy.context.collection.objects.link(cam); sc.camera = cam; cd.type = 'ORTHO'; far = 0
    dg = bpy.context.evaluated_depsgraph_get(); src = [(o, bpy.data.meshes.new_from_object(o.evaluated_get(dg))) for o, _ in PARTS]
    for o, _ in PARTS: o.hide_render = True
    w = shots[0][3]; h = w * size[1] / size[0] * cols / rows
    for pre, turn, c, w_, cx, cy in shots:
        M_ = Matrix(np.vstack([np.hstack([yaw(turn) * (w / w_), (V(0, (cx - (cols - 1) / 2) * w, ((rows - 1) / 2 - cy) * h + 50) - yaw(turn) @ V(*c) * (w / w_))[:, None]]), [0, 0, 0, 1]]))
        for o, me in src:
            if pre is None or o.name.startswith(pre): x = bpy.data.objects.new('s', me); x.matrix_world = M_; bpy.context.collection.objects.link(x)
    cam.location = (6, 0, 50); cam.rotation_euler = (math.radians(90), 0, math.radians(90)); cd.ortho_scale = w * cols; sc.render.filepath = os.path.join(OUT, file); bpy.ops.render.render(write_still=True); log('studio ready')
    for x in set(bpy.data.objects) - before: bpy.data.objects.remove(x)
    for o, _ in PARTS: o.hide_render = False

# ------------------------------------------------------------------------------------------------ the three people
YRSA = dict(rows=[(z, d, w * .985, u) for z, d, w, u in BASE['rows']], cheek=.0050, hollow=.0026, brow=.0030, glabella=.0018, chin_w=.0125, chin=.0050, nose_h=.84, nose_w=.76, wing=.72, mouth_w=.0222, lip_u=.0078, lip_l=.0098, lip_full=1.35, corner=-.0014, eye_w=.0170, eye_u=.0056, eye_l=.0042, tilt=.13, inner_drop=.0014, eye_in=.0108, lips=(.62, .33, .32), blush=.42, shade=.36, iris='iris_blue')
ORVELL = dict(rows=[(z, d, w * 1.0 - (.002 if -.07 < z < -.01 else 0), u) for z, d, w, u in BASE['rows']], cheek=.0066, hollow=.0085, brow=.0062, glabella=.0045, socket=.0125, nose_h=1.12, nose_w=1.04, hump=.0014, wing=1.05, mouth_w=.0250, lip_u=.0045, lip_l=.0062, lip_full=.75, corner=-.0040, eye_w=.0146, eye_u=.0040, eye_l=.0034, tilt=.02, inner_drop=.0012, crease=.0030, eye_in=.0140, temple=.0065, fold=.0024, bag=.0010, wrinkle=.0011, lips=(.80, .56, .52), blush=.42, shade=.55, iris='iris_grey')
TAMRIN = dict(rows=[(z, d + .001, w * 1.075 + (.003 if z < -.06 else 0), u) for z, d, w, u in BASE['rows']], cheek=.0056, hollow=.0050, jaw=.0062, brow=.0082, glabella=.0066, socket=.0132, chin_w=.0200, nose_h=1.08, nose_w=1.14, wing=1.12, hump=.0008, mouth_w=.0265, lip_u=.0050, lip_l=.0076, lip_full=.85, corner=-.0034, eye_w=.0148, eye_u=.0036, eye_l=.0034, tilt=.05, inner_drop=.0024, crease=.0030, eye_in=.0142, fold=.0024, bag=.0008, wrinkle=.0010, lips=(.78, .52, .48), blush=.38, shade=.50, stubble=.7, iris='iris_blue')

def yrsa(at, size=1.0):
    on = face('yF', at, 'skin_f', YRSA, size); lashes('yFlash', on, .0010); brows('yFbrow', on, [(.0104, .0088), (.0190, .0122), (.0300, .0162), (.0400, .0168), (.0495, .0126)], 'hair_brown', 170, .0075, .00036, .0017); return on
def orvell(at, size=1.0):
    on = face('oF', at, 'skin_old', ORVELL, size); lashes('oFlash', on, .0006); brows('oFbrow', on, [(.0080, .0105), (.0180, .0145), (.0300, .0195), (.0410, .0190), (.0500, .0130)], 'hair_white', 190, .0135, .00055, .0042, .0016)
    ears('oFear', at, 'skin_old', size); slick('oFhair', at, 'hair_steel', size); skull('oFback', at, 'skin_old', size)
    beard('oFbeard', on, 'hair_white', size, 'head', side=(.030, -.004, -.066), end=lambda y, q: (.118 + .012 * q, y * (.88 - 2.2 * abs(y)), -.350 + 2.7 * abs(y) ** 1.05 + .035 * q), locks=104, r=(.0088, .0014), wave=.0075, n=10, hairs=9); return on
def tamrin(at, size=1.0):
    on = face('tF', at, 'skin_m', TAMRIN, size); lashes('tFlash', on, .0008); brows('tFbrow', on, [(.0065, .0070), (.0170, .0112), (.0300, .0178), (.0420, .0182), (.0510, .0125)], 'hair_brown', 250, .0110, .00055, .0040, .0011)
    ears('tFear', at, 'skin_m', size); slick('tFhair', at, 'hair_brown', size, tail=True); skull('tFback', at, 'skin_m', size)
    beard('tFbeard', on, 'hair_beard', size, 'head', end=lambda y, q: (.088 - .55 * abs(y) + .010 * q, y * .86, -.158 + .9 * abs(y) ** 1.05 + .022 * (1 - q)), locks=120, r=(.0078, .0018), wave=.0032, n=6, hairs=12); return on

if __name__ == '__main__':
    start('HumanFaces'); A = [V(0, 0, 0), V(0, 1, 0), V(0, 2, 0)]; yrsa(A[0]); orvell(A[1]); tamrin(A[2]); log('built')
    studio('HumanFaces_face.png', [(pre, turn, a + V(.02, 0, -.003), .27, c, r) for r, (pre, a) in enumerate((('yF', A[0]), ('tF', A[2]), ('oF', A[1]))) for c, turn in enumerate((0, 38, 88))], (1500, 1500))
