"""All movements of the Dunefang animals.  python beast.py hyena [clip ...] -> out/hyena.json + .bin
Predators work from the hips: weight goes back first, the spine loads, head and forepaws arrive last and the jaw closes at the hit."""
import sys
from tmotion import *
import doll
C = {}
def clip(name, loop=False, only=None, **meta):
    def d(fn): C[name] = (fn, loop, meta, only); return fn
    return d
# ------------------------------------------------ going
def cyc(n): return np.arange(n) / (n - 1)
def foot(ph, td, duty, sweep, lift, x0, tl_end, tl_air):
    """toe path of one step: flat on the ground and moving back evenly, rolls off over the toes, folds, reaches forward and is already moving back when it lands"""
    p = (ph - td) % 1; on = p < duty; q = np.clip((p - duty) / (1 - duty), 0, 1); a = sweep / 2; vs = -sweep / duty * (1 - duty); h00, h10, h01, h11 = 2 * q ** 3 - 3 * q ** 2 + 1, q ** 3 - 2 * q ** 2 + q, -2 * q ** 3 + 3 * q ** 2, q ** 3 - q ** 2
    x = np.where(on, a - sweep * p / duty, h00 * -a + h10 * vs * .55 + h01 * a + h11 * vs * .55); z = np.where(on, 0, lift * np.sin(np.pi * q ** .85) ** 1.2); s = np.clip(p / duty, 0, 1); roll_ = tl_end * np.clip((s - .62) / .38, 0, 1) ** 1.6; air = tl_end * (1 - q) ** 2 + tl_air * np.sin(np.pi * np.clip(q, 0, 1) ** .7) - 10 * np.sin(np.pi * np.clip((q - .6) / .4, 0, 1)); return col(x + x0, 0 * x, z, np.where(on, roll_, air), 0)
def gait(b, n, v, td, duty, lift, base, x0=(0, 0), narrow=0., te=(26, 24), ta=(62, 40)):
    """v = speed on the ground in m/s; the stride follows from it, so paws never slide"""
    ph = cyc(n); S = v * (n - 1) / FPS; p = hold(base, n)
    for i, f in enumerate(FEET): j = 0 if f[0] == 'F' else 1; q = foot(ph, td[i], duty[j], S * duty[j], lift[j] * b.leg, x0[j] * b.leg, te[j], ta[j]); q[:, 1] = (-1 if f[1] == 'L' else 1) * narrow; p[f] = p[f] * [0, 1, 0, 0, 1] + q
    return p
W = lambda n, k=1, ph0=0.: np.cos(2 * np.pi * (k * cyc(n) - ph0))
def low(b, **k):
    """hunting carriage: head low, ahead of the shoulders"""
    q = dict(hyena=dict(neck=(0, 8, 0), head=(0, 12, 0), tail=(0, -6)), wolf=dict(neck=(0, 22, 0), head=(0, 14, 0), tail=(0, 6)), bear=dict(neck=(0, 10, 0), head=(0, 8, 0)), ox=dict(neck=(0, 3, 0), head=(0, 2, 0)))[b.name.replace('tentox', 'ox')]; return pose(**{**q, **k})
def walk_(b, v, n, seed, base):
    ph = cyc(n); big = b.name in ('bear', 'ox', 'tentox'); p = gait(b, n, v, (.25, .75, 0, .5), (.64, .66), (.13, .10), base, x0=(-.02, .03), narrow=.03 if not big else -.0)
    a = 1.35 if big else 1.; return shift(p, mv=col(0, .022 * a * W(n, 1, .58), .012 * W(n, 2, .10)), hip=col(5 * a * W(n, 1, .93), 1.0 * W(n, 2, .2), 4.5 * a * W(n, 1, .33)), chest=col(-4 * a * W(n, 1, .93), -.8 * W(n, 2, .35), -4.5 * a * W(n, 1, .08)), neck=col(2.5 * W(n, 1, .3), 3.5 * W(n, 2, .18), 0), head=col(1.5 * W(n, 1, .35), 2.0 * W(n, 2, .25), 2 * W(n, 1, .1)), tail=col(12 * W(n, 1, .1), 3 * W(n, 2), )), dict(speed=v)
def gallop_(b, v, n, base, lead=1, P=6., F=(15., 9.), up=.055, duty=(.29, .30), lift=(.34, .26)):
    """rotary gallop: both hind legs push one after the other, the back stretches, the fore legs catch, the back rounds and the hind legs reach past them"""
    td = np.array([.53, .42, 0., .10]); td = td if lead > 0 else td[[1, 0, 3, 2]]; p = gait(b, n, v, td, duty, lift, base, x0=(.03, .10), narrow=.02, te=(30, 32), ta=(74, 52)); f = W(n, 1, .93); pt = -P * W(n, 1, .30); L = b.leg; s = lead
    return shift(p, mv=col(.05 * L * W(n, 1, .28), 0, L * (up * W(n, 1, .92) + .018 * W(n, 2, .92))), hip=col(3 * s * W(n, 1, .15), pt - F[0] * f, 4 * s * W(n, 1, .05)), chest=col(-2.5 * s * W(n, 1, .5), pt + F[1] * f, -3.5 * s * W(n, 1, .5)), neck=col(0, .5 * pt + 6 * W(n, 1, .62), 0), head=col(0, .35 * pt + 3 * W(n, 1, .68), 1.5 * s * W(n, 1, .4)), tail=col(5 * W(n, 1, .2), -10 + 9 * W(n, 1, .2)), ear=col(18), jaw=col(7 + 4 * W(n, 1, .6))), dict(speed=v)
def trot_(b, v, n, base, duty=.45):
    big = b.name in ('bear', 'ox', 'tentox'); a = 1.6 if big else 1.; p = gait(b, n, v, (0, .5, .5, 0), (duty, duty), (.24, .19), base, x0=(-.0, .05), narrow=.02); return shift(p, mv=col(0, .012 * a * W(n, 1, .2), .034 * b.leg * W(n, 2, .47)), hip=col(4 * a * W(n, 1, .45), 1.5 * W(n, 2, .3), 3 * a * W(n, 1, .2)), chest=col(-4 * a * W(n, 1, .45), 1.2 * W(n, 2, .6), -3.5 * a * W(n, 1, .2)), neck=col(1.5 * W(n, 1, .5), 2.5 * W(n, 2, .3), 0), head=col(0, 1.5 * W(n, 2, .4), 0), tail=col(6 * W(n, 1, .1), 4 * W(n, 2, .5)), ear=col(6)), dict(speed=v)
@clip('walk', True)
def _(b): return walk_(b, dict(hyena=1.15, wolf=1.25, bear=1.15, ox=1.15)[b.name.replace('tentox', 'ox')], dict(hyena=31, wolf=33, bear=37, ox=37)[b.name.replace('tentox', 'ox')], 1, low(b))
@clip('trot', True)
def _(b): return trot_(b, dict(hyena=2.5, wolf=2.9, bear=2.6, ox=2.6)[b.name.replace('tentox', 'ox')], dict(hyena=18, wolf=19, bear=21, ox=21)[b.name.replace('tentox', 'ox')], low(b, jaw=5))
@clip('run', True)
def _(b):
    if b.name in ('bear', 'ox', 'tentox'): return trot_(b, 3.7, 18, low(b, jaw=8, ear=10), .40)
    return gallop_(b, dict(hyena=4.1, wolf=5.2)[b.name.replace('tentox', 'ox')], dict(hyena=15, wolf=15)[b.name.replace('tentox', 'ox')], low(b, neck=(0, 4, 0), head=(0, 6, 0)))
@clip('run2', True)
def _(b):
    if b.name in ('bear', 'ox', 'tentox'): return gallop_(b, 4.2, 18, low(b, jaw=8), 1, 7., (11., 7.), .06, (.33, .34), (.30, .22))
    return gallop_(b, dict(hyena=3.9, wolf=5.0)[b.name.replace('tentox', 'ox')], 16, low(b, neck=(0, 12, 0), head=(0, 10, 0)), -1, 5., (13., 8.))

# ------------------------------------------------ guards. L = height of the shoulder joint, all lengths scale with it
BASE = dict(FL=(.0, .0, 0, 0, 0), FR=(-.0, 0, 0, 0, 0), HL=(-.05, 0, 0, 0, 4), HR=(.05, 0, 0, 0, -4))
def ft(b, **k):
    """toe offsets given in leg lengths"""
    return {f: np.array([*(np.asarray(v[:3], float) * b.leg), *(tuple(v[3:]) + (0, 0))[:2]]) for f, v in k.items()}
def mv(b, x=0, y=0, z=0): return np.array([x, y, z]) * b.leg
NECK = dict(hyena=0, wolf=14, bear=4, ox=4)
def stand(b, **k): q = dict(mv=mv(b, 0, 0, -.01), neck=(0, NECK[b.name.replace('tentox', 'ox')] * .95 - 3, 0), head=(0, 5, 0), tail=(0, 0), **ft(b, FL=(.05, .01, 0, 0, 3), FR=(-.05, -.01, 0, 0, -3), HL=(-.09, .01, 0, 0, 4), HR=(.06, -.01, 0, 0, -4))); return pose(**{**q, **k})
def ready(b, **k): q = dict(mv=mv(b, -.07, 0, -.13), hip=(0, 3, 0), chest=(0, 7, 0), neck=(0, 14 + NECK[b.name.replace('tentox', 'ox')], 0), head=(0, 3, 0), jaw=13, ear=26, tail=(0, -14), **ft(b, FL=(.14, .05, 0, 0, 6), FR=(-.07, -.05, 0, 0, -8), HL=(-.13, .05, 0, 0, 8), HR=(.07, -.05, 0, 0, -8))); return pose(**{**q, **k})
def alive(b, p0, n, seed, br=2, a=1.):
    t = cyc(n) * 2 * np.pi; s = np.sin(br * t); L = b.leg; q = lambda x, k, f=(1, 2, 3): noise(n, x * a, seed * 17 + k, f); return shift(hold(p0, n), mv=col(q(.012, 1) * L, q(.016, 2, (1, 2)) * L, -.008 * s * L), hip=col(q(1., 3), q(.6, 4), q(1.2, 5)), chest=col(q(1., 6), 1.0 * s, q(1.3, 7)), neck=col(q(2.5, 8), 1.4 * s + q(1.4, 9), 0 * s), head=col(q(4., 10, (1, 2)), q(1.8, 11), q(2., 12)), tail=col(q(7, 13), q(3, 14)), ear=col(q(5, 15, (1, 2, 4))), jaw=col(np.maximum(1.2 * s, 0)))
@clip('idle', True)
def _(b): return alive(b, stand(b), 121, 1, 3), {}
@clip('idle2', True)
def _(b):   # nose to the ground, follows a trail, then lifts the head and tests the wind
    n = 151; s = stand(b); d = dict(hyena=30, wolf=52, bear=30, ox=30)[b.name.replace('tentox', 'ox')]; dn = but(s, mv=mv(b, .06, 0, -.09), chest=(0, 9, 0), hip=(0, 3, 0), neck=(6, d, 0), head=(4, d + 12, 0), ear=8); d2 = but(dn, neck=(-13, d + 1, 0), head=(-14, d + 10, -5), mv_=mv(b, .02, -.02, 0)); up = but(s, chest=(0, -5, 0), neck=(10, -20 + NECK[b.name.replace('tentox', 'ox')] * .3, 0), head=(12, -17, 4), ear=-8); u2 = but(up, neck=(-9, -18, 0), head=(-16, -15, -4))
    p = seq(n, (0, s), (22, dn), (38, d2), (56, but(dn, neck_=(5, 0, 0))), (66, d2), (88, up), (108, u2), (124, u2), (150, s)); k = bump(n, 18, 26, 66, 76); sn = np.sin(np.arange(n) * 1.25) * k; q = alive(b, pose(), n, 2, 4, .5); return shift(p, neck=col(0, 1.2 * sn, 0), head=col(0, -1.8 * sn, 0), jaw=col(1.5 * np.abs(sn)), **{a: q[a] for a in ('mv', 'hip', 'chest', 'tail', 'ear')}), {}
@clip('idle3', True)
def _(b):   # shakes the coat from head to tail, weight from paw to paw
    n = 121; k = np.stack([bump(n, a, a + 6, a + 16, a + 26) for a in (44, 48, 53, 58)], 1); w = np.sin(np.arange(n) * 2 * np.pi / 4.6); p = alive(b, stand(b, neck=(0, 4 + NECK[b.name.replace('tentox', 'ox')] * .4, 0)), n, 3, 3, .9); g = np.sin(2 * np.pi * cyc(n)) * .05 * b.leg
    return shift(p, mv=col(0, g, 0), head=col(0, 12 * k[:, 0], 30 * w * k[:, 0]), neck=col(0, 10 * k[:, 0], 14 * w * k[:, 1]), chest=col(0, 0, 7 * np.roll(w, 1) * k[:, 2]), hip=col(0, 0, -6 * np.roll(w, 2) * k[:, 3]), tail=col(24 * np.roll(w, 2) * k[:, 3], 0), ear=col(18 * k[:, 0])), {}
@clip('ready', True)
def _(b): return alive(b, ready(b), 61, 4, 2, 1.1), {}
@clip('ready2', True)
def _(b):   # lies in wait: deeper, sways from side to side, eyes fixed
    n = 91; p = alive(b, ready(b, mv=mv(b, -.12, 0, -.21), chest=(0, 3, 0), hip=(0, 6, 0), jaw=8), n, 5, 3); s = np.sin(2 * np.pi * 2 * cyc(n)); return shift(p, mv=col(0, .055 * s * b.leg, -.01 * np.abs(s)), chest=col(5 * s, 0, 4 * s), hip=col(-5 * s, 0, 3 * s), neck=col(-7 * s, 0, 0), head=col(-3 * s, 0, 3 * s), tail=col(-14 * s, 0)), {}
@clip('ready3', True)
def _(b):   # snaps at the air twice, a growl through the whole body
    n = 97; p = alive(b, ready(b, ear=32), n, 6, 3); a = bump(n, 20, 25, 26, 34) + .8 * bump(n, 34, 38, 39, 48); j = bump(n, 19, 23, 24, 26) + bump(n, 33, 36, 37, 39); g = np.sin(np.arange(n) * 2.1) * bump(n, 56, 62, 78, 86); return shift(p, mv=col(.10 * a * b.leg, 0, .02 * a * b.leg), neck=col(6 * a, -7 * a, 0), head=col(4 * a, 3 * a + .7 * g, 1.5 * g), jaw=col(22 * j + 5 * np.abs(g))), {}
# ------------------------------------------------ attacks: start and end in the guard, the hit at about 41 %
def snap(n, a, hit, wide=26): j = bump(n, a, hit - 2.2, hit - 1., hit + .4); return col(wide * j)
@clip('attack', hit=13 / 33)
def _(b):   # bite and tear
    n = 34; r = ready(b); c = but(r, mv=mv(b, -.24, 0, -.22), hip=(0, 7, 0), chest=(0, 2, 0), neck=(0, 6 + NECK[b.name.replace('tentox', 'ox')], 0), head=(0, -4, 0), ear=36, jaw=8); F = ft(b, FL=(.46, .04, 0, 0, 4), FR=(.26, -.05, 0, 0, -6)); h = but(r, mv=mv(b, .30, 0, -.07), hip=(0, -5, 0), chest=(0, 5, 0), neck=(0, 13 + NECK[b.name.replace('tentox', 'ox')], 0), head=(0, 14, 0), jaw=3, ear=38, tail=(0, -24), **F)
    t1 = but(h, mv=mv(b, .20, .03, -.13), chest=(5, 9, 5), neck=(15, 18 + NECK[b.name.replace('tentox', 'ox')], 8), head=(26, 16, 26), jaw=6); t2 = but(h, mv=mv(b, .13, -.03, -.15), chest=(-6, 8, -5), hip=(4, 2, 0), neck=(-16, 17 + NECK[b.name.replace('tentox', 'ox')], -8), head=(-27, 15, -28), jaw=6); e = but(r, mv=mv(b, -.02, 0, -.14), neck_=(4, 0, 0), jaw=16)
    p = seq(n, (0, r), (8, c), (13, h), (17, t1), (21, t2), (27, e), (33, r)); p['FL'][:, 2] *= 0; p = hop(hop(hop(hop(p, 'FL', 8.5, 13, .16 * b.leg), 'FR', 9.5, 14, .14 * b.leg), 'FR', 22, 27, .07 * b.leg), 'FL', 25, 31, .07 * b.leg); return shift(p, jaw=snap(n, 7, 13)), {}
@clip('attack2', hit=13 / 33)
def _(b):   # throws the bone collar on the shoulder into the enemy
    if b.name in ('bear', 'ox', 'tentox'): return swipe(b)
    n = 34; r = ready(b); c = but(r, mv=mv(b, -.22, -.05, -.22), hip=(10, 5, -3), chest=(16, 4, -6), neck=(14, 12 + NECK[b.name.replace('tentox', 'ox')], 0), head=(6, 6, 0), ear=36); h = but(r, mv=mv(b, .34, .07, -.06), hip=(-6, -3, 6), chest=(-24, 6, 16), neck=(-34, 18 + NECK[b.name.replace('tentox', 'ox')], 0), head=(-26, 22, -10), jaw=4, ear=40, **ft(b, FL=(.48, .10, 0, 0, -6), FR=(.20, .0, 0, 0, -12))); s = but(h, mv=mv(b, .27, .06, -.13), chest_=(-3, 2, 3)); e = but(r, mv=mv(b, .0, .02, -.12), chest=(-6, 6, 3), neck_=(-6, 0, 0))
    p = seq(n, (0, r), (8, c), (13, h), (17, s), (26, e), (33, r)); return hop(hop(hop(hop(p, 'FL', 8, 12.6, .15 * b.leg), 'FR', 9.5, 14, .12 * b.leg), 'FR', 20, 25, .07 * b.leg), 'FL', 23, 30, .07 * b.leg), {}
def swipe(b):
    """the bear rises on the hind legs and strikes once with the right paw"""
    n = 44; H_ = 17; r = ready(b); c = but(r, mv=mv(b, -.20, 0, -.16), hip=(0, 2, 0), chest=(0, -4, 0), neck=(0, 0, 0)); F1 = ft(b, FL=(.05, .02, .20, 40), FR=(-.05, -.20, .52, 50)); u = but(r, mv=mv(b, -.34, 0, .24), hip=(-8, -38, 0), chest=(-22, -46, -6), neck=(-10, -26, 0), head=(0, -8, 0), jaw=30, fr=(1, 1, 0, 0), HL=ft(b, HL=(-.02, .06, 0, 0, 10))['HL'], HR=ft(b, HR=(.08, -.06, 0, 0, -10))['HR'], **F1); h = but(u, mv=mv(b, -.12, .02, .12), hip=(6, -28, 2), chest=(26, -30, 10), neck=(14, -14, 0), head=(8, 4, 0), jaw=34, FR=ft(b, FR=(.52, .16, .36, -10))['FR'], FL=ft(b, FL=(-.10, .06, .22, 50))['FL']); a = but(h, chest=(34, -20, 12), mv=mv(b, -.05, .03, .02), FR=ft(b, FR=(.30, .42, .10, 20))['FR'], jaw=20); d = but(r, mv=mv(b, .02, 0, -.16), chest=(6, 10, 0), neck=(4, 16, 0), jaw=16)
    p = seq(n, (0, r), (6, c), (13, u), (H_, h), (20, a), (28, d), (43, r)); return p, dict(hit=H_ / (n - 1))
@clip('attack3', hit=14 / 35)
def _(b):   # rises over the fallen prey, bites straight down and drags it back
    n = 36; r = ready(b); K = NECK[b.name.replace('tentox', 'ox')]; u = but(r, mv=mv(b, -.12, 0, .02), hip=(0, 2, 0), chest=(0, -13, 0), neck=(0, -14 + K, 0), head=(0, 2, 0), jaw=26, ear=34); h = but(r, mv=mv(b, .20, 0, -.22), hip=(0, 3, 0), chest=(0, 19, 0), neck=(0, 38 + K * .7, 0), head=(0, 46, 0), jaw=4, ear=40, **ft(b, FL=(.34, .07, 0, 0, 6), FR=(.10, -.07, 0, 0, -8))); g = but(h, mv=mv(b, -.04, .02, -.25), chest=(4, 15, 4), hip=(0, 6, 0), neck=(9, 36 + K * .7, 6), head=(12, 40, 18)); g2 = but(h, mv=mv(b, -.16, -.02, -.24), chest=(-4, 13, -4), hip=(0, 7, 0), neck=(-9, 32 + K * .7, -6), head=(-12, 36, -18)); e = but(r, neck_=(0, 6, 0), jaw=15)
    p = seq(n, (0, r), (9, u), (14, h), (19, g), (24, g2), (30, e), (35, r)); return shift(hop(hop(hop(hop(p, 'FL', 7, 13, .15 * b.leg), 'FR', 8, 13.5, .13 * b.leg), 'FR', 22, 27, .06 * b.leg), 'FL', 25, 31, .06 * b.leg), jaw=snap(n, 8, 14, 14)), {}
@clip('attack4', hit=19 / 45)
def _(b):   # leap: loads deep, all four paws leave the ground, lands with the whole weight on the forepaws; the bear rises and crashes down
    n = 46; r = ready(b); K = NECK[b.name.replace('tentox', 'ox')]; L = b.leg; c = but(r, mv=mv(b, -.22, 0, -.31), hip=(0, 9, 0), chest=(0, 3, 0), neck=(0, 2 + K, 0), head=(0, -8, 0), ear=38, jaw=8)
    if b.name in ('bear', 'ox', 'tentox'): u = but(r, mv=mv(b, -.32, 0, .27), hip=(0, -42, 0), chest=(0, -54, 0), neck=(0, -34, 0), head=(0, -14, 0), jaw=34, fr=(1, 1, 0, 0), **ft(b, FL=(.16, .06, .42, 30), FR=(.16, -.06, .42, 30))); h = but(r, mv=mv(b, .20, 0, -.17), hip=(0, -2, 0), chest=(0, 15, 0), neck=(0, 24, 0), head=(0, 20, 0), jaw=30, **ft(b, FL=(.34, .04, 0, 0, 5), FR=(.30, -.04, 0, 0, -5))); s = but(h, mv=mv(b, .16, 0, -.25), chest=(0, 18, 0), jaw=12); p = seq(n, (0, r), (6, but(c, mv=mv(b, -.2, 0, -.16))), (13, u), (15, but(u, mv_=mv(b, .02, 0, .0))), (19, h), (22, s), (32, but(r, jaw=16)), (45, r)); p = hop(hop(p, 'FR', 24, 29, .06 * L), 'FL', 27, 33, .06 * L); return p, {}
    up = but(r, mv=mv(b, .12, 0, .30), hip=(0, -17, 0), chest=(0, -20, 0), neck=(0, -10 + K, 0), head=(0, 0, 0), jaw=34, tail=(0, 20), **ft(b, FL=(.26, .03, .46, 60), FR=(.18, -.03, .40, 66), HL=(-.16, .03, .05, 46), HR=(-.10, -.03, .06, 46))); ov = but(up, mv=mv(b, .42, 0, .38), hip=(0, 3, 0), chest=(0, 0, 0), neck=(0, 8 + K, 0), head=(0, 12, 0), jaw=38, **ft(b, FL=(.66, .05, .34, 5), FR=(.58, -.05, .36, 8), HL=(-.05, .04, .30, 66), HR=(.02, -.04, .32, 66)))
    h = but(r, mv=mv(b, .44, 0, .04), hip=(0, 13, 0), chest=(0, 15, 0), neck=(0, 20 + K, 0), head=(0, 22, 0), jaw=4, ear=40, **ft(b, FL=(.60, .05, 0, 0, 5), FR=(.52, -.05, 0, 0, -5), HL=(.18, .05, .20, 50), HR=(.24, -.05, .18, 50))); s = but(h, mv=mv(b, .34, 0, -.25), hip=(0, 0, 0), chest=(0, 10, 0), neck_=(0, 6, 0), **ft(b, HL=(.16, .06, 0, 0, 6), HR=(.26, -.06, 0, 0, -6))); t1 = but(s, neck_=(12, 0, 6), head_=(18, 0, 22), mv_=mv(b, -.05, .02, .02)); t2 = but(s, neck_=(-12, 0, -6), head_=(-18, 0, -22), mv_=mv(b, -.1, -.02, .03))
    bk = but(r, mv=mv(b, .12, 0, -.02), hip=(0, 2, 0), chest=(0, -3, 0), **ft(b, FL=(.36, .05, .13, 50), FR=(.22, -.05, .12, 50), HL=(.02, .05, .05, 25), HR=(.14, -.05, .05, 25)))
    p = seq(n, (0, r), (8, c), (12, up), (16, ov), (19, h), (22, s), (26, t1), (30, t2), (35, bk), (40, but(r, mv_=mv(b, 0, 0, -.05))), (45, r), lead=.6)
    for f, (x0, x1, y0, y1) in dict(FL=(10, 19, 32, 39), FR=(10, 19, 32, 39), HL=(12, 22, 33, 40), HR=(12, 22, 33, 40)).items(): k = np.arange(n); air = ((k > x0) & (k < x1)) | ((k > y0) & (k < y1)); p[f][:, 2] = np.where(air, np.maximum(p[f][:, 2], .013), 0)
    return p, {}
# ------------------------------------------------ voice, prey
@clip('cast', hit=.42)
def _(b):   # short howl of command
    n = 50; r = ready(b); u = but(stand(b), mv=mv(b, -.08, 0, -.02), hip=(0, 0, 0), chest=(0, -11, 0), neck=(0, -34, 0), head=(0, -38, 0), jaw=30, ear=30, tail=(0, 8), FL=r['FL'], FR=r['FR'], HL=r['HL'], HR=r['HR']); d = but(r, mv=mv(b, -.02, 0, -.17), neck_=(0, 8, 0), head=(0, 14, 0), jaw=4); p = seq(n, (0, r), (8, d), (20, u), (34, but(u, neck_=(4, -3, 0), head_=(5, -4, 0))), (49, r)); w = np.sin(np.arange(n) * 1.9) * bump(n, 17, 21, 32, 38); return shift(p, jaw=col(4 * w), head=col(0, 1.6 * w, 0), chest=col(0, .7 * w, 0)), {}
@clip('victory', True)
def _(b):   # long howl, head back, breath, again
    n = 121; s = stand(b); K = dict(hyena=0, wolf=6, bear=14, ox=14)[b.name.replace('tentox', 'ox')]; u = but(s, mv=mv(b, -.09, 0, -.03), hip=(0, 1, 0), chest=(0, -13 - K * .3, 0), neck=(0, -42 + K, 0), head=(0, -52 + K, 0), jaw=24, ear=34, tail=(0, 16)); u2 = but(u, neck_=(7, -4, 0), head_=(9, -5, 3), jaw=30); m = but(s, neck=(0, 4, 0), head=(0, 8, 0), jaw=9); p = seq(n, (0, s), (10, but(m, mv_=mv(b, .02, 0, -.04))), (24, u), (46, u2), (60, m), (74, but(u, neck_=(-6, 2, 0), head_=(-8, 0, -3))), (98, but(u2, neck_=(-12, 0, 0), head_=(-15, 0, -5))), (120, s)); k = bump(n, 20, 26, 46, 54) + bump(n, 70, 76, 98, 106); w = np.sin(np.arange(n) * 2.0) * k; return shift(p, jaw=col(2.5 * w), head=col(0, 1. * w, 0), chest=col(0, .8 * np.sin(np.arange(n) * .35) * k, 0)), {}
@clip('victory2', True)
def _(b):   # eats: holds the prey with a paw, tears, lifts the head and swallows
    n = 121; r = stand(b); K = NECK[b.name.replace('tentox', 'ox')]; dn = but(r, mv=mv(b, .03, 0, -.20), hip=(0, 6, 0), chest=(0, 15, 0), neck=(0, 42 + K * .5, 0), head=(0, 50, 0), jaw=12, ear=20, **ft(b, FL=(.26, .03, 0, 0, 4), FR=(-.02, -.06, 0, 0, -8), HL=(-.08, .05, 0, 0, 6), HR=(.08, -.05, 0, 0, -6))); pl = but(dn, mv=mv(b, -.10, 0, -.17), chest=(0, 9, 0), neck_=(6, -10, 5), head=(10, 34, 16), jaw=3); p2 = but(dn, mv=mv(b, -.10, 0, -.17), chest=(0, 9, 0), neck_=(-6, -10, -5), head=(-11, 34, -16), jaw=3); up = but(dn, mv=mv(b, -.04, 0, -.10), chest=(0, 3, 0), neck=(8, 2 + K * .3, 0), head=(12, -8, 5), jaw=10)
    p = seq(n, (0, dn), (12, pl), (20, dn), (30, p2), (38, but(dn, neck_=(4, 0, 0))), (50, pl), (66, up), (84, but(up, neck_=(-14, 0, 0), head_=(-22, 2, -8))), (104, but(dn, neck_=(-3, -2, 0))), (120, dn)); k = bump(n, 62, 68, 82, 90); g = bump(n, 8, 12, 14, 18) + bump(n, 26, 30, 32, 36) + bump(n, 46, 50, 52, 56); w = np.sin(np.arange(n) * 2.4); return shift(p, jaw=col(7 * np.maximum(np.sin(np.arange(n) * .95), 0) * k), head=col(0, 0, 9 * w * g), neck=col(3 * w * g, 0, 0)), {}
# ------------------------------------------------ being hit
def recoil(n, f=2.6, z=.38): t = np.arange(n) / FPS; w = 2 * np.pi * f; x = np.exp(-z * w * t) * np.sin(w * np.sqrt(1 - z * z) * t); x = x * (1 - ramp(n, n - 5, n - 1)); return x / np.abs(x).max()
@clip('hit1')
def _(b): n = 13; r = recoil(n); return shift(hold(ready(b), n), mv=col(-.09 * r, .02 * r, -.05 * np.abs(r)) * b.leg, chest=col(-9 * r, -5 * r, -7 * r), neck=col(-16 * r, -6 * r, 0), head=col(-24 * r, 4 * r, -14 * r), jaw=col(16 * np.abs(r)), hip=col(4 * r, 0, 0), ear=col(12 * np.abs(r))), {}
@clip('hit2')
def _(b): n = 13; r = recoil(n); return shift(hold(ready(b), n), mv=col(-.05 * r, -.05 * r, -.07 * np.abs(r)) * b.leg, hip=col(-9 * r, 4 * r, 9 * r), chest=col(6 * r, 3 * r, 6 * r), neck=col(12 * r, 7 * r, 0), head=col(22 * r, 6 * r, 10 * r), jaw=col(12 * np.abs(r))), {}
@clip('hithard')
def _(b):   # knocked aside, stumbles, shakes the head, stands again
    n = 28; r = ready(b); a = but(r, mv=mv(b, -.20, -.10, -.09), chest=(-20, -12, -16), hip=(8, -2, -9), neck=(-28, -10, 0), head=(-40, -8, -26), jaw=30, ear=40); c = but(r, mv=mv(b, -.13, -.09, -.30), chest=(-8, 11, -8), hip=(3, 3, -5), neck=(-8, 26 + NECK[b.name.replace('tentox', 'ox')] * .5, 0), head=(-12, 30, -10), jaw=10, **ft(b, FL=(.02, .0, 0, 0, 0), FR=(-.12, -.22, 0, 0, -10))); p = seq(n, (0, r), (4, a), (11, c), (18, but(r, mv_=mv(b, -.02, -.02, -.04), neck_=(4, 6, 0))), (27, r), lead=.3); w = np.sin(np.arange(n) * 1.7) * bump(n, 10, 13, 16, 21); return shift(hop(hop(hop(p, 'FR', 3, 8, .10 * b.leg), 'FL', 6, 11, .08 * b.leg), 'FR', 17, 23, .06 * b.leg), head=col(14 * w, 0, 18 * w)), {}
def duck(b, s): n = 15; k = ramp(n, 0, 3) * (1 - ramp(n, 7, 14)); L = b.leg; return shift(hold(ready(b), n), mv=col(-.13 * k, s * .11 * k, -.17 * k) * L, chest=col(-s * 7 * k, 3 * k, -s * 11 * k), hip=col(s * 7 * k, 3 * k, -s * 6 * k), neck=col(-s * 10 * k, 10 * k, 0), head=col(-s * 6 * k, 2 * k, -s * 12 * k), ear=col(14 * k), jaw=col(12 * k))
@clip('block1')
def _(b): return duck(b, 1), {}     # ducks away under the blow, takes it on the collar
@clip('block2')
def _(b): return duck(b, -1), {}
# ------------------------------------------------ death
@clip('death', land=24 / FPS)
def _(b):   # struck in the flank, the legs give way and it falls on its right side
    n = 58; r = ready(b); m = b.m; z = -(.45 * m['hips'][1] + .55 * m['chest'][1]) / b.leg; w = m['girth'] * .80 / b.leg; a = but(r, mv=mv(b, -.06, .05, -.04), chest=(10, -9, -10), hip=(-5, 0, -6), neck=(18, -22, 0), head=(26, -26, -14), jaw=36, ear=40); k = but(r, mv=mv(b, .02, -.05, z * .34), chest=(6, 8, 20), hip=(-4, -6, 26), neck=(4, 14, 10), head=(4, 10, 16), jaw=18, fr=(.2, .5, .2, .6))
    LG = ft(b, FL=(.16, .02, .14, 22), FR=(-.10, .06, .10, 30), HL=(-.14, .02, .12, 20), HR=(.12, .06, .08, 24)); s = but(r, mv=mv(b, .06, -.26, z + w), chest=(5, 2, 82), hip=(-5, 0, 88), neck=(12, 4, 74), head=(18, 0, 72), jaw=16, ear=24, tail=(0, -8), fr=1, **LG); u = but(s, mv_=mv(b, 0, -.02, .05), head_=(-7, 0, -12), neck_=(-5, 0, -8), **ft(b, FL=(.24, .02, .04, 10), FR=(.0, .06, .02, 14), HL=(-.02, .02, .02, 10), HR=(.2, .06, .02, 10))); e = but(s, neck=(9, 6, 80), head=(12, 8, 78), jaw=11, chest=(4, 2, 84), hip=(-5, 0, 88), tail=(-14, -8), **ft(b, FL=(.20, -.30, .06, 24), HL=(-.06, -.34, .06, 20), FR=(-.10, .02, .06, 30), HR=(.14, .02, .04, 24))); p = seq(n, (0, r), (5, a), (14, k), (24, s), (28, u), (35, s), (46, e), (57, e), lead=.4); tw = np.sin(np.arange(n) * 1.4) * bump(n, 34, 37, 40, 46) * .03 * b.leg; return shift(p, HL=col(tw, 0, 0, 200 * tw, 0), FR=col(-tw, 0, 0, 0, 0)), {}
@clip('death2', land=16 / FPS)
def _(b):   # the forelegs fold in full run, the chest ploughs the ground, the hind end sinks after it; it stays on its belly, tipped to one side
    n = 54; r = ready(b); m = b.m; z = -(.45 * m['hips'][1] + .55 * m['chest'][1]) / b.leg; g = m['girth'] * 1.0 / b.leg
    a = but(r, mv=mv(b, .12, 0, -.20), chest=(0, 13, 3), hip=(0, 2, 0), neck=(0, 4, 0), head=(0, -8, 5), jaw=30, ear=38, fr=(.2, .2, 0, 0), **ft(b, FL=(-.05, .06, 0, 30), FR=(-.22, -.06, 0, 40)))
    c = but(r, mv=mv(b, .34, 0, z * .66), chest=(3, 15, 5), hip=(0, 19, 2), neck=(4, -4, 6), head=(6, -2, 8), jaw=24, fr=(.9, .9, 0, 0), **ft(b, FL=(-.34, .20, 0, 60), FR=(-.42, -.20, 0, 70), HL=(.02, .07, 0, 0, 8), HR=(.16, -.07, 0, 0, -8)))
    d = but(c, mv=mv(b, .46, 0, z + g * 1.1), chest=(6, 0, 8), hip=(-5, 6, 14), neck=(14, 9, 14), head=(24, 6, 22), jaw=16, fr=(1, 1, .6, .6), **ft(b, FL=(-.30, .26, 0, 50), FR=(-.44, -.22, 0, 66), HL=(.26, .30, 0, 10, 24), HR=(.30, -.22, 0, 14, -20)))
    e = but(d, mv=mv(b, .50, -.03, z + g), chest=(9, 1, 16), hip=(-10, 0, 34), neck=(24, 24, 30), head=(36, 12, 52), jaw=11, ear=16, fr=1, tail=(12, 26), **ft(b, FL=(.24, .40, 0, 10, 24), FR=(-.40, -.24, 0, 66), HL=(.30, .56, 0, 8, 44), HR=(.34, .10, 0, 14, -8)))
    if b.name in OX:   # the hind legs stay under the blanket
        for q in (d, e): q['HL'] = q['HL'] * [1, .3, 1, 1, .4]; q['HR'] = q['HR'] * [1, .5, 1, 1, .5]
    return seq(n, (0, r), (6, a), (14, c), (21, d), (25, but(d, mv_=mv(b, .02, 0, .03))), (36, e), (53, e), lead=.4), {}

# ------------------------------------------------ the great flood
@clip('awe', True)
def _(b):   # freezes, head high, ears up, tests the wind, then a whimper and one shift backwards
    n = 91; K = NECK[b.name.replace('tentox', 'ox')]; s = stand(b, mv=mv(b, -.05, 0, -.02), hip=(0, 3, 0), chest=(0, -7, 0), neck=(4, -30 + K, 0), head=(5, -27 + K * .5, 0), jaw=6, ear=-16, tail=(0, -16)); k = bump(n, 32, 46, 58, 78); w = np.sin(np.arange(n) * 1.7) * bump(n, 6, 10, 20, 26); return shift(alive(b, s, n, 41, 4, .7), mv=col(-.07 * k, 0, -.05 * k) * b.leg, neck=col(-6 * k, 5 * k, 0), head=col(-8 * k, 1.2 * w, 4 * k), jaw=col(3 * np.abs(w) + 8 * k), ear=col(34 * k)), {}
@clip('panic', True)
def _(b):   # flat out, ears back, tail tucked, throws one look back
    m = dict(hyena=13, wolf=13, bear=16, ox=16)[b.name.replace('tentox', 'ox')]; v = dict(hyena=5.8, wolf=6.8, bear=5.2, ox=5.2)[b.name.replace('tentox', 'ox')]; p, e = gallop_(b, v, m, low(b, mv=mv(b, 0, 0, -.07), neck=(0, 2, 0), head=(0, 4, 0)), P=8., F=(17., 11.), duty=(.21, .22), lift=(.36, .28)); p = {q: np.concatenate([x[:-1]] * 4 + [x[:1]]) for q, x in p.items()}; n = 4 * (m - 1) + 1; a = (m - 1) / 12.; k = bump(n, 12 * a, 18 * a, 26 * a, 35 * a); return shift(p, neck=col(-26 * k, 0, 0), head=col(-38 * k, -4 * k, -8 * k), ear=col(np.full(n, 20.)), jaw=col(np.full(n, 12.)), tail=col(np.zeros(n), -16.)), e
@clip('brace', True)
def _(b):   # presses itself flat to the ground, claws in, ears back, tail tucked, trembles
    n = 61; K = NECK[b.name.replace('tentox', 'ox')]; k = bump(n, 26, 32, 38, 46); t = lambda x, i: tremble(n, x, i); s = ready(b, mv=mv(b, -.12, 0, -.34), hip=(0, 2, 0), chest=(0, 6, 0), neck=(0, 22 + K, 0), head=(0, 2, 0), jaw=10, ear=44, tail=(0, -30)); return shift(alive(b, s, n, 43, 3, .4), mv=col(t(.005, 1), t(.006, 2), .02 * k) * b.leg, chest=col(0, t(.7, 3), t(.6, 4)), neck=col(0, -8 * k, 0), head=col(t(.8, 5), -5 * k, 0), jaw=col(8 * k)), {}
def loose(b, n, seed):
    """limp body in the water: the legs paddle and drift behind the turning trunk"""
    u = np.arange(n) / (n - 1) * 2 * np.pi; w = lambda a, i, k=1: a * np.sin(k * u + seed * 1.7 + i); p = hold(pose(neck=(0, NECK[b.name.replace('tentox', 'ox')] * .5, 0), jaw=26, ear=10, fr=1, **ft(b, FL=(.10, .10, .26, 40), FR=(-.05, -.10, .30, 44), HL=(-.05, .10, .24, 34), HR=(.12, -.10, .28, 36))), n); L = b.leg
    q = lambda i, h: col(w(.40, i) * L, w(.08, i + 1) * L, w(.16, i + 2) * L, w(22, i) * h, 0); return shift(p, FL=q(0, 1), FR=q(2.6, 1), HL=q(4.0, 1), HR=q(1.4, 1), hip=col(w(10, 1), w(15, 0), w(12, 2)), chest=col(w(10, 3.4), w(-13, 0), w(12, 3.4)), neck=col(w(24, 4), w(18, 1), 0), head=col(w(30, 5), w(16, 2), w(24, 1)), jaw=col(w(10, 0)), tail=col(w(34, 3), w(26, 4)))
@clip('swept', True)
def _(b): return loose(b, 61, 1), {}
@clip('swept2', True)
def _(b): return loose(b, 71, 2), {}


# ================================================ the musk ox: a grazing animal with a rider. Weight sits over the forelegs, the mouth stays shut, the back never tips more than about 20 degrees
OX = ('ox', 'tentox'); _ready, _low = ready, low
def ready(b, **k):
    if b.name not in OX: return _ready(b, **k)
    q = dict(mv=mv(b, -.03, 0, -.06), hip=(0, 1, 0), chest=(0, 4, 0), neck=(0, 5, 0), head=(0, 1, 0), jaw=0, ear=24, tail=(0, -6), **ft(b, FL=(.12, .03, 0, 0, 5), FR=(-.06, -.03, 0, 0, -6), HL=(-.12, .02, 0, 0, 6), HR=(.08, -.02, 0, 0, -6))); return pose(**{**q, **k})
def _oxclip(name, loop=False, **meta):
    old = C.get(name)
    def d(fn):
        C[name] = ((lambda b: fn(b) if b.name in OX or old is None else old[0](b)), loop, meta, None if old else OX); return fn
    return d
@_oxclip('run', True)
def _(b): return gallop_(b, 5.0, 18, low(b, neck=(0, 6, 0), head=(0, 6, 0)), 1, 4.5, (9., 6.), .055, (.33, .34), (.30, .22))
@_oxclip('run2', True)
def _(b): return gallop_(b, 5.2, 18, low(b, neck=(0, 8, 0), head=(0, 4, 0)), -1, 4.5, (9., 6.), .05, (.33, .34), (.30, .22))
@_oxclip('ready2', True)
def _(b):   # paws the ground twice with the right hoof, head low
    n = 91; p = alive(b, ready(b, neck=(0, 17, 0)), n, 5, 3); L = b.leg
    for a in (14, 34):
        q = np.clip((np.arange(n) - a) / 17., 0, 1); s = np.sin(np.pi * q); p = shift(p, FR=col(L * np.where(q < .5, .16 * np.sin(np.pi * q * 2), -.20 * np.sin(np.pi * (q * 2 - 1))), 0, L * .13 * np.maximum(np.sin(np.pi * np.clip(q * 1.9, 0, 1)), 0), 34 * s, 0), chest=col(0, 1.6 * s, -2.2 * s), neck=col(0, 3 * s, 0), mv=col(0, .02 * L * s, 0))
    k = bump(n, 60, 65, 70, 80); return shift(p, neck=col(0, -9 * k, 0), head=col(0, -14 * k, 0)), {}
@_oxclip('ready3', True)
def _(b):   # weaves the horns from side to side
    n = 97; p = alive(b, ready(b), n, 6, 3); s = np.sin(2 * np.pi * 2 * cyc(n)); c = np.sin(2 * np.pi * 4 * cyc(n)); return shift(p, neck=col(8 * s, 2 * c, 5 * s), head=col(7 * s, 0, 9 * s), chest=col(2.5 * s, 0, 1.5 * s), mv=col(0, .03 * s * b.leg, 0)), {}
@_oxclip('attack', hit=14 / 35)
def _(b):   # head butt: weight goes back, chin to the chest, the whole mass follows the brow plate
    n = 36; r = ready(b); c = but(r, mv=mv(b, -.17, 0, -.10), hip=(0, 4, 0), chest=(0, -3, 0), neck=(0, 6, 0), head=(0, 24, 0), ear=34); h = but(r, mv=mv(b, .27, 0, -.06), hip=(0, -3, 0), chest=(0, 8, 0), neck=(0, 24, 0), head=(0, 34, 0), ear=38, **ft(b, FL=(.40, .04, 0, 0, 4), FR=(.18, -.04, 0, 0, -5))); s = but(h, mv=mv(b, .20, 0, -.10), chest=(0, 10, 0), neck=(0, 19, 0), head=(0, 26, 0)); u = but(h, mv=mv(b, .14, 0, -.04), chest=(0, 0, 0), neck=(0, -4, 0), head=(0, -2, 0))
    p = seq(n, (0, r), (8, c), (14, h), (17, s), (22, u), (28, but(r, mv_=mv(b, .02, 0, 0))), (35, r)); return hop(hop(hop(hop(p, 'FL', 8.5, 13.6, .13 * b.leg), 'FR', 9.5, 14.5, .11 * b.leg), 'FR', 23, 28, .06 * b.leg), 'FL', 26, 33, .06 * b.leg), {}
def hook_(b, g):
    n = 38; r = ready(b); c = but(r, mv=mv(b, -.12, -.05 * g, -.11), hip=(3 * g, 2, 0), chest=(-7 * g, 5, -4 * g), neck=(-17 * g, 20, -8 * g), head=(-15 * g, 24, -16 * g), ear=34); h = but(r, mv=mv(b, .19, .06 * g, -.03), hip=(-3 * g, -1, 2 * g), chest=(9 * g, -3, 6 * g), neck=(22 * g, -2, 14 * g), head=(20 * g, 0, 30 * g), ear=38, **ft(b, FL=(.32, .04, 0, 0, 4), FR=(.14, -.04, 0, 0, -5))); o = but(h, mv=mv(b, .15, .07 * g, -.03), neck=(27 * g, -14, 12 * g), head=(26 * g, -14, 22 * g), chest=(11 * g, -5, 6 * g))
    p = seq(n, (0, r), (9, c), (15, h), (19, o), (28, but(r, neck_=(5 * g, 0, 0))), (37, r)); return hop(hop(hop(hop(p, 'FL', 9, 14.4, .11 * b.leg), 'FR', 10, 15.2, .10 * b.leg), 'FR', 23, 28, .06 * b.leg), 'FL', 26, 33, .06 * b.leg), {}
@_oxclip('attack2', hit=15 / 37)
def _(b): return hook_(b, 1)
@_oxclip('attack3', hit=15 / 37)
def _(b): return hook_(b, -1)
@_oxclip('attack4', hit=18 / 45)
def _(b):   # stamps: the forelegs leave the ground, the rider leans in, both hooves come down together
    n = 46; r = ready(b); L = b.leg; c = but(r, mv=mv(b, -.12, 0, -.14), hip=(0, 4, 0), chest=(0, 5, 0), neck=(0, 12, 0), head=(0, 14, 0)); u = but(r, mv=mv(b, -.16, 0, .06), hip=(0, -14, 0), chest=(0, -20, 0), neck=(0, -7, 0), head=(0, 8, 0), ear=36, **ft(b, FL=(.17, .02, .40, 38), FR=(.12, -.02, .34, 44))); h = but(r, mv=mv(b, .12, 0, -.11), hip=(0, -1, 0), chest=(0, 9, 0), neck=(0, 19, 0), head=(0, 20, 0), **ft(b, FL=(.30, .03, 0, 0, 5), FR=(.24, -.03, 0, 0, -5))); s = but(h, mv=mv(b, .10, 0, -.17), chest=(0, 11, 0))
    p = seq(n, (0, r), (6, c), (13, u), (15, but(u, mv_=mv(b, .02, 0, .01))), (18, h), (21, s), (32, r), (45, r)); return hop(hop(p, 'FR', 24, 29, .06 * L), 'FL', 27, 33, .06 * L), {}
@_oxclip('cast', hit=.42)
def _(b):   # one deep bellow, neck stretched forward
    n = 50; r = ready(b); u = but(r, mv=mv(b, .03, 0, -.01), chest=(0, -4, 0), neck=(0, -16, 0), head=(0, -30, 0), jaw=17, ear=12); d = but(r, neck_=(0, 6, 0), head_=(0, 8, 0)); p = seq(n, (0, r), (8, d), (20, u), (35, but(u, neck_=(4, 0, 0))), (49, r)); w = np.sin(np.arange(n) * 1.9) * bump(n, 17, 21, 32, 38); return shift(p, jaw=col(2 * w), head=col(0, .8 * w, 0)), {}
@_oxclip('victory', True)
def _(b):   # bellows to the left and to the right
    n = 121; s = stand(b); u = but(s, mv=mv(b, .02, 0, 0), chest=(0, -5, 0), neck=(9, -18, 0), head=(10, -30, 0), jaw=18, ear=10); m = but(s, neck=(0, 6, 0), head=(0, 10, 0), jaw=0); p = seq(n, (0, s), (12, m), (24, u), (44, but(u, neck_=(4, 0, 0))), (58, m), (72, but(u, neck=(-9, -18, 0), head=(-10, -30, 0))), (94, but(u, neck=(-13, -18, 0), head=(-12, -30, 0))), (108, m), (120, s)); k = bump(n, 20, 26, 44, 52) + bump(n, 68, 74, 94, 102); w = np.sin(np.arange(n) * 2.) * k; return shift(p, jaw=col(1.6 * w), head=col(0, .7 * w, 0)), {}
@_oxclip('victory2', True)
def _(b):   # throws the head up twice and stamps
    n = 121; s = stand(b); p = alive(b, s, n, 8, 3); L = b.leg; k = bump(n, 12, 20, 24, 36) + bump(n, 40, 48, 52, 64); d = bump(n, 4, 9, 11, 17) + bump(n, 32, 37, 39, 45); w = np.sin(np.arange(n) * 1.5) * bump(n, 14, 20, 26, 34); p = shift(p, neck=col(5 * w, 12 * d - 17 * k, 0), head=col(0, 12 * d - 22 * k, 6 * w), chest=col(0, 2 * d - 4 * k, 0)); return hop(hop(p, 'FR', 72, 82, .20 * L), 'FL', 90, 100, .20 * L), {}

def charge_(b, g):
    """ram ox: gathers far back with the chin on the chest, two driving steps, the whole weight goes into the brow plate, then the horns tear upwards"""
    n = 42; r = ready(b); L = b.leg
    c = but(r, mv=mv(b, -.30, -.02 * g, -.17), hip=(0, 5, 0), chest=(-3 * g, 4, 0), neck=(-4 * g, 16, 0), head=(-3 * g, 30, -4 * g), ear=36, **ft(b, HL=(-.16, .02, 0, 0, 6), HR=(-.10, -.02, 0, 0, -6)))
    h = but(r, mv=mv(b, .46, 0, -.09), hip=(0, -4, 0), chest=(0, 10, 0), neck=(0, 31, 0), head=(0, 37, 0), ear=40, **ft(b, FL=(.66, .05, 0, 0, 4), FR=(.44, -.05, 0, 0, -5), HL=(.10, .03, 0, 0, 6), HR=(.26, -.03, 0, 0, -6)))
    s = but(h, mv=mv(b, .42, 0, -.15), chest=(0, 13, 0), neck=(0, 25, 0), head=(0, 27, 0)); u = but(h, mv=mv(b, .40, .02 * g, -.03), chest=(3 * g, -8, 3 * g), neck=(7 * g, -16, 5 * g), head=(6 * g, -14, 9 * g))
    p = seq(n, (0, r), (10, c), (16.5, h), (19, s), (25, u), (30, but(u, neck_=(0, 9, 0), head_=(0, 8, 0), mv_=mv(b, -.10, 0, 0))), (41, r))
    for f, a, e, k in (('HR', 9.5, 14, .12), ('FL', 10.5, 16, .17), ('HL', 12, 16.5, .11), ('FR', 11.5, 17, .15), ('HL', 27, 33, .07), ('FL', 28.5, 35, .08), ('HR', 31, 37, .07), ('FR', 33, 39.5, .08)): p = hop(p, f, a, e, k * L)
    return p, {}
@_oxclip('attack', hit=16.5 / 41)
def _(b): return charge_(b, 1)
@_oxclip('attack3', hit=16.5 / 41)
def _(b): return charge_(b, -1)

if __name__ == '__main__':
    G = np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0.]]); os.makedirs(D + '/out', exist_ok=True)
    for an in [x for x in sys.argv[1:] if x in SPECIES] or SPECIES:
        b = Beast(an); v, f, J, Wt, c = doll.build(b); b.vol = (v[::3], J[::3], Wt[::3]); cloth = np.isin(J[::3, 0], [I(x) for x in ('flapL', 'flapR', 'sailA', 'sailB', 'tail1', 'tail2')]); horn = cloth | np.isin(J[::3, 0], [I(x) for x in ('bladeL', 'bladeR', 'toesFL', 'toesFR', 'toesHL', 'toesHR', 'armL', 'armR')]); js = dict(fps=FPS, joints=NB, names=NAMES, clips=[]); data = []; at = 0
        want = [x for x in sys.argv[1:] if x not in SPECIES] or list(C)
        for name in C:
            fn, loop, meta, only = C[name]
            if name not in want or only and an not in only: continue
            p, e = fn(b); e = {**meta, **e}; dead = name.startswith('death'); M = b.solve(p, loop, e.get('speed', 0), name, dead); assert np.isfinite(M).all(), name; M = tumble(M, name, 1., I('spine'), b.h('spine')) if name.startswith('swept') else M; z = b.low(M); lo = z[:, ~cloth].min(1); lb = z[:, ~horn].min(1) + .02
            if dead: k = ramp(len(M), e['land'] * FPS - 5, e['land'] * FPS + 3); M[..., 2, 3] -= smooth(np.where(lb < 0, lb, lb * k), .8, False)[:, None]   # a dead body lies on the ground, neither in it nor above it
            r = np.degrees(Ro.from_matrix((np.swapaxes(M[:-1, ..., :3], 2, 3) @ M[1:, ..., :3]).reshape(-1, 3, 3)).magnitude()).reshape(len(M) - 1, NB); k = r.max(0); fast = [f'{NAMES[i]} {k[i]:.0f}@{r[:, i].argmax()}' for i in np.argsort(-k)[:3] if k[i] > 38]; q = b.info
            print(f"{an} {name:8s} {len(M):3d} v {e.get('speed', 0):.2f} short on ground {q['short']:.1f} cm, in air {q.get('air', 0):.1f}, heel {q['tilt']:.0f} deg, trunk sinks {q['drop']:.1f} cm, lowest {lo.min() * 100:+.1f}..{lo.max() * 100:+.1f} cm {fast}")
            data.append(np.concatenate([G @ M[..., :3] @ G.T, (M[..., 3] @ G.T)[..., None]], -1).astype('<f4')); js['clips'].append(dict(name=name, start=at, frames=len(M), loop=loop, **{k: round(float(v), 4) for k, v in e.items()})); at += len(M)
        np.concatenate(data).tofile(f'{D}/out/{an}.bin'); json.dump(js, open(f'{D}/out/{an}.json', 'w'), indent=1); print(an, at, 'pictures', round(at / FPS, 1), 's')
