"""All movements of the knight.  python knight.py [clip ...] -> out/knight.json + .bin
Horse first: weight, hooves, neck; the rider answers with the seat; the lance comes last. Attack: 45 pictures = 1.45 s, the hit at picture 17 (0.58 s)."""
from kmotion import *; from beast import gait, foot, cyc, W, ft, mv, alive, recoil
b = HORSE; L = b.leg; C = {}; HIT = 17; LEN = 45
def clip(name, loop=False, **meta):
    def d(fn): C[name] = (fn, loop, meta); return fn
    return d
def hstand(**k): q = dict(mv=mv(b, 0, 0, -.012), neck=(0, 6, 0), head=(0, 4, 0), tail=(0, -36), **ft(b, FL=(.03, 0, 0, 0, 2), FR=(-.05, 0, 0, 0, -2), HL=(-.08, 0, 0, 0, 3), HR=(.06, 0, 0, 0, -3))); return pose(**{**q, **k})
def hready(**k): q = dict(mv=mv(b, -.03, 0, -.055), hip=(0, 2, 0), chest=(0, 1, 0), neck=(0, -3, 0), head=(0, 14, 0), jaw=5, ear=16, tail=(0, -26), **ft(b, FL=(.10, .02, 0, 0, 3), FR=(-.07, -.02, 0, 0, -4), HL=(-.14, .03, 0, 0, 5), HR=(.10, -.03, 0, 0, -5))); return pose(**{**q, **k})
UPR = rp()                                                              # lance upright, butt at the thigh
LOWR = rp(seat=(.0, 0, 0), hip=(0, 4, 0), chest=(-12, 13, 0), head=(4, 8, 0), gR=(.13, -.36, -.24), eR=(-1, -.55, -.2), la=(5, 10), st=.25)      # lance lowered along the horse's neck
RUNR = rp(LOWR, chest=(-10, 24, 0), hip=(0, 9, 0), head=(2, 4, 0), la=(5, -12), gR=(.16, -.36, -.20), st=.8)
def rlive(p, n, seed, a=1., br=2):
    t = cyc(n) * 2 * np.pi; q = lambda x, k, f=(1, 2, 3): noise(n, x * a, seed * 31 + k, f); s = np.sin(br * t); o = rhold(p, n) if p['seat'].ndim == 1 else dict(p); return shift(o, chest=col(q(1.6, 1), q(.7, 2) - .8 * s, q(.8, 3)), head=col(q(5, 4, (1, 2)), q(1.8, 5), q(1.2, 6)), gR=col(q(.008, 7), 0, q(.008, 8) + .006 * s), la=col(q(1.4, 9), q(1.1, 10)), hip=col(q(.8, 11), 0, q(.8, 12)))
def rgait(p, n, sway, nod, k=2, ph=0.): return shift(rhold(p, n), seat=col(.012 * nod * W(n, k, ph + .2), 0, 0), hip=col(0, 2.2 * nod * W(n, k, ph), 1.2 * sway * W(n, 1, .3)), chest=col(1.6 * sway * W(n, 1, .0), 1.8 * nod * W(n, k, ph + .15), -1.2 * sway * W(n, 1, .3)), head=col(0, -1.0 * nod * W(n, k, ph + .15), 0), gR=col(0, 0, .010 * nod * W(n, k, ph + .3)), la=col(0, 1.6 * nod * W(n, k, ph + .35)))
# ------------------------------------------------ gaits
def walk_(v, n, base, sway=1.):
    p = gait(b, n, v, (.25, .75, 0, .5), (.63, .64), (.13, .11), base, x0=(.10, .16), te=(16, 18), ta=(66, 34)); return shift(p, mv=col(0, .014 * sway * W(n, 1, .58), .010 * W(n, 2, .10)), hip=col(2.2 * W(n, 1, .93), .7 * W(n, 2, .2), 2.6 * W(n, 1, .33)), chest=col(-2.0 * W(n, 1, .93), -.6 * W(n, 2, .35), -2.0 * W(n, 1, .08)), neck=col(1.5 * W(n, 1, .3), 5.0 * W(n, 2, .18), 0), head=col(1. * W(n, 1, .35), 2.4 * W(n, 2, .25), 0), tail=col(8 * W(n, 1, .1), 2 * W(n, 2)), ear=col(5 * W(n, 1, .4))), dict(speed=v)
@clip('walk', True)
def _(): n = 33; return *walk_(1.45, n, hstand(mv=mv(b, 0, 0, -.045), neck=(0, 8, 0))), rgait(UPR, n, 1.3, .8)
@clip('walk2', True)
def _(): n = 36; return *walk_(1.30, n, hstand(mv=mv(b, 0, 0, -.045), neck=(0, 2, 0), head=(0, 12, 0)), 1.2), rgait(rp(LOWR, la=(4, -38), gR=(.2, -.37, -.2), chest=(-6, 6, 0), st=0), n, 1.5, .9, ph=.1)
def canter(v, n, base, lead=1, P=5., F=(6., 3.), up=.060, duty=(.36, .37), lift=(.36, .26), ta=(92, 58), td=(.62, .32, 0, .27)):
    """three beats and a moment in the air: outer hind leg, then the pair across, then the leading fore leg; the horse rocks, the neck nods"""
    td = np.array(td); td = td if lead > 0 else td[[1, 0, 3, 2]]; p = gait(b, n, v, td, duty, lift, base, x0=(.13, .16), narrow=.03, te=(24, 30), ta=ta); f = W(n, 1, .95); pt = -P * W(n, 1, .30); s = lead; return shift(p, mv=col(.03 * W(n, 1, .28), 0, up * W(n, 1, .95) + .012 * W(n, 2, .92)) * L, hip=col(2 * s * W(n, 1, .15), pt - F[0] * f, 2 * s * W(n, 1, .05)), chest=col(-1.5 * s * W(n, 1, .5), pt + F[1] * f, -2 * s * W(n, 1, .5)), neck=col(0, .4 * pt + 7 * W(n, 1, .60), 0), head=col(0, .3 * pt + 3.5 * W(n, 1, .66), s * W(n, 1, .4)), tail=col(4 * W(n, 1, .2), 36 + 6 * W(n, 1, .2)), ear=col(14), jaw=col(5 + 3 * W(n, 1, .6))), dict(speed=v)
@clip('run', True)
def _(): n = 18; return *canter(5.0, n, hstand(mv=mv(b, 0, 0, -.06), neck=(0, 14, 0), head=(0, -2, 0))), rgait(RUNR, n, .8, 1.6, 1, .55)
@clip('run2', True)
def _(): n = 19; return *canter(4.8, n, hstand(mv=mv(b, 0, 0, -.06), neck=(0, 9, 0), head=(0, 6, 0)), -1), rgait(rp(RUNR, la=(8, -44), gR=(.24, -.37, -.14), chest=(-6, 20, 0)), n, .8, 1.6, 1, .55)
# ------------------------------------------------ standing
@clip('idle', True)
def _(): n = 121; return alive(b, hstand(), n, 1, 3, .7), {}, rlive(UPR, n, 1, 1., 3)
@clip('idle2', True)
def _():   # the horse nods and snorts, scrapes with a hoof; the rider pats its neck
    n = 151; s = hstand(); p = seq(n, (0, s), (18, but(s, neck_=(4, 14, 0), head_=(5, 6, 0))), (26, but(s, neck_=(2, -8, 0), head_=(4, 10, 0))), (34, but(s, neck_=(0, 10, 0))), (50, but(s, mv_=mv(b, -.02, -.02, 0))), (96, but(s, neck_=(-7, 4, 0), head_=(-9, 2, 0))), (128, but(s, neck_=(-3, 2, 0))), (150, s)); t = np.arange(n)
    for a in (54, 70): p = hop(p, 'FL', a, a + 14, .20 * L, 60); p['FL'][:, 0] += .14 * L * np.sin(np.pi * 2 * np.clip((t - a) / 14, 0, 1))
    q = alive(b, pose(), n, 2, 4, .6); p = shift(p, **{a: q[a] for a in ('mv', 'hip', 'chest', 'tail', 'ear')}); k = bump(n, 92, 104, 126, 138); pat = np.maximum(np.sin((t - 104) * 2 * np.pi / 8), 0) * bump(n, 102, 105, 122, 126); m = rp(UPR, chest=(-6, 16, 4), head=(8, 22, 0), rl=0, gL=(.52, .18, -.14), seat=(.03, 0, 0)); r_ = rseq(n, (0, UPR), (92, UPR), (105, m), (125, m), (138, UPR), (150, UPR)); r_ = shift(r_, gL=col(0, 0, .05 * pat)); return p, {}, rlive(r_, n, 2, .8, 4)
@clip('idle3', True)
def _():   # weight changes, tail beats, ears turn; the rider looks left and right and settles the lance
    n = 121; g = np.sin(2 * np.pi * cyc(n)); p = shift(alive(b, hstand(neck=(0, 10, 0)), n, 3, 3, .8), mv=col(0, .03 * g, 0), hip=col(0, 0, 2.5 * g), tail=col(22 * np.sin(np.arange(n) * .42) * bump(n, 50, 60, 80, 92), 0), neck=col(-6 * bump(n, 20, 34, 54, 70) + 5 * bump(n, 74, 86, 98, 114), 0, 0), head=col(-8 * bump(n, 20, 34, 54, 70) + 6 * bump(n, 74, 86, 98, 114), 0, 0)); r_ = rseq(n, (0, UPR), (22, rp(UPR, head_=(32, 0, 0), chest_=(9, 0, 0))), (44, rp(UPR, head_=(30, 2, 0), chest_=(8, 0, 0))), (66, rp(UPR, head_=(-34, 0, 0), chest_=(-9, 0, 0), gR_=(0, 0, .05))), (72, rp(UPR, head_=(-34, 0, 0), chest_=(-9, 0, 0), gR_=(0, 0, -.02))), (92, rp(UPR, head_=(-26, 0, 0))), (120, UPR)); return p, {}, rlive(r_, n, 3, .7, 3)
@clip('ready', True)
def _(): n = 81; return alive(b, hready(), n, 4, 3, 1.), {}, rlive(LOWR, n, 4, 1.1, 3)
@clip('ready2', True)
def _():   # the horse dances on the spot, trotting in place
    n = 65; s = hready(neck=(0, -8, 0), head=(0, 20, 0)); p = alive(b, s, n, 5, 2, .8); k = 4; ph = cyc(n) * k
    for f, o in (('FL', 0), ('HR', 0), ('FR', .5), ('HL', .5)): u = (ph + o) % 1; h_ = np.where(u < .5, np.maximum(np.sin(np.pi * u / .5), 0) ** 1.3, 0); p[f] = p[f] + col(0, 0, (.15 if f[0] == 'F' else .09) * L * h_, (58 if f[0] == 'F' else 26) * h_, 0)
    q = np.sin(2 * np.pi * cyc(n)); p = shift(p, mv=col(0, .04 * q, .016 * np.cos(4 * np.pi * ph + .6)), hip=col(5 * q, 0, 0), chest=col(-3 * q, 0, 0), tail=col(12 * q, 0)); return p, {}, shift(rlive(LOWR, n, 5, .8, 2), chest=col(-4 * q, 0, 0), la=col(4 * q, 0))
@clip('ready3', True)
def _():   # throws the head up twice against the reins
    n = 97; k = bump(n, 18, 23, 25, 33) + .8 * bump(n, 34, 38, 40, 50); p = shift(alive(b, hready(), n, 6, 3), neck=col(7 * k, -13 * k, 0), head=col(9 * k, 16 * k, 5 * k), mv=col(-.025 * k, 0, .012 * k), chest=col(0, -2 * k, 0), jaw=col(14 * k), ear=col(10 * k)); return p, {}, shift(rlive(LOWR, n, 6, 1., 3), chest=col(0, -7 * k, 0), seat=col(-.015 * k, 0, 0), la=col(0, -6 * k))
# ------------------------------------------------ attacks
def steps(p, a=.16, q=(8, 17, 24, 34)):
    """the forelegs step out with the thrust and come back"""
    for f, d in (('FL', 0), ('FR', 1.5)): p = hop(hop(p, f, q[0] + d, q[1] - 1.5 + d, a * L, 66), f, q[2] + d, q[3] + d, .10 * L, 50)
    return p
FWD = lambda x=.24, y=0: ft(b, FL=(.10 + x, .02 + y, 0, 0, 3), FR=(-.07 + x, -.02 + y, 0, 0, -4))
@clip('attack', hit=HIT / (LEN - 1))
def _():   # thrust along the horse's neck, the whole weight of the horse behind it
    n = LEN; r_ = hready(); c = but(r_, mv=mv(b, -.15, 0, -.10), hip=(0, 6, 0), chest=(0, -2, 0), neck=(0, -10, 0), head=(0, 18, 0), ear=26); h = but(r_, mv=mv(b, .20, 0, -.05), hip=(0, -2, 0), chest=(0, 3, 0), neck=(0, 12, 0), head=(0, 2, 0), jaw=12, ear=34, **FWD()); p = steps(seq(n, (0, r_), (8, c), (HIT, h), (22, but(h, mv_=mv(b, -.03, 0, -.02))), (35, but(r_, mv_=mv(b, -.01, 0, 0))), (n - 1, r_)))
    a = rp(LOWR, chest=(-30, 6, -3), hip=(-6, 0, 0), head=(12, 6, 0), gR=(-.10, -.40, -.17), eR=(-1, -.8, .1), la=(9, 12), st=.4); s = rp(LOWR, chest=(26, 30, 4), hip=(6, 10, 0), head=(-6, 4, 0), gR=(.50, -.26, -.04), eR=(-.4, -1, -.4), la=(3, 19), st=1, seat=(.05, 0, 0)); return p, {}, rseq(n, (0, LOWR), (9, a), (12, a), (HIT, s), (20, rp(s, gR_=(-.02, 0, -.01))), (29, rp(LOWR, chest_=(-6, -2, 0), gR_=(-.05, 0, .03))), (n - 1, LOWR))
@clip('attack2', hit=HIT / (LEN - 1))
def _():   # lance raised over the shoulder, stab down beside the horse
    n = LEN; r_ = hready(); c = but(r_, mv=mv(b, -.08, .03, -.04), chest=(5, -3, 0), neck=(10, -8, 0), head=(12, 14, 0), ear=24); h = but(r_, mv=mv(b, .09, -.03, -.10), chest=(-4, 3, 3), hip=(3, 0, 2), neck=(14, 4, 0), head=(16, 10, 0), ear=32, **FWD(.13)); p = steps(seq(n, (0, r_), (8, c), (HIT, h), (22, h), (35, r_), (n - 1, r_)), .12)
    a = rp(LOWR, chest=(-34, -10, -8), hip=(-8, -4, 0), head=(-10, 14, 0), gR=(.02, -.46, .52), eR=(-.5, -1, .25), la=(-10, 30), st=1); s = rp(LOWR, chest=(12, 33, 14), hip=(0, 8, 4), head=(-14, 26, 0), gR=(.44, -.42, .02), eR=(-.3, -1, .2), la=(-13, 44), st=.7, seat=(.03, -.02, 0)); return p, {}, rseq(n, (0, LOWR), (10, a), (13, rp(a, gR_=(.0, 0, .02))), (HIT, s), (21, rp(s, gR_=(-.02, 0, -.02))), (31, rp(LOWR, la=(-2, -14), gR_=(.03, -.02, .10))), (n - 1, LOWR))
@clip('attack3', hit=HIT / (LEN - 1))
def _():   # across the neck to the left side
    n = LEN; r_ = hready(); c = but(r_, mv=mv(b, -.08, -.03, -.05), chest=(-5, -2, 0), neck=(-14, -2, 0), head=(-18, 14, 0), ear=24); h = but(r_, mv=mv(b, .10, .04, -.07), chest=(5, 3, -2), hip=(-3, 0, -2), neck=(-22, 8, 0), head=(-26, 14, 0), ear=32, **FWD(.14, .02)); p = steps(seq(n, (0, r_), (8, c), (HIT, h), (22, h), (35, r_), (n - 1, r_)), .12)
    a = rp(LOWR, chest=(-16, 2, 0), head=(26, 8, 0), gR=(.12, -.40, .34), eR=(-.5, -1, .1), la=(26, 4), st=.8); s = rp(LOWR, chest=(40, 24, -8), hip=(8, 6, 0), head=(14, 20, 0), gR=(.42, -.02, .16), eR=(-.1, -1, .15), la=(30, 30), st=.8, seat=(.02, .02, 0)); return p, {}, rseq(n, (0, LOWR), (10, a), (12, rp(a, gR_=(-.05, -.02, .02))), (HIT, s), (21, rp(s, gR_=(-.03, 0, 0))), (31, rp(LOWR, la=(12, -12), gR_=(.05, .02, .22))), (n - 1, LOWR))
@clip('attack4', hit=HIT / (LEN - 1))
def _():   # the horse rears, both hooves strike and the lance comes down with them
    n = LEN; r_ = hready(); c = but(r_, mv=mv(b, -.12, 0, -.12), hip=(0, 7, 0), chest=(0, 1, 0), neck=(0, -6, 0), head=(0, 16, 0), ear=30); H4 = ft(b, HL=(.02, .03, 0, 0, 5), HR=(.10, -.03, 0, 0, -5)); u = but(r_, mv=mv(b, -.13, 0, .20), hip=(0, -31, 0), chest=(0, -33, 0), neck=(0, -16, 0), head=(0, 8, 0), jaw=22, ear=40, tail=(0, -6), fr=(1, 1, 0, 0), **{**H4, **ft(b, FL=(.06, .02, .38, 92), FR=(-.02, -.02, .28, 104))}); u2 = but(u, mv_=mv(b, .07, 0, -.05), hip_=(0, 9, 0), chest_=(0, 11, 0), **ft(b, FL=(.34, .02, .40, 38), FR=(.16, -.02, .34, 70))); h = but(r_, mv=mv(b, .13, 0, -.08), hip=(0, 0, 0), chest=(0, 5, 0), neck=(0, 14, 0), head=(0, 6, 0), jaw=12, ear=36, **{**H4, **FWD(.20)}); p = seq(n, (0, r_), (4, c), (11, u), (13.5, u2), (HIT, h), (20, but(h, mv_=mv(b, .0, 0, -.05))), (34, r_), (n - 1, r_), lead=.4); k = np.arange(n)
    for f, d in (('FL', 0), ('FR', 1.5)): p[f][k >= HIT, 2] = 0; p[f][k >= HIT, 3] = 0; p = hop(p, f, 23 + d, 33 + d, .10 * L, 50)
    for f, d in (('HL', 0), ('HR', 2)): p[f][:, 2] = 0; p[f][:, 3] = 0; p = hop(p, f, 27 + d, 35 + d, .05 * L, 20)
    a = rp(LOWR, chest=(-16, 22, -4), hip=(0, 10, 0), head=(0, 18, 0), gR=(.10, -.44, .40), eR=(-.5, -1, .2), la=(-4, 14), st=.8, seat=(.04, 0, 0)); s = rp(LOWR, chest=(14, 34, 6), hip=(0, 10, 0), head=(-6, 20, 0), gR=(.48, -.34, .04), eR=(-.3, -1, .1), la=(-3, 34), st=.6, seat=(.03, 0, 0)); return p, {}, rseq(n, (0, LOWR), (10, a), (13, a), (HIT, s), (21, rp(s, gR_=(-.03, 0, -.02))), (32, rp(LOWR, la=(2, -8), gR_=(.02, 0, .06))), (n - 1, LOWR))
@clip('attack5', hit=HIT / (LEN - 1))
def _():   # swings the shaft in a wide arc from the right to the left
    n = LEN; r_ = hready(); c = but(r_, mv=mv(b, -.06, .04, -.05), hip=(4, 0, -2), chest=(6, 0, -3), neck=(12, -4, 0), head=(10, 14, 0), ear=24); h = but(r_, mv=mv(b, .08, -.02, -.08), hip=(-4, 0, 2), chest=(-3, 2, 3), neck=(10, 12, 0), head=(8, 12, 0), ear=34, **FWD(.12)); p = steps(seq(n, (0, r_), (8, c), (HIT, h), (23, but(h, neck_=(-14, 0, 0), chest_=(6, 0, 0))), (35, r_), (n - 1, r_)), .12)
    a = rp(LOWR, chest=(-44, 4, -6), hip=(-10, 0, 0), head=(-14, 10, 0), gR=(-.06, -.52, .16), eR=(-.6, -1, 0), la=(-88, 0), st=.8); s = rp(LOWR, chest=(6, 18, 8), head=(-8, 14, 0), gR=(.40, -.44, -.02), eR=(-.4, -1, -.2), la=(-12, 13), st=.8); e = rp(s, chest=(36, 16, -4), hip=(8, 0, 0), head=(14, 14, 0), gR=(.44, -.06, .20), eR=(0, -1, .1), la=(36, 6)); return p, {}, rseq(n, (0, LOWR), (10, a), (12, a), (HIT, s), (22, e), (32, rp(LOWR, la=(16, -14), gR_=(.07, .04, .22))), (n - 1, LOWR))
# ------------------------------------------------ being hit
def jolt(n, x, y, seed=1): q = recoil(n); return shift(hold(hready(), n), mv=col(-.05 * x * q, .03 * y * q, -.03 * np.abs(q)), chest=col(4 * y * q, -3 * x * q, -3 * y * q), hip=col(-3 * y * q, 0, 2 * y * q), neck=col(9 * y * q, -9 * np.abs(q), 0), head=col(13 * y * q, 5 * q, 6 * y * q), jaw=col(14 * np.abs(q)), ear=col(14 * np.abs(q))), {}, shift(rhold(LOWR, n), chest=col(14 * y * q, -15 * x * q, 9 * y * q), head=col(10 * y * q, -13 * x * q, 7 * y * q), seat=col(-.02 * q, 0, 0), gR=col(-.05 * q, 0, .02 * q), la=col(-7 * y * q, -8 * q))
@clip('hit1')
def _(): return jolt(13, 1, -1)
@clip('hit2')
def _(): return jolt(13, .8, 1)
@clip('hithard')
def _():   # the horse is thrown aside and catches itself, the rider nearly loses the saddle
    n = 30; r_ = hready(); a = but(r_, mv=mv(b, -.10, -.09, -.05), chest=(-9, -9, -8), hip=(5, -3, -5), neck=(-14, -20, 0), head=(-20, 10, -14), jaw=28, ear=40); c = but(r_, mv=mv(b, -.08, -.10, -.15), chest=(-4, 7, -4), neck=(-6, 14, 0), head=(-8, 14, -6), jaw=10, **ft(b, FL=(.04, -.06, 0, 0, 0), FR=(-.09, -.20, 0, 0, -8), HR=(.08, -.14, 0, 0, -8))); p = seq(n, (0, r_), (5, a), (12, c), (20, but(r_, mv_=mv(b, -.02, -.03, -.03))), (n - 1, r_), lead=.3); p = hop(hop(hop(hop(p, 'FR', 3, 9, .18 * L, 60), 'HR', 4, 10, .10 * L, 30), 'FL', 7, 12, .10 * L), 'FR', 18, 26, .08 * L); p = hop(p, 'HR', 19, 27, .06 * L, 24)
    x = rp(LOWR, chest=(-26, -22, -20), hip=(-4, -8, -6), head=(-22, -20, -16), gR=(.10, -.56, .06), eR=(-.4, -1, .1), la=(-22, -34), seat=(-.03, -.05, 0), rl=.4, gL=(.42, .34, .24)); y = rp(LOWR, chest=(-6, 26, -10), head=(-4, 28, 0), gR=(.24, -.42, -.12), la=(-4, 2), seat=(.02, -.03, 0)); return p, {}, rseq(n, (0, LOWR), (5, x), (8, x), (15, y), (23, rp(LOWR, chest_=(0, 4, 0))), (n - 1, LOWR))
def guard(s): n = 15; k = ramp(n, 0, 3) * (1 - ramp(n, 7, 14)); f = rp(LOWR, chest=(8 if s > 0 else -26, 4, -8 * s), head=(10 * s, 10, 0), gR=(.34, -.16 if s > 0 else -.46, .10), eR=(-.2, -1, -.2), la=(66 if s > 0 else -34, -50), st=.4); a, c = rhold(LOWR, n), rhold(f, n); return shift(hold(hready(), n), mv=col(-.04 * k, -.03 * s * k, -.05 * k), neck=col(-8 * s * k, -8 * k, 0), head=col(-6 * s * k, 6 * k, 0), chest=col(-3 * s * k, 0, -2 * s * k), ear=col(14 * k)), {}, {q: a[q] * (1 - k)[:, None] + c[q] * k[:, None] for q in a}
@clip('block1')
def _(): return guard(1)
@clip('block2')
def _(): return guard(-1)
# ------------------------------------------------ death
def topple(t=(5, 14, 24), n=62, reart=0):
    r_ = hready(); m = b.m; z = -(.45 * m['hips'][1] + .55 * m['chest'][1]); w = m['girth'] * .86; a = but(r_, mv=mv(b, -.05, .05, -.05), chest=(6, -7, -8), hip=(-4, 0, -5), neck=(10, -20, 0), head=(14, 0, -10), jaw=32, ear=40); k = but(r_, mv=mv(b, .02, -.10, z * .34), chest=(4, 8, 22), hip=(-3, -5, 28), neck=(4, 8, 14), head=(4, 6, 18), jaw=18, fr=(.2, .5, .2, .6)); LG = ft(b, FL=(.16, .02, .16, 34), FR=(-.06, .06, .12, 44), HL=(-.12, .02, .12, 24), HR=(.12, .06, .08, 30)); s = but(r_, mv=mv(b, .05, -.42, z + w), chest=(4, 2, 84), hip=(-4, 0, 88), neck=(10, 4, 80), head=(16, 4, 80), jaw=14, ear=24, tail=(0, -6), fr=1, **LG); u = but(s, mv_=mv(b, 0, -.02, .04), neck_=(-8, 0, -14), head_=(-9, 0, -18)); e = but(s, neck=(12, 14, 86), head=(16, 18, 84), jaw=10, tail=(-10, -6), **ft(b, FL=(.22, -.16, .08, 30), HL=(-.04, -.20, .08, 26), FR=(-.06, .02, .08, 40), HR=(.14, .02, .05, 30))); return r_, a, k, s, u, e
@clip('death', land=24 / FPS)
def _():   # struck in the flank, the horse falls on its right side, the rider is thrown clear
    n = 62; r_, a, k, s, u, e = topple(); p = seq(n, (0, r_), (5, a), (14, k), (24, s), (28, u), (35, s), (46, e), (n - 1, e), lead=.4); x = rp(LOWR, chest=(-20, -16, -14), head=(-14, -18, -10), gR=(.10, -.52, .16), la=(-16, -36), rl=.2, gL=(.36, .4, .3)); return p, dict(over=fall('death', 12, 28, (.15, -1.95), -100, 10, 23, lance=((1.35, -1.5), -20, 28))), rseq(n, (0, LOWR), (5, x), (14, rp(x, chest_=(0, 4, 16))), (n - 1, x))
@clip('death2', land=18 / FPS)
def _():   # the forelegs fold, the chest ploughs into the ground, the rider flies over the head
    n = 60; r_ = hready(); m = b.m; z = -(.45 * m['hips'][1] + .55 * m['chest'][1]); g = m['girth'] * 1.02
    a = but(r_, mv=mv(b, .10, 0, -.16), chest=(0, 10, 2), hip=(0, 0, 0), neck=(0, 6, 0), head=(0, -4, 4), jaw=30, ear=38, fr=(.2, .2, 0, 0), **ft(b, FL=(-.05, .04, 0, 40), FR=(-.20, -.04, 0, 50))); c = but(r_, mv=mv(b, .28, 0, z * .60), chest=(3, 17, 5), hip=(0, 21, 2), neck=(4, 0, 6), head=(6, -4, 8), jaw=24, fr=(.9, .9, 0, 0), **ft(b, FL=(-.30, .12, .10, 84), FR=(-.38, -.12, .06, 92), HL=(.02, .05, 0, 0, 8), HR=(.16, -.05, 0, 0, -8))); d = but(c, mv=mv(b, .40, 0, z + g * 1.1), chest=(6, 2, 10), hip=(-5, 9, 16), neck=(14, 12, 18), head=(20, 4, 24), jaw=16, fr=(1, 1, .6, .6), **ft(b, FL=(-.20, .14, .10, 90), FR=(-.34, -.14, .06, 96), HL=(.24, .24, 0, 10, 24), HR=(.28, -.18, 0, 14, -20))); e = but(d, mv=mv(b, .42, -.10, z + g), chest=(8, 1, 40), hip=(-8, 0, 58), neck=(22, 22, 58), head=(30, 14, 70), jaw=11, ear=16, fr=1, tail=(12, 4), **ft(b, FL=(.10, .10, .16, 60), FR=(-.30, -.10, .12, 88), HL=(.16, .16, .10, 26, 20), HR=(.24, .02, .06, 34, -8))); p = seq(n, (0, r_), (6, a), (14, c), (21, d), (25, but(d, mv_=mv(b, .02, 0, .03))), (38, e), (n - 1, e), lead=.4)
    x = rp(LOWR, chest=(6, 38, 4), hip=(0, 20, 0), head=(0, 20, 0), gR=(.48, -.40, .10), la=(-6, 4), seat=(.12, 0, .06), st=1, rl=.3, gL=(.55, .25, .10)); return p, dict(over=fall('death3', 13, 27, (2.05, .25), 0, 14, 30, lance=((2.0, -.95), -14, 25))), rseq(n, (0, LOWR), (8, rp(LOWR, chest_=(0, 10, 0))), (14, x), (n - 1, x))
@clip('death3', land=33 / FPS)
def _():   # rears up, the rider slides off behind, the horse topples to the left
    n = 72; r_, a, k, s, u, e = topple(); q = lambda y: {k_: v[0] for k_, v in mirror({k_: v[None] for k_, v in y.items()}).items()}; up = but(r_, mv=mv(b, -.14, 0, .20), hip=(0, -33, 0), chest=(0, -37, 0), neck=(0, -26, 0), head=(0, -2, 0), jaw=34, ear=40, tail=(0, -6), fr=(1, 1, 0, 0), **ft(b, FL=(.08, .02, .36, 86), FR=(-.0, -.02, .30, 98), HL=(.02, .03, 0, 0, 5), HR=(.10, -.03, 0, 0, -5))); k2 = but(q(k), chest=(-6, -8, -24), hip=(3, -14, -30), neck=(-6, -12, -20), head=(-8, 0, -20), fr=(1, 1, .3, .6)); p = seq(n, (0, r_), (4, but(r_, mv_=mv(b, -.05, 0, -.05))), (13, up), (17, but(up, neck_=(-6, 4, 0))), (25, k2), (33, q(s)), (37, q(u)), (44, q(s)), (55, q(e)), (n - 1, q(e)), lead=.4)
    x = rp(LOWR, chest=(-6, -24, 0), hip=(0, -8, 0), head=(0, -26, 0), gR=(.30, -.44, .34), la=(-10, -62), seat=(-.10, 0, .02), rl=.4, gL=(.46, .30, .20)); return p, dict(over=fall('death', 15, 31, (-1.75, -.50), 20, 8, 23, lance=((-.25, -1.25), 158, 30))), rseq(n, (0, LOWR), (9, rp(x, chest=(0, 8, 0), seat=(0, 0, 0))), (15, x), (n - 1, x))
# ------------------------------------------------ victory
@clip('victory', True)
def _():   # rears and paws the air twice while the rider thrusts the lance to the sky
    n = 121; s = hstand(neck=(0, 0, 0), head=(0, 10, 0)); up = but(s, mv=mv(b, -.14, 0, .20), hip=(0, -34, 0), chest=(0, -37, 0), neck=(0, -20, 0), head=(0, 8, 0), jaw=24, ear=20, tail=(0, -6), fr=(1, 1, 0, 0), **ft(b, FL=(.08, .02, .38, 84), FR=(-.0, -.02, .30, 98), HL=(.02, .03, 0, 0, 4), HR=(.10, -.03, 0, 0, -4))); dn = but(s, mv=mv(b, -.08, 0, -.10), hip=(0, 6, 0), chest=(0, 1, 0), neck=(0, -4, 0)); ld = but(s, mv=mv(b, .06, 0, -.09), chest=(0, 4, 0), neck=(0, 12, 0)); p = seq(n, (0, s), (12, dn), (24, up), (32, but(up, hip_=(0, -2, 0))), (40, but(up, chest_=(0, 2, 0))), (50, ld), (62, s), (n - 1, s), lead=.5); k = np.arange(n); paw = bump(n, 22, 26, 38, 43); an = (k - 24) * 2 * np.pi / 11
    for f, o in (('FL', 0), ('FR', np.pi)): p[f] = p[f] + col(.12 * np.sin(an + o) * paw, 0, .05 * np.cos(an + o) * paw, -24 * np.sin(an + o) * paw, 0); g = (k < 14) | (k >= 50); p[f][g, 2] = 0; p[f][g, 3] = 0
    for f in ('HL', 'HR'): p[f][:, 2:4] = 0
    p = hop(hop(p, 'HL', 52, 60, .05 * L, 20), 'HR', 56, 64, .05 * L, 20); q = alive(b, pose(), n, 7, 3, .6); p = shift(p, **{a: q[a] for a in ('hip', 'chest', 'neck', 'head', 'ear', 'tail')}); hi = rp(UPR, chest=(-10, 14, 0), hip=(0, 8, 0), head=(-6, -8, 0), gR=(.22, -.42, .72), eR=(-.2, -1, 0), la=(-6, -74), st=1, seat=(.04, 0, 0)); return p, {}, rlive(rseq(n, (0, UPR), (12, rp(UPR, gR_=(0, 0, .08), chest_=(0, 4, 0))), (24, hi), (40, hi), (50, rp(hi, gR_=(0, 0, -.06), chest=(-8, 6, 0))), (58, rp(hi, chest=(-10, -2, 0))), (72, rp(hi, gR_=(0, 0, -.10), chest=(-8, 0, 0))), (80, rp(hi, chest=(-10, -3, 0))), (100, UPR), (n - 1, UPR)), n, 7, .6, 3)
@clip('victory2', True)
def _():   # the horse struts on the spot, the rider waves the pennant from side to side
    n = 97; s = hstand(neck=(0, -8, 0), head=(0, 20, 0), tail=(0, -18)); p = alive(b, s, n, 8, 2, .7); ph = cyc(n) * 4
    for f, o in (('FL', 0), ('HR', 0), ('FR', .5), ('HL', .5)): u = (ph + o) % 1; h_ = np.where(u < .5, np.maximum(np.sin(np.pi * u / .5), 0) ** 1.2, 0); p[f] = p[f] + col(0, 0, (.24 if f[0] == 'F' else .10) * L * h_, (66 if f[0] == 'F' else 26) * h_, 0)
    p = shift(p, mv=col(0, 0, .014 * np.cos(4 * np.pi * ph + .6)), neck=col(0, 2 * np.cos(4 * np.pi * ph), 0)); q = 2 * np.pi * 2 * cyc(n); return p, {}, shift(rlive(rp(UPR, chest=(-8, 0, 0), head=(0, -4, 0), gR=(.24, -.42, .66), eR=(-.2, -1, 0), st=.4), n, 8, .6, 2), la=col(0, 0) + col(24 * np.sin(q), 13 * np.cos(q)), gR=col(0, .06 * np.sin(q), .02 * np.cos(2 * q)), chest=col(5 * np.sin(q), 0, -4 * np.sin(q)))
# ------------------------------------------------ the great flood
@clip('awe', True)
def _():   # both see the wave: the horse throws up its head and backs away, the rider lets the lance sink
    n = 91; s = hstand(mv=mv(b, -.04, 0, -.03), hip=(0, 3, 0), chest=(0, -3, 0), neck=(3, -16, 0), head=(4, -4, 0), jaw=10, ear=-10, tail=(0, -14)); k = bump(n, 30, 42, 56, 76); w = np.sin(np.arange(n) * 1.5) * bump(n, 30, 34, 50, 58); p = shift(alive(b, s, n, 41, 4, .8), mv=col(-.06 * k, 0, -.04 * k), neck=col(-7 * k, -5 * k, 0), head=col(-9 * k + 2 * w, 3 * k, 5 * k), jaw=col(12 * k), ear=col(36 * k)); p = hop(hop(hop(hop(p, 'FL', 31, 39, .12 * L, 50), 'FR', 36, 44, .12 * L, 50), 'FR', 60, 68, .08 * L), 'FL', 66, 74, .08 * L); m = rp(UPR, chest=(0, -9, 0), head=(0, -18, 0), gR=(.24, -.42, -.20), la=(-14, -66)); return p, {}, shift(rlive(m, n, 41, .6, 4), chest=col(0, -5 * k, 0), head=col(0, -4 * k, 0), la=col(0, 12 * k), seat=col(-.02 * k, 0, 0))
@clip('panic', True)
def _():   # flat out, the rider low over the neck, one look back
    m = 14; v = 7.6; p, e = canter(v, m, hstand(mv=mv(b, 0, 0, -.05), neck=(0, 22, 0), head=(0, -12, 0)), 1, 6., (9., 5.), .05, (.24, .25), (.40, .30), (96, 62), (.58, .45, 0, .12)); lp = lambda p: {q: np.concatenate([x[:-1]] * 5 + [x[:1]]) for q, x in p.items()}; r_ = lp(rgait(rp(RUNR, chest=(-6, 40, 0), hip=(0, 16, 0), head=(0, 10, 0), gR=(.24, -.34, -.12), la=(6, -6), seat=(.05, 0, 0), st=1), m, .5, 1.6, 1, .55)); p = lp(p); n = 5 * (m - 1) + 1; k = bump(n, 16, 24, 34, 44); return shift(p, ear=col(np.full(n, 18.)), jaw=col(np.full(n, 8.))), e, shift(r_, chest=col(24 * k, -8 * k, 0), head=col(80 * k, -4 * k, 0))
@clip('brace', True)
def _():   # low on spread legs, the rider clings to the neck
    n = 61; k = bump(n, 24, 30, 38, 46); t = lambda x, i: tremble(n, x, i); s = hready(mv=mv(b, -.08, 0, -.17), hip=(0, 6, 0), chest=(0, 2, 0), neck=(0, 22, 0), head=(0, 6, 0), jaw=8, ear=44, tail=(0, -44), **ft(b, FL=(.16, .10, 0, 0, 6), FR=(.08, -.10, 0, 0, -6), HL=(-.06, .10, 0, 0, 8), HR=(.04, -.10, 0, 0, -8))); p = shift(alive(b, s, n, 43, 3, .4), mv=col(t(.003, 1), t(.004, 2), .015 * k), head=col(t(.8, 5), -5 * k, 0), neck=col(0, -8 * k, 0)); return p, {}, shift(rlive(rp(RUNR, chest=(4, 48, 0), hip=(0, 18, 0), head=(4, 28, 0), gR=(.40, -.32, .0), la=(4, -4), seat=(.05, 0, 0), st=0, rl=0, gL=(.50, .16, -.02)), n, 43, .4, 3), chest=col(t(.5, 7), t(.5, 8) - 5 * k, 0), head=col(0, -10 * k, 0))
def adrift(name, n, off, lag_):
    u = np.arange(n) / (n - 1) * 2 * np.pi; w = lambda a, i, k=1: a * np.sin(k * u + i); p = hold(pose(neck=(0, 6, 0), jaw=24, ear=10, fr=1, **ft(b, FL=(.06, .06, .24, 60), FR=(-.05, -.06, .26, 66), HL=(-.05, .06, .20, 34), HR=(.12, -.06, .22, 36))), n); q = lambda i: col(w(.26, i), w(.06, i + 1), w(.12, i + 2), w(26, i), 0); p = shift(p, FL=q(0), FR=q(2.6), HL=q(4.0), HR=q(1.4), hip=col(w(5, 1), w(8, 0), w(7, 2)), chest=col(w(5, 3.4), w(-7, 0), w(7, 3.4)), neck=col(w(20, 4), w(16, 1), 0), head=col(w(20, 5), w(14, 2), w(16, 1)), jaw=col(w(8, 0)), tail=col(w(30, 3), w(24, 4)))
    FR, FT = footman(name); ix = np.round((np.arange(n) / (n - 1) + lag_) % 1 * (len(FR) - 1)).astype(int) % (len(FR) - 1)
    def fn(R, T):
        d = V(*off) + col(.10 * np.sin(u), .14 * np.sin(u + 1), .10 * np.sin(u + 2)); R[:, 1:24] = FR[ix, 1:]; T[:, 1:24] = FT[ix, 1:] + d[:, None]; T[:, 0] = 0; R[:, 0] = np.eye(3)
        Wl = (yaw_(30 * np.sin(u)) @ E(col(np.degrees(u), 20 * np.sin(u), 0))) @ frame(D0, FORER - D0 * (D0 @ FORER)).T; R[:, 20] = Wl; T[:, 20] = V(.2, -off[1] * 1.0, 1.0) + col(.1 * np.sin(u + 2), 0, .15 * np.sin(u)) - ap(Wl, D0 * .55)
    return p, dict(over=fn), rhold(UPR, n)
yaw_ = lambda a: E(col(a, 0, 0))
@clip('swept', True)
def _(): return adrift('swept', 61, (-.3, 1.45, .35), .3)
@clip('swept2', True)
def _(): return adrift('swept2', 71, (.35, -1.45, .15), .55)

if __name__ == '__main__':
    js = dict(fps=FPS, joints=57, names=NAMES57, clips=[]); data = []; at = 0; want = sys.argv[1:] or list(C)
    for name in C:
        if name not in want: continue
        fn, loop, meta = C[name]; p, e, rq = fn(); e = {**meta, **e}; ov = e.pop('over', None); dead = name.startswith('death'); M = solve(p, rq, loop, e.get('speed', 0), name, dict(fn=ov, land=e.get('land', 0)) if ov else None, dead); assert np.isfinite(M).all(), name; q = INFO['horse']; T = np.einsum('nbij,bj->nbi', M[..., :3], HEAD57) + M[..., 3]; lt = T[:, 20] + ap(M[:, 20, :, :3], D0) * TIP; lb = T[:, 20] + ap(M[:, 20, :, :3], D0) * BUTT
        print(f"{name:9s} {len(M):4d} v {e.get('speed', 0):.2f} horse: short {q['short']:.1f} air {q.get('air', 0):.1f} heel {q['tilt']:.0f} sinks {q['drop']:.1f} | rider short R {INFO['R']:.0f} L {INFO['L']:.0f} leg {INFO['leg']:.0f} wrist {INFO['bent']:.0f} | lance lowest {min(lt[:, 2].min(), lb[:, 2].min()):+.2f}" + (f" tip at hit {lt[HIT].round(2)}" if 'attack' in name else ''))
        data.append(np.concatenate([G2 @ M[..., :3] @ G2.T, (M[..., 3] @ G2.T)[..., None]], -1).astype('<f4')); js['clips'].append(dict(name=name, start=at, frames=len(M), loop=loop, **{k: round(float(v), 4) for k, v in e.items()})); at += len(M)
    np.concatenate(data).tofile(D + '/out/knight.bin'); json.dump(js, open(D + '/out/knight.json', 'w'), indent=1); print(at, 'pictures', len(js['clips']), 'clips')
