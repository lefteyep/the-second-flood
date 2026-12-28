# Orc warrior (tier 0). Reference: 04-armee-orcs.jpg, first from left; slag iron and anvil shoulders after the style rules.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from body import *; from kit import _tm; import kit, heraldry
kit.TEAM = '#7A2226'
start('Warrior')
rig = biped(1.90, shoulder=.285, hip=.135, arm=1.08, hunch=.075, forward=.045); H = rig.head
muscles(rig, 'orc', 1.0); o = orc_head(rig, 'orc', 1.08)
ch, sp, hp = H['chest'], H['spine'], H['hips']

# ---- iron cap: beaten plates, brow band, nose guard, cheek plates
c = Clay(.007); c.ball(o + V(-.022, 0, .050), (.134, .112, .124)).brick(o + V(0, 0, -.045), (.5, .5, .17), R=pitch(-6), k=.008, cut=True).mesh('cap', 'iron', 'head', keep=1.8)
band = [o + V(.136 * math.cos(a) - .020, .116 * math.sin(a), .052 + .010 * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 28)]
tube('capband', band, .0125, 'iron', 'head', n=6, flat=1.7); rivets('capstuds', [p * 1.0 + (p - o) * V(.10, .10, 0) for p in band[::2]], .010, 'steel_dark', 'head', keep=.6)
for a0 in (0, 1): tube(f'capridge{a0}', [o + V(-.022 + .137 * math.cos(q) * (1 - a0), .115 * math.cos(q) * a0, .052 + .128 * math.sin(q)) for q in np.linspace(0, math.pi, 15)], .010, 'iron', 'head', n=6, flat=1.5)
slab('nose', [(-.016, .06), (.016, .06), (.013, -.03), (0, -.045), (-.013, -.03)], .012, 'iron', 'head', at=o + V(.128, 0, .018), R=np.array([[0, 0, 1], [1, 0, 0], [0, 1, 0.]]) @ rot((1, 0, 0), 6), bevel=.003)
for s in (1, -1): sheet(f'cheek{s}', lambda u, v, s=s: o + V(-.012 + .050 * (u - .5) * (1 - .5 * v) + .035 * v, s * (.104 - .012 * v), .040 - .110 * v), 5, 6, 'iron', 'head', thick=.012)

# ---- leather jerkin over the chest, sign of the tusks
def jerkin(u, v):
    a = (u - .5) * 2 * math.pi; z = 1.505 - .285 * v; f = max(0, math.cos(a)); d = .226 - .035 * v + .034 * f ** 2 * math.sin(math.pi * min(1, .25 + v * .8)) - .034 * max(0, -math.cos(a)) ** 2 * (.45 + v * .55); k = 1 - .20 * ease(1 - v / .22) * (1 if f > 0 else .35); return V(ch[0] - .012 + d * k * math.cos(a), (.290 - .040 * v) * k * math.sin(a), z)
sheet('jerkin', jerkin, 41, 12, 'leather', ['spine', 'chest'], thick=.020, keep=1.1); tube('jhem', rim(jerkin, 1, 41), .012, 'leather_dark', ['spine', 'chest'], n=6, flat=1.4)
rivets('jstuds', [jerkin(u, .90) * V(1.05, 1.03, 1) for u in np.linspace(.02, .98, 24)], .0095, 'iron', ['spine', 'chest'], detail=True)
for v in (.36, .66): tube(f'jseam{v}', [jerkin(u, v) for u in np.linspace(0, 1, 50)], .012, 'leather_dark', ['spine', 'chest'], n=6, flat=.7, detail=True)
def on_chest(x, y, off): a = x / .22; p = np.asarray(jerkin(.5 + a / (2 * math.pi), (1.505 - y) / .285)); return p + (.012 + off) * V(math.cos(a), math.sin(a), 0)
heraldry.put(kit, 'tuskS', heraldry.tusks(), .19, (0, 1.372), on_chest, 'bone', 'chest', lift=.012, layer=.004)

# ---- anvil shoulders: broad slabs of slag iron, held by chain links
for n, y in SIDES.items():
    a, e, h = H['arm' + n], H['fore' + n], H['hand' + n]; t, k_, f = H['thigh' + n], H['shin' + n], H['foot' + n]; PB = ['chest', 'arm' + n]
    up_ = a[2]
    def shell(u, v, y=y, up_=up_, a=a):
        yy = .105 + .265 * v; zc = up_ + float(np.interp(yy, (.10, .17, .26, .32, .37), (.135, .140, .162, .142, .080))); q = (u - .5) * 2.45; R_ = .168 + .012 * math.sin(math.pi * v); return V(a[0] - .012 + R_ * math.sin(q), y * (yy + .010 * math.cos(q)), zc - R_ * (1 - math.cos(q)) * .95)
    for i, (v0, v1) in enumerate(((0, .40), (.34, .74), (.68, 1.0))):
        W_ = 'chest' if i == 0 else PB if i == 1 else 'arm' + n; pl = lambda u, v, v0=v0, v1=v1, i=i, shell=shell: shell(u, v0 + (v1 - v0) * v) + V(0, 0, .010 * (2 - i) * (v if i < 2 else 1) + .004)
        sheet(f'slab{n}{i}', pl, 17, 5, 'iron', W_, thick=.020, keep=1.5); tube(f'slabe{n}{i}', [pl(u, 1) for u in np.linspace(0, 1, 17)], .0105, 'iron_edge', W_, n=6, keep=.8)
        for e0 in (0, 1): tube(f'slabs{n}{i}{e0}', [pl(e0, v) for v in np.linspace(0, 1, 5)], .010, 'iron_edge', W_, n=6, keep=.7)
        rivets(f'slabr{n}{i}', [pl(u, .5) + V(0, y * .004, .012) for u in (.10, .30, .70, .90)], .0135, 'steel_dark', W_, keep=.6)
        for u in ((.5,) if i != 1 else (.24, .76)): p0, R0 = frame_on(pl, u, .5); nn = R0[:, 2] * (1 if R0[2, 2] > 0 else -1); tube(f'spike{n}{i}{u}', [p0, p0 + nn * .030, p0 + nn * .072], (.024, .017, .002), 'iron_edge', W_, n=7, keep=.8)
    # bracers
    br = around(e * .78 + h * .22, h + V(0, 0, .01), .076, .060, .95); sheet('bracer' + n, br, 16, 6, 'leather_dark', 'fore' + n, thick=.016)
    for i, v in enumerate((.12, .50, .88)): tube(f'bband{n}{i}', rim(br, v, 18), .0125, 'iron', 'fore' + n, n=6, flat=1.5); rivets(f'bst{n}{i}', [br(u, v) + (br(u, v) - (e * .5 + h * .5)) * V(.16, .16, 0) for u in np.linspace(.05, .95, 7)], .0105, 'steel_dark', 'fore' + n, detail=True)
    hand(rig, n, 'orc', 1.28)
    # greaves and bare feet
    g1 = around(k_ + V(.0, 0, -.125), f + V(0, 0, .040), .098, .084, .95, -.010); gr = lambda u, v, g1=g1: g1(u, v) + V(0, 0, (.050 * max(0, math.cos((u - .5) * 2 * math.pi)) ** 3 - .015) * (1 - v) ** 2); sheet('greave' + n, gr, 18, 7, 'iron', 'shin' + n, thick=.016)
    for v in (.03, .97): tube(f'grim{n}{v}', rim(gr, v, 18), .012, 'iron_edge', 'shin' + n, n=6)
    tube('gridge' + n, [gr(.5, v) + V(.004, 0, 0) for v in np.linspace(.05, .95, 5)], .012, 'iron', 'shin' + n, n=6); rivets('gst' + n, [gr(u, v) for u in (.32, .42, .58, .68) for v in (.16, .84)], .011, 'steel_dark', 'shin' + n, detail=True)
    for i in range(2): tube(f'wrap{n}{i}', [f + V(.074 * math.cos(q) + .006, .072 * math.sin(q), .040 - .022 * i + .012 * math.sin(q * 2 + i)) for q in np.linspace(0, 2 * math.pi, 16)], .014, 'cloth', 'shin' + n, n=6, keep=.6)
    bare_foot(rig, n, 'orc', 1.18)

# ---- belt, torn loin cloth in the team colour, side guards
belt = [V(sp[0] - .012 + .172 * math.cos(a), .200 * math.sin(a), 1.065 + .012 * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 28)]
tube('sash', [p - V(0, 0, .038) for p in belt], .026, 'team', 'hips', n=8, flat=1.3); tube('belt', belt, .024, 'leather_dark', 'hips', n=8, flat=1.7); rivets('beltst', [sp * V(1, 0, 0) + (p - sp * V(1, 0, 0)) * V(1.14, 1.12, 1) for p in belt[2:-2:2]], .0125, 'iron', 'hips', keep=.5)
tube('ring', [V(.185, .048 * math.cos(q), 1.068 + .048 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 15)], .013, 'iron', 'hips', n=8); rivets('boss', [V(.180, 0, 1.068)], .026, 'iron_edge', 'hips')
def torn(u, k=0): return .045 * abs(math.sin(u * 17 + k)) + .055 * abs(math.sin(u * 7.3 + k * 2)) + .03 * math.sin(u * 41 + k)
def loin(front):
    s = 1 if front else -1
    def fn(u, v): q = u - .5; L_ = .56 - torn(u, front) * 1.2; return V(s * (.155 + .055 * v - .28 * q * q + .020 * math.sin(u * 15 + front) * (.25 + v)), q * (.33 if front else .38) * (1 - .08 * v), 1.03 - L_ * v)
    return fn
def lw(b): return lambda P: (lambda q: {b: q, 'hips': 1 - q})(np.clip((1.02 - P[:, 2]) / .16, 0, 1))
for i, fr in enumerate((True, False)): sheet(f'loin{i}', loin(fr), 33, 16, 'team', lw('skirtF' if fr else 'skirtB'), thick=.012, keep=1.3)
for n, y in SIDES.items():
    for j, a0 in enumerate((.62, 1.18, 1.75, 2.35)):
        def strip(u, v, a0=a0, y=y, j=j): a = a0 + (u - .5) * .50; r = .200 + .055 * v; return V(sp[0] - .012 + r * math.cos(a), y * r * 1.12 * math.sin(a), 1.035 - (.24 + .03 * math.sin(j * 2.3)) * v)
        LB = (lambda n: lambda P: (lambda q: {'hips': 1 - q, 'thigh' + n: q})(np.clip((1.02 - P[:, 2]) / .22, 0, 1) * .75))(n)
        sheet(f'strip{n}{j}', strip, 5, 6, 'leather', LB, thick=.013, keep=.8); sheet(f'splate{n}{j}', lambda u, v, strip=strip: strip(.05 + .90 * u, .34 + .62 * v) * V(1.05, 1.05, 1), 4, 5, 'iron', LB, thick=.011, keep=.8); rivets(f'sr{n}{j}', [strip(.5, v) * V(1.07, 1.07, 1) for v in (.15, .44, .88)], .009, 'steel_dark', LB, detail=True)
tube('jaw', [V(.10, -.185, 1.03), V(.115, -.205, .985), V(.105, -.215, .93)], (.018, .014, .004), 'bone', 'hips', n=7); tube('jaw2', [V(.13, -.165, 1.03), V(.15, -.18, .99), V(.145, -.185, .945)], (.016, .012, .004), 'bone', 'hips', n=7)

# ---- axe: heavy bearded blade of slag iron with an edge ground bright
g = grip(rig, 'R', 1.28); F = np.array([[1, 0, 0], [0, 0, 1], [0, 1, 0.]])
tube('haft', [g + V(x, 0, .006 * math.sin(x * 9)) for x in np.linspace(-.20, .50, 9)], (.026, .020, .019, .019, .019, .020, .021, .022, .022), 'wood', 'itemR', n=8); tube('haftwrap', [g + V(x, .019 * math.cos(x * 230), .019 * math.sin(x * 230)) for x in np.linspace(-.06, .10, 60)], .006, 'leather', 'itemR', n=5, detail=True); tube('butt', [g + V(-.225, 0, 0), g + V(-.185, 0, 0)], .029, 'iron', 'itemR', n=8)
box('eye', (.115, .058, .066), 'iron', 'itemR', at=g + V(.40, 0, 0), bevel=.010); tube('spike', [g + V(.40, 0, .03), g + V(.40, 0, .105)], (.024, .003), 'iron', 'itemR', n=6)
B = [(.350, -.025), (.452, -.025), (.500, -.085), (.560, -.150), (.585, -.225), (.560, -.300), (.480, -.350), (.375, -.355), (.270, -.330), (.215, -.285), (.290, -.255), (.330, -.190), (.345, -.110)]
slab('axe', B, .024, 'iron', 'itemR', at=g, R=F, bevel=.007, keep=1.6); E_ = [(.585, -.225), (.560, -.300), (.480, -.350), (.375, -.355), (.270, -.330), (.215, -.285)]
inn = [(.545, -.232), (.524, -.285), (.462, -.318), (.375, -.322), (.290, -.300), (.215, -.285)]
for s in (1, -1): add(f'edge{s}', [g + V(x, 0, z) for x, z in E_] + [g + V(x, s * .0145, z) for x, z in inn], [(i, i + 1, i + 7, i + 6) for i in range(5)], 'steel', 'itemR', smooth=False)
rivets('axr', [g + V(.40, s * .030, z) for s in (1, -1) for z in (.016, -.016)] + [g + V(.42, s * .014, -.10) for s in (1, -1)], .009, 'steel_dark', 'itemR', detail=True)

# ---- round shield: planks, iron rim, sign of the tusks
sc = grip(rig, 'L', 1.28) + V(.070, .035, .02); RS = .262
def disc(u, v, off=0): r = RS * v; a = (u - .5) * 2 * math.pi; return sc + V(.055 - .85 * r * r + off, r * math.sin(a), r * math.cos(a) * 1.04)
def board(x, y, off): r2 = x * x + y * y; return sc + V(.055 - .85 * r2 + off, x, y * 1.04)
for i in range(7):
    w = 2 * RS / 7; x0 = -RS + w * i
    def plank(u, v, x0=x0, w=w, i=i): x = x0 + w * (.03 + .94 * u); h_ = math.sqrt(max(.0008, (RS - .006) ** 2 - x * x)); return board(x, h_ * (1 - 2 * v), .003 * math.sin(i * 2.1) - .006 * (2 * u - 1) ** 6)
    sheet(f'plank{i}', plank, 5, 12, 'wood', 'itemL', thick=.020, keep=.9)
tube('srim', [disc(u, 1, .004) for u in np.linspace(0, 1, 41)], .029, 'iron', 'itemL', n=10, keep=1.3); rivets('srimst', [disc(u, 1, .032) for u in np.arange(14) / 14], .013, 'steel_dark', 'itemL', keep=.6)
heraldry.put(kit, 'tusk', heraldry.tusks(), .36, (0, 0), board, 'bone', 'itemL', lift=.010, layer=.004); rivets('sboss', [board(0, .01, .024)], .030, 'iron', 'itemL')

class Moves(Biped):
    stride = .40; crouch = .085; width = .07; bounce = .045
    def hold(s, p, n, at, keep, bend): p.reach('arm' + n, 'fore' + n, 'hand' + n, p.point('chest', at), p.world('chest')[0] @ V(*bend), p.world('chest')[0] @ keep)
    def rest(s, p, w): s.hold(p, 'L', (.20, .40, 1.02 + .008 * w), yaw(12), (-.6, 1, -.1)); s.hold(p, 'R', (.10, -.44, .99 + .008 * w), yaw(-22) @ pitch(20), (-1, -.7, .1))
    def stance(s, p, w): p.turn('head', pitch(-3)); s.hold(p, 'L', (.36, .24, 1.14 + .01 * w), yaw(-14), (-.3, 1, -.6)); s.hold(p, 'R', (.14, -.50, 1.20 + .01 * w), yaw(18) @ pitch(-52), (-1, -.9, -.2))
    def spell(s, p, t): s.hold(p, 'R', keys(t, (0, (.14, -.50, 1.20)), (.4, (.12, -.46, 1.96)), (.7, (.14, -.46, 2.0)), (1, (.14, -.50, 1.20))), pitch(keys(t, (0, -52), (.4, -92), (.7, -88), (1, -52))), (-.4, -1, 0)); p.turn('head', pitch(keys(t, (0, 0), (.45, -20), (.75, -20), (1, 0))))
    def strike(s, p, t, second):
        A = (.14, -.50, 1.20)
        if second: at = keys(t, (0, A), (.28, (-.02, -.58, 1.38)), (.45, (.62, -.10, 1.26)), (.62, (.52, .10, 1.18)), (1, A)); R = yaw(keys(t, (0, 18), (.28, -85), (.45, 16), (.62, 62), (1, 18))) @ rot((1, 0, 0), keys(t, (0, 0), (.2, 80), (.7, 80), (1, 0))) @ pitch(keys(t, (0, -52), (.28, -5), (.45, 0), (1, -52)))
        else: at = keys(t, (0, A), (.28, (-.08, -.42, 1.86)), (.45, (.60, -.14, 1.18)), (.62, (.52, -.06, .92)), (1, A)); R = yaw(keys(t, (0, 18), (.45, 6), (1, 18))) @ pitch(keys(t, (0, -52), (.28, -140), (.45, 14), (.62, 44), (1, -52)))
        s.hold(p, 'R', at, R, (-.6, -1, .1)); s.hold(p, 'L', keys(t, (0, (.36, .24, 1.14)), (.4, (.16, .46, 1.14)), (1, (.36, .24, 1.14))), yaw(-8), (-.3, 1, -.6))
L, img, M = finish('Warrior', rig, Moves(rig), tris=40000, size=2048)
look(L, img, M, rig, 'Warrior')
