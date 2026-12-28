"""python mammut.py -> out/mastodon.json + .bin : movements of the war mastodon (38 joints: the 35 of the other animals and trunk1 to trunk3).
It weighs tons: four-beat walk with one foot at a time in the air, no gallop; it fights with the tusks, its forefeet and its weight. Hits, death and flood come from the bear, slower."""
import sys, pickle, json
sys.path.insert(0, '/root/w/t')
import beast as B_
from beast import *
import mastodon as A
from bau import vnorm
NAMES38 = A.NAMES; Hx = A.S([(287, 386, 0), (266, 508, 0), (330, 552, 0)])
def measures():
    d = {}
    for j, (u, v) in A.MASS.items(): p = A.S([[u, v, 0]])[0]; d[j] = (float(p[0]), float(p[2]))
    d.update({k: float(v) for k, v in A.LATERAL.items()}); return d
def make():
    SPECIES['mastodon'] = measures(); b = Beast('mastodon'); b.name = 'bear'; m = [x for x in pickle.load(open('/root/w/t/mastodon.pkl', 'rb'))['m'] if x.name == 'body'][0]; J, W = m.J[::60], m.W[::60]; J = np.where(J > 34, I('head'), J); b.vol = (m.v[::60], J[:, :2], W[:, :2]/np.maximum(W[:, :2].sum(1, keepdims=True), 1e-6)); return b
C = {}
def clip(name, loop=False, **meta):
    def d(fn): C[name] = (fn, loop, meta); return fn
    return d
st = lambda b, **k: pose(**{**dict(mv=mv(b, 0, 0, -.01), neck=(0, 0, 0), head=(0, 0, 0), **ft(b, FL=(.05, 0, 0, 0, 2), FR=(-.05, 0, 0, 0, -2), HL=(-.07, 0, 0, 0, 2), HR=(.05, 0, 0, 0, -2))), **k})
rd = lambda b, **k: pose(**{**dict(mv=mv(b, -.03, 0, -.05), hip=(0, 1, 0), chest=(0, 2, 0), neck=(0, 3, 0), head=(0, 4, 0), ear=-14, **ft(b, FL=(.10, .03, 0, 0, 4), FR=(-.06, -.03, 0, 0, -4), HL=(-.10, .02, 0, 0, 4), HR=(.06, -.02, 0, 0, -4))), **k})
TR = {}                                       # trunk: name -> function n -> (swing, curl up) per joint, degrees
def go(b, v, n, base, duty, lift, a=1.):
    ph = cyc(n); p = gait(b, n, v, (.25, .75, 0, .5), (duty, duty+.01), (lift, lift*.8), base, x0=(0, .02), narrow=.03, te=(14, 16), ta=(26, 20)); return shift(p, mv=col(0, .028*a*W(n, 1, .58), .010*b.leg/1.0*W(n, 2, .10)), hip=col(3*a*W(n, 1, .93), .7*W(n, 2, .2), 3.2*a*W(n, 1, .33)), chest=col(-2.4*a*W(n, 1, .93), -.6*W(n, 2, .35), -3*a*W(n, 1, .08)), neck=col(1.5*W(n, 1, .3), 1.6*a*W(n, 2, .18), 0), head=col(1.6*W(n, 1, .38), 1.8*a*W(n, 2, .27), 1.5*W(n, 1, .1)), tail=col(10*W(n, 1, .1), 2*W(n, 2)), ear=col(7*W(n, 2, .3))), dict(speed=v)
@clip('walk', True)
def _(b): return go(b, 1.40, 43, st(b), .69, .075)
@clip('trot', True)
def _(b): return go(b, 2.2, 32, st(b, neck=(0, 2, 0)), .60, .10, 1.25)
@clip('run', True)
def _(b): return go(b, 3.2, 26, rd(b, mv=mv(b, .02, 0, -.07)), .52, .13, 1.6)      # fast walk of the big ones: never all feet in the air
@clip('run2', True)
def _(b): return go(b, 3.0, 27, rd(b, mv=mv(b, .02, 0, -.04), neck=(0, -3, 0)), .53, .12, 1.5)
flap = lambda n, k, a: col(a*np.sin(2*np.pi*k*cyc(n)))
@clip('idle', True)
def _(b): n = 151; return shift(alive(b, st(b), n, 21, 3, .7), ear=flap(n, 3, 14)), {}
@clip('idle2', True)
def _(b):   # shifts its weight, looks to both sides
    n = 151; s = st(b); a = but(s, mv=mv(b, 0, .05, -.01), neck=(9, -2, 0), head=(12, -2, 3)); c = but(s, mv=mv(b, 0, -.05, -.01), neck=(-9, 0, 0), head=(-13, 2, -3)); p = seq(n, (0, s), (35, a), (60, a), (95, c), (120, c), (150, s)); q = alive(b, pose(), n, 22, 3, .5); return shift(p, **{k: q[k] for k in ('mv', 'hip', 'chest', 'tail')}, ear=flap(n, 4, 12)), {}
@clip('idle3', True)
def _(b): return B_.C['idle3'][0](b)
@clip('ready', True)
def _(b): n = 91; return shift(alive(b, rd(b), n, 24, 3, .8), ear=flap(n, 2, 10)), {}
@clip('ready2', True)
def _(b):   # rocks and swings the tusks
    n = 97; s = np.sin(2*np.pi*cyc(n)); return shift(alive(b, rd(b), n, 25, 3, .6), mv=col(0, .05*s*b.leg, 0), chest=col(3*s, 0, 2*s), hip=col(-3*s, 0, 1.5*s), neck=col(8*s, 2*np.abs(s), 2*s), head=col(8*s, 0, 4*s)), {}
@clip('ready3', True)
def _(b):   # paws the ground with the right forefoot
    n = 91; p = alive(b, rd(b, mv=mv(b, -.05, .05, -.04)), n, 26, 2, .5); k = bump(n, 14, 22, 62, 74); s = np.sin(np.arange(n)*2*np.pi/20)*k; p['FR'] = p['FR']+col(.13*b.leg*s, 0, .05*b.leg*k*(1+np.cos(np.arange(n)*2*np.pi/20))*.8, 10*k, 0); return shift(p, head=col(0, 4*k, 0)), {}
@clip('attack', hit=.42)
def _(b):   # lowers the tusks and heaves them up into the enemy
    n = 40; r = rd(b); c = but(r, mv=mv(b, -.13, 0, -.12), hip=(0, 2, 0), chest=(0, 5, 0), neck=(0, 9, 0), head=(0, 10, 0)); h = but(r, mv=mv(b, .17, 0, -.03), hip=(0, -1, 0), chest=(0, -4, 0), neck=(2, -13, 0), head=(4, -20, 3), ear=22, **ft(b, FL=(.30, .03, 0, 0, 4), FR=(.06, -.03, 0, 0, -4))); e = but(h, mv=mv(b, .15, 0, -.02), neck=(3, -19, 0), head=(6, -28, 5)); p = seq(n, (0, r), (10, c), (17, h), (21, e), (31, but(r, mv_=mv(b, .02, 0, -.02))), (39, r)); return hop(hop(p, 'FL', 9, 16, .09*b.leg, 16), 'FL', 26, 34, .06*b.leg, 14), {}
@clip('attack2', hit=.42)
def _(b):   # sweeps both tusks from one side to the other
    n = 42; r = rd(b); c = but(r, mv=mv(b, -.05, -.06, -.09), chest=(8, 3, 3), hip=(4, 1, 0), neck=(20, 5, 3), head=(18, 7, 6)); h = but(r, mv=mv(b, .08, .02, -.09), chest=(-2, 3, -2), neck=(-6, 5, -3), head=(-10, 6, -5), ear=20); e = but(r, mv=mv(b, .06, .06, -.07), chest=(-8, 2, -3), hip=(-4, 1, 0), neck=(-22, 3, -4), head=(-20, 3, -8), ear=20); return seq(n, (0, r), (11, c), (17.4, h), (22, e), (32, but(r, neck_=(-5, 0, 0))), (41, r)), {}
def crash(b, n, t, a):
    """rises on the hind legs and comes down with its whole weight"""
    r = rd(b); u = but(r, mv=mv(b, -.20, 0, .15*a), hip=(0, -17*a, 0), chest=(0, -24*a, 0), neck=(0, -10*a, 0), head=(0, -4, 0), ear=26, fr=(1, 1, 0, 0), **ft(b, FL=(.12, .03, .20*a, 22), FR=(.06, -.03, .26*a, 30), HL=(-.02, .04, 0, 0, 5), HR=(.08, -.04, 0, 0, -5))); h = but(r, mv=mv(b, .10, 0, -.10), hip=(0, 1, 0), chest=(0, 6, 0), neck=(0, 5, 0), head=(0, 6, 0), ear=30, **ft(b, FL=(.22, .04, 0, 0, 4), FR=(.18, -.04, 0, 0, -4), HL=(-.02, .04, 0, 0, 5), HR=(.08, -.04, 0, 0, -5))); s = but(h, mv=mv(b, .09, 0, -.14), chest=(0, 8, 0), neck_=(0, 3, 0)); return seq(n, (0, r), (t[0], but(r, mv=mv(b, -.12, 0, -.12), hip=(0, 3, 0))), (t[1], u), (t[2], but(u, mv_=mv(b, .02, 0, .01))), (t[3], h), (t[3]+4, s), (t[3]+14, but(r, mv_=mv(b, .03, 0, -.02), **ft(b, FL=(.12, .03, .05, 8), FR=(-.02, -.03, 0, 0)))), (n-1, r), lead=.5), {}
@clip('attack3', hit=22/49)
def _(b): return crash(b, 50, (7, 14, 17, 22), .7)
@clip('attack4', hit=26/59)
def _(b): return crash(b, 60, (8, 17, 21, 26), 1.)
@clip('cast', hit=.42)
def _(b):   # head up, trunk up, trumpets
    n = 64; r = rd(b); u = but(r, mv=mv(b, -.04, 0, 0), chest=(0, -5, 0), neck=(0, -14, 0), head=(0, -16, 0), ear=-30); p = seq(n, (0, r), (12, but(r, mv_=mv(b, 0, 0, -.04), head=(0, 8, 0))), (26, u), (46, but(u, head_=(5, -3, 0))), (63, r)); w = np.sin(np.arange(n)*2.0)*bump(n, 22, 27, 42, 50); return shift(p, head=col(0, .9*w, 0)), {}
@clip('victory', True)
def _(b): n = 121; s = st(b); u = but(s, mv=mv(b, -.04, 0, 0), chest=(0, -5, 0), neck=(0, -14, 0), head=(0, -17, 0), ear=-28); p = seq(n, (0, s), (20, u), (46, but(u, head_=(6, -2, 0))), (62, but(s, head=(0, 5, 0))), (80, u), (102, but(u, head_=(-7, -2, 0))), (120, s)); return p, {}
@clip('victory2', True)
def _(b): p, e = B_.C['idle3'][0](b); return p, {}
def from_bear(name, k, **ex):
    fn, loop, meta, _ = B_.C[name]
    def f(b):
        p, e = fn(b); n = len(p['mv']); m = int(round((n-1)*k))+1; x = np.linspace(0, n-1, m); q = {a: np.stack([np.interp(x, np.arange(n), v[:, i]) for i in range(v.shape[1])], 1) for a, v in p.items()}
        r0, r1 = B_.ready(b), rd(b); t = np.arange(m)
        if name in ('hit1', 'hit2', 'hithard', 'block1', 'block2', 'brace'):      # only what differs from the bear's guard, smaller, on top of the mastodon's own guard
            for a in q: q[a] = r1[a]+(q[a]-r0[a])*dict(mv=.45, neck=.55, head=.45, chest=.6, hip=.7, ear=.6, jaw=0).get(a, .6)
        elif name == 'awe': q = {**q, **{a: q[a]*.5 for a in ('neck', 'head', 'chest', 'mv')}}
        elif name.startswith('death'): w = (1-ramp(m, 0, 9))[:, None]; q = {a: v+(r1[a]-r0[a])*w for a, v in q.items()}
        return q, {**e, **{a: (v*k if a == 'land' else v) for a, v in meta.items()}}
    C[name] = (f, loop, {})
for nm, k in (('hit1', 1.3), ('hit2', 1.3), ('hithard', 1.35), ('block1', 1.2), ('block2', 1.2), ('death', 1.3), ('awe', 1.2), ('brace', 1.2), ('swept', 1.4), ('swept2', 1.4)): from_bear(nm, k)
from_bear('death', 1.55); C['death2'] = C.pop('death'); from_bear('death', 1.3)      # a body this heavy only falls on its side, faster or slower
@clip('panic', True)
def _(b): return go(b, 4.6, 24, rd(b, neck=(0, -4, 0), ear=20), .47, .15, 1.8)
def trunk(name, n, loop, M, p, H):
    """the trunk hangs from the head, lags behind and is lifted for the calls"""
    s = 2*np.pi*cyc(n); hd = p['head']+p['neck']*.0; k = 2 if name in ('walk', 'trot', 'run', 'run2', 'panic') else 3; a = {'walk': 7, 'trot': 8, 'run': 9, 'run2': 9, 'idle': 6, 'idle2': 9}.get(name, 4); soft = lambda x, f: spring(x, f, .35, loop); up = np.zeros(n); limp = np.zeros(n)
    if name == 'cast': up = bump(n, 14, 28, 46, 60)
    if name == 'victory': up = bump(n, 6, 22, 48, 62)+bump(n, 64, 82, 104, 119)
    if name == 'attack': up = -.35*bump(n, 2, 10, 14, 20)+.6*bump(n, 14, 21, 26, 38)
    if name in ('attack3', 'attack4'): up = .8*bump(n, 6, 16, 20, 30)
    if name == 'idle2': up = .35*bump(n, 40, 56, 70, 90)
    Rh = M[:, I('head'), :, :3]; Th = lambda M_, h: np.einsum('nij,j->ni', M_[..., :3], h)+M_[..., 3]; out = []; par = M[:, I('head')]; yaw = soft(hd[:, 0], 1.6)-hd[:, 0]; R = Rh
    if name.startswith('death'): limp = ramp(n, 4, n*.5)
    for i, (sw, cu, hang) in enumerate(((.5, 52, .75), (.9, 38, .1), (1.2, 26, .0))):
        w = a*sw*(1-limp)*np.sin(k*s-.7*i-.4) if loop else soft(a*sw*np.sin(k*s-.7*i)*bump(n, 0, 8, n-9, n-1), 2.); d = col(yaw*.45+w, -cu*up-(0 if name.startswith(('death', 'swept')) else hang*np.clip(hd[:, 1], -40, 12))+a*.35*np.sin(k*s-.5*i+1)*(1-limp)*(1 if loop else bump(n, 0, 8, n-9, n-1)), 0); R = R@E(d); T = Th(par, H[i]); m = np.zeros((n, 3, 4)); m[..., :3] = R; m[..., 3] = T-np.einsum('nij,j->ni', R, H[i]); out.append(m); par = m
    return np.concatenate([M, np.stack(out, 1)], 1)
if __name__ == '__main__':
    b = make(); G = np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0.]]); js = dict(fps=FPS, joints=38, names=NAMES38, clips=[]); data = []; at = 0; want = sys.argv[1:] or list(C)
    for name in C:
        if name not in want: continue
        fn, loop, meta = C[name]; p, e = fn(b); e = {**meta, **e}; dead = name.startswith('death'); M = b.solve(p, loop, e.get('speed', 0), name, dead); assert np.isfinite(M).all(), name; M = tumble(M, name, 1., I('spine'), b.h('spine')) if name.startswith('swept') else M; z = b.low(M); lb = z.min(1)
        if dead: k = ramp(len(M), e['land']*FPS-5, e['land']*FPS+3); M[..., 2, 3] -= smooth(np.where(lb < 0, lb, lb*k), .8, False)[:, None]
        q = b.info; M = trunk(name, len(M), loop, M, p, Hx)
        if loop: M[-1] = M[0]
        print(f"mastodon {name:8s} {len(M):3d} v {e.get('speed', 0):.2f} short on ground {q['short']:.1f} cm, in air {q.get('air', 0):.1f}, heel {q['tilt']:.0f}, sinks {q['drop']:.1f} cm, lowest {lb.min()*100:+.1f}..{lb.max()*100:+.1f}"); data.append(np.concatenate([G@M[..., :3]@G.T, (M[..., 3]@G.T)[..., None]], -1).astype('<f4')); js['clips'].append(dict(name=name, start=at, frames=len(M), loop=loop, **{k: round(float(v), 4) for k, v in e.items()})); at += len(M)
    np.concatenate(data).tofile(f'{D}/out/mastodon.bin'); json.dump(js, open(f'{D}/out/mastodon.json', 'w'), indent=1); print(at, 'pictures')
