"""Bewegungen des Weidenwidders: schwerer Vierbeiner über tmotion.py; Bart aus Weidenzweigen pendelt, Decke und Schweif folgen."""
import numpy as np, masse_h, tmotion as tm, tierbew as bs, doll
from tmotion import *
from tierbew import mv, ft, stand, ready, alive, walk_, trot_
def alle(r, netz=None):
    b = tm.Beast('ram'); b.name = 'ox'; v, f, J, Wt, c = doll.build(b); b.vol = (v[::3], J[::3], Wt[::3]); hart = ~np.isin(J[::3, 0], [I(x) for x in ('flapL', 'flapR', 'sailA', 'sailB', 'tail1', 'tail2')])
    nam = r.names; ix = nam.index; H = np.array([r.head[n] for n in nam]); par = [n for n in tm.NAMES if n in nam]; L = b.leg
    def bauen(p, loop, speed=0., dead=False, name='', land=None):
        M = b.solve(p, loop, speed, name, dead); n = len(M)
        if dead: lb = b.low(M)[:, hart].min(1)+.01; k = ramp(n, land*FPS-5, land*FPS+3); M[..., 2, 3] -= smooth(np.where(lb < 0, lb, lb*k), .8, False)[:, None]
        O = np.zeros((n, len(nam), 3, 4))
        for a in par: O[:, ix(a)] = M[:, I(a)]
        Rn, Tn = O[:, ix('neck1'), :, :3], O[:, ix('neck1'), :, 3]; e = Ro.from_matrix(Rn).as_euler('ZYX', degrees=True); fest = ramp(n, 10, 24) if dead else np.zeros(n)
        for s, g in (('L', 1), ('R', -1)):
            h = H[ix('bart'+s)]; T = ap(Rn, h)+Tn; q = np.concatenate([T[:-1]]*3) if loop else T; acc = np.gradient(np.gradient(q, axis=0), axis=0)[n-1 if loop else 0:][:n]*FPS*FPS; acc = smooth(np.clip(acc, -25, 25), 1.2, loop); wl = 1.6*np.sin(2*np.pi*np.arange(n)/(n-1)*(2 if n > 40 else 1)+g) if loop else np.zeros(n)
            pe = spring(1.5*acc[:, 0], 1.3, .3, loop)+1.8*speed+wl; ro = spring(-1.2*acc[:, 1], 1.3, .3, loop); ro = np.maximum(ro*g, -4)*g; k = .75*(1-fest); R = E(np.stack([e[:, 0], e[:, 1]*(1-k)+np.clip(pe, -16, 24)*(1-fest), e[:, 2]*(1-k)+np.clip(ro, -14, 14)*(1-fest)], 1)); O[:, ix('bart'+s), :, :3] = R; O[:, ix('bart'+s), :, 3] = T-ap(R, h)
        if loop: O[-1] = O[0]
        return O
    aus = []; st = lambda **k: stand(b, **{**dict(neck=(0, -3, 0), head=(0, -2, 0)), **k}); rd = lambda **k: ready(b, **{**dict(neck=(0, 3, 0), head=(0, 4, 0), mv=mv(b, -.04, 0, -.045)), **k})
    n = 121; p = alive(b, st(), n, 1, 2, .8); s1 = np.sin(2*np.pi*np.arange(n)/(n-1)); p = shift(p, neck=col(5*s1, 0, 0), head=col(4*s1, 0, 1.5*s1)); aus.append(('idle', bauen(p, True)))
    gv, gn = 1.7, 43; p, e = walk_(b, gv, gn, 1, st()); aus.append(('walk', bauen(p, True, gv)))
    # Angriff: hebt beide Vorderbeine, nimmt das Kinn an die Brust und fällt mit dem ganzen Gewicht in den Kopfstoß
    n = 46; r0 = rd(); c_ = but(r0, mv=mv(b, -.13, 0, -.11), hip=(0, 4, 0), chest=(0, 4, 0), neck=(0, 6, 0), head=(0, 10, 0)); u = but(r0, mv=mv(b, -.20, 0, .07), hip=(0, -13, 0), chest=(0, -19, 0), neck=(0, -4, 0), head=(0, 18, 0), fr=(.5, .5, 0, 0), **ft(b, FL=(.16, .02, .34, 38), FR=(.10, -.02, .28, 46))); h_ = but(r0, mv=mv(b, .25, 0, -.08), hip=(0, 0, 0), chest=(0, 8, 0), neck=(0, 9, 0), head=(0, 20, 0), **ft(b, FL=(.40, .03, 0, 0, 4), FR=(.28, -.03, 0, 0, -4))); s_ = but(h_, mv=mv(b, .20, 0, -.13), chest=(0, 10, 0), neck=(0, 7, 0), head=(0, 14, 0)); a_ = but(h_, mv=mv(b, .12, 0, -.05), chest=(0, 0, 0), neck=(0, -9, 0), head=(0, -8, 0))
    p = seq(n, (0, r0), (6, c_), (13, u), (15, but(u, mv_=mv(b, .03, 0, .01))), (18.5, h_), (22, s_), (30, a_), (45, r0)); aus.append(('attack', bauen(hop(hop(p, 'FR', 28, 34, .07*L), 'FL', 33, 40, .07*L), False)))
    # zweiter Angriff: Hörner von rechts unten nach links oben
    def haken(g):
        n = 46; c = but(r0, mv=mv(b, -.12, -.05*g, -.10), hip=(3*g, 2, 0), chest=(-7*g, 4, -4*g), neck=(-15*g, 8, -7*g), head=(-14*g, 10, -14*g)); h = but(r0, mv=mv(b, .19, .06*g, -.03), hip=(-3*g, -1, 2*g), chest=(9*g, -3, 5*g), neck=(18*g, -6, 10*g), head=(18*g, -4, 22*g), **ft(b, FL=(.32, .04, 0, 0, 4), FR=(.14, -.04, 0, 0, -5))); o = but(h, mv=mv(b, .15, .07*g, -.03), neck=(23*g, -14, 9*g), head=(22*g, -12, 17*g), chest=(11*g, -5, 5*g))
        p = seq(n, (0, r0), (11, c), (18.5, h), (23, o), (34, but(r0, neck_=(5*g, 0, 0))), (45, r0)); return hop(hop(hop(hop(p, 'FL', 11, 17.6, .11*L), 'FR', 12, 18.6, .10*L), 'FR', 28, 34, .06*L), 'FL', 32, 40, .06*L)
    aus.append(('attack2', bauen(haken(1), False)))
    # Tod: knickt ein und fällt auf die rechte Seite, das Horn stützt den Kopf
    p, e = bs.C['death'][0](b); n0 = len(p['mv']); n = int(n0*1.25); t = np.linspace(0, n0-1, n); p = {a: np.stack([np.interp(t, np.arange(n0), w[:, i]) for i in range(w.shape[1])], 1) if w.ndim > 1 else np.interp(t, np.arange(n0), w) for a, w in p.items()}
    k = np.clip(np.arange(n)/7, 0, 1); rh = hold(r0, n); p = {a: rh[a]*((1-k)[:, None] if p[a].ndim > 1 else 1-k)+p[a]*(k[:, None] if p[a].ndim > 1 else k) for a in p}; kr = np.clip((np.arange(n)-12)/16, 0, 1); p['head'][:, 2] *= 1-.55*kr; p['neck'][:, 2] *= 1-.3*kr
    A = bauen(p, False, 0., True, 'death', 28/FPS)
    if netz:
        P_, J_, w_ = [q[::60] for q in netz]; ln = [ix(q) for q in nam if q not in ('bartL', 'bartR', 'flapL', 'flapR', 'tail1', 'tail2')]; ok = np.isin(J_[np.arange(len(J_)), w_.argmax(1)], ln); P_, J_, w_ = P_[ok], J_[ok], w_[ok]; tief = []; wo = []
        for a in A: T_ = np.einsum('nk,nkij->nij', w_, a[J_]); z = (T_[:, 2, :3]*P_).sum(1)+T_[:, 2, 3]; tief.append(z.min()); wo.append(nam[J_[z.argmin(), w_[z.argmin()].argmax()]])
        tief = np.array(tief); print('Sturz: tiefster Punkt', tief.round(2)[::6], wo[::6]); k_ = ramp(n, 22, 32); A[:, :, 2, 3] += smooth(np.where(tief < 0, -tief, -tief*k_), .8, False)[:, None]
    aus.append(('death', A))
    n = 91; aus.append(('ready', bauen(alive(b, rd(), n, 4, 2, 1.), True)))
    sp, n = 3.6, 25; p, e = trot_(b, sp, n, st(neck=(0, 2, 0)), .42); La = bauen(p, True, sp)
    print('Widder', {k: round(float(v_), 1) for k, v_ in b.info.items()}); b.name = 'ram'; return aus, La, sp, gv
