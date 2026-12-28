"""python eber.py [clip ...] -> out/eber.json + .bin : movements of the boar rider (48 joints: 35 of the boar, 13 of rider, spear and shawl).
The boar comes from the four-legged engine (measures in w/o/eber.py). The rider's hips and legs clamp the boar; trunk and head balance with a small delay,
the left fist stays on the ring of the neck plate, the right one carries the spear."""
import sys, pickle, json
sys.path.insert(0, '/root/w/o')
import beast as B_
from beast import *
import eber as A
SC = .80                                       # the sheet is drawn at 3.5 m; the game file is scaled down
S = A.S; N48 = A.NAMES; J48 = N48.index; px = lambda *p: S([p])[0]
HR = dict(rhip=px(508, 352, 0), rspine=px(478, 330, 0), rchest=px(428, 294, 0), rhead=px(372, 258, 0), rjaw=px(300, 280, 0), rarmL=px(397, 290, 94), rforeL=px(428, 328, 128), rhandL=px(334, 361, 102), rarmR=px(397, 290, -94), rforeR=px(428, 328, -128), rhandR=px(334, 361, -102), spear=px(400, 560, -262), rcape=px(525, 320, 0))
Hx = np.array([HR[n] for n in N48[35:]]); FAUST = px(306, 388, -92); G0 = nrm(np.array([11.5, 12.5, 0.])); A0 = nrm(FAUST-HR['rhandR'])
def measures():
    d = {}
    for j, (u, v) in A.MASS.items(): p = S([[u, v, 0]])[0]; d[j] = (float(p[0]), float(p[2]))
    d.update({k: float(v) for k, v in A.LATERAL.items()}); return d
def make():
    SPECIES['eber'] = measures(); b = Beast('eber'); b.name = 'bear'; D = pickle.load(open('/root/w/o/eber.pkl', 'rb')); m = [x for x in D['m'] if x.name == 'body'][0]; J, W = m.J[::60], m.W[::60]; b.vol = (m.v[::60], np.where(J > 34, 0, J)[:, :2], W[:, :2]/np.maximum(W[:, :2].sum(1, keepdims=True), 1e-6)); return b
H48 = lambda b: np.concatenate([b.H, Hx])
C = {}
def clip(name, loop=False, **meta):
    def d(fn): C[name] = (fn, loop, meta); return fn
    return d
# ---- rider keys: sp, ch, hd = yaw pitch roll of spine, chest, head; hand = right wrist in sheet pixels beside the chest; el, yw = where the spear points; jaw; lf = left fist let go (0..1) and its place lh
R0 = dict(sp=(0, 0, 0), ch=(0, 0, 0), hd=(0, 0, 0), hand=(402, 408, -184), el=58., yw=-6., jaw=0., lf=0., lh=(330, 361, 102))
def rk(**k): return {**R0, **k}
GU = rk(hand=(424, 392, -182), el=14., yw=-3., sp=(-4, 0, 0), ch=(-6, 2, 0), hd=(0, -2, 0), jaw=6.); RU = rk(hand=(408, 396, -184), el=20., yw=-4., ch=(0, 4, 0), hd=(0, -6, 0))
def keys(n, *kv):
    t = [k for k, _ in kv]; o = {}
    for a in R0: y = np.array([np.atleast_1d(np.asarray(p[a], float)) for _, p in kv]); o[a] = np.repeat(y, n, 0) if len(t) == 1 else PchipInterpolator(t, y, axis=0)(np.clip(np.arange(n), t[0], t[-1]))
    return o
RID = {}                                       # clip -> function(n) giving the rider keys
STOSS = lambda n, h: keys(n, (0, GU), (h*.55, rk(hand=(486, 336, -168), el=4., yw=2., sp=(-14, -4, 0), ch=(-26, -6, 4), hd=(-4, -2, 0), jaw=8.)), (h, rk(hand=(286, 366, -128), el=-14., yw=4., sp=(12, 12, 0), ch=(26, 20, -4), hd=(4, 8, 0), jaw=24.)), (h+3, rk(hand=(292, 366, -130), el=-16., yw=4., sp=(12, 12, 0), ch=(24, 20, -4), hd=(4, 8, 0), jaw=22.)), (n-8, rk(hand=(420, 380, -180), el=8., yw=-2., ch=(-4, 4, 0), jaw=8.)), (n-1, GU))
SCHLAG = lambda n, h: keys(n, (0, GU), (h*.6, rk(hand=(420, 172, -150), el=112., yw=0., sp=(-8, -12, 0), ch=(-18, -20, 6), hd=(0, -8, 0), jaw=30.)), (h, rk(hand=(290, 330, -140), el=-6., yw=6., sp=(10, 14, 0), ch=(22, 24, -4), hd=(3, 10, 0), jaw=24.)), (h+4, rk(hand=(290, 392, -140), el=-24., yw=8., sp=(12, 18, 0), ch=(26, 28, -4), hd=(3, 12, 0), jaw=14.)), (n-8, rk(hand=(420, 376, -180), el=6., ch=(-4, 4, 0))), (n-1, GU))
HOCH = rk(hand=(388, 150, -150), el=80., yw=0., sp=(-4, -14, 0), ch=(-10, -22, 0), hd=(0, -20, 0), jaw=34.)
def rider(name, n, loop, M, p, r, speed):
    """rider on top of the boar's skin matrices"""
    limp = np.zeros(n); dead = name.startswith('death'); sw = name.startswith('swept'); Ms = M[:, I('spine')]; Rb = Ms[..., :3]; at = lambda X, h: np.einsum('nij,j->ni', X[..., :3], h)+X[..., 3]; out = np.zeros((n, 13, 3, 4)); s = 2*np.pi*cyc(n); soft = lambda x, f, z=.45: spring(x, f, z, loop)
    def put(j, R, T, h): out[:, J48(j)-35, :, :3] = R; out[:, J48(j)-35, :, 3] = T-np.einsum('nij,j->ni', R, h)
    if dead: limp = ramp(n, 4, n*.42)
    if sw: limp[:] = 1
    put('rhip', Rb, at(Ms, HR['rhip']), HR['rhip']); Mh = out[:, 0]
    e = Ro.from_matrix(Rb).as_euler('ZYX', degrees=True); e = np.unwrap(e, axis=0, period=360); z = at(Ms, HR['rhip'])[:, 2]; acc = np.gradient(np.gradient(np.concatenate([z[:-1]]*3) if loop else z))[n-1 if loop else 0:][:n]*FPS*FPS; acc = smooth(np.clip(acc, -14, 14)[:, None], 1., loop)[:, 0]; bob = soft(-acc*.55, 3.2, .4)*(1-limp)      # the trunk nods when the back comes up
    sway = np.zeros((n, 3)); f = 1-limp; w = np.sin
    if sw: sway = col(14*w(s), 22*w(s+1), 16*w(s+2))
    if dead: sway = col(-8*limp, 20*limp, 26*limp)
    E1 = [E(e*k*f[:, None]+r[a]*f[:, None]+col(0, bob*q, 0)*1.) for a, k, q in (('sp', .70, .5), ('ch', .45, 1.), ('hd', .15, .2))]; El = [Rb@E(sway*q) for q in (.5, 1.2, 1.6)]
    def orth(X): u, _, v = np.linalg.svd(X); return u@v
    Rs = [orth(a*f[:, None, None]+b*(1-f)[:, None, None]) for a, b in zip(E1, El)]
    Rs = [Ro.concatenate([Ro.from_matrix(x) for x in R_]).as_matrix() if 0 else R_ for R_ in Rs]
    T = at(Mh, HR['rspine']); put('rspine', Rs[0], T, HR['rspine']); T = at(out[:, 1], HR['rchest']); put('rchest', Rs[1], T, HR['rchest']); Mc = out[:, 2]; T = at(Mc, HR['rhead']); put('rhead', Rs[2], T, HR['rhead']); jw = np.clip(r['jaw'][:, 0]*f+14*limp, 0, 40)-0; put('rjaw', Rs[2]@E(col(0, jw, 0)), at(out[:, 3], HR['rjaw']), HR['rjaw'])
    q = Rs[1]@E(col(4*w(s*2 if loop else s*0), soft(-3.*speed+acc*.4, 2., .3)*f, soft(-e[:, 2]*.3, 2., .3)*f)); put('rcape', q, at(Mc, HR['rcape']), HR['rcape'])
    for sd, g in (('L', 1), ('R', -1)):
        U, F_, Hn = HR['rarm'+sd], HR['rfore'+sd], HR['rhand'+sd]; Ap = at(Mc, U); hm = M[:, I('chest')]; fest = at(hm, Hn)
        if g > 0: lf = r['lf'][:, :1]; t = fest*(1-lf)+at(Mc, np.zeros(3))*0+lf*(np.einsum('nij,nj->ni', Rs[1], np.stack([S(x[None])[0] for x in r['lh']])-HR['rchest'])+at(Mc, HR['rchest']))
        else: t = np.einsum('nij,nj->ni', Rs[1], np.stack([S(np.array([[x[0], x[1], x[2]]]))[0] for x in r['hand']])-HR['rchest'])+at(Mc, HR['rchest'])
        lm = limp[:, None]; low = at(Mc, U)+np.einsum('nij,j->ni', Rb, np.array([.18, g*.30, -.34])); t = t*(1-lm)+low*lm if (g < 0 or dead or sw) else t; t[:, 2] = np.maximum(t[:, 2], .16) if dead else t[:, 2]
        ru, rl = F_-U, Hn-F_; bend = np.einsum('nij,j->ni', Rs[1], np.array([-.7, g*.8, -.35])); Kp, En, sp_ = two_bone(Ap, t, np.linalg.norm(ru), np.linalg.norm(rl), bend); rs0 = F_-(U+Hn)/2; s_ = np.cross(En-Ap, sp_); rs = np.cross(ru+rl, rs0); RU_ = frame(Kp-Ap, s_)@frame(ru, rs).T; RL_ = frame(En-Kp, s_)@frame(rl, rs).T; put('rarm'+sd, RU_, Ap, U); put('rfore'+sd, RL_, Kp, F_)
        if g > 0: Rh = orth(RL_*(r['lf'][:, :1]*.8+.2)[..., None]+hm[..., :3]*(1-(r['lf'][:, :1]*.8+.2))[..., None]); put('rhandL', Rh, En, Hn); continue
        el, yw = np.radians(r['el'][:, 0]+bob*.5), np.radians(r['yw'][:, 0]); d = np.stack([np.cos(el)*np.cos(yw), np.cos(el)*np.sin(yw), np.sin(el)], 1); ey = np.radians(e[:, :1]*.45); d = np.c_[d[:, :1]*np.cos(ey)-d[:, 1:2]*np.sin(ey), d[:, :1]*np.sin(ey)+d[:, 1:2]*np.cos(ey), d[:, 2:]]; lay = np.einsum('nij,j->ni', Rb, nrm(np.array([.9, -.15, .05]))); lay = nrm(lay*[1, 1, 0 if dead else 1]); d = nrm(d*(1-lm)+lm*lay); a = nrm(En-Kp); Rh = frame(d, a)@frame(G0, A0).T; put('rhandR', Rh, En, Hn); fc = En+np.einsum('nij,j->ni', Rh, FAUST-Hn)
        side = np.einsum('nij,j->ni', Rs[1], np.array([0, 1., 0])); Rsp = frame(d, side)@frame(np.array([0, 0, 1.]), np.array([0, 1., 0])).T; o = out[:, J48('spear')-35]; o[..., :3] = Rsp; o[..., 3] = fc-np.einsum('nij,j->ni', Rsp, HR['spear'])
    return np.concatenate([M, out], 1)
# ---- boar
st = lambda b, **k: pose(**{**dict(mv=mv(b, 0, 0, -.01), neck=(0, 2, 0), head=(0, 2, 0), **ft(b, FL=(.05, 0, 0, 0, 2), FR=(-.05, 0, 0, 0, -2), HL=(-.07, 0, 0, 0, 2), HR=(.05, 0, 0, 0, -2))), **k})
rd = lambda b, **k: pose(**{**dict(mv=mv(b, -.05, 0, -.08), hip=(0, 1, 0), chest=(0, 4, 0), neck=(0, 7, 0), head=(0, 8, 0), ear=18, **ft(b, FL=(.12, .03, 0, 0, 4), FR=(-.07, -.03, 0, 0, -4), HL=(-.11, .03, 0, 0, 5), HR=(.07, -.03, 0, 0, -5))), **k})
@clip('walk', True)
def _(b): return walk_(b, 1.7, 33, 1, st(b, neck=(0, 5, 0), head=(0, 6, 0)))
@clip('trot', True)
def _(b): return trot_(b, 3.6, 20, st(b, neck=(0, 4, 0), head=(0, 4, 0)))
@clip('run', True)
def _(b): return gallop_(b, 6.2, 16, st(b, mv=mv(b, 0, 0, -.04), neck=(0, 5, 0), head=(0, 5, 0)), 1, 6., (10., 6.), .06, (.30, .31), (.32, .24))
@clip('run2', True)
def _(b): return gallop_(b, 6.0, 17, st(b, mv=mv(b, 0, 0, -.05), neck=(0, 9, 0), head=(0, 9, 0)), -1, 5., (9., 6.), .05, (.31, .32), (.30, .23))
@clip('panic', True)
def _(b): return gallop_(b, 7.4, 15, st(b, mv=mv(b, 0, 0, -.05), neck=(0, 0, 0), ear=30), 1, 8., (13., 8.), .06, (.25, .26), (.34, .26))
@clip('idle', True)
def _(b): return alive(b, st(b), 121, 31, 3, .8), {}
@clip('idle2', True)
def _(b):   # roots in the ground with the snout
    n = 151; s = st(b); d = but(s, mv=mv(b, .05, 0, -.12), chest=(0, 8, 0), neck=(6, 20, 0), head=(5, 26, 0)); u = but(d, neck=(-6, 14, 0), head=(-6, 10, -6)); p = seq(n, (0, s), (24, d), (36, u), (48, d), (60, u), (74, d), (96, but(s, neck=(0, -8, 0), head=(4, -8, 0))), (118, s), (150, s)); return shift(p, **{k: alive(b, pose(), n, 32, 3, .5)[k] for k in ('mv', 'hip', 'chest', 'tail')}), {}
@clip('idle3', True)
def _(b): p, e = B_.C['idle3'][0](b); q = hold(st(b), len(p['mv'])); return {k: q[k]+(p[k]-p[k][:1])*(.55 if k in ('head', 'neck') else .8) for k in p}, {}
@clip('ready', True)
def _(b): return alive(b, rd(b), 61, 34, 2, .8), {}
@clip('ready2', True)
def _(b): n = 91; s = np.sin(2*np.pi*2*cyc(n)); return shift(alive(b, rd(b), n, 35, 3, .6), mv=col(0, .04*s*b.leg, 0), chest=col(3*s, 0, 2*s), hip=col(-3*s, 0, 2*s), neck=col(5*s, 0, 0), head=col(6*s, 0, 4*s)), {}
@clip('ready3', True)
def _(b):   # paws the ground
    n = 91; p = alive(b, rd(b, mv=mv(b, -.05, .04, -.07)), n, 36, 2, .5); k = bump(n, 14, 22, 62, 74); s = np.sin(np.arange(n)*2*np.pi/15)*k; p['FR'] = p['FR']+col(.15*b.leg*s, 0, .06*b.leg*k*(1+np.cos(np.arange(n)*2*np.pi/15))*.8, 14*k, 0); return shift(p, head=col(0, 5*k, 0)), {}
def hauen(b, n, h, s=0, a=1.):
    """charges in low and rips the tusks upward"""
    r = rd(b); c = but(r, mv=mv(b, -.20*a, 0, -.16), hip=(0, 3, 0), chest=(-4*s, 7, 0), neck=(-8*s, 14, 0), head=(-10*s, 16, -4*s)); H_ = but(r, mv=mv(b, .30*a, 0, -.05), hip=(0, -2, 0), chest=(5*s, 0, 0), neck=(6*s, -4, 0), head=(9*s, -10, 6*s), jaw=14, ear=30, **ft(b, FL=(.42*a, .03, 0, 0, 4), FR=(.16, -.04, 0, 0, -4))); e = but(H_, mv=mv(b, .26*a, 0, -.02), neck=(10*s, -12, 0), head=(16*s, -22, 12*s)); p = seq(n, (0, r), (h*.6, c), (h, H_), (h+3, e), (n-9, but(r, mv_=mv(b, .02, 0, -.02))), (n-1, r)); return hop(hop(hop(p, 'FL', h*.6, h, .13*b.leg), 'FR', h*.7, h+1, .11*b.leg), 'FL', n-14, n-5, .07*b.leg), {}
@clip('attack', hit=14/35)
def _(b): return hauen(b, 36, 14)
@clip('attack2', hit=14/35)
def _(b): return hauen(b, 36, 14, 1, .7)
@clip('attack3', hit=16/39)
def _(b): return hauen(b, 40, 16, -1, .8)
@clip('attack4', hit=19/45)
def _(b):   # rears and crashes down while the spear strikes
    n = 46; r = rd(b); u = but(r, mv=mv(b, -.22, 0, .20), hip=(0, -22, 0), chest=(0, -30, 0), neck=(0, -12, 0), head=(0, -4, 0), jaw=20, ear=30, fr=(1, 1, 0, 0), **ft(b, FL=(.12, .03, .26, 26), FR=(.08, -.03, .32, 34), HL=(-.02, .05, 0, 0, 6), HR=(.09, -.05, 0, 0, -6))); h = but(r, mv=mv(b, .16, 0, -.13), hip=(0, 1, 0), chest=(0, 9, 0), neck=(0, 9, 0), head=(0, 8, 0), jaw=16, ear=34, **ft(b, FL=(.30, .04, 0, 0, 4), FR=(.24, -.04, 0, 0, -4), HL=(-.02, .05, 0, 0, 6), HR=(.09, -.05, 0, 0, -6))); return seq(n, (0, r), (6, but(r, mv=mv(b, -.16, 0, -.18), hip=(0, 5, 0))), (13, u), (15, but(u, mv_=mv(b, .02, 0, 0))), (19, h), (23, but(h, mv_=mv(b, 0, 0, -.05))), (33, but(r, mv_=mv(b, .03, 0, -.02), **ft(b, FL=(.14, .03, .05, 8)))), (45, r), lead=.5), {}
@clip('cast', hit=.42)
def _(b): n = 50; r = rd(b); u = but(r, mv=mv(b, -.08, 0, 0), chest=(0, -7, 0), neck=(0, -14, 0), head=(0, -14, 0), jaw=26); return seq(n, (0, r), (8, but(r, mv_=mv(b, 0, 0, -.05))), (20, u), (34, but(u, head_=(6, -2, 0))), (49, r)), {}
@clip('victory', True)
def _(b): n = 121; s = st(b); u = but(s, mv=mv(b, -.08, 0, 0), chest=(0, -7, 0), neck=(0, -12, 0), head=(0, -14, 0), jaw=24); return seq(n, (0, s), (20, u), (44, but(u, head_=(7, -2, 0))), (60, s), (78, u), (100, but(u, head_=(-7, 0, 0))), (120, s)), {}
@clip('victory2', True)
def _(b): return C['idle2'][0](b)
def from_bear(name, k, **ex):
    fn, loop, meta, _ = B_.C[name]
    def f(b):
        p, e = fn(b); n = len(p['mv']); m = int(round((n-1)*k))+1; x = np.linspace(0, n-1, m); q = {a: np.stack([np.interp(x, np.arange(n), v[:, i]) for i in range(v.shape[1])], 1) for a, v in p.items()}; r0, r1 = B_.ready(b), rd(b)
        if name in ('hit1', 'hit2', 'hithard', 'block1', 'block2', 'brace'):
            for a in q: q[a] = r1[a]+(q[a]-r0[a])*dict(neck=.6, head=.5).get(a, .75)
        elif name == 'awe': q = {**q, **{a: q[a]*.55 for a in ('neck', 'head')}}
        elif name.startswith('death'): w = (1-ramp(m, 0, 9))[:, None]; q = {a: v+(r1[a]-r0[a])*w for a, v in q.items()}
        return q, {**e, **{a: (v*k if a == 'land' else v) for a, v in meta.items()}}
    C[name] = (f, loop, {})
for nm, k in (('hit1', 1.1), ('hit2', 1.1), ('hithard', 1.15), ('block1', 1.05), ('block2', 1.05), ('death', 1.35), ('awe', 1.1), ('brace', 1.1), ('swept', 1.2), ('swept2', 1.2)): from_bear(nm, k)
C['death2'] = C['death']; from_bear('death', 1.12)
def reiten(name, n):
    s = 2*np.pi*cyc(n); w = np.sin
    if name in ('attack', 'attack2'): return STOSS(n, 14)
    if name in ('attack3', 'attack4'): return SCHLAG(n, 16 if name == 'attack3' else 19)
    if name == 'cast': return keys(n, (0, GU), (20, HOCH), (34, {**HOCH, 'ch': (6, -24, 0)}), (49, GU))
    if name == 'victory': return keys(n, (0, R0), (18, HOCH), (30, {**HOCH, 'hand': (384, 176, -150)}), (42, HOCH), (60, R0), (76, HOCH), (88, {**HOCH, 'hand': (384, 176, -150)}), (100, HOCH), (120, R0))
    if name.startswith('hit'): o = keys(n, (0, GU)); k = bump(n, 0, 3, 4, n-1)[:, None]*(1.5 if name == 'hithard' else 1); g = -1 if name == 'hit2' else 1; o['ch'] = o['ch']+k*[-14*g, -14, -10*g]; o['hd'] = o['hd']+k*[-18*g, -10, -12*g]; o['sp'] = o['sp']+k*[-6*g, -6, -5*g]; o['jaw'] = o['jaw']+k*18; return o
    if name.startswith('block') or name == 'brace': o = keys(n, (0, GU)); k = bump(n, 0, 4, 8, n-1)[:, None] if name != 'brace' else np.ones((n, 1)); o['ch'] = o['ch']+k*[0, 16, 0]; o['hd'] = o['hd']+k*[0, 8, 0]; o['sp'] = o['sp']+k*[0, 8, 0]; return o
    if name in ('run', 'run2', 'panic', 'trot'): o = keys(n, (0, RU)); o['hd'] = o['hd']+col(2*w(s), 0, 0); return o
    o = keys(n, (0, GU if name.startswith('ready') else R0)); br = max(1, round(n/45)); o['ch'] = o['ch']+col(3*w(s), 1.6*w(br*s), 1.5*w(s+1)); o['sp'] = o['sp']+col(1.5*w(s+.6), .6*w(br*s), 0); o['hd'] = o['hd']+col(9*w(s+.8)+4*w(2*s), -1.2*w(br*s), 3*w(s)); o['el'] = o['el']+col(2.5*w(s)); o['hand'] = o['hand']+col(2*w(s), 3*w(br*s), 0)
    if name == 'idle3': o['ch'] = o['ch']+col(0, -10*bump(n, 40, 50, 70, 84), 0); o['hd'] = o['hd']+col(0, -12*bump(n, 40, 50, 70, 84), 0); o['jaw'] = o['jaw']+col(26*bump(n, 44, 52, 66, 78))
    if name == 'awe': o['ch'] = o['ch']+[0, -8, 0]; o['hd'] = o['hd']+[0, -14, 0]; o['jaw'] = o['jaw']+10
    return o
if __name__ == '__main__':
    b = make(); G = np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0.]]); js = dict(fps=FPS, joints=48, names=N48, clips=[]); data = []; at = 0; want = sys.argv[1:] or list(C)
    for name in C:
        if name not in want: continue
        fn, loop, meta = C[name]; p, e = fn(b); e = {**meta, **e}; dead = name.startswith('death'); v = e.get('speed', 0); M = b.solve(p, loop, v, name, dead); assert np.isfinite(M).all(), name; M = tumble(M, name, 1., I('spine'), b.h('spine')) if name.startswith('swept') else M; lb = b.low(M).min(1)
        if dead: k = ramp(len(M), e['land']*FPS-5, e['land']*FPS+3); M[..., 2, 3] -= smooth(np.where(lb < 0, lb, lb*k), .8, False)[:, None]
        q = b.info; M = rider(name, len(M), loop, M, p, reiten(name, len(M)), v); assert np.isfinite(M).all(), name
        if loop: M[-1] = M[0]
        a = np.degrees(Ro.from_matrix((np.swapaxes(M[:-1, ..., :3], 2, 3)@M[1:, ..., :3]).reshape(-1, 3, 3)).magnitude()).reshape(len(M)-1, 48).max(0); fast = [f'{N48[i]} {a[i]:.0f}' for i in np.argsort(-a)[:3] if a[i] > 38]
        if 'speed' in e: e['speed'] = v*SC
        print(f"eber {name:8s} {len(M):3d} v {v:.2f} short {q['short']:.1f} cm heel {q['tilt']:.0f} sinks {q['drop']:.1f} lowest {lb.min()*100:+.1f}..{lb.max()*100:+.1f} {fast}"); M = M.copy(); M[..., 3] *= SC; data.append(np.concatenate([G@M[..., :3]@G.T, (M[..., 3]@G.T)[..., None]], -1).astype('<f4')); js['clips'].append(dict(name=name, start=at, frames=len(M), loop=loop, **{k: round(float(v), 4) for k, v in e.items()})); at += len(M)
    np.concatenate(data).tofile(f'{D}/out/eber.bin'); json.dump(js, open(f'{D}/out/eber.json', 'w'), indent=1); print(at, 'pictures')
