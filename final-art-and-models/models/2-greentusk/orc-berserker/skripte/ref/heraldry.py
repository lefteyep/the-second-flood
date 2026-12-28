# Signs of the peoples as outlines (x to the side, y up, about 1 unit high). Own designs. Each sign is a list of (outline, layer).
import numpy as np, math
def blade(x, y, ang, length, w, curve=0, blunt=.35, n=7):
    """A feather: root, direction in degrees, length, width, sideways bend."""
    t = np.linspace(0, 1, n); a = math.radians(ang); d, s = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
    c = np.array([x, y]) + t[:, None] * length * d + (curve * length * t ** 2)[:, None] * s; h = w * (.62 + .38 * np.sin(np.pi * np.minimum(1, t * 1.25))) * (1 - t ** (9 if blunt == 1 else 4) * .96) + .001
    return np.concatenate([c + h[:, None] * s, (c - h[:, None] * s)[::-1]])
def falcon():
    """Sign of the Humans: falcon with raised wings, head turned to the side."""
    out = []
    for m in (1, -1):
        for k, q in enumerate(np.linspace(0, 1, 9)):
            x, y = .07 + .30 * q ** .9, .10 + .30 * q ** 1.15; b = blade(x, y, -80 + 140 * q ** 1.1, .27 + .06 * q, .037, .10 * (1 - q), 1); b[:, 0] *= m; out.append((b, k % 2))
        for k, q in enumerate(np.linspace(0, 1, 6)):
            x, y = .06 + .24 * q, .14 + .24 * q ** 1.1; b = blade(x, y, -74 + 118 * q, .15, .034, 0, 1); b[:, 0] *= m; out.append((b, 2 + k % 2))
        b = np.array([(.03, .10), (.07, .21), (.20, .29), (.33, .43), (.40, .50), (.36, .38), (.24, .22), (.10, .08)]); b[:, 0] *= m; out.append((b, 4))
        for a in (-60, -92, -124): b = blade(.09, -.24, a, .10, .012); b[:, 0] *= m; out.append((b, 1))
        b = blade(.045, -.08, -72, .18, .032); b[:, 0] *= m; out.append((b, 3))
    for k, a in enumerate((-122, -58, -108, -72, -90)): out.append((blade(0, -.17, a, .33, .032), k // 2))
    out.append((np.array([(0, .30), (.06, .22), (.085, .10), (.075, -.05), (.04, -.17), (0, -.24), (-.04, -.17), (-.075, -.05), (-.085, .10), (-.06, .22)]), 4))
    out.append((np.array([(-.055, .22), (-.06, .32), (-.04, .40), (.01, .43), (.06, .41), (.12, .36), (.125, .325), (.085, .345), (.05, .34), (.055, .22)]), 5)); return [(o * np.array([.80, 1]), l) for o, l in out]
def tusks():
    """Sign of the Orcs: two crossed boar tusks with iron rings."""
    out = []
    for m in (1, -1):
        t = np.linspace(0, 1, 14); c = np.stack([-.30 + .66 * t + .13 * np.sin(np.pi * t), -.46 + .95 * t ** 1.2], 1); d = np.gradient(c, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.stack([-d[:, 1], d[:, 0]], 1) * (.115 * (1 - t) ** .60 + .006)[:, None]
        p = np.concatenate([c + n, (c - n)[::-1]]); p[:, 0] *= m; out.append((p, 1 if m > 0 else 3))
    return out
def put(kit, name, sign, size, at, fn, mat, bone, lift=.005, layer=.0022, **kw):
    """Fixes a sign to a surface. fn(x, y, off) as in kit.relief."""
    for i, (o, l) in enumerate(sign): kit.relief(f'{name}{i}', np.asarray(o) * size + np.array(at), fn, mat, bone, lift=lift + l * layer, bevel=0, **{'detail': True, **kw})
