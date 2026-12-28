# Human foot soldier (tier 0). Reference: 03-armee-menschen.jpg, first from left; steel feathers and falcon hood after the style rules.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from body import *; from kit import _tm; import kit, heraldry
start('Footman')
rig = biped(1.86, shoulder=.225, hip=.105); H = rig.head
LEGW = lambda top, depth, most=.7: (lambda P: (lambda L_, d: {'hips': 1 - d, 'thighL': d * L_, 'thighR': d * (1 - L_)})(np.clip(.5 + P[:, 1] / .14, 0, 1), np.clip((top - P[:, 2]) / depth, 0, 1) * most))
torso = ['hips', 'spine', 'chest']

# ---- mail under the coat
def mail(u, v): a = (u - .5) * 2 * math.pi; r = .150 + .075 * v; return V(r * math.cos(a), r * 1.12 * math.sin(a), 1.04 - .44 * v)
sheet('mail', mail, 37, 12, 'chain_base', LEGW(1.0, .32), thick=.010); cover('mailrings', mail, 20, 58, ring_shape(), 'chain', LEGW(1.0, .32), u=(.26, .74))

# ---- the coat of waxed linen: body, then a skirt that is open in front
def coat(u, v):
    a = (u - .5) * 2 * math.pi; z = 1.50 - .44 * v; k = ease(v / .30); w = .115 + .105 * k - .038 * ease((v - .45) / .55); d = .105 + .078 * k - .036 * ease((v - .45) / .55)
    f = .0045 * math.sin(a * 9 + 6 * v) * ease((v - .55) / .45); return V((d + f + .018 * math.cos(a) * k * (1 - v)) * math.cos(a), (w + f) * math.sin(a), z)
sheet('coat', coat, 41, 16, 'team', torso, thick=.012, keep=1.1)
SLIT = .40
def skirt(u, v):
    a = SLIT + (2 * math.pi - 2 * SLIT) * u; r = .183 + .115 * v ** 1.15; f = (.016 * math.sin(a * 8 + .6) + .008 * math.sin(a * 13)) * v; e = .02 * v * (1 if u in (0, 1) else 0)
    return V((r + f + e) * math.cos(a) * (1.0 + .06 * v), (r * 1.10 + f) * math.sin(a), 1.055 - .455 * v + .012 * math.sin(a * 5) * v)
SW = LEGW(1.02, .36, .75)
sheet('skirt', skirt, 65, 14, 'team', SW, thick=.013, keep=1.2)
hem = [skirt(0, v) for v in np.linspace(.02, 1, 12)] + [skirt(u, 1) for u in np.linspace(.01, .99, 60)] + [skirt(1, v) for v in np.linspace(1, .02, 12)]
tube('hem', hem, .0085, 'gold', SW, n=6, keep=.8)
dia = ([(0, .5, .05), (.36, 0, .12), (0, -.5, .05), (-.36, 0, .12), (0, 0, .2)], [(0, 3, 4), (3, 2, 4), (2, 1, 4), (1, 0, 4)])
cover('stitch', skirt, 1, 44, dia, 'white', SW, u=(.02, .98), v=(.86, .93), lift=.007, keep=1); tube('stitchline', [skirt(u, .81) * V(1.03, 1.03, 1) for u in np.linspace(0, 1, 70)], .0035, 'gold', SW, n=5, detail=True)
def chest_at(x, y, off): a = x / .205; p = np.asarray(coat(.5 + a / (2 * math.pi), (1.50 - y) / .44)); return p + (.008 + off) * V(math.cos(a), math.sin(a), 0)
heraldry.put(kit, 'falconS', heraldry.falcon(), .25, (0, 1.265), chest_at, 'white', 'chest')

# ---- belt, buckle, pouch, scabbard
tube('belt', oval(.176, .196, 1.075, x=.004), .021, 'leather', 'spine', n=8, flat=1.55); tube('belt2', [V(.19 * math.cos(a), .212 * math.sin(a), 1.02 - .035 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 26)], .014, 'leather_dark', 'hips', n=8, flat=1.5)
buckle('buckle', (.205, 0, 1.076), (.066, .058), 'gold', 'spine', d=.007); rivets('beltstuds', [V(.200 * math.cos(a), .220 * math.sin(a), 1.076) for a in np.linspace(.35, 5.9, 18)], .0075, 'gold', 'spine', detail=True)
box('pouch', (.055, .095, .10), 'leather', 'hips', at=(.03, -.245, .965), R=yaw(80), taper=(.85, .9), bevel=.014); box('flap', (.062, .10, .045), 'leather_dark', 'hips', at=(.032, -.249, 1.0), R=yaw(80), bevel=.012)
tube('scabbard', [(.02, .245, 1.0), (-.12, .285, .74), (-.26, .315, .46)], (.030, .027, .016), 'leather_dark', 'hips', n=8, flat=.5); tube('chape', [(-.235, .310, .505), (-.27, .317, .44)], (.021, .010), 'gold', 'hips', n=8, flat=.6)

for n, y in SIDES.items():
    a, e, h = H['arm' + n], H['fore' + n], H['hand' + n]; t, k_, f = H['thigh' + n], H['shin' + n], H['foot' + n]; B = ['arm' + n, 'fore' + n]
    # sleeve of steel feathers over padded cloth
    up = around(a + V(0, y * .01, .01), e, .086, .064, .95, .008); sheet('sleeve' + n, up, 17, 8, 'steel_dark', B, thick=.012)
    cover('feathers' + n, up, 7, 9, scale_shape(), 'steel', 'arm' + n, v=(.12, 1.0), lift=.003)
    lo = around(e, h, .060, .044, .95, .006); sheet('under' + n, lo, 14, 6, 'cloth', B, thick=.01, keep=.6)
    Clay(.009).ball(e + V(-.022, y * .012, 0), (.056, .060, .062)).ball(e + V(-.062, y * .02, .004), (.026, .018, .036), k=.03).mesh('elbow' + n, 'steel', B, keep=.8); rivets('elbowR' + n, [e + V(-.015, y * .068, .0)], .013, 'gold', 'fore' + n)
    # winged shoulder: long steel feathers sweep outwards
    C = a + V(-.005, y * .010, .016)
    def dome(u, v, C=C, y=y): az = (u - .5) * math.pi * 1.15; el = math.radians(82 - 88 * v); r = 1 + .08 * v * v; return C + V(.128 * r * math.sin(az) * math.cos(el), y * (.148 * r * math.cos(az) * math.cos(el) - .025), .098 * math.sin(el))
    PB = ['chest', 'arm' + n]
    sheet('pauldron' + n, dome, 19, 9, 'steel', PB, thick=.014, keep=1.5); cover('wing' + n, dome, 4, 9, scale_shape(2.1, 1.1, .5, .12, .3), 'steel', PB, flip=-y, v=(.16, .98), lift=.002)
    tube('prim' + n, rim(dome, 1, 19), .0085, 'gold', PB, n=6)
    # bracer: two riveted plates, gold edges
    br = around(e * .80 + h * .20, h + V(0, 0, .012), .074, .056, .92); sheet('bracer' + n, br, 18, 6, 'steel', 'fore' + n, thick=.012, keep=1.1)
    for v in (.02, .98): tube(f'brim{n}{v}', rim(br, v, 18), .0075, 'gold', 'fore' + n, n=6, keep=.7)
    for q in (.28, .72): tube(f'bridge{n}{q}', [br(q, v) for v in np.linspace(.04, .96, 5)], .006, 'steel_dark', 'fore' + n, n=6, detail=True)
    rivets('brivets' + n, [br(q, v) for q in (.33, .67) for v in (.15, .5, .85)], .0075, 'gold', 'fore' + n, detail=True)
    hand(rig, n, 'leather_dark', 1.05, back='steel')
    # legs: trousers, knee cop with wing, ridged greave, boot
    th = around(t + V(0, 0, -.02), k_, .108, .076, 1, .01); sheet('thigh' + n, th, 16, 8, 'cloth', ['hips', 'thigh' + n, 'shin' + n], thick=.012, keep=.7)
    g0 = around(k_ + V(.004, 0, -.040), f + V(0, 0, .040), 1, 1, .93); gax = lambda v, k_=k_, f=f: (k_ + V(.004, 0, -.040)) * (1 - v) + (f + V(0, 0, .040)) * v
    def gr(u, v, g0=g0, gax=gax): r = float(np.interp(v, (0, .06, .28, .55, .82, .93, 1), (.088, .078, .086, .072, .057, .060, .070))); return gax(v) + (g0(u, v) - gax(v)) * r + V(-.014 * math.sin(math.pi * min(1, v * 1.5)) , 0, 0) + V(.010 * max(0, math.cos((u - .5) * 2 * math.pi)) ** 6, 0, 0)
    sheet('greave' + n, gr, 20, 9, 'steel', 'shin' + n, thick=.012, keep=1)
    tube('shinridge' + n, [gr(.5, v) for v in np.linspace(.03, .97, 7)], .008, 'steel', 'shin' + n, n=6, keep=.7)
    for v in (.015, .97): tube(f'grim{n}{v}', rim(gr, v, 18), .0075, 'gold', 'shin' + n, n=6, keep=.6)
    for v in (.35, .72): tube(f'gstrap{n}{v}', rim(gr, v, 18), .0075, 'leather', 'shin' + n, n=6, flat=1.6, keep=.6)
    rivets('grivets' + n, [gr(q, v) for q in (.30, .70) for v in (.1, .22, .5, .62, .86)], .007, 'steel', 'shin' + n, detail=True)
    KB = ['thigh' + n, 'shin' + n]
    Clay(.008).ball(k_ + V(.034, 0, .008), (.062, .070, .070), k=.02).limb(k_ + V(.094, 0, .058), k_ + V(.094, 0, -.045), .012, .008, k=.03).ball(k_ + V(.02, y * .066, .008), (.040, .018, .040), k=.02).mesh('knee' + n, 'steel', KB, keep=1); rivets('kneeR' + n, [k_ + V(.02, y * .084, .008)], .013, 'gold', 'shin' + n)
    Clay(.009).limb(f + V(.004, 0, .08), f + V(-.004, 0, -.02), .064, .056, k=.03).limb(f + V(-.028, 0, -.038), f + V(.12, y * .010, -.052), .050, .046, k=.04).ball(f + V(.150, y * .014, -.058), (.062, .048, .030), k=.04).brick(f + V(.05, 0, -.090 - .05), (.7, .5, .10), k=.006, cut=True).mesh('boot' + n, 'leather', 'foot' + n, keep=.9)
    sheet('sole' + n, lambda u, v, f=f, y=y: f + V(-.082 + .296 * v, y * .012 * v + (u - .5) * (.096 + .012 * math.sin(math.pi * v * 1.5)) * (1 - max(0, v - .8) ** 1 * 1.6), -.083), 5, 8, 'leather_dark', 'foot' + n, thick=.016, keep=.5)
    tube('bootstrap' + n, [f + V(.045 + .012 * math.cos(q), math.sin(q) * .058, -.022 + .062 * math.cos(q) * .55) for q in np.linspace(-1.9, 1.9, 9)], .0085, 'leather_dark', 'foot' + n, n=6, flat=1.5, keep=.5)

# ---- mantle of cloth with an embroidered band
def mantle(u, v): a = (u - .5) * 2 * math.pi; r = .098 + .150 * v ** .85; f = 1 + (.045 * math.sin(a * 6 + 1) + .025 * math.sin(a * 11)) * v; return V(r * (.90 - .06 * math.cos(a)) * f * math.cos(a) + .004, r * 1.14 * f * math.sin(a), 1.612 - .165 * v ** 1.5 - .04 * math.cos(a) * v)
sheet('mantle', mantle, 49, 9, 'team', 'chest', thick=.015, keep=1.5); tube('mantlerim', rim(mantle, 1, 49), .008, 'gold', 'chest', n=6, keep=.9); cover('mantlestitch', mantle, 1, 34, dia, 'white', 'chest', v=(.74, .90), lift=.008); tube('mantleline', rim(mantle, .68, 49), .0045, 'gold', 'chest', n=5, detail=True)
for i, (r, z) in enumerate(((.106, 1.628), (.098, 1.655))): tube(f'scarf{i}', [V(r * .92 * math.cos(a) + .008, r * math.sin(a), z + .010 * math.sin(2 * a + i * 2)) for a in np.linspace(0, 2 * math.pi, 22)], .027, 'team', 'chest', n=8, keep=.8)
# short cape, worn at the hem
def cape(u, v): x = u - .5; return V(-.165 - .13 * v ** 1.2 + x * x * .30 + .026 * math.sin(u * 19) * (.2 + v), x * (.40 + .20 * v), 1.50 - .86 * v + (.022 * math.sin(u * 23) + .016 * math.sin(u * 41)) * ease((v - .85) / .15))
def capew(P): z = P[:, 2]; a = np.clip((1.48 - z) / .25, 0, 1); b = np.clip((1.15 - z) / .4, 0, 1); return {'chest': 1 - a, 'capeA': a * (1 - b), 'capeB': a * b}
sheet('cape', cape, 41, 18, 'team_dark', capew, thick=.012, keep=1.2); tube('capehem', rim(cape, 1, 41), .0075, 'gold', capew, n=6, keep=.7)

# ---- falcon helmet: pointed skull with ridge, beaked visor
hc = V(.012, 0, 1.735)
c = Clay(.006); c.ball(hc + V(-.006, 0, .012), (.116, .097, .124)).limb(hc + V(-.01, 0, .08), hc + V(-.035, 0, .142), .050, .010, k=.06).limb(hc, hc + V(-.008, 0, -.085), .098, .092, k=.03).ball(hc + V(-.05, 0, -.092), (.092, .104, .022), k=.02).brick(hc + V(0, 0, -.165), (.5, .5, .12), k=.006, cut=True); c.mesh('helmet', 'steel', 'head', keep=2.4)
def visor(u, v): a = (u - .5) * 2.75; b = math.exp(-(a / .55) ** 2); z = .040 - .165 * v - .030 * b * v; r = .122 + b * (.022 + .050 * math.sin(math.pi * min(1, .15 + v * .62)) ** 1.2 * (1 - .35 * v)); return hc + V(r * math.cos(a), .112 * math.sin(a), z)
sheet('visor', visor, 29, 11, 'steel', 'head', thick=.010, keep=2.4)
tube('beak', [visor(.5, v) + V(.002, 0, 0) for v in np.linspace(0, 1, 8)], (.007, .009, .011, .011, .010, .009, .007, .005), 'gold', 'head', n=6, keep=1.2)
tube('visorrim', rim(visor, 1, 25), .0065, 'gold', 'head', n=6)
tube('crest', [hc + V(.122, 0, .045), hc + V(.108, 0, .078), hc + V(.070, 0, .116), hc + V(.02, 0, .142), hc + V(-.035, 0, .158), hc + V(-.085, 0, .118), hc + V(-.118, 0, .055), hc + V(-.128, 0, -.02)], (.007, .008, .009, .010, .009, .009, .008, .006), 'gold', 'head', n=6, flat=1.4)
tube('brow', [hc + V(.130 * math.cos(a) + .006 * math.exp(-(a / .3) ** 2), .110 * math.sin(a), .062 - .010 * abs(math.sin(a)) - .012 * math.exp(-(a / .25) ** 2)) for a in np.linspace(-1.5, 1.5, 19)], .0095, 'steel', 'head', n=6)
for s in (1, -1):
    tube(f'slit{s}', [visor(.5 + s * q, .085) + V(.004, 0, 0) for q in np.linspace(.055, .36, 7)], .0088, 'black', 'head', n=6, flat=.8); rivets(f'hinge{s}', [hc + V(.0, s * .106, .040)], .017, 'gold', 'head')
    for i in range(3): tube(f'breath{s}{i}', [visor(.5 + s * (.07 + .062 * i), v) for v in (.46 + .03 * i, .56 + .03 * i)] , .0075, 'black', 'head', n=6, detail=True); tube(f'breathb{s}{i}', [visor(.5 + s * (.07 + .062 * i), v) + V(.002, 0, 0) for v in (.66, .76)], .0075, 'black', 'head', n=6, detail=True)
    rivets(f'vr{s}', [visor(.5 + s * q, .92) for q in (.12, .22, .32, .42)], .006, 'gold', 'head', detail=True)
for i in range(2): tube(f'neckguard{i}', [hc + V((.112 + .012 * i) * math.cos(a) - .016, (.108 + .010 * i) * math.sin(a), -.075 - .030 * i) for a in np.linspace(math.pi * .5, math.pi * 1.5, 13)], .016, 'steel', 'head', n=6, flat=.6)

# ---- sword, blade along +X from the right hand
g = grip(rig, 'R', 1.05); F = np.array([[1, 0, 0], [0, 0, 1], [0, 1, 0.]])
slab('blade', [(.075, .027), (.56, .021), (.70, .012), (.775, 0), (.70, -.012), (.56, -.021), (.075, -.027)], .006, 'steel', 'itemR', at=g, R=F, bevel=.002, keep=2)
for s in (1, -1): add(f'bevel{s}', [g + V(.08, s * .003, .026), g + V(.56, s * .003, .020), g + V(.77, 0, 0), g + V(.56, s * .003, -.020), g + V(.08, s * .003, -.026), g + V(.08, s * .0085, 0), g + V(.60, s * .007, 0)], [(0, 1, 6, 5), (1, 2, 6), (2, 3, 6), (3, 4, 5, 6)], 'steel', 'itemR', smooth=False)
tube('guard', [g + V(.072 + .030 * (abs(z) / .1) ** 1.6, 0, z) for z in np.linspace(-.105, .105, 9)], (.014, .011, .010, .012, .015, .012, .010, .011, .014), 'gold', 'itemR', n=8); tube('grip', [g + V(-.082, 0, 0), g + V(.068, 0, 0)], .0145, 'leather', 'itemR', n=8); rivets('pommel', [g + V(-.098, 0, 0)], .024, 'gold', 'itemR')

# ---- long curved shield: worn paint, steel edge with rivets, falcon in pale gold
sc = grip(rig, 'L', 1.05) + V(.085, .035, -.03)
def width(v): return .225 * (1 - .10 * max(0, .3 - v)) * (1 if v < .30 else max(.0, math.cos((v - .30) / .70 * math.pi / 2)) ** .75)
def face(u, v, off=0):
    q = 2 * u - 1; w = max(.002, width(v)); y = q * w; top = .055 * (1 - q * q) * (1 - v) ** 6; return sc + V(.045 - 1.0 * y * y + .020 * math.cos(math.pi * (v - .45)) + .016 * math.exp(-(y / .016) ** 2) + off, y, .37 - .90 * v + top)
sheet('shield', face, 25, 28, 'team', 'itemL', thick=.022, keep=1.4)
edge = [face(u, 0, .003) for u in np.linspace(0, 1, 13)] + [face(1, v, .003) for v in np.linspace(.03, .985, 28)] + [face(0, v, .003) for v in np.linspace(.985, 0, 28)]
tube('shieldrim', edge, .0145, 'steel', 'itemL', n=8, keep=1.2); inner = [p * V(1, 1, 1) + (sc + V(.05, 0, -.02) - p) * .10 + V(.018, 0, 0) for p in edge]; tube('shieldline', inner, .0045, 'gold', 'itemL', n=5, detail=True)
rivets('shieldstuds', [p + V(.012, 0, 0) for p in edge[::4]], .0085, 'gold', 'itemL', detail=True)
def on_shield(x, y, off): v = float(np.clip((.37 - y) / .90, 0, 1)); return face(.5 + x / (2 * max(.05, width(v))), v, .011 + off)
heraldry.put(kit, 'falcon', heraldry.falcon(), .47, (0, .015), on_shield, 'gold_pale', 'itemL', lift=.004, layer=.0028)
sheet('shieldback', lambda u, v: face(u * .9 + .05, .03 + v * .92, -.016), 9, 12, 'wood', 'itemL', thick=.006, keep=.4)

class Moves(Biped):
    stride = .36; crouch = .045; width = .035
    def hold(s, p, n, at, keep, bend): p.reach('arm' + n, 'fore' + n, 'hand' + n, p.point('chest', at), p.world('chest')[0] @ V(*bend), p.world('chest')[0] @ keep)
    def rest(s, p, w):
        s.hold(p, 'L', (.15, .33, 1.02 + .006 * w), yaw(14) @ pitch(3), (-.6, 1, -.2)); s.hold(p, 'R', (.02, -.36, .98 + .006 * w), yaw(-14) @ pitch(58), (-1, -.5, .0))
    def stance(s, p, w):
        s.hold(p, 'L', (.34, .17, 1.15 + .008 * w), yaw(-16), (-.3, 1, -.7)); s.hold(p, 'R', (.18, -.38, 1.14 + .008 * w), yaw(14) @ pitch(-38), (-1, -.7, -.3))
    def spell(s, p, t): s.hold(p, 'R', keys(t, (0, (.18, -.38, 1.14)), (.4, (.16, -.32, 1.90)), (.7, (.18, -.32, 1.93)), (1, (.18, -.38, 1.14))), pitch(keys(t, (0, -38), (.4, -84), (.7, -84), (1, -38))), (-.4, -1, -.2))
    def strike(s, p, t, second):
        A = (.18, -.38, 1.14)
        if second: at = keys(t, (0, A), (.28, (.02, -.48, 1.30)), (.45, (.58, -.10, 1.24)), (.62, (.54, .04, 1.22)), (1, A)); R = yaw(keys(t, (0, 14), (.28, -75), (.45, 14), (.62, 50), (1, 14))) @ pitch(keys(t, (0, -38), (.28, -12), (.45, 2), (1, -38)))
        else: at = keys(t, (0, A), (.28, (-.05, -.34, 1.72)), (.45, (.56, -.12, 1.20)), (.62, (.50, -.06, 1.02)), (1, A)); R = yaw(keys(t, (0, 14), (.45, 8), (1, 14))) @ pitch(keys(t, (0, -38), (.28, -128), (.45, 16), (.62, 42), (1, -38)))
        s.hold(p, 'R', at, R, (-.6, -1, .1)); s.hold(p, 'L', keys(t, (0, (.34, .17, 1.15)), (.4, (.20, .34, 1.18)), (1, (.34, .17, 1.15))), yaw(-12), (-.3, 1, -.7))
L, img, M = finish('Footman', rig, Moves(rig), tris=40000, size=2048)
look(L, img, M, rig, 'Footman')
