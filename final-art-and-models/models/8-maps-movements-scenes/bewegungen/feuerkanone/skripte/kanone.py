"""Joins the fire cannon and its two men to one figure of 56 joints.  python kanone.py -> out/kanone.json + .bin, doll_kanone.glb (with 'doll')
0-7 cannon: root wagen rohr federn seilL bandL seilR bandR; 8-31 man A (left rope, linstock on a_itemL); 32-55 man B (right rope, rammer on b_itemR), the mirror image of the man that crew.py calculates.
Input: out/crewA, out/crewB (24 joints each, world places of the cannon). The rest places of the men are OFF."""
import json, os, sys; os.environ.setdefault('FIG', 'crewA')
from umotion import *
CN = ['root', 'wagen', 'rohr', 'federn', 'seilL', 'bandL', 'seilR', 'bandR']
CH = np.array(json.load(open(D + '/kanone_joints.json')) if os.path.exists(D + '/kanone_joints.json') else [[0, 0, 0], [0, 0, .20], [-.10, 0, .91], [.10, 0, 1.15], [1.10, .42, .48], [-.62, .50, .55], [1.10, -.42, .48], [-.62, -.50, .55]], float)
OFF = [V(1.75, .72, 0), V(1.75, -.72, 0)]; PX = np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0.]]); S = np.diag([1., -1, 1]); N24 = NAMES[:24]; SW = [N24.index(x[:-1] + 'R' if x.endswith('L') else x[:-1] + 'L' if x.endswith('R') else x) for x in N24]
def load(f): j = json.load(open(f'{D}/out/{f}.json')); b = np.fromfile(f'{D}/out/{f}.bin', '<f4').reshape(-1, 24, 3, 4).astype(float); R = PX.T @ b[..., :3] @ PX; T = b[..., 3] @ PX; return j, R, T
def wrist(R, T, dead):
    """the rope hand (itemR of both men, before B is mirrored) bends no further from its forearm than a wrist can; after untwist.py, because that turns the forearms. The rope looks at the fist, so it follows"""
    lo, up = (22, 18) if dead else (58, 14); f, h = I('foreR'), I('handR'); P = np.einsum('nij,j->ni', R[:, h], H('handR')) + T[:, h]; v = Ro.from_matrix(np.swapaxes(R[:, f], 1, 2) @ R[:, h]).as_rotvec(); n = len(v)
    for t in range(1, n):      # no jump where the turn passes half a circle
        l = max(np.linalg.norm(v[t]), 1e-9); o = v[t] * (1 - 2 * np.pi / l)
        if np.linalg.norm(o - v[t - 1]) < np.linalg.norm(v[t] - v[t - 1]): v[t] = o
    l = np.degrees(np.linalg.norm(v, axis=1)); m = np.where(l > lo, lo + up * np.tanh((l - lo) / 40), l); w = ramp(n, 0, 8) if dead else 1.; k = 1 + (m / np.maximum(l, 1e-9) - 1) * w; W = R[:, f] @ Ro.from_rotvec(v * k[:, None]).as_matrix()
    for b in ('handR', 'itemR'): R[:, I(b)] = W; T[:, I(b)] = P - np.einsum('nij,j->ni', W, H('handR'))
def shake(n, i, a, f=2.2, z=.18): t = np.maximum(0, np.arange(n) - i) / FPS; w = 2 * np.pi * f; return a * np.exp(-z * w * t) * np.sin(w * t) * (np.arange(n) >= i)
HIT = 24
def recoil_x(n, back=.32, a=HIT, home=(48, 72)): t = np.maximum(0, np.arange(n) - a); k = 1 - np.exp(-t / 1.9); return -back * k * (1 - .5 * ease((np.arange(n) - home[0]) / 11) - .5 * ease((np.arange(n) - home[0] - 13) / 11))
def cannon(name, n, loop, sp):
    """x y z yaw pitch roll of the sled, slide and pitch of the barrel, ruffling of the feathers, swing of the cloth"""
    t = np.arange(n); u = t / (n - 1) * 2 * np.pi; o = {k: np.zeros(n) for k in ('x', 'y', 'z', 'yaw', 'pi', 'ro', 'bx', 'bp', 'fe', 'cl', 'cs')}
    if sp:
        k = 3 if name == 'panic' else 1; w = k * u; f = sp / 1.4; q = noise(n, 1, 7, (3, 5, 7)); q2 = noise(n, 1, 8, (3, 4, 6))
        o['x'] = .018 * np.cos(2 * w + 1.2); o['z'] = .008 * f * (1 + np.sin(2 * w + .4)) * .5 + .004 * f * np.abs(q); o['pi'] = -.5 * f + .7 * np.sin(2 * w + .2) * f ** .5 + .25 * f * q; o['ro'] = .8 * np.sin(w + .5) * f ** .5 + .3 * f * q2; o['yaw'] = .8 * np.sin(w + 1.); o['fe'] = -2.5 * f + 1.6 * f * np.sin(2 * w - .6) + .8 * q; o['cl'] = -12 * f + 6 * np.sin(2 * w - 1.); o['cs'] = 4 * np.sin(w)
    elif name.startswith('attack'):
        o['x'] = recoil_x(n); r = shake(n, HIT, 1.); o['pi'] = -3.6 * r - .5 * shake(n, 50, 1, 3) - .5 * shake(n, 63, 1, 3); o['z'] = .045 * np.clip(shake(n, HIT, 1., 2.6, .3), 0, 1); o['ro'] = 1.4 * shake(n, HIT + 1, 1, 3.1); e = np.maximum(0, t - HIT); o['bx'] = -.20 * (1 - np.exp(-e / .8)) * np.exp(-np.maximum(0, e - 2) / 9.); o['bp'] = -3. * shake(n, HIT, 1, 2.8); o['fe'] = -26 * (1 - np.exp(-e / 1.2)) * np.exp(-e / 7.) + 7 * shake(n, HIT + 4, 1, 3.4, .10); o['cl'] = 38 * shake(n, HIT + 1, 1, 1.5, .16); o['cs'] = 14 * shake(n, HIT + 2, 1, 1.9, .16)
        for a in {'attack': (72, 86), 'attack2': (77,), 'attack3': (69, 77, 86)}[name]: o['x'] -= .012 * bump(n, a - 1, a + 1, a + 1, a + 8); o['bp'] += .5 * shake(n, a, 1, 4)
    elif name.startswith('hit'):
        k = 2.2 if name == 'hithard' else 1; s = -1 if name == 'hit2' else 1; r = recoil(n, 1., 2.6, .25); o['x'] = -.03 * k * r; o['ro'] = 1.4 * k * s * r; o['pi'] = -1.0 * k * r; o['yaw'] = 1. * k * s * r; o['fe'] = 7 * k * r; o['cl'] = 12 * k * r
    elif name.startswith('death'):
        s = 1 if name == 'death' else -1; a = ramp(n, 2, 7) - .35 * bump(n, 6, 10, 10, 15); d = lambda i, l: ease((t - i) / l); o['ro'] = s * (7 * d(2, 5) - 2.5 * d(7, 6)) + 1.2 * shake(n, 12, 1, 3); o['pi'] = -3 * bump(n, 1, 4, 5, 10) ; o['x'] = -.16 * d(1, 6); o['yaw'] = s * 5 * d(1, 9); o['z'] = -.035 * d(3, 9); drop = np.clip((t - 12) / 9., 0, 1) ** 2; o['bp'] = 15 * drop - 2.4 * np.abs(shake(n, 21, 1, 2.6, .2)); o['bx'] = .10 * drop; o['fe'] = -16 * bump(n, 1, 4, 5, 12) + 9 * drop + 4 * shake(n, 21, 1, 3); o['cl'] = 26 * shake(n, 2, 1, 1.4, .15); o['cs'] = s * 6 * d(3, 8)
    elif name.startswith('swept'):
        o['z'] = .75 + .12 * np.sin(u + .3); o['ro'] = 24 * np.sin(u) + 8 * np.sin(2 * u + 1); o['pi'] = 13 * np.sin(u + 1.4); o['yaw'] = 16 * np.sin(u + 2.4); o['bp'] = 4 * np.sin(u); o['fe'] = 10 * np.sin(2 * u); o['cl'] = 40 * np.sin(u + 1); o['cs'] = 30 * np.sin(u)
    else: o['fe'] = noise(n, 1.6, 3, (2, 3, 5)); o['cl'] = noise(n, 4, 4, (1, 2, 3)); o['cs'] = noise(n, 2.5, 5, (1, 2))
    if name == 'brace': o['fe'] = 6 + 3 * tremble(n, 1, 4); o['cl'] = -22 + 6 * tremble(n, 1, 6)
    if name == 'victory2':
        for x in (28, 42, 56, 70): o['ro'] += -.5 * shake(n, x, 1, 4); o['fe'] += 3 * shake(n, x, 1, 4)
    o['pi'] = np.minimum(o['pi'], 0) if not name.startswith('swept') else o['pi']; return o      # it turns about the heel of the runners: the nose can only rise
def rigid(c, n, hands):
    R = np.tile(np.eye(3), (n, 8, 1, 1)); T = np.zeros((n, 8, 3)); m = lambda y, p, r: (yaw(y) * pitch(p) * roll(r)).as_matrix(); z = np.zeros(n); R[:, 1] = m(c['yaw'], c['pi'], c['ro']); T[:, 1] = CH[1] + np.stack([c['x'], c['y'], c['z']], 1)
    def put(i, a, r, d=None): R[:, i] = R[:, a] @ r; T[:, i] = T[:, a] + np.einsum('nij,nj->ni', R[:, a], np.broadcast_to(CH[i] - CH[a], (n, 3)) + (0 if d is None else d))
    put(2, 1, m(z, c['bp'], z), col(c['bx'], 0, 0)); put(3, 2, m(z, c['fe'], z)); put(5, 1, m(z, c['cl'], c['cs'])); put(7, 1, m(z, c['cl'] * .9, c['cs']))
    for i, h, o in ((4, hands[0], OFF[0] + H('itemR')), (6, hands[1], OFF[1] + H('itemL'))):      # the rope looks from its loop to the fist
        put(i, 1, m(z, z, z)); a = nrm(o - CH[i]); d = nrm(h - T[:, i]); x = np.cross(np.broadcast_to(a, d.shape), d); s = np.linalg.norm(x, axis=1); R[:, i] = Ro.from_rotvec(x / np.maximum(s, 1e-9)[:, None] * np.arctan2(s, d @ a)[:, None]).as_matrix()
    return R, T - np.einsum('nbij,bj->nbi', R, CH)
def swim(name, n):      # where the two men drift beside the gun in the flood
    u = np.arange(n) / (n - 1) * 2 * np.pi; return [V(1.75, 1.45, 0) + np.stack([.2 * np.sin(u), .1 * np.cos(u), .16 * np.sin(u + 1)], 1), V(1.45, -1.5, 0) + np.stack([.2 * np.sin(u + 2), .1 * np.cos(u + 1), .16 * np.sin(u + 3)], 1)]
if __name__ == '__main__':
    (ja, Ra, Ta), (jb, Rb, Tb) = load('crewA'), load('crewB'); out = []; at = 0; clips = []; rope = []; EX = json.load(open(D + '/fig_crewA.json'))
    nm = {c['name']: c for c in jb['clips']}
    for c in ja['clips']:
        name, n, loop = c['name'], c['frames'], c['loop']; b = nm[name]; assert b['frames'] == n, name; a_ = slice(c['start'], c['start'] + n); b_ = slice(b['start'], b['start'] + n)
        RA, TA, RB, TB = Ra[a_].copy(), Ta[a_].copy(), Rb[b_].copy(), Tb[b_].copy(); wrist(RA, TA, name.startswith('death')); wrist(RB, TB, name.startswith('death')); RB = S @ RB[:, SW] @ S; TB = TB[:, SW] @ S
        if name.startswith('swept'): q = swim(name, n); TA = TA + q[0][:, None]; TB = TB + q[1][:, None]
        h = [np.einsum('nij,j->ni', RA[:, I('itemR')], H('itemR')) + TA[:, I('itemR')], np.einsum('nij,j->ni', RB[:, I('itemL')], H('itemL')) + TB[:, I('itemL')]]
        TA = TA - np.einsum('nbij,j->nbi', RA, OFF[0]); TB = TB - np.einsum('nbij,j->nbi', RB, OFF[1]); o = cannon(name, n, loop, c.get('speed', 0)); RC, TC = rigid(o, n, h); R = np.concatenate([RC, RA, RB], 1); T = np.concatenate([TC, TA, TB], 1)
        if loop: R[-1], T[-1] = R[0], T[0]
        assert np.isfinite(R).all(); L = [np.linalg.norm(h[k] - (np.einsum('nij,j->ni', RC[:, i], CH[i]) + TC[:, i]), axis=1) for k, i in ((0, 4), (1, 6))]; print(f"{name:9}{n:4}  rope A {L[0].min():.2f}..{L[0].max():.2f} m  B {L[1].min():.2f}..{L[1].max():.2f} m")
        e = {k: v for k, v in c.items() if k not in ('name', 'start', 'frames', 'loop')}; clips.append(dict(name=name, start=at, frames=n, loop=loop, **e)); at += n; Q = np.zeros((n, 56, 3, 4), '<f4'); Q[..., :3] = PX @ R @ PX.T; Q[..., 3] = T @ PX.T; out.append(Q)
    np.concatenate(out).tofile(D + '/out/kanone.bin'); json.dump(dict(fps=30, joints=56, names=CN + ['a_' + x for x in N24] + ['b_' + x for x in N24], clips=clips), open(D + '/out/kanone.json', 'w'), indent=1); print(at, 'pictures')
