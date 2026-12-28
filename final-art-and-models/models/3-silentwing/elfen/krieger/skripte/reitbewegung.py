"""Bewegungen des Hirschreiters: der Hirsch über die Vierbeiner-Bewegung (tmotion.py, beast.py), der Reiter obenauf mit eigenem Gleichgewicht, Lanze, Zügel, Haar und Mantel."""
import numpy as np, masse_h, tmotion as tm, tierbew as bs, doll
from tmotion import *
from tierbew import mv, ft, stand, ready, alive, walk_, gallop_, W as WL
G = lambda *a: E(np.array(a, float))      # Winkel (Gieren, Nicken, Rollen)
def alle(r, netz=None):
    b = tm.Beast('stag'); b.name = 'ox'; v, f, J, Wt, c = doll.build(b); b.vol = (v[::3], J[::3], Wt[::3]); hart = ~np.isin(J[::3, 0], [I(x) for x in ('flapL', 'flapR', 'sailA', 'sailB', 'tail1', 'tail2')])
    nam = r.names; ix = nam.index; H = np.array([r.head[n] for n in nam]); h = lambda n: H[ix(n)]; par = [n for n in tm.NAMES if n in nam]
    orth = lambda M: (lambda u: u[0]@u[2])(np.linalg.svd(M)); L1, L2 = [np.linalg.norm(h(a)-h(c_)) for a, c_ in (('rarmR', 'rforeR'), ('rforeR', 'rhandR'))]
    def bauen(p, loop, speed=0., dead=False, name='', reiter=None, land=None):
        M = b.solve(p, loop, speed, name, dead); n = len(M)
        if dead: lb = b.low(M)[:, hart].min(1)+.01; k = ramp(n, land*FPS-5, land*FPS+3); M[..., 2, 3] -= smooth(np.where(lb < 0, lb, lb*k), .8, False)[:, None]
        q = {k: np.broadcast_to(np.asarray(w, float), (n, np.size(w) if np.ndim(w) < 2 else np.shape(w)[1])).copy() for k, w in dict(dict(lean=(0, 0, 0), kopf=(0, 0, 0), aufrecht=.7, hand=(0, 0, 0), lanze=(0, 0, 0), gleit=0, links=(0, 0, 0), schlaff=0, boden=0), **(reiter(n) if reiter else {})).items()}
        O = np.zeros((n, len(nam), 3, 4)); R = {}; Z_ = {}
        for a in par: O[:, ix(a)] = M[:, I(a)]
        def setze(a, Ra, Ta): R[a], Z_[a] = Ra, Ta; O[:, ix(a), :, :3] = Ra; O[:, ix(a), :, 3] = Ta-ap(Ra, h(a))
        def an(a, p_, Ra): setze(a, Ra, Z_[p_]+ap(R[p_], h(a)-h(p_)))
        Ms = .62*M[:, I('spine')]+.38*M[:, I('chest')]; Rs = orth(Ms[..., :3]); setze('sattel', Rs, ap(Ms[..., :3], h('sattel'))+Ms[..., 3])
        w = q['aufrecht']*(1-q['schlaff']); ew = Ro.from_matrix(Rs).as_euler('ZYX', degrees=True); auf = lambda k: E(np.stack([ew[:, 0], ew[:, 1]*(1-k), ew[:, 2]*(1-k)], 1))
        acc = np.gradient(np.gradient(np.concatenate([Z_['sattel'][:-1]]*3) if loop else Z_['sattel'], axis=0), axis=0)[n-1 if loop else 0:][:n]*FPS*FPS; acc = smooth(np.clip(acc, -25, 25), 1.2, loop); soft = lambda x, f_, z: spring(x, f_, z, loop)
        nick = soft(-.35*acc[:, 0]+.45*acc[:, 2]*(1-q['schlaff'][:, 0]), 2.6, .5); Rb = auf(w[:, 0])@E(q['lean']+col(0, nick, 0)); an('brust', 'sattel', Rb); Rk = auf(np.minimum(w[:, 0]+.2, 1)*(1-q['schlaff'][:, 0]))@E(q['lean']*(.45+.55*q['schlaff'])+q['kopf']+col(0, .3*nick, 0)); an('kopf', 'brust', Rk)
        # Haar: hängt, weht nach hinten
        weh = 3.6*speed+soft(-1.0*acc[:, 2]+.9*np.abs(acc[:, 0]), 2.2, .35); wl = 2.5*np.sin(2*np.pi*np.arange(n)/(n-1)*(2 if n > 40 else 1)) if loop else 0*weh; Ra = Rk@E(col(0, np.clip(.45*weh, 0, 26), .5*wl)); an('haarA', 'kopf', Ra); an('haarB', 'haarA', Ra@E(col(0, np.clip(.55*weh+wl, -4, 24), wl)))
        # Mantel: Seiten heben sich vom Hirsch ab
        for s, g in (('L', 1), ('R', -1)): z = np.clip(1.6*speed+soft(.9*np.abs(acc[:, 2]), 2.4, .35)+.4*wl, 0, 17)*(1-.8*q['schlaff'][:, 0]); an('umS'+s, 'sattel', Rs@E(col(0, np.clip(2.2*speed+.6*wl, 0, 12)*(1-q['schlaff'][:, 0]), g*z)))
        # Arme: Hand = Ruheort im Brustraum plus Versatz; die Lanze kippt aus der Senkrechten
        def arm(s, ziel, Rh):
            a, e, k = 'rarm'+s, 'rfore'+s, 'rhand'+s; g = 1 if s == 'L' else -1; A = Z_['brust']+ap(R['brust'], h(a)-h('brust')); ru, rl = h(e)-h(a), h(k)-h(e); rs = np.cross(ru+rl, np.cross(h(e)-(h(a)+h(k))/2, ru+rl)); bend = ap(R['brust'], V(-.55, .75*g, -.45)); K_, F_, s_ = two_bone(A, ziel, np.linalg.norm(ru), np.linalg.norm(rl), bend); sn = np.cross(F_-A, s_); rn_ = np.cross(ru+rl, h(e)-(h(a)+h(k))/2)
            setze(a, frame(K_-A, sn)@frame(ru, rn_).T, A); setze(e, frame(F_-K_, sn)@frame(rl, rn_).T, K_); setze(k, Rh, F_)
        Rl = R['brust']@E(q['links']*0); zl = Z_['sattel']+ap(orth(Rs+R['brust']), h('rhandL')-h('sattel')); bz = Z_['brust']+ap(R['brust'], h('rhandL')-h('brust')); arm('L', zl*.7+bz*.3+ap(R['brust'], V(1, 0, 0))*q['links'][:, :1]+col(0*nick, 0*nick, 1)*q['links'][:, 2:3], orth(Rs+R['brust']))
        gier = E(np.stack([ew[:, 0]*(1-q['schlaff'][:, 0]), 0*ew[:, 0], 0*ew[:, 0]], 1)); RL = gier@E(q['lanze']); ha = Z_['brust']+ap(R['brust'], h('lanze')-h('brust'))+ap(gier, q['hand']); hz = ha+ap(RL, h('rhandR')-h('lanze')); arm('R', hz, RL)
        g_ = Z_['rhandR']+ap(RL, h('lanze')-h('rhandR')); sch = q['boden']; ort = g_+ap(RL, V(0, 0, 1))*q['gleit']
        if sch.max() > 0: zi = np.array(reiter.ziel); ort = ort*(1-sch)+zi*sch; RL = orth(RL*(1-sch)[..., None]+E(np.broadcast_to(np.array(reiter.rl, float), (n, 3)))*sch[..., None])
        setze('lanze', RL, ort)
        if loop: O[-1] = O[0]
        return O
    seqr = lambda n, **k: {a: PchipInterpolator([t for t, _ in kv], np.array([np.atleast_1d(np.asarray(v_, float)) for _, v_ in kv]), axis=0)(np.arange(n)) for a, kv in k.items()}
    aus = []; S1 = lambda n, k=1, p=0: np.sin(2*np.pi*(k*np.arange(n)/(n-1)-p))
    # Stand: atmet, sieht sich um
    n = 91; p = alive(b, stand(b), n, 1, 2, .8); aus.append(('idle', bauen(p, True, reiter=lambda n: dict(lean=col(1.5*S1(n), .8*S1(n, 2), .8*S1(n, 1, .2)), kopf=col(9*S1(n, 1, .1)+3*S1(n, 2), 1.5*S1(n, 2, .3), 0), lanze=col(0, .8*S1(n), .8*S1(n, 1, .3))))))
    gv, gn = 1.45, 33; p, e = walk_(b, gv, gn, 1, stand(b)); aus.append(('walk', bauen(p, True, gv, reiter=lambda n: dict(lean=col(1.5*S1(n, 1, .2), 2+1.2*S1(n, 2, .1), 1.5*S1(n, 1, .45)), aufrecht=.8, lanze=col(0, 2+1.2*S1(n, 2, .2), 1.2*S1(n, 1, .5))))))
    # Lanzenstoß: Hirsch zieht zurück, springt vor, der Reiter senkt die Lanze und stößt
    rd = lambda **k: ready(b, **{**dict(neck=(0, 6, 0), head=(0, 8, 0), mv=mv(b, -.04, 0, -.05), jaw=0), **k}); RR = dict(lean=(0, 6, 0), lanze=(0, 9, 0), hand=(.02, 0, -.04))
    n = 31; r0 = rd(); c_ = but(r0, mv=mv(b, -.20, 0, -.10), chest=(0, -3, 0), hip=(0, 3, 0), neck=(0, -8, 0), head=(0, 16, 0), ear=30); h_ = but(r0, mv=mv(b, .24, 0, -.03), chest=(0, 3, 0), hip=(0, -2, 0), neck=(0, 12, 0), head=(0, 18, 0), ear=34, **ft(b, FL=(.36, .02, 0, 0, 2), FR=(.12, -.02, 0, 0, -3))); s_ = but(h_, mv=mv(b, .20, 0, -.07)); p = seq(n, (0, r0), (6, c_), (12, h_), (17, s_), (30, r0)); p = hop(hop(hop(hop(p, 'FL', 6, 11.6, .16*b.leg), 'FR', 7, 13, .12*b.leg), 'FR', 18, 24, .07*b.leg), 'FL', 21, 28, .08*b.leg)
    aus.append(('attack', bauen(p, False, reiter=lambda n: seqr(n, lean=((0, (0, 6, 0)), (6, (-16, 1, 0)), (12, (11, 27, -3)), (16, (12, 28, -3)), (30, (0, 6, 0))), kopf=((0, (0, 0, 0)), (6, (14, 0, 0)), (12, (-14, -12, 0)), (16, (-14, -12, 0)), (30, (0, 0, 0))), hand=((0, (.02, 0, -.04)), (6, (-.10, -.07, -.10)), (12, (.10, -.17, -.12)), (16, (.10, -.17, -.12)), (22, (.02, -.09, -.05)), (30, (.02, 0, -.04))), lanze=((0, (0, 9, 0)), (3, (0, 40, 0)), (7, (0, 86, 0)), (12, (-1, 97, 0)), (16, (-1, 97, 0)), (23, (0, 50, 0)), (30, (0, 9, 0))), gleit=((0, 0), (6, -.16), (12, .30), (16, .30), (24, .05), (30, 0))))))
    p, e = bs.hook_(b, 1); r1 = rd(); n = len(p['mv']); k = np.minimum(np.arange(n)/5, 1)*np.minimum((n-1-np.arange(n))/6, 1); k = k*k*(3-2*k); rh = hold(r1, n); p = {a: rh[a]*(1-k)[:, None]+p[a]*k[:, None] for a in p}
    aus.append(('attack2', bauen(p, False, reiter=lambda n: seqr(n, lean=((0, (0, 6, 0)), (9, (4, 13, 0)), (15, (-4, -4, 0)), (22, (-3, -5, 0)), (n-1, (0, 6, 0))), hand=((0, (.02, 0, -.04)), (9, (-.02, -.06, .02)), (15, (-.02, -.08, .06)), (n-1, (.02, 0, -.04))), lanze=((0, (0, 9, 0)), (9, (0, -6, 4)), (15, (0, -14, 8)), (22, (0, -12, 7)), (n-1, (0, 9, 0)))))))
    # Zauber: steigt auf die Hinterbeine, Lanze hoch
    n = 49; r0 = rd(); c_ = but(r0, mv=mv(b, -.12, 0, -.13), hip=(0, 4, 0), chest=(0, 5, 0), neck=(0, 12, 0), head=(0, 14, 0)); u = but(r0, mv=mv(b, -.26, 0, .13), hip=(0, -22, 0), chest=(0, -31, 0), neck=(0, -14, 0), head=(0, 4, 0), ear=20, fr=(1, 1, 0, 0), **ft(b, FL=(.10, .02, .30, 48), FR=(.02, -.02, .20, 60))); u2 = but(u, mv_=mv(b, .02, 0, .015), **ft(b, FL=(.05, .02, .24, 60), FR=(.10, -.02, .30, 48))); l_ = but(r0, mv=mv(b, .04, 0, -.13), chest=(0, 8, 0), neck=(0, 13, 0)); p = seq(n, (0, r0), (8, c_), (20, u), (27, u2), (35, l_), (48, r0))
    aus.append(('cast', bauen(p, False, reiter=lambda n: seqr(n, aufrecht=((0, .7), (48, .7)), lean=((0, (0, 6, 0)), (8, (0, 12, 0)), (20, (0, 10, 0)), (27, (0, 9, 0)), (35, (0, 14, 0)), (48, (0, 6, 0))), kopf=((0, (0, 0, 0)), (20, (0, -14, 0)), (27, (0, -14, 0)), (48, (0, 0, 0))), hand=((0, (.02, 0, -.04)), (8, (.02, 0, -.08)), (20, (.0, -.05, .20)), (27, (.0, -.05, .20)), (35, (.03, 0, -.04)), (48, (.02, 0, -.04))), lanze=((0, (0, 9, 0)), (8, (0, 12, 0)), (20, (0, -4, 6)), (27, (0, -3, 6)), (35, (0, 10, 0)), (48, (0, 9, 0)))))))
    # Tod: fällt auf die rechte Seite, der Reiter mit ihm
    p, e = bs.C['death'][0](b); n = len(p['mv']); k = np.clip(np.arange(n)/5, 0, 1); rh = hold(r0, n); p = {a: rh[a]*(1-k)[:, None]+p[a]*k[:, None] for a in p}
    def tot(n): return seqr(n, schlaff=((0, 0), (8, .15), (22, .9), (n-1, 1)), lean=((0, (0, 6, 0)), (5, (8, -14, 6)), (14, (4, 14, -12)), (24, (0, 26, 6)), (32, (0, 30, 2)), (n-1, (0, 32, 4))), kopf=((0, (0, 0, 0)), (5, (0, -14, 0)), (14, (0, 12, 0)), (26, (0, 22, 6)), (n-1, (0, 24, 8))), hand=((0, (.02, 0, -.04)), (6, (-.05, -.08, .08)), (16, (.05, -.1, .0)), (n-1, (.05, 0, .0))), lanze=((0, (0, 9, 0)), (6, (0, -12, 10)), (16, (0, 30, 46)), (24, (0, 55, 80)), (n-1, (0, 55, 80))), boden=((0, 0), (13, 0), (25, 1), (n-1, 1)))
    tot.ziel = (.15, -2.35, .045); tot.rl = (68, 90, 0); kr = np.clip((np.arange(n)-10)/14, 0, 1); p['head'][:, 2] *= 1-.72*kr; p['neck'][:, 2] *= 1-.45*kr; p['head'][:, 1] -= 14*kr; p['neck'][:, 1] -= 16*kr      # das Geweih stützt den Kopf
    A = bauen(p, False, 0., True, 'death', tot, 24/FPS)
    if netz:      # auf dem wirklichen Netz aufsetzen: nichts im Boden außer einem Rest des Mantels
        P_, J_, w_ = [q[::60] for q in netz]; ln = [ix(q) for q in nam if q not in ('lanze', 'umSL', 'umSR', 'haarA', 'haarB', 'tail1', 'tail2')]; ok = np.isin(J_[np.arange(len(J_)), w_.argmax(1)], ln); P_, J_, w_ = P_[ok], J_[ok], w_[ok]; tief = []
        for a in A: T_ = np.einsum('nk,nkij->nij', w_, a[J_]); tief.append(((T_[:, 2, :3]*P_).sum(1)+T_[:, 2, 3]).min())
        tief = np.array(tief); print('Sturz: tiefster Punkt', tief.round(2)[::6]); k_ = ramp(n, 18, 27); hub = np.where(tief < 0, -tief, -tief*k_); m_ = np.array([q != 'lanze' for q in nam]); A[:, m_, 2, 3] += smooth(hub, .8, False)[:, None]
    aus.append(('death', A))
    n = 61; p = alive(b, rd(), n, 4, 2, 1.); aus.append(('ready', bauen(p, True, reiter=lambda n: dict(lean=col(1.5*S1(n), 6+1.2*S1(n, 2), 0), kopf=col(4*S1(n, 1, .2), 0, 0), hand=(.02, 0, -.04), lanze=col(0, 9+1.2*S1(n, 2, .2), 0)))))
    sp, n = 6.2, 16; p, e = gallop_(b, sp, n, stand(b, neck=(0, 9, 0), head=(0, 6, 0)), 1, 5., (12., 8.), .075, (.27, .28), (.34, .26)); L = bauen(p, True, sp, reiter=lambda n: dict(lean=col(0, 17+3*S1(n, 1, .1), 0), kopf=col(0, -12, 0), aufrecht=.85, hand=(.03, 0, -.05), lanze=col(0, 24+2.5*S1(n, 1, .25), 0)))
    print('Hirsch', {k: round(float(v_), 1) for k, v_ in b.info.items()}); b.name = 'stag'; return aus, L, sp, gv
