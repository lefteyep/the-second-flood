"""HU_Cannon: the falcon gun.  A bronze mortar whose muzzle is a screaming falcon head (sculpted: brow, cere, hooked beak, tongue, layered hackles), on an iron-bound block carriage with spoked wheels.
Crew: the gunner with the burning linstock (left), the loader with the rammer (right).  Bones: gun > barrel, wheel.L, wheel.R, jaw; a_* gunner, b_* loader."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from kit.core import *
from kit.body import Body
from kit.char import Character
from kit.part import Part
from kit.sdf import Field
from kit import armor as ar, arms as am, cloth as cl, emblem, hard, moves, multi, mats as M
from kit.main import kit_main

R_W, AX, PIV, PITCH = .53, A(0, .02, .53), A(0, .06, .93), 24.          # wheel radius, axle, trunnions, elevation of the barrel
RB = rot(X, -PITCH); WX = .54
g2w = lambda v: np.asarray(v, float) @ RB.T + PIV                      # gun space (barrel along -Y, trunnions at 0) -> world

# ------------------------------------------------------------------ materials
def oldbronze(c, col='#96702F', **k):
    "cast bronze: dark warm patina in the depths, rubbed bright on the edges"
    r = M.steel(c, col=col, rough=.36, metal=.90, wear=1.15, dent=.5, light=(.93, .76, .44), scr=.5, dirt=.9, grad=.12, **k); d = np.clip(-c.curv * .9 - .5 * c.big, 0, 1) + .8 * (1 - c.ao); r['col'] = M.mix(r['col'], M.C('#2C1D10'), np.clip(d * .85, 0, .88)); v = sstep(.8, 1.9, M.fbm(c.P, .07, 3, off=2) + .9 * np.clip(-c.big, 0, 1)); r['col'] = M.mix(r['col'], M.C('#48604F'), v * .22); r['rough'] = np.clip(r['rough'] + .22 * np.clip(d, 0, 1) + .12 * v, 0, 1); r['metal'] = r['metal'] * (1 - .35 * np.clip(d, 0, 1)); return r
def apronhide(c, team=1):
    "team coloured leather apron: scuffed, powder burns, grease"
    r = M.cloth(c, team=team, wear=1., dirt=.9); P = c.P; s = sstep(.55, 1.5, M.fbm(P, .075, 4, .6, off=31)); b = sstep(1.15, 1.9, M.fbm(P, .03, 3, off=17)); k = np.clip(s * .75 + b * .6, 0, .85); r['col'] = M.mix(M.val(r['col'], np.full(len(P), .74)), M.C('#33291F'), k); r['team'] = r['team'] * (1 - .8 * k); r['rough'] = np.clip(r['rough'] - .18 + .15 * k, 0, 1); r['h'] = r['h'] + .0007 * np.abs(noise(P, .010, 4)); return r
def padded(c, col='#5A5346', size=.052, depth=.007):
    "padded jacket: horizontal rolls around the arms"
    r = M.cloth(c, col=col, wear=.9); a = c.uv[:, 1] / size + .10 * noise(c.P, .07); d = np.abs(a - np.round(a)); r['h'] = r['h'] + depth * np.sqrt(np.clip(d * 2, 0, 1)) + .0010 * np.sin(c.uv[:, 0] / .0065 + 2 * noise(c.P, .03)) * np.exp(-(d / .22) ** 2); r['col'] = M.val(r['col'], .56 + .50 * sstep(0, .24, d)); return r

# ------------------------------------------------------------------ the falcon
def falcon(draft, metal, eye_, dark, tongue):
    "gun space: neck at y -.20, crown up, beak toward -Y.  Real sculpture on a distance field"
    h = .0056 if not draft else .0095; f = Field((-.40, -1.36, -.50), (.40, .06, .50), h); f.mir = True; no = dict(mir=False)
    # neck and skull
    f.muscle([(0, -.08, -.005), (0, -.26, .0), (0, -.44, .035), (0, -.58, .060)], [.205, .232, .240, .205], k=.03, mat=1, **no)
    f.ell((0, -.60, .085), (.205, .250, .190), k=.07, mat=1, **no); f.ell((0, -.50, .17), (.150, .230, .125), k=.08, mat=1, **no)                    # skull, flat crown
    f.ell((.120, -.62, -.030), (.095, .165, .100), k=.06, mat=1)                                                                                                      # cheeks
    # upper beak: cere, culmen, hook
    f.muscle([(0, -.70, .125), (0, -.85, .150), (0, -1.00, .120), (0, -1.115, .020), (0, -1.150, -.110)], [.150, .146, .114, .062, .007], flat=.72, up=X, k=.035, mat=1, **no)
    f.muscle([(.105, -.70, .045), (.098, -.86, .052), (.062, -1.00, .035), (.018, -1.09, -.02)], [.040, .036, .030, .018], k=.03, mat=1)                                 # cutting edge (tomium)
    f.muscle([(0, -.72, .285), (0, -.86, .306), (0, -1.00, .245), (0, -1.12, .120)], [.012, .018, .014, .006], k=.03, mat=1, **no)                                      # culmen ridge
    # open lower mandible: a trough
    f.muscle([(.130, -.58, -.130), (.110, -.76, -.205), (.060, -.92, -.262), (0, -1.00, -.272)], [.055, .050, .042, .034], k=.03, mat=1); f.ell((0, -.76, -.225), (.105, .235, .045), rot(X, 17), k=.03, mat=1, **no); f.muscle([(0, -.40, -.20), (0, -.60, -.235), (0, -.78, -.262)], [.11, .080, .035], k=.06, mat=1, **no)
    # the gape
    f.muscle(GAPE[0], GAPE[1], k=.014, mode='sub', mat=None, **no); f.ell((0, -.88, -.105), (.088, .22, .072), rot(X, 15), k=.02, mode='sub', mat=None, **no)
    f.muscle([(0, -1.00, .105), (0, -1.085, .055), (0, -1.135, -.040), (0, -1.150, -.150), (0, -1.128, -.215)], [.080, .064, .044, .024, .003], flat=.78, up=X, k=.03, mat=1, **no)
    f.muscle([(.150, -.535, -.085), (.158, -.60, -.070), (.140, -.70, -.030), (.112, -.80, .010)], [.012, .026, .022, .010], k=.012, mat=1); f.muscle([(.150, -.535, -.085), (.150, -.62, -.125), (.120, -.74, -.180)], [.012, .024, .012], k=.012, mat=1)       # fleshy corners of the beak
    f.muscle([(0, -.52, -.120), (0, -.70, -.150), (0, -.84, -.178), (0, -.92, -.170)], [.050, .046, .034, .008], flat=.55, up=Z, k=.008, mat=4, **no)            # tongue
    f.op(lambda P: np.maximum(np.hypot(P[..., 0], P[..., 2] + .018) - .098, np.abs(P[..., 1] + .575) - .018) * np.float32(.9), (-.1, -.60, -.12), (.1, -.55, .09), k=.004, mat=1, mir=False); f.op(lambda P: np.maximum(np.hypot(P[..., 0], P[..., 2] + .018) - .072, np.abs(P[..., 1] + .50) - .16), (-.08, -.68, -.10), (.08, -.33, .07), k=.004, mode='sub', mat=3, mir=False)       # bore with its ring, deep in the throat
    # nostrils, cere border
    f.ell((.100, -.800, .190), (.030, .026, .016), rot(Y, 40), k=.006, mode='sub', mat=3); f.muscle([(.0, -.752, .290), (.080, -.752, .255), (.142, -.735, .165), (.150, -.715, .070)], [.013, .014, .014, .010], k=.012, mat=1)
    # eye: deep socket, ball, lids, the scowling brow shelf
    f.ell((.200, -.625, .120), (.062, .088, .058), rot(Z, 16) @ rot(X, -12), k=.03, mode='sub', mat=None); f.ball((.156, -.632, .118), .062, k=.001, mat=2)
    f.muscle([(.170, -.705, .098), (.205, -.655, .152), (.212, -.600, .162), (.196, -.545, .128)], [.008, .013, .014, .008], k=.008, mat=1); f.muscle([(.170, -.705, .092), (.203, -.650, .074), (.208, -.600, .078), (.196, -.545, .120)], [.008, .012, .012, .008], k=.008, mat=1)
    f.muscle([(.090, -.780, .170), (.150, -.715, .190), (.202, -.620, .216), (.205, -.500, .226), (.170, -.390, .200)], [.012, .030, .038, .030, .008], flat=.60, up=Z, k=.055, mat=1)
    f.muscle([(.182, -.520, .055), (.196, -.440, .030), (.190, -.340, .015)], [.016, .020, .008], k=.02, mode='sub', mat=None)                                                                       # groove behind the eye
    f.muscle([(.170, -.700, .060), (.202, -.640, .018), (.205, -.560, -.015), (.190, -.470, -.020)], [.010, .020, .024, .010], k=.02, mat=1)                                                        # cheek bone / malar stripe
    # feathers cut into the bronze: overlapping pointed tiles that grow toward the neck
    c0 = np.float32([0, 0, .03])
    def tiles(P, up=0):
        x, y, z = P[..., 0], P[..., 1], P[..., 2] - .03; a = np.arctan2(np.abs(x), z) / np.pi; s = (y + .80) + .05 * np.cos(a * np.pi); v = 9.6 * np.maximum(s, 0) ** .84; n = 8.; best = np.zeros(np.shape(x), np.float32); q_ = np.zeros(np.shape(x), np.float32)
        for dr in (1, 0):
            r = np.floor(v) + dr; u = a * n + .5 * (r % 2); w = u - np.round(u); t = v - r + 1.0; tip = 1.28 - 1.9 * np.abs(w) ** 1.5; ins = t < tip; e = np.clip((tip - t) * 2.2, 0, 1); hh = (.30 + .55 * np.clip(t / 1.3, 0, 1)) * (.55 + .45 * np.sqrt(e)) * (1 - .9 * np.abs(w) ** 2); quill = np.exp(-(w / .055) ** 2) * .16; best = np.where(ins, hh + quill, best); q_ = np.where(ins, w * 40 + t * 9, q_)
        return best, q_
    def mask(P):
        x, y, z = np.abs(P[..., 0]), P[..., 1], P[..., 2]; m = sstep(-.70, -.55, y + .30 * np.maximum(z - .10, 0) - .10 * sstep(.05, -.12, z)); eye = np.sqrt(((y + .625) / .13) ** 2 + ((z - .12) / .11) ** 2); m = m * sstep(1.0, 1.45, eye); top = sstep(.17, .22, z) * sstep(-.76, -.66, y); return np.maximum(m, top * sstep(.9, 1.5, eye)) * sstep(-.055, -.085, y) * (np.hypot(P[..., 0], P[..., 2] + .02) > .14)
    f.displace(lambda P: (.0215 * sstep(-.74, -.42, P[..., 1]) + .0085) * tiles(P)[0] * mask(P)); f.displace(lambda P: .0016 * noise(P, .035, 5))
    f.op(lambda P: P[..., 1] + np.float32(.10), f.lo, f.lo + f.n * f.h, k=.002, mode='int', mir=False)
    m = f.mesh(it=3); m.at['mat'] = np.select([m.at['mat'] == 2, m.at['mat'] == 3, m.at['mat'] == 4], [eye_, dark, tongue], metal); m.at['mat'] = np.where(m.at['mat'] == dark, metal, m.at['mat']); p = Part('falcon', m, 'barrel', tris=2600 if not draft else 2400, dens=1.05); p.weight = lambda V: (lambda q: 1 + 1.3 * (q[:, 1] < -.60) + 3.0 * (np.hypot(q[:, 1] + .628, q[:, 2] - .118) < .10))((V - PIV) @ RB); p.tiles, p.fmask = tiles, mask; return p
GAPE = ([(0, -.46, -.010), (0, -.66, -.036), (0, -.86, -.082), (0, -1.03, -.140)], [.085, .110, .106, .100])
def throat(q):
    "1 deep in the gape, 0 on the lips: darkness of the bore (gun space)"
    C = catmull(GAPE[0], 40); r = np.interp(np.linspace(0, 1, 40), np.linspace(0, 1, 4), GAPE[1]); from scipy.spatial import cKDTree
    d, j = cKDTree(C).query(q); return sstep(.012, -.006, d - r[j]) * sstep(-1.02, -.66, q[:, 1]) * (q[:, 1] < -.30)
def hackles(metal):
    "separate cast feathers: the raised crest and the ruff that breaks the silhouette"
    out = []; g = np.random.default_rng(4)
    def fe(a, y, r, L, w, lift, i):
        s, c = np.sin(a), np.cos(a); o = A(s, 0, c); t = A(c, 0, -s); d = unit(A(0, 1, 0) * np.cos(lift) + o * np.sin(lift)); p0 = A(0, y, .03) + o * r; n = unit(np.cross(d, t)); n = n * np.sign(n @ o); bend = lambda k: p0 + d * L * k + o * L * .20 * k ** 2 * np.sign(np.cos(lift)); out.append(hard.bar([bend(0) - d * .03, bend(.30), bend(.68), bend(1.)], np.array([.60, 1.0, .72, .04]) * w, 'barrel', f'hackle{i}', n=5, k=3, flat=.30, up=t, mat=metal, hi_n=18, keep='all')); q = out[-1]
        for sgn in (1, -1): q.line([bend(.02) + n * w * .30, bend(.5) + n * w * .28, bend(.93) + n * w * .06], .005, .003)
        for k in np.linspace(.10, .82, 9):
            for sgn in (1, -1): q.line([bend(k) + n * w * .28, bend(min(k + .14, .98)) + t * sgn * w * .95 + n * w * .05], .0032, -.0020)
    i = 0
    for y, r, L, w, lf, al in ((-.60, .185, .200, .044, 24, (0,)), (-.52, .205, .230, .048, 27, (-24, 24)), (-.42, .225, .245, .052, 30, (0, -44, 44)), (-.33, .225, .240, .052, 30, (-22, 22, -68, 68)), (-.24, .220, .215, .052, 28, (0, -44, 44, -92, 92)), (-.20, .215, .20, .050, 22, (-118, 118, -145, 145, 180))):
        for a in al: fe(np.radians(a + g.uniform(-3, 3)), y, r, L * g.uniform(.9, 1.1), w, np.radians(lf), i); i += 1
    return out
def ornament():
    "running vine for the barrel, box -1..1"
    P = [emblem.taper([(x, .34 * np.sin(x * 9.4)) for x in np.linspace(-1.05, 1.05, 30)], [.06, .06], n=90)]
    for i, x in enumerate(np.arange(-.92, 1., .334)): s = 1 if i % 2 else -1; P.append(emblem.taper([(x, 0), (x + .10, .45 * s), (x + .03, .80 * s), (x - .09, .66 * s), (x - .06, .48 * s)], [.05, .06, .06, .05, .01])); P.append(emblem.feather(x + .05, .1 * s, 40 * s, .34, .07, 20 * s))
    return emblem.Emblem(P)

def gun(C, draft):
    r = C.rig; bronze = C.mat(oldbronze); br2 = C.mat(oldbronze, col='#7C5A28'); iron = C.mat('iron', col='#4B4D52', rust=.22); wood = C.mat('wood', col='#4A3322', light='#8C6E4C', plank=.085, axis=X); spoke = C.mat('wood', col='#4F3725', light='#90714E'); beam = C.mat('wood', col='#4A3322', light='#8C6E4C'); gold = C.mat('gold', col='#A8854A'); dark = C.mat('plain', col='#0D0907'); tongue = C.mat(oldbronze, col='#6B4722'); eye_ = C.mat('eye', iris='#F0A018', white='#4A3012', centers=[g2w((s * .156, -.632, .118)) for s in (1, -1)], fwd=unit(RB @ A(0, -1, .1)), size=.66, glow=.55); team = C.mat('cloth', team=1); silver = C.mat('steel', col='#C3C6CB', rough=.38, metal=.75, dent=.3); rope = C.mat('plain', col='#8A7550', rough=.95); fal = emblem.falcon()
    # each eye looks to its own side
    fn, k = C.mats[eye_]; C.mats[eye_] = ((lambda c, a=k: side_eye(c, a)), {})
    r.add('gun', None, A(0, 0, 0), A(0, 0, .5), 0); r.add('barrel', 'gun', PIV, PIV + A(0, -.8, 0), 0)
    for S, s in (('L', 1), ('R', -1)): r.add('wheel.' + S, 'gun', AX + A(WX * s, 0, 0), None, 0)
    # ---- barrel
    F = falcon(draft, bronze, eye_, dark, tongue); F.xf(RB, PIV); inv = lambda P: (P - PIV) @ RB
    def barbs(P): q = inv(P); b_, x = F.tiles(q); return (np.sin(np.abs(x - np.round(x / 40) * 40) * 2.6 + 0 * b_) > .15) * F.fmask(q) * (b_ > .30)
    F.region(barbs, h=-.0014, tint=(.86, .84, .80)); F.region(lambda P: throat(inv(P)), tint=(.045, .038, .035)); C.add(F); [C.add(q.xf(RB, PIV)) for q in hackles(bronze)]
    L = lambda pr, name, mat, n=16, dens=1.: am.lathe([(rr, z) for rr, z in pr], 'barrel', name, n=n, axis=-Y, mat=mat, hi_n=72, dens=dens)
    tube_ = L([(.001, -.47), (.030, -.465), (.050, -.440), (.030, -.405), (.045, -.385), (.120, -.375), (.185, -.345), (.212, -.300), (.216, -.270), (.200, -.255), (.196, -.150), (.188, .02), (.186, .085), (.205, .095), (.212, .115), (.205, .135), (.215, .150), (.236, .170), (.240, .200), (.225, .222), (.15, .225)], 'tube', bronze, 14, 1.15); vine = ornament()
    # vine wrapped around the tube: u = angle, v = along
    tube_.region(lambda P: ornate(inv(P), vine, r=.19, y0=-.035, hv=.052, rep=2), br2, h=.0045) if False else None
    tube_ = C.add(tube_.xf(RB, PIV)); tube_.region(lambda P: ornate(inv(P), vine, .19, -.035, .056, 2), bronze, h=.0052, tint=(1.12, 1.10, 1.02)); tube_.region(lambda P: (np.abs(inv(P)[:, 1] - .20) < .05) * (np.sin(np.arctan2(inv(P)[:, 0], inv(P)[:, 2]) * 22) > .0), h=.0030, tint=(1.05, 1.05, 1.0)); tube_.region(lambda P: np.maximum.reduce([np.exp(-((inv(P)[:, 1] - y) / .003) ** 2) for y in (.030, -.100, .125, .285)]), h=-.003, tint=(.55, .5, .45))
    for s in (1, -1):
        C.add(am.lathe([(.075, .13), (.075, .20), (.068, .215), (.052, .22), (.052, .375), (.060, .38), (.060, .40), (.001, .402)], 'barrel', f'trunnion{s}', n=8, axis=X * s, c=PIV, mat=bronze)); C.add(hard.bar([PIV + RB @ (A(s * .045, .075, .185)), PIV + RB @ A(s * .055, .045, .262), PIV + RB @ A(s * .050, -.035, .262), PIV + RB @ A(s * .045, -.065, .185)], [.020, .017, .017, .020], 'barrel', f'dolphin{s}', n=6, k=5, mat=bronze, up=X))
    vent = g2w((0, .235, .215)); C.add(am.lathe([(.036, -.03), (.036, .012), (.022, .02), (.016, .012), (.001, .010)], 'barrel', 'vent', n=8, axis=RB @ Z, c=vent, mat=br2)); C.vent = vent
    # ---- block carriage: planked body between the wheels, four iron hoops, crest plate, cheeks
    prof = [(-.265, .46), (-.285, .56), (-.265, .67), (-.19, .735), (.19, .735), (.27, .67), (.29, .56), (.27, .46), (.18, .385), (-.18, .385)]; pr = np.array(prof)
    def block(x0, x1, grow, name, mat, n=1, dens=1., bev=.008):
        c0 = pr.mean(0); P = c0 + (pr - c0) * (1 + grow / .28); P = hard.smooth_poly(P, 3, (0, 2, 3, 4, 5, 7, 8, 9)); return hard.slab(P, 'gun', name, thick=x1 - x0, bevel=bev, edge=(x1 - x0) / 2 - bev, warp=lambda v: np.c_[v[:, 2] + (x0 + x1) / 2, v[:, 0], v[:, 1]], mat=mat, lo_step=.25, lo_inner=1., simp=.006, step=.010, dens=dens)
    bd = C.add(block(-.405, .405, 0, 'block', wood, dens=1.)); [bd.region(lambda P, z=z: np.exp(-((P[:, 2] - z) / .0035) ** 2) * (np.abs(P[:, 1]) > .2), h=-.004, tint=(.35, .33, .32)) for z in (.475, .565, .655)]; [bd.region(lambda P, y=y: np.exp(-((P[:, 1] - y) / .0035) ** 2) * (P[:, 2] > .70), h=-.004, tint=(.35, .33, .32)) for y in (-.09, .01, .11)]
    for s in (1, -1):
        for x0, w in ((.355, .070), (.155, .046)): hp = C.add(block(s * x0 - w / 2 + s * w * .0, s * x0 + w / 2, .018 if w > .05 else .012, 'hoop', iron, dens=1.)); c0 = pr.mean(0); q = hard._resample((c0 + (pr - c0) * (1 + .018 / .28)), .085); hp.dots(np.c_[np.full(len(q), s * x0), q], .011, .007, iron)
        # cheeks that carry the trunnions
        ck = hard.slab(hard.smooth_poly([(-.17, .70), (-.115, .90), (-.060, .975), (.005, .985), (.030, .930), (.090, .930), (.115, .985), (.180, .975), (.215, .88), (.255, .70)], 3, (0, 3, 4, 5, 6, 9)), 'gun', f'cheek{s}', thick=.085, bevel=.010, edge=.033, warp=lambda v, s=s: np.c_[v[:, 2] + s * .285, v[:, 0], v[:, 1]], mat=beam, lo_step=.10, lo_inner=1., simp=.004, step=.007); ck.trim(.028, .004, iron); C.add(ck); ck.dots([(s * (.285 + o), y, z) for o in (.040, -.040) for y, z in ((-.10, .76), (.0, .80), (.11, .80), (.19, .76))], .013, .008, iron)
        C.add(hard.bar([(s * .285, -.030, .935), (s * .285, .0, .995), (s * .285, .06, 1.018), (s * .285, .12, .995), (s * .285, .150, .935)], [.030], 'gun', f'capsq{s}', n=5, k=4, flat=.34, up=Y, mat=iron)) if False else None
        C.add(hard.plate(lambda u, v, s=s: np.stack([s * .285 + (v - .5) * .098, .06 + np.sin((u - .5) * np.pi * 1.10) * -.088, .938 + np.cos((u - .5) * np.pi * 1.10) * .088], -1), 'gun', f'capsquare{s}', nu=6, nv=1, thick=.016, mat=iron, lip=.012, out=Z).dots([(s * .285, -.022, .972), (s * .285, .142, .972)], .014, .009, iron))
        # wheels
        wheel(C, S := 'L' if s > 0 else 'R', s, spoke, iron, gold)
    # crest plate on the front
    fy = -.297; pl = hard.slab([(-.110, -.150), (.110, -.150), (.110, .150), (-.110, .150)], 'gun', 'crest', thick=.026, bevel=.006, edge=.007, warp=lambda v: np.c_[v[:, 0], fy - v[:, 2] + .06 * np.abs(v[:, 1] / .15) ** 2.5 * .35, v[:, 1] + .565], mat=iron, lo_step=.12, lo_inner=1., simp=.001, dens=1.6); C.add(pl); pl.region(lambda P: ((np.abs(P[:, 0]) < .080) & (np.abs(P[:, 2] - .565) < .120) & (P[:, 1] < fy + .01)).astype(float), team, h=-.004); pl.region(lambda P: (((np.abs(np.abs(P[:, 0]) - .083) < .004) & (np.abs(P[:, 2] - .565) < .126) | (np.abs(np.abs(P[:, 2] - .565) - .123) < .004) & (np.abs(P[:, 0]) < .086)) & (P[:, 1] < fy + .01)).astype(float), gold, h=.002); pl.emblem(fal, (0, fy, .565), X, Z, .088, h=.004, mat=silver, n=FRONT, depth=1.); pl.dots([(x, fy, .565 + z) for x in (-.097, .097) for z in (-.136, 0, .136)], .009, .006, iron)
    # axle, trail with shoe and handspikes, elevating wedge, ropes, ammunition box
    C.add(hard.bar([AX - A(WX + .02, 0, 0), AX + A(WX + .02, 0, 0)], [.045], 'gun', 'axle', n=6, k=1, mat=iron)); C.add(hard.bar([(0, .20, .60), (0, .62, .42), (0, 1.12, .175), (0, 1.36, .085)], [.075, .074, .062, .052], 'gun', 'trail', n=4, k=4, flat=1.25, up=Z, mat=beam, squash=.35)); tr = C.parts[-1]
    for y0, y1 in ((.40, .47), (.80, .86), (1.20, 1.36)): z = lambda y: np.interp(y, [.2, .62, 1.12, 1.36], [.60, .42, .175, .085]); ry = lambda y: np.interp(y, [.2, .62, 1.12, 1.36], [.075, .074, .062, .052]); C.add(hard.bar([(0, y0, z(y0)), (0, y1, z(y1))], [ry(y0) + .007, ry(y1) + .007], 'gun', 'trailband', n=4, k=1, flat=1.22, up=Z, mat=iron, squash=.35))
    C.add(am.torus(A(0, 1.43, .10), X, .050, .012, 'gun', 'lunette', mat=iron, n=8, k=4)); C.add(hard.bar([(-.30, 1.16, .20), (.30, 1.16, .20)], [.021, .025, .025, .021], 'gun', 'handspike', n=6, k=3, mat=spoke)); C.add(hard.slab([(-.02, -.015), (.22, -.015), (.22, .075), (-.02, .012)], 'gun', 'quoin', thick=.17, bevel=.008, edge=.075, warp=lambda v: np.c_[v[:, 2], v[:, 0] + .10, v[:, 1] + .745], mat=beam, lo_step=.3, lo_inner=1., simp=.002))
    bx = hard.slab([(-.13, -.085), (.13, -.085), (.13, .085), (-.13, .085)], 'gun', 'ammobox', thick=.17, bevel=.008, edge=.076, warp=lambda v: np.c_[v[:, 0], v[:, 2] * 1. + .54, v[:, 1] + .60], mat=wood, lo_step=.3, lo_inner=1., simp=.002); C.add(bx); bx.region(lambda P: (np.minimum(.13 - np.abs(P[:, 0]), np.minimum(np.abs(P[:, 0] - .06), np.abs(P[:, 0] + .06))) < .013).astype(float), iron, h=.003)
    for x, y in ((-.06, .50), (.06, .50), (0, .585)): C.add(ball(A(x, y, .705), .054, iron))
    C.meta['muzzle'] = (PIV + rot(X, -PITCH - 2) @ A(0, -.98, -.06)).tolist(); return iron, beam
def side_eye(c, a):
    r = None; P = c.P
    for i, s in enumerate((1, -1)):
        k = P[:, 0] * s > 0; q = type('q', (), {})()
        for n, v in c.__dict__.items(): setattr(q, n, v[k] if isinstance(v, np.ndarray) and len(v) == len(P) else v)
        o = M.eye(q, iris=a['iris'], white=a['white'], centers=[a['centers'][i]], fwd=unit(RB @ unit(A(s * .90, -.44, .04))), size=a['size'], glow=a['glow'])
        if r is None: r = {n: np.zeros((len(P),) + v.shape[1:]) for n, v in o.items()}
        for n, v in o.items(): r[n][k] = v
    r['metal'][:] = 0; r['rough'][:] = .30; return r
def ornate(q, E, r, y0, hv, rep):
    a = np.arctan2(q[:, 0], q[:, 2]) / np.pi; u = ((a * rep + 1) % 2) - 1; return ((E(u, (q[:, 1] - y0) / hv) > 0) & (np.abs(q[:, 1] - y0) < hv * 1.05) & (np.hypot(q[:, 0], q[:, 2]) > r * .85)).astype(float)
def ball(c, r, mat):
    p = am.lathe([(.001, -r), (r * .5, -r * .866), (r * .866, -r * .5), (r, 0), (r * .866, r * .5), (r * .5, r * .866), (.001, r)], 'gun', 'shot', n=6, c=c, mat=mat); return p
def wheel(C, S, s, wood, iron, gold):
    "eight-spoked wheel: felloes, riveted iron tyre with side flanges, dished hub plate with bolts"
    c = AX + A(WX * s, 0, 0); R = R_W; w = .085; b = 'wheel.' + S; F = frame(X, Z); P = lambda a, r, o=0.: c + X * o + (F[:, 0] * np.cos(a) + F[:, 1] * np.sin(a)) * r; N = 18
    fl = am.lathe([(R * .80, -w * .40), (R * .90, -w * .40), (R * .90, w * .40), (R * .80, w * .40), (R * .80, -w * .40)], b, 'felloe', n=N, c=c, axis=X, mat=wood, hi_n=96); [fl.line([P(a, R * .78, s * w * .41), P(a, R * .92, s * w * .41)], .005, -.003) for a in np.arange(8) * np.pi / 4]; C.add(fl)
    ty = am.lathe([(R * .885, -w * .52), (R * .975, -w * .54), (R, -w * .46), (R, w * .46), (R * .975, w * .54), (R * .885, w * .52)], b, 'tyre', n=N, c=c, axis=X, mat=iron, hi_n=96, dens=1.05); ty.dots(np.array([P(a, R * .935, o * w * .53) for a in (np.arange(16) + .5) / 16 * 2 * np.pi for o in (-1, 1)]), .012, .008, iron); C.add(ty)
    for i in range(8): a = (i + .5) / 8 * 2 * np.pi; C.add(hard.bar([P(a, R * .16), P(a, R * .45), P(a, R * .82)], np.array([.068, .050, .060]) * R, b, 'spoke', n=4, k=2, mat=wood, flat=.86, up=X, squash=.5))
    hb = am.lathe([(R * .16, -.075 * s), (R * .245, -.040 * s), (R * .250, .046 * s), (R * .205, .056 * s), (R * .165, .060 * s), (R * .160, .110 * s), (R * .175, .116 * s), (R * .170, .140 * s), (R * .105, .148 * s), (R * .090, .158 * s), (.001, .162 * s)], b, 'hub', n=9, c=c, axis=X, mat=iron, hi_n=72, dens=1.1); hb.dots(np.array([P(a, R * .215, s * .054) for a in np.arange(8) * np.pi / 4]), .011, .007, iron); hb.region(lambda q: (np.linalg.norm(q - c - A(s * .155, 0, 0), axis=1) < R * .10).astype(float), gold, h=.002); hb.region(lambda q: (np.abs((q - c)[:, 0] * s - .086) < .022).astype(float), wood); C.add(hb)

# ------------------------------------------------------------------ the crew
def man(name, draft, kind):
    a = kind == 'a'; b = Body(1.76 if a else 1.80, 'human', legsp=2.4, sh=.140 if a else .134, arm=1.36, leg=1.30, wa=1.22 if a else 1.10, ch=1.24, belly=.45 if a else .25, hd=1.14, hand=1.30, foot=1.16, nk=1.35); c = Character(name, b, draft=draft); H = b.H; r = c.rig; u = b.hs; J = b.J
    skin = c.mat('skin', col='#A5745A' if a else '#AE7F66', crease=.7, light=1.08); eye = c.mat('eye', iris='#4A3A24', white='#B9B0A0', centers=[b.h(s * .116, -.330, .487) for s in (1, -1)]); mouth = c.mat('skin', col='#6E4338'); teeth = c.mat('bone'); c.alias = {250: eye, 251: teeth, 252: mouth}
    steel = c.mat('steel', col='#6C727B', rough=.40, rust=.10, dent=1.5); gold = c.mat('gold', col='#A8854A'); lea = c.mat('leather', col='#43301F', light='#7F674E'); dlea = c.mat('leather', col='#2C2119', light='#6B5946'); apron = c.mat(apronhide); jack = c.mat(padded, col='#5C5547' if a else '#4C4640'); tr = c.mat('cloth', col='#3F3A33'); sole = c.mat('leather', col='#211812'); hair = c.mat('hair', col='#241A13', light='#5B4633') if a else c.mat('hair', col='#5A2F18', light='#9A6238'); glass = c.mat('plain', col='#5E6A70', rough=.12, metal=.4); wood = c.mat('wood', col='#523A26', light='#92734F'); wool = c.mat('fur', col='#6E6250', light='#A89A80')
    f = b.sculpt(h=.0058 if not draft else .0095, hands='grip', skin=skin); hm = lambda V: b.hand_mask(V)
    f.displace(lambda P: .006 * sstep(b.T(0, 0, .83)[2], b.T(0, 0, .78)[2], P[..., 2]) * sstep(.02, .06, np.minimum(np.linalg.norm(P - J['hand.L'], axis=-1), np.linalg.norm(P - J['hand.R'], axis=-1)) - .055))
    m = f.multires([(b.h(-.6, -.62, -.12), b.h(.6, .55, 1.06), .0030 if not draft else .005)]); z = m.V[:, 2]; arm = np.abs(m.V[:, 0]) > .13 * H; hand = hm(m.V); m.at['mat'] = np.where(hand, m.at['mat'], np.where((z < .50 * H) & ~arm, tr, np.where((z < b.T(0, 0, .845)[2]) | (np.abs(m.V[:, 0]) > .046 * H) & (z < b.h(0, 0, .02)[2]), jack, m.at['mat']))); b.limb_uv(m)
    p = Part('body', m, 'skin', tris=1570, dens=.85, keep='cull'); hz = b.h(0, 0, -.02)[2]; p.src = f.mesh(); p.zones = [(lambda q: (q[:, 2] > hz) & (np.abs(q[:, 0]) < .8 * u), 1.6)]; p.weight = lambda V: 1 + 1.2 * (V[:, 2] > hz); h0 = b.h(0, 0, 0); Hq = lambda P: (P - h0) / u
    p.region(lambda P: (lambda q: sstep(.36, .22, q[:, 2] + .15 * np.abs(q[:, 0])) * sstep(-.12, .0, q[:, 2]) * (q[:, 1] < -.02))(Hq(P)), tint=(.42, .36, .33)); p.region(lambda P: (lambda q: sstep(.9, 1.6, M.fbm(P, .03, 3, off=9)) * (q[:, 2] < .8) * (q[:, 2] > 0))(Hq(P)), tint=(.62, .60, .60)); p.crop(lambda C_: (C_[:, 2] < J['knee.L'][2] - .11)); c.add(p)
    r.chain('robF', 'hips', [(0, -.135, .57 * H), (0, -.175, .42 * H), (0, -.195, .27 * H)], stiff=.42); r.chain('robB', 'hips', [(0, .125, .57 * H), (0, .15, .42 * H), (0, .16, .30 * H)], stiff=.42)
    # ---- apron: bib with riveted border, long skirt open at the back; jacket tails behind
    W = hard.Wrap(b.f, b.T(0, .004, .800), b.T(0, .004, .560), th=(-66, 66), off=.017, relax=4, rmax=.34); bib = c.add(hard.plate(hard.edgecurve(lambda uu, v: W(uu, v) + FRONT * (.004 * np.sin(uu * 21 + v * 5) * v)[..., None], lo=lambda uu: .40 * np.clip(np.abs(uu * 2 - 1) - .52, 0, 1) ** .7), {'chest': .7, 'spine': .3}, 'bib', nu=10, nv=5, thick=.007, mat=apron)); bib.trim(.012, .0022, lea); bib.trim(.002, .0012, gold, at=.0145)
    rw = cl.robe_weights(b, r, follow=.86); ap = c.add(cl.ring_skirt(b, rw, .578, .285, off=(.022, .060), th=(-112, 112), n_folds=5, depth=.013, mat=apron, nu=14, nv=5, name='apron', thick=.007, seed=2 if a else 5, dens=1.05)); ap.trim(.016, .0024, lea); ap.trim(.0024, .0014, gold, at=.0185)
    c.add(cl.ring_skirt(b, rw, .572, .400, off=(.012, .034), n_folds=6, depth=.008, mat=jack, nu=14, nv=3, name='tails', seed=4))
    for s in (1, -1):      # braces over the shoulders with buckles
        X_ = [b.T(s * .052, -.085, .765), b.T(s * .060, -.050, .815), b.T(s * .062, .010, .838), b.T(s * .052, .062, .800), b.T(s * .010, .080, .700), b.T(-s * .040, .070, .600)]; st = c.add(hard.strap(X_, {'chest': .85, 'spine': .15}, f, w=.034, thick=.006, off=.013, mat=lea, n=7, name=f'brace{s}')); q = b.T(s * .054, -.06, .772); d = b.f.rays(q[None] * [1, 0, 1], FRONT[None], 0, .4)[0]; c.add(hard.buckle(A(q[0], -d - .030, q[2]), Z, FRONT, 'chest', w=.036, h=.044, r=.0042, mat=gold, name=f'bk{s}', tris=44))
    c.add(ar.belt(b, lea, z=.582, w=.046, off=.036, buckle_mat=gold, thick=.010)); c.add(ar.belt(b, dlea, z=.548, w=.028, off=.040, tilt=.024, name='belt2', thick=.008, studs=gold)); c.add(am.pouch(b, lea, at=(.105 if a else -.105, -.045, .520), size=(.088, .100, .055), trim=gold)); c.add(am.pouch(b, dlea, at=(-.09 if a else .09, .085, .535), size=(.10, .085, .05), trim=gold, name='pouch2'))
    hw = {'hips': .7, ('thigh.R' if a else 'thigh.L'): .3}; hx = -1 if a else 1; hp = A(hx * .172, -.085, .535 * H); c.add(hard.bar([hp + A(0, .0, .05), hp + A(hx * .012, -.022, -.03), hp + A(hx * .020, -.035, -.115), hp + A(hx * .020, -.015, -.185)], [.033, .029, .018, .008], hw, 'horn', n=6, k=4, mat=c.mat('horn', col='#3B2E22'), up=Y)); c.add(am.lathe([(.036, -.012), (.036, .012), (.014, .018), (.012, .035), (.001, .036)], hw, 'horncap', n=7, c=hp + A(0, 0, .05), axis=Z, mat=gold))
    # ---- collar, bracers, boots
    cw = c.add(cl.cowl(b, {'chest': .8, 'neck': .2}, mat=c.mat('cloth', team=1, weave=.8), r=(.056, .094), z=(.874, .806), nu=18, nv=4, off=.028, depth=.011, rolls=2.2, field=f, name='collar')); cw.trim(.0024, -.0014, None, at=.012, line=False); cw.region(lambda P: np.ones(len(P)), tint=(.86, .86, .88))
    for S in 'LR':
        lm, d_, fr, ou = b.limb('elbow.' + S, 'wrist.' + S); v = c.add(ar.limb_plate(b, 'elbow.' + S, 'wrist.' + S, 'fore.' + S, steel if S == 'R' else lea, v=(.30, .98), off=.013, flare=(.008, .006), front=ou, nu=9, nv=2, trim=gold if S == 'R' else dlea, name='bracer.' + S)); [v.line(v.W(np.linspace(0, 1, 40), np.full(40, k)), .008, .003, dlea if S == 'L' else steel) for k in (.33, .66)]; v.dots(np.concatenate([v.W(np.linspace(.05, .95, 7), np.full(7, k)) for k in (.33, .66)]), .0055, .003, gold)
        c.add(ar.boot(b, S, lea, sole, top=.150, tris=250, cuff=.014, shaft=1.10)); bt = c.parts[-1]; an = J['ankle.' + S]; td = unit(A(.22 * ar.side(S), -1, 0)); dx = lambda P, an=an, td=td: ((P - an) @ td) / H; bt.region(lambda P, dx=dx, an=an: ((np.abs(dx(P) + .55 * (P[:, 2] - an[2]) / H - .030) < .008) & (P[:, 2] > .02 * H)).astype(float), dlea, h=.0026); [bt.region(lambda P, k=k: (np.abs(P[:, 2] / H - k) < .008).astype(float), dlea, h=.003) for k in (.095, .135)]; bt.region(lambda P: np.exp(-((P[:, 2] - .013 * H) / .0016) ** 2), h=-.0018, tint=(.5, .5, .5))
    # ---- kettle hat, goggles, beard
    c.add(am.helm_kettle(b, steel, gold if a else steel, brim=.13)); hat = c.parts[-1]; hat.tris = 340; hat.dots(b.h(0, -.42, .88), .012, .005, gold)
    if a: c.add(goggles(b, steel, glass, dlea, .50, -.415))
    else: c.add(goggles(b, gold, glass, dlea, .50, -.415))
    c.add(beard(b, hair, L=.42 if a else .52, w=.225, seed=1 if a else 6))
    return c, dict(lea=lea, dlea=dlea, steel=steel, gold=gold, wood=wood, wool=wool)
def goggles(b, fr, glass, strap_, z, y):
    "brass or iron cups with leather cushions, bridge and strap"
    u = b.hs; out = [hard.strap([b.h(np.sin(t) * .345, -np.cos(t) * .405 + .02, z + .015) for t in np.linspace(-np.pi, np.pi, 13)[:-1]], 'head', None, w=.024, thick=.005, mat=strap_, closed=True, name='gogglestrap', n=8)]
    for s in (1, -1):
        c = b.h(s * .128, y, z); ax = unit(A(s * .30, -1, -.03)); g = am.lathe([(.112 * u, -.070 * u), (.118 * u, -.020 * u), (.100 * u, -.008 * u), (.104 * u, .045 * u), (.086 * u, .058 * u), (.080 * u, .030 * u), (.001, .044 * u)], 'head', 'goggle', n=8, c=c, axis=ax, mat=fr, dens=1.5); rad = lambda P, c=c, ax=ax: np.linalg.norm(P - c - ((P - c) @ ax)[:, None] * ax, axis=1); g.region(lambda P, rad=rad: (rad(P) < .080 * u).astype(float), glass); g.region(lambda P, rad=rad, c=c: ((rad(P) < .070 * u) & ((P - c) @ unit(A(-.5, 0, 1)) > .018 * u) & ((P - c) @ unit(A(-.5, 0, 1)) < .040 * u)).astype(float), tint=(1.9, 1.9, 1.9)); g.region(lambda P, c=c, ax=ax: (((P - c) @ ax) < -.012 * u).astype(float), strap_); out.append(g)
    out.append(hard.bar([b.h(-.04, y - .03, z), b.h(0, y - .045, z + .012), b.h(.04, y - .03, z)], [.018 * u], 'head', 'gbridge', n=4, k=2, mat=fr)); return out
def beard(b, mat, L=.42, w=.22, seed=1):
    "full beard: one sculpted mass that follows the jaw, with carved strands and a ragged lower edge, plus a few loose locks"
    u = b.hs; p = b.h; f = Field(p(-.45, -.80, -.62), p(.45, .10, .52), .0042 * b.H / 1.8); g = np.random.default_rng(seed); mu = lambda P, r, k=.05: f.muscle([p(*q) for q in P], np.array(r) * u, k=k * u, mat=1, mir=False)
    for s in (1, -1): mu([(s * .285, -.02, .44), (s * .275, -.10, .26), (s * .200, -.26, .10), (s * .06, -.36, .02)], [.030, .062, .092, .110]); mu([(0, -.468, .275), (s * .075, -.452, .262), (s * .150, -.385, .195), (s * .175, -.355, .09)], [.024, .038, .036, .012], .02)
    mu([(0, -.355, .06), (0, -.375, -.10), (0, -.36, .05 - L)], [.125, .120, .020], .08); mu([(.10, -.32, .05), (.11, -.33, -.08), (.07, -.33, .10 - L)], [.09, .085, .012], .06); mu([(-.10, -.32, .05), (-.11, -.33, -.08), (-.07, -.33, .08 - L)], [.09, .085, .012], .06); f.muscle([p(0, -.40, .155), p(0, -.47, .150)], np.array([.022, .020]) * u, k=.01 * u, mode='sub', mir=False); z0 = p(0, 0, 0).astype(np.float32)
    f.displace(lambda P: (lambda q: .0062 * np.sin(np.arctan2(q[..., 0], -q[..., 1]) * 26 + 2.2 * np.sin(q[..., 2] * 9 + seed) + 1.2 * noise(P, .05)) + .003 * np.sin(np.arctan2(q[..., 0], -q[..., 1]) * 57 + 3 * np.sin(q[..., 2] * 13)))((P - z0) / np.float32(u))); m = f.mesh(mats=False); q = (m.V - p(0, 0, 0)) / u; m.set(uv=np.stack([np.arctan2(q[:, 0], -q[:, 1]) * .38 * u + .010 * np.sin(q[:, 2] * 9), m.V[:, 2]], 1), t=np.full(len(m.V), .5), edge=1.)
    out = [Part('beard', m, 'head', tris=330, mat=mat, dens=1.25)]
    return out
def linstock(b, m, fire, ember, bind='prop.R'):
    "short pitch torch in an iron cup (built along +Z)"
    H = b.H; k = dict(bind=bind, held=True); pv = [hard.bar([(0, 0, -.16), (0, 0, .15)], [.0165, .0185], name='torch', n=6, k=1, mat=m['wood'], **k), am.lathe([(.018, .11), (.026, .13), (.034, .20), (.037, .27), (.030, .27), (.001, .262)], bind, 'cup', n=8, c=(0, 0, 0), mat=m['steel'], held=True)]
    for i, (dx, dy, L, r) in enumerate(((0, 0, .175, .030), (.014, .008, .120, .021), (-.012, -.012, .100, .019))): pv.append(hard.bar([(dx, dy, .255), (dx * 1.5, dy * 1.4, .255 + L * .30), (dx * .7 + .012, dy, .255 + L * .68), (dx * 1.2 - .004, dy, .255 + L)], np.array([.55, 1.0, .55, .02]) * r, 'flame' if bind != 'x' else bind, f'flame{i}', n=5, k=3, mat=fire if i else ember, held=True, keep='all'))
    return pv
def rammer(b, m):
    "ramrod with fleece head and iron hook at the other end"
    k = dict(bind='prop.R', held=True); L0, L1 = .62, .88; ps = [hard.bar([(0, 0, -L0), (0, 0, L1)], [.0165, .0185, .0165], name='rod', n=6, k=2, mat=m['wood'], **k), am.lathe([(.017, L1 - .05), (.030, L1 - .04), (.030, L1 - .02), (.052, L1), (.060, L1 + .05), (.060, L1 + .14), (.045, L1 + .19), (.001, L1 + .20)], 'prop.R', 'fleece', n=9, mat=m['wool'], held=True), am.lathe([(.001, -L0 - .11), (.026, -L0 - .10), (.028, -L0 + .02), (.017, -L0 + .03)], 'prop.R', 'ferrule', n=8, mat=m['steel'], held=True)]
    ps[1].dots(np.random.default_rng(2).normal(size=(160, 3)) * 0 + np.array([(np.cos(t * 2.4) * .061, np.sin(t * 2.4) * .061, L1 + .02 + .15 * t / 160) for t in range(160)]), .008, .006); return ps

def make(draft=False):
    C = Character('HU_Cannon', None, height=1.9, draft=draft, tex=2048); iron, beam = gun(C, draft)
    C.a, ma = man('a', draft, 'a'); C.b, mb = man('b', draft, 'b'); fire = C.a.mat('glow', col='#FF6A14', power=.95); ember = C.a.mat('glow', col='#FFB040', power=1.05)
    b = C.a.body; cc, d_, p_, g_ = b.hand_frame('R'); C.torch = g_; C.a.rig.add('flame', 'prop.R', cc + g_ * .262, None, 0); C.a.add(ar.in_hand(b, 'R', linstock(b, ma, fire, ember))); C.b.add(ar.in_hand(C.b.body, 'R', rammer(C.b.body, mb)))
    for c in (C.a, C.b): c.tuck('body', ['bib', 'apron', 'tails', 'bracer*', 'boot*', 'collar']); c.tuck('tails', 'apron', .008); c.tuck(['bib', 'apron', 'tails'], ['belt', 'belt2'], .004); c.tuck('body', ['brace*'], .004, .03); c.tuck(['brace1', 'brace-1', 'bib'], 'collar', .007, .05)
    multi.join(C, C.a, (.66, .98, 0), 10, 'a_'); multi.join(C, C.b, (-.66, 1.02, 0), -10, 'b_'); C.webp_q = dict(base=50, normal=34, orm=27); return C, None

# ------------------------------------------------------------------ clips
P_ = moves.put
moves.STANCE['hu_gunner'] = {**moves.STANCE['unarmed'], 'hips': (0, 0, -.045), 'hipr': (3, 0, 4), 'chest': (3, 0, 0), 'handR': (.20, .52, -.20), 'wdR': (.10, .22, 1), 'elR': (.7, -.3, -.8), 'handL': (.20, .24, -.68), 'wdL': (-.3, .8, .2), 'elL': (.5, -.8, -.4), 'footL': (.06, .13, 0), 'head': (-2, 0, 8)}
moves.STANCE['hu_loader'] = {**moves.STANCE['unarmed'], 'hips': (0, 0, -.05), 'hipr': (4, 0, -8), 'handR': (.34, .42, -.34), 'wdR': (.10, .05, 1), 'elR': (.8, -.4, -.6), 'handL': (.20, .30, -.62), 'wdL': (-.3, .8, .4), 'elL': (.5, -.8, -.4), 'footR': (.06, .12, 0), 'footL': (.08, -.14, 0), 'head': (-2, 0, -8)}
G_ = moves.STANCE['hu_gunner']; L_ = moves.STANCE['hu_loader']
moves.ATTACK['hu_gunner'] = lambda st, D: {0: st, .20 * D: P_(st, hips=(0, .03, -.06), hipr=(4, 0, -4), chest=(2, 0, -8), handR=(.26, .42, .20), wdR=(.15, .25, 1), handL=(.28, .14, -.55), head=(-4, 0, 4)), .345 * D: P_(st, hips=(-.03, .13, -.13), hipr=(12, 0, -14), spine=(7, 0, -4), chest=(9, 0, -10), handR=(.24, .80, -.22), wdR=(.30, .92, -.12), elR=(.8, -.1, -.6), handL=(.34, .0, -.30), head=(-8, 0, -14), footL=(.07, .28, 0)), .395 * D: P_(st, hips=(-.03, .13, -.14), hipr=(13, 0, -13), spine=(7, 0, -4), chest=(10, 0, -9), handR=(.24, .80, -.30), wdR=(.30, .90, -.24), elR=(.8, -.1, -.6), handL=(.28, .12, -.05), head=(2, 0, 10), footL=(.07, .28, 0)),
    .50 * D: P_(st, hips=(.03, -.10, -.20), hipr=(18, 0, 30), spine=(12, 0, 6), chest=(16, 0, 8), handR=(.42, .20, -.10), wdR=(.30, -.10, 1), handL=(-.02, .30, .22), wdL=(-.7, .1, .7), elL=(.9, .3, .1), head=(20, 0, 20), footL=(.07, .16, 0), footR=(.10, -.22, 0)), .72 * D: P_(st, hips=(.01, -.05, -.11), hipr=(10, 0, 20), chest=(8, 0, 4), handR=(.30, .40, -.15), wdR=(.15, .10, 1), handL=(.10, .34, .06), head=(4, 0, 12), footR=(.08, -.18, 0)), D: st}
moves.ATTACK['hu_loader'] = lambda st, D: {0: st, .20 * D: P_(st, hips=(0, -.02, -.10), hipr=(8, 0, -16), chest=(8, 0, -6), handR=(.42, .36, -.30), handL=(.12, .24, .08), wdL=(-.6, .2, .8), elL=(1, .2, -.2), head=(6, 0, -8)), .37 * D: P_(st, hips=(0, -.05, -.17), hipr=(15, 0, -22), spine=(11, 0, -4), chest=(13, 0, -6), handR=(.46, .32, -.28), wdR=(.22, .0, 1), handL=(.0, .12, .20), wdL=(-.7, .1, .7), elL=(1, .4, 0), head=(16, 0, -12)),
    .46 * D: P_(st, hips=(0, -.12, -.25), hipr=(22, 0, -26), spine=(14, 0, -4), chest=(16, 0, -6), handR=(.50, .26, -.18), wdR=(.30, -.12, 1), handL=(.0, .12, .20), wdL=(-.7, .1, .7), elL=(1, .4, 0), head=(20, 0, -14), footL=(.08, -.24, 0)), .72 * D: P_(st, hips=(0, -.03, -.10), hipr=(9, 0, -14), chest=(6, 0, -2), handL=(.22, .30, -.25), head=(0, 0, -6), footL=(.08, -.20, 0)), D: st}
moves.RUNPOSE['hu_gunner'] = (((.26, .44, -.10), (.01, .03, .03), (.18, .15, 1), (.03, .05, 0)), ((-.06, .74, -.36), (0, .02, .02), (-.9, .3, .3), (0, 0, 0))); moves.RUNPOSE['hu_loader'] = (((.36, .30, -.40), (.01, .05, .03), (.12, .22, 1), (.02, .06, 0)), ((-.06, .74, -.36), (0, .02, .02), (-.9, .3, .3), (0, 0, 0)))
def clips(C):
    D = 1.3; kw = dict(walk=2.2, kind='walk', attack=D, lean=14, death_s=0) if False else dict(walk=2.2, kind='walk', attack=D, lean=14)
    a = moves.make(multi.view(C, C.a), 'hu_gunner', **kw); b = moves.make(multi.view(C, C.b), 'hu_loader', death='back', **kw); b['death'] = late(b['death'], 4)
    b['walk'] = half(b['walk'])                                                                                                # out of step with the gunner
    m = lambda n, k, d, **q: multi.merge(C, multi.machine(C, k, d, n=len(a[n].Q), **q), [a[n], b[n]]); w = a['walk']; T = (len(w.Q) - 1) / 30; turn = round(np.degrees(w.speed * T / R_W) / 45) * 45; W2 = lambda v: {'wheel.L': (v, 0, 0), 'wheel.R': (v, 0, 0)}
    jog = {T * k / 8: {**W2(turn * k / 8), 'gun@': (.004 * np.sin(k * np.pi / 2), 0, .007 * (k % 2)), 'gun': (.7 * np.sin(k * np.pi / 2), .8 * np.sin(k * np.pi / 4), 0), 'barrel': (1.1 * np.sin(k * np.pi / 2 - .9), 0, 0)} for k in range(9)}
    h = .4 * D; deg = lambda m_: np.degrees(m_ / R_W); out = {'idle': m('idle', {0: {'barrel': (0, 0, 0)}, 1.0: {'barrel': (.6, 0, 0)}, 2.0: {'barrel': (0, 0, 0)}}, 2.), 'walk': m('walk', jog, T, speed=w.speed),
        'attack': m('attack', {h - .10: {'gun@': (0, 0, 0), 'gun': (0, 0, 0), 'barrel': (0, 0, 0), **W2(0)}, h - .012: {'gun@': (0, 0, 0), 'barrel': (1.5, 0, 0), 'gun': (0, 0, 0), **W2(0)}, h + .055: {'gun@': (0, -.30, .055), 'gun': (-7, 0, 0), 'barrel': (-9, 0, 0), **W2(-deg(.30))}, h + .13: {'gun@': (0, -.40, .012), 'gun': (-3, 0, 0), 'barrel': (-4, 0, 0), **W2(-deg(.40))}, h + .20: {'gun@': (0, -.41, 0), 'gun': (1.2, 0, 0), 'barrel': (2.5, 0, 0), **W2(-deg(.41))}, h + .30: {'gun@': (0, -.39, 0), 'gun': (0, 0, 0), 'barrel': (-.8, 0, 0), **W2(-deg(.39))}, h + .40: {'gun@': (0, -.36, 0), 'barrel': (0, 0, 0), **W2(-deg(.36))}, D: {'gun@': (0, 0, 0), **W2(0)}}, D),
        'death': m('death', {.15: {'gun': (0, 0, 0), 'gun@': (0, 0, 0), 'barrel': (0, 0, 0), 'wheel.R': (0, 0, 0)}, .45: {'gun': (3, -5, 0), 'gun@': (0, -.05, .02), 'barrel': (-4, 0, 0), 'wheel.R': (-10, 8, 0)}, .75: {'gun': (5, -13, 4), 'gun@': (-.03, -.08, -.05), 'barrel': (22, 0, 0), 'wheel.R': (-14, 26, 0)}, .86: {'gun': (4, -11.5, 4), 'gun@': (-.03, -.08, -.035), 'barrel': (18, 0, 0), 'wheel.R': (-14, 23, 0)}, 1.0: {'gun': (5, -13, 4), 'gun@': (-.03, -.08, -.05), 'barrel': (22, 0, 0), 'wheel.R': (-14, 26, 0)}}, 1.2)}
    # the torch flickers
    from kit.anim import _arc, q_from; i, ip = C.rig.names.index('a_flame'), C.rig.names.index('a_prop.R')
    for n, cl_ in out.items():
        N = len(cl_.Q); ph = np.arange(N) / (N - 1) * 2 * np.pi * max(2, round((N - 1) / 30 * 3)); Rf = []
        for k in range(N):
            Rw = cl_.world[0][k, ip]; d = unit(Rw @ C.torch); w = A(.16 * np.sin(ph[k]), (.55 if n == 'walk' else .05) + .10 * np.sin(2 * ph[k]), 0); goal = unit(.45 * d + Z * 1.0 + w); Rf.append(Rw.T @ _arc(d, goal) @ Rw @ rot(C.torch, 50 * np.sin(ph[k])))
        cl_.Q[:, i] = q_from(np.array(Rf))
    return out
def late(c, k):
    "holds the first frame for k frames, then plays (the loader falls after the gunner)"
    n = len(c.Q); ix = np.r_[np.zeros(k, int), np.arange(n)]; c.Q = c.Q[ix]; c.T = {q: v[ix] for q, v in c.T.items()}; c.world = (c.world[0][ix], c.world[1][ix]); return c
def half(c):
    "shifts a loop by half a cycle"
    n = len(c.Q) - 1; ix = np.r_[(np.arange(n) + n // 2) % n, n // 2]; c.Q = c.Q[ix]; c.T = {k: v[ix] for k, v in c.T.items()}; c.world = (c.world[0][ix], c.world[1][ix]); return c
if __name__ == '__main__': kit_main(make, clips)
