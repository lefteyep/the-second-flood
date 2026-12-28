"""A plain test body around the 35 joints (tubes with two joints per point), only to judge the movements. python doll.py hyena -> doll_hyena.glb"""
import sys, json, struct, numpy as np
from tmotion import *
def tube(pts, rad, js, ws, seg=14, sub=5, caps=True):
    """pts k x 3, rad k x 2 (side, up), js/ws joint pair and weight of the first per point"""
    P = np.array(pts, float); r = np.array(rad, float); u = np.linspace(0, len(P) - 1, (len(P) - 1) * sub + 1); C = PchipInterpolator(np.arange(len(P)), P, axis=0)(u); Q = PchipInterpolator(np.arange(len(P)), r, axis=0)(u); d = nrm(np.gradient(C, axis=0)); up = np.where(np.abs(d[:, 2:3]) > .8, X, Z); s = nrm(np.cross(up, d)); w = np.cross(d, s); a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    v = (C[:, None] + s[:, None] * (np.cos(a)[None, :, None] * Q[:, None, :1]) + w[:, None] * (np.sin(a)[None, :, None] * Q[:, None, 1:2])).reshape(-1, 3); f = []; k = len(C)
    for i in range(k - 1):
        for j in range(seg): a0, a1, b0, b1 = i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + j, (i + 1) * seg + (j + 1) % seg; f += [(a0, a1, b1), (a0, b1, b0)]
    v = np.concatenate([v, C[[0, -1]]]); m = len(v); f += [(m - 2, (j + 1) % seg, j) for j in range(seg)] + [(m - 1, (k - 1) * seg + j, (k - 1) * seg + (j + 1) % seg) for j in range(seg)]
    # weights: each ring between the joints of its neighbours
    J = np.zeros((k, 2), int); W = np.zeros((k, 2))
    for i, x in enumerate(u): a = min(int(x), len(P) - 2); t = x - a; t = t * t * (3 - 2 * t); J[i] = (I(js[a]), I(js[a + 1])); W[i] = (1 - t, t)
    J = np.concatenate([np.repeat(J, seg, 0), J[[0, -1]]]); W = np.concatenate([np.repeat(W, seg, 0), W[[0, -1]]]); return v, np.array(f), J, W
def build(b):
    m, h = b.m, b.h; parts = []; add = lambda t, c: parts.append((*t, np.tile(np.array(c, float), (len(t[0]), 1)))); fur, dark, light, bone, cloth = (.42, .30, .18), (.20, .14, .09), (.52, .38, .24), (.80, .74, .60), (.50, .10, .06)
    g, r, nr, sk, lm = m['girth'], m['rump'], m['neckr'], m['skull'], m['limb']; hp, sp, ch, n1, n2, hd = [h(x) for x in ('hips', 'spine', 'chest', 'neck1', 'neck2', 'head')]; dn = lambda p, z: p - V(0, 0, z); nose = V(m['nose'][0], 0, m['nose'][1])
    add(tube([hp - V(r * .95, 0, .02), hp - V(r * .55, 0, .03), dn(hp, r * .25), dn(sp, g * .38), dn(ch, g * .42), dn(n1, nr * .30), dn(n2, nr * .10), hd, hd + (nose - hd) * .15], [(.03, .03), (r * .62, r * .7), (r * .80, r), (g * .74, g * .90), (g * .80, g * 1.12), (nr * .85, nr * 1.15), (nr * .72, nr * .85), (sk * .85, sk), (sk * .7, sk * .7)], ['hips', 'hips', 'hips', 'spine', 'chest', 'neck1', 'neck2', 'head', 'head'], None), fur)
    add(tube([hd - V(.03, 0, 0), hd + (nose - hd) * .35 + V(0, 0, .01), hd + (nose - hd) * .7, nose], [(sk * .85, sk * .85), (sk * .75, sk * .62), (sk * .46, sk * .42), (sk * .32, sk * .30)], ['head'] * 4, None), light)
    j0 = h('jaw'); add(tube([j0 - V(.03, 0, 0), j0 + (nose - hd) * .45 - V(0, 0, .0), j0 + (nose - hd) * .82 + V(0, 0, .0)], [(sk * .55, sk * .25), (sk * .42, sk * .20), (sk * .24, sk * .12)], ['jaw'] * 3, None), dark)
    for s, q in (('L', 1), ('R', -1)):
        e = h('ear' + s); add(tube([e, e + V(-.02, q * .02, m['ear'] * .6), e + V(-.05, q * .03, m['ear'])], [(.045, .03), (.04, .02), (.008, .008)], ['ear' + s] * 3, None, 8, 3), dark); c = fur if s == 'L' else tuple(np.array(fur) * .55); c2 = light if s == 'L' else tuple(np.array(dark) * .8)
        B, A, F, P_, t = [h(x + s) for x in ('blade', 'arm', 'fore', 'paw', 'toesF')]; add(tube([B, (B + A) / 2, A, F, (F + P_) / 2, P_, t, t + V(lm * 1.7, 0, -t[2] * .45)], [(lm * .6, lm * 1.5), (lm * 1.0, lm * 2.2), (lm * 1.15, lm * 1.9), (lm * .95, lm * 1.15), (lm * .72, lm * .80), (lm * .66, lm * .70), (lm * .85, lm * .75), (lm * .7, t[2] * .5)], ['blade' + s, 'blade' + s, 'arm' + s, 'fore' + s, 'fore' + s, 'paw' + s, 'toesF' + s, 'toesF' + s], None), c)
        A, F, P_, t = [h(x + s) for x in ('thigh', 'shin', 'hock', 'toesH')]; add(tube([A + V(-.02, 0, r * .3), A, (A + F) / 2, F, (F + P_) / 2, P_, t, t + V(lm * 1.7, 0, -t[2] * .45)], [(lm * .9, lm * 2.), (lm * 1.3, lm * 2.6), (lm * 1.2, lm * 2.2), (lm * 1., lm * 1.35), (lm * .75, lm * .85), (lm * .6, lm * .75), (lm * .8, lm * .7), (lm * .65, t[2] * .5)], ['hips', 'thigh' + s, 'thigh' + s, 'shin' + s, 'shin' + s, 'hock' + s, 'toesH' + s, 'toesH' + s], None), c)
        for k in range(3): z = V(.13 - k * .13, q * (.05 + m['wf'] * .3), .05 - abs(k - 1) * .02); add(tube([h('blade' + s) + z, h('blade' + s) + z * V(1, 1.6, 1) + V(-.05, q * .04, .10), h('blade' + s) + z * V(1, 1.8, 1) + V(-.13, q * .05, .17)], [(.03, .03), (.024, .024), (.005, .005)], ['blade' + s] * 3, None, 7, 3), bone)
        f = h('flap' + s); add(tube([f + V(.14, 0, 0), f + V(.12, q * .03, -g * .55)], [(.012, .012)] * 2, ['flap' + s] * 2, None, 6, 2), cloth); add(tube([f + V(-.16, 0, 0), f + V(-.14, q * .03, -g * .55)], [(.012, .012)] * 2, ['flap' + s] * 2, None, 6, 2), cloth); add(tube([f + V(.13, q * .02, -g * .3), f + V(-.15, q * .02, -g * .3)], [(.012, g * .28)] * 2, ['flap' + s] * 2, None, 8, 2), cloth)
    t1, t2 = h('tail1'), h('tail2'); add(tube([t1 + V(.05, 0, 0), t1, (t1 + t2) / 2, t2, t2 + (t2 - t1)], [(.05, .05), (.055, .055), (.06, .065), (.055, .06), (.012, .012)], ['hips', 'tail1', 'tail1', 'tail2', 'tail2'], None, 9), dark)
    a, c = h('sailA'), h('sailB'); add(tube([a + V(.05, 0, .0), (a + c) / 2 + V(0, 0, .02), c + V(0, 0, .01), c + V(-.30, 0, -.03)], [(g * .55, .015), (g * .62, .015), (g * .60, .015), (g * .45, .010)], ['sailA', 'sailA', 'sailB', 'sailB'], None, 10), cloth)
    v = []; f = []; J = []; W = []; C = []; o = 0
    for a, b_, c, d, e in parts: v.append(a); f.append(b_ + o); J.append(c); W.append(d); C.append(e); o += len(a)
    return [np.concatenate(x) for x in (v, f, J, W, C)]
def glb(b, fn):
    v, f, J, W, C = build(b); n = np.zeros_like(v); fn_ = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); [np.add.at(n, f[:, i], fn_) for i in range(3)]; n = nrm(n + 1e-12); g = lambda a: a[:, [1, 2, 0]].astype('<f4'); J4 = np.c_[J, 0 * J].astype('u1'); W4 = np.c_[W, 0 * W].astype('<f4'); ib = np.tile(np.eye(4), (NB, 1, 1)); ib[:, 3, :3] = -b.H[:, [1, 2, 0]]; B = b''; views = []; acc = []
    def put(a, ct, ty, tg=None, mm=False):
        nonlocal B; views.append(dict(buffer=0, byteOffset=len(B), byteLength=a.nbytes, **({'target': tg} if tg else {}))); x = dict(bufferView=len(views) - 1, componentType=ct, count=len(a), type=ty)
        if mm: x.update(min=a.min(0).tolist(), max=a.max(0).tolist())
        acc.append(x); B += a.tobytes(); B += b'\0' * (-len(B) % 4); return len(acc) - 1
    at = dict(POSITION=put(g(v), 5126, 'VEC3', 34962, True), NORMAL=put(g(n), 5126, 'VEC3', 34962), COLOR_0=put(C.astype('<f4'), 5126, 'VEC3', 34962), JOINTS_0=put(J4, 5121, 'VEC4', 34962), WEIGHTS_0=put(W4, 5126, 'VEC4', 34962)); ix = put(f.astype('<u4').reshape(-1, 1), 5125, 'SCALAR', 34963); im = put(ib.astype('<f4').reshape(NB, 16), 5126, 'MAT4')
    nodes = [dict(name='b%d' % i, translation=b.H[i, [1, 2, 0]].tolist(), extras=dict(joint=NAMES[i])) for i in range(NB)] + [dict(name='LOD0', mesh=0, skin=0)]
    js = dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=list(range(NB + 1)))], nodes=nodes, meshes=[dict(name='LOD0', primitives=[dict(attributes=at, indices=ix, material=0)])], materials=[dict(pbrMetallicRoughness=dict(roughnessFactor=.85, metallicFactor=0), doubleSided=True)], skins=[dict(joints=list(range(NB)), inverseBindMatrices=im)], accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(B))]); s = json.dumps(js).encode(); s += b' ' * (-len(s) % 4)
    open(fn, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(s) + len(B)) + struct.pack('<II', len(s), 0x4E4F534A) + s + struct.pack('<II', len(B), 0x4E4942) + B); print(fn, len(v), 'points', len(f), 'triangles')
if __name__ == '__main__':
    for x in sys.argv[1:] or SPECIES: glb(Beast(x), f'{D}/doll_{x}.glb')
