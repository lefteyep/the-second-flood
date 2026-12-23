"""kit.emblem: heraldry as polygon lists in a [-1,1] box (x right, y up), rasterised to a signed distance image that can be stamped on any surface.
Own emblem: polys = [[(x,y),...], ...]; holes = polygons that are cut out.  E = Emblem(polys, holes)"""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from .core import *

class Emblem:
    def __init__(s, polys, holes=(), n=768, rough=0., seed=3, box=1.12):
        k = 2; im = Image.new('L', (n * k, n * k), 0); d = ImageDraw.Draw(im); q = lambda P: [((x / box + 1) * .5 * n * k, (1 - y / box) * .5 * n * k) for x, y in P]
        for P in polys: d.polygon(q(P), fill=255)
        for P in holes: d.polygon(q(P), fill=0)
        a = np.asarray(im.resize((n, n), Image.BOX), float) / 255; s.box = box; px = 2 * box / n
        sd = (ndimage.distance_transform_edt(a > .5) - ndimage.distance_transform_edt(a <= .5)) * px; s.sd = ndimage.gaussian_filter(sd, 1.2)          # + inside, unit = emblem units
        if rough:
            g = np.random.default_rng(seed).normal(size=(n, n)); s.sd += rough * (ndimage.gaussian_filter(g, 9) * 18 * 1.5 + ndimage.gaussian_filter(g, 3) * 6)
        s.n = n
    def __call__(s, x, y):
        "signed distance (+ inside) at emblem coordinates"
        c = (np.asarray(x) / s.box + 1) * .5 * s.n - .5; r = (1 - np.asarray(y) / s.box) * .5 * s.n - .5; return ndimage.map_coordinates(s.sd, [r, c], order=1, mode='constant', cval=-1)

def feather(x, y, ang, L, w, bend=0., n=9, tip=.55):
    "one pointed feather from (x,y) in direction ang (deg, 0 = right, 90 = up)"
    t = np.linspace(0, 1, n); a = np.radians(ang) + np.radians(bend) * t; dx = np.r_[0, np.cumsum(np.cos(a[:-1]))] / (n - 1) * L; dy = np.r_[0, np.cumsum(np.sin(a[:-1]))] / (n - 1) * L
    prof = w * np.where(t < tip, .62 + .38 * np.sin(t / tip * np.pi / 2), np.sqrt(np.clip(1 - ((t - tip) / (1 - tip)) ** 2, 0, 1)))
    cx, cy = x + dx, y + dy; nx, ny = -np.sin(a), np.cos(a); return [(cx[i] + nx[i] * prof[i], cy[i] + ny[i] * prof[i]) for i in range(n)] + [(cx[i] - nx[i] * prof[i], cy[i] - ny[i] * prof[i]) for i in range(n - 1, -1, -1)]
def mir(P): return [(-x, y) for x, y in P]
def taper(P, w, n=24):
    "ribbon along a curve with a width table"
    C = catmull(np.c_[np.asarray(P, float), np.zeros(len(P))], n)[:, :2]; T = unit(np.gradient(C, axis=0)); W = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(w)), w)[:, None]; Nn = np.c_[-T[:, 1], T[:, 0]]
    return [tuple(p) for p in np.r_[C + Nn * W, (C - Nn * W)[::-1]]]

def falcon():
    "silver falcon, wings spread and raised, head turned"
    P = []; arm = catmull(A([.10, .30, 0], [.30, .52, 0], [.52, .74, 0], [.70, .93, 0]), 40)[:, :2]
    for i, (t, a, L, w) in enumerate(((1.0, 24, .30, .046), (.95, 6, .36, .05), (.88, -12, .43, .054), (.79, -28, .50, .056), (.69, -42, .55, .056), (.58, -54, .55, .055), (.46, -64, .52, .053), (.34, -73, .47, .050), (.22, -82, .40, .046))):
        x, y = arm[int(t * 39)]; P.append(feather(x, y - .03, a, L, w, -14))
    for t, a, L in ((.95, 10, .17), (.80, -22, .20), (.64, -40, .21), (.48, -54, .21), (.32, -66, .20)): x, y = arm[int(t * 39)]; P.append(feather(x + .005, y - .005, a, L, .05, -8))
    W = [taper([(.08, .24), (.30, .50), (.52, .73), (.71, .95)], [.09, .075, .060, .028])]
    B = [taper([(0, .52), (.0, .30), (0, -.02), (0, -.30)], [.095, .165, .150, .055])]                                        # body
    T = [feather(x * .5, -.24, a, L, .047, 0) for x, a, L in ((-.13, -112, .52), (-.065, -101, .60), (0, -90, .64), (.065, -79, .60), (.13, -68, .52))]
    leg = []
    for sx in (1, -1):
        leg += [taper([(.08 * sx, -.16), (.20 * sx, -.30), (.24 * sx, -.44)], [.055, .045, .022])]
        for a in (-150, -105, -60, -20): leg.append(taper([(.24 * sx, -.44), (.24 * sx + .07 * np.cos(np.radians(a)), -.44 + .07 * np.sin(np.radians(a))), (.24 * sx + .115 * np.cos(np.radians(a - 18)), -.44 + .125 * np.sin(np.radians(a - 18)))], [.02, .018, .003]))
    head = [taper([(0, .46), (-.015, .62), (-.035, .735)], [.09, .080, .080]), [(-.09, .80), (-.02, .815), (.035, .76), (.04, .69), (-.03, .655), (-.10, .675), (-.125, .70), (-.175, .655), (-.185, .605), (-.215, .665), (-.205, .735), (-.15, .785)]]
    holes = [[(-.075, .735), (-.055, .752), (-.035, .738), (-.055, .725)]]
    # breast feathers cut as small chevrons
    for r, y in enumerate((.32, .20, .08, -.04)):
        for i in range(-1, 2):
            x = (i + .5 * (r % 2)) * .10; holes.append([(x - .035, y + .03), (x, y - .005), (x + .035, y + .03), (x, y - .022)])
    return Emblem(P + [mir(p) for p in P] + W + [mir(p) for p in W] + B + T + leg + head, holes)
def tusks(rough=.0055):
    "two crossed boar tusks with bound roots"
    R = taper([(-.52, -.86), (-.30, -.42), (.10, .02), (.44, .42), (.50, .92)], [.125, .150, .135, .085, .004], 40); H = []
    for t0 in (.10, .20): 
        x, y = catmull(A([-.52, -.86, 0], [-.30, -.42, 0], [.10, .02, 0], [.44, .42, 0], [.50, .92, 0]), 40)[int(t0 * 39)][:2]; a = np.radians(61); H.append([(x + dx * np.cos(a + np.pi / 2) + e * np.cos(a), y + dx * np.sin(a + np.pi / 2) + e * np.sin(a)) for dx, e in ((-.2, -.016), (.2, -.016), (.2, .016), (-.2, .016))])
    # the front tusk separates from the one behind by a thin gap
    a = Emblem([R], H, rough=rough); b = Emblem([mir(R)], [mir(h) for h in H], rough=rough, seed=5); a.sd = np.maximum(a.sd, np.minimum(b.sd, -(a.sd + .035))); return a
def polygon_star(n=8, r=.5): return Emblem([[((1 if i % 2 == 0 else r) * np.sin(i * np.pi / n), (1 if i % 2 == 0 else r) * np.cos(i * np.pi / n)) for i in range(2 * n)]])
