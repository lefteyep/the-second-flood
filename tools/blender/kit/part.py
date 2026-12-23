"""kit.part: a Part = one piece of the figure: high poly + optional clean low poly + bone binding + texel detail ("stamps")."""
import numpy as np
from .core import *

class Part:
    """bind: 'hand.R' (rigid) | {'chest':.7,'spine':.3} | 'skin' (automatic weights) | 'skin:0.03' (blur width in m) | fn(V)->{bone: weight array}
    tris: triangle target of the low poly (ignored if lo given). dens: texel density factor. held: baked away from the body (weapon, shield)."""
    def __init__(s, name, hi, bind, lo=None, tris=300, dens=1., held=False, mat=None, uv='auto', keep=None, ao=1., group=0):
        s.name = name; s.hi = hi; s.lo = lo; s.bind = bind; s.tris = tris; s.dens = dens; s.held = held; s.stamps = []; s.uv = uv; s.keep = keep; s.ao = ao; s.group = group
        if mat is not None: hi.set(mat=mat)
        if 'mat' not in hi.at: hi.set(mat=1)
    # ---- texel-precise details, evaluated in 3D during the bake (they need no polygons)
    def dots(s, P, r=.006, h=.003, mat=None): "round rivets at points P"; s.stamps.append(dict(k='dots', P=np.atleast_2d(P), r=r, h=h, mat=mat)); return s
    def line(s, P, w=.004, h=-.002, mat=None, tint=None, soft=.5, taper=False): "groove (h<0) or ridge along a polyline; tint = colour multiplier"; s.stamps.append(dict(k='line', P=np.asarray(P, float), w=w, h=h, mat=mat, tint=tint, soft=soft, taper=taper)); return s
    def trim(s, w=.012, h=.0025, mat=None, at=0., line=True): "raised band along the open borders of a plate, starting `at` metres from the edge"; s.stamps.append(dict(k='trim', w=w, h=h, mat=mat, at=at, line=line)); return s
    def studs(s, at=.012, pitch=.035, r=.0045, h=.0025, mat=None): "row of rivets parallel to the border (only plates made by hard.plate)"; s.stamps.append(dict(k='studs', at=at, pitch=pitch, r=r, h=h, mat=mat)); return s
    def emblem(s, E, c, x, y, size, h=.002, mat=None, n=None, team=None, outline=None, wear=.35, depth=.12, warp=None):
        "stamps Emblem E: centre c, directions x (right) and y (up) in space, half size in metres; mat = material id of the figure"
        s.stamps.append(dict(k='emblem', E=E, c=np.asarray(c, float), x=unit(x), y=unit(y), size=size, h=h, mat=mat, n=unit(n) if n is not None else unit(np.cross(x, y)), team=team, outline=outline, wear=wear, depth=depth, warp=warp)); return s
    def region(s, fn, mat=None, h=0., tint=None): "fn(P)-> mask 0..1 in space: other material / height / tint there"; s.stamps.append(dict(k='region', fn=fn, mat=mat, h=h, tint=tint)); return s
    def crop(s, fn):
        "removes faces for which fn(centroids) is True (legs under a long robe, a body under closed armour)"
        for m in (s.hi, getattr(s, 'src', None)):
            if m is not None and len(m.F): m.F = m.F[~np.asarray(fn(m.V[m.F].mean(1)), bool)]; m._N = None
        return s
    def xf(s, R=None, t=None):
        s.hi = s.hi.xf(R, t); s.lo = s.lo.xf(R, t) if s.lo is not None else None; f = lambda P: (np.asarray(P) @ np.asarray(R).T if R is not None else np.asarray(P)) + (0 if t is None else np.asarray(t)); g = lambda v: v if R is None else np.asarray(R) @ v
        for q in s.stamps:
            if 'P' in q: q['P'] = f(q['P'])
            if 'c' in q: q['c'] = f(q['c']); q['x'], q['y'], q['n'] = g(q['x']), g(q['y']), g(q['n'])
            if q['k'] == 'region': raise ValueError('add region stamps after xf')
        return s
    def mirrored(s, name=None):
        "copy on the other side (x -> -x), bone names .L <-> .R"
        import copy
        sw = lambda b: b[:-2] + ('.R' if b.endswith('.L') else '.L') if isinstance(b, str) and b[-2:] in ('.L', '.R') else b
        b = s.bind; nb = sw(b) if isinstance(b, str) else {sw(k): v for k, v in b.items()} if isinstance(b, dict) else (lambda V, b=b: {sw(k): v for k, v in b(V * [-1, 1, 1]).items()})
        q = copy.copy(s); q.name = name or (s.name[:-2] + ('.R' if s.name.endswith('.L') else '.L') if s.name[-2:] in ('.L', '.R') else s.name + '_m'); q.hi = s.hi.mirror(); q.lo = s.lo.mirror() if s.lo is not None else None; q.bind = nb; M = A(-1, 1, 1); q.stamps = []
        for d in s.stamps:
            d = dict(d)
            if 'P' in d: d['P'] = d['P'] * M
            if 'c' in d: d['c'] = d['c'] * M; d['x'] = -d['x'] * M; d['y'] = d['y'] * M; d['n'] = d['n'] * M
            if d['k'] == 'region': fn = d['fn']; d['fn'] = lambda P, fn=fn: fn(P * M)
            q.stamps.append(d)
        return q
