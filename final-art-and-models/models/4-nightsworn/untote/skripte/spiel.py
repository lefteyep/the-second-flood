"""python skripte/spiel.py <Figur> [fast] [bilder|vergleich|haltung] [liste] [ohnebild]    Skulptur -> Spielmodell fuer Unreal (siehe SPIEL.md).
Umgebung: DETAIL (Zwischenspeicher, 1.8), GROESSE (Textur), DREIECKE, FARBE (Teamfarbe der Bilder), UNDIR, SLOTS."""
import sys, os, importlib, pickle, time, fcntl, math, json, struct
HIER = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HIER, os.path.join(HIER, 'methode')]
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
B = os.environ.get('UNDIR', os.path.expanduser('~/un')); name = sys.argv[1]; D = os.environ.get('DETAIL') or next((d for d in ('1', '1.8', '1.4', '1.5', '2', '2.2', '2.6') if os.path.exists(f'{B}/cache/{name}_{d}.pkl')), '1.8'); FAST = 'fast' in sys.argv[2:]
NUR = next((a for a in ('bilder', 'vergleich', 'haltung') if a in sys.argv[2:]), None); T0 = time.time()
def log(*a): print(f'[{time.time() - T0:5.1f}s]', *a, flush=True)
def slot(n):   # dieselbe Warteschlange wie pruef.py
    fs = [open(f'{B}/slot{i}', 'w') for i in range(n)]
    while 1:
        for f in fs:
            try: fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB); return f
            except OSError: pass
        time.sleep(.5)
_s = None if NUR == 'haltung' or os.environ.get('HAT_PLATZ') else slot(int(os.environ.get('SLOTS', '2'))); log('Platz frei')     # haltung ist leicht und braucht keinen Platz; T0 = time.time()
import bpy
from mathutils.bvhtree import BVHTree
import kit, studio
from kit import V as VV
kit.OUT = os.path.join(B, 'spiel'); os.makedirs(kit.OUT, exist_ok=True)
fig = importlib.import_module('fig_' + name)
try: mv = importlib.import_module('moves_' + name)
except ModuleNotFoundError as e:
    if e.name != 'moves_' + name: raise
    mv = fig
studio.MATS.update(getattr(fig, 'MATS', {})); MATS = studio.MATS; H = getattr(fig, 'H', 1.9) * getattr(fig, 'MASS', 1.)
SPIEL = getattr(mv, 'SPIEL', getattr(fig, 'SPIEL', {})); TEILE = SPIEL.get('teile', {}); kit.SCALE = SC = SPIEL.get('scale', max(1., H / 2.1))
TRIS = int(os.environ.get('DREIECKE', SPIEL.get('tris', 60000 if H > 2.35 else 40000))); SIZE = int(os.environ.get('GROESSE', 1024 if FAST else 2048))
import skelett
_J = getattr(mv, 'JOINTS', None) or fig.JOINTS; EINHEIT = 'thighL' in _J and 'armL' in _J; _J = skelett.normal(name, skelett.mass_gelenke(fig, _J)) if EINHEIT else _J
rig = kit.Rig(_J); BI = {b: i for i, b in enumerate(rig.names)}; NB = len(rig.names); assert NB <= 45, 'zu viele Knochen'
class Starr:
    """Gebaeude und Dinge ohne Beine: steht still. Eigene Moves mit frame(clip, t) gehen vor"""
    stride = 0
    def __init__(s, rig): s.rig = rig
    def frame(s, clip, t): return kit.Pose(s.rig)
moves = getattr(mv, 'Moves', kit.Biped if {'hips', 'thighL', 'armL', 'capeB', 'skirtB'} <= set(BI) else Starr)(rig); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))

# ------------------------------------------------------------------------------------------------ Knochengewichte
def gewicht(teil, bone, P):
    """[n, Knochen]: weiche Gewichte aus dem Knochennamen des Teils. Eigene Regel: SPIEL['teile'][teil]['gewicht'] = Funktion(Punkte) -> {Knochen: Anteil}"""
    n = len(P); W = np.zeros((n, NB)); hd = rig.head; k = SC; x, y, z = P[:, 0], P[:, 1], P[:, 2]
    def put(b, w): W[:, BI[b]] += w
    bone = skelett.TEILKNOCHEN.get(name, {}).get(teil, skelett.ALIAS.get(bone, bone)); own = TEILE.get(teil, {}).get('gewicht')
    if own:
        for b, w in own(P).items(): put(b, w)
    elif bone.startswith('clav'):                       # Schulterplatte: folgt dem Arm zum Teil, Lamellen aussen mehr
        s = bone[-1]; a = hd['arm' + s]; w = .30 + .40 * ss(-.10 * k, .13 * k, np.abs(y) - abs(a[1])); put('arm' + s, w); put('chest', 1 - w)
    elif bone == 'neck':
        a, b = hd['chest'], hd['head']; q = (P - a) @ (b - a) / ((b - a) @ (b - a)); u = float(((hd['neck'] - a) @ (b - a)) / ((b - a) @ (b - a))) if 'neck' in BI else .55; w = ss(1 - (1 - u) * .45, 1.02, q); v = ss(u - .12, u + .12, q)
        put('head', w); put('neck' if 'neck' in BI else 'chest', (1 - w) * v); put('chest', (1 - w) * (1 - v))
    elif bone[:4] == 'foot' and 'toes' + bone[-1] in BI:   # Zehen
        t = hd['toes' + bone[-1]]; d = (t - hd[bone]) * (1, 1, 0); d = d / np.linalg.norm(d); w = ss(-.03 * k, .03 * k, (P - t) @ d); put('toes' + bone[-1], w); put(bone, 1 - w)
    elif bone[:4] == 'hand' and 'claw' + bone[-1] in BI:   # Finger
        t = hd['claw' + bone[-1]]; d = t - hd[bone]; d = d / np.linalg.norm(d); w = ss(-.025, .025, (P - t) @ d); put('claw' + bone[-1], w); put(bone, 1 - w)
    elif bone in ('capeA', 'capeB') and 'capeB' in BI:
        a, b = hd['capeA'][2], hd['capeB'][2]; w = ss(a, a - .14 * k, z); q = ss(a - (a - b) * .45, b - (a - b) * .35, z); put('chest', 1 - w); put('capeA', w * (1 - q)); put('capeB', w * q)
    elif bone in ('skirtF', 'skirtB', 'hips', 'spine', 'chest') and 'skirtB' in BI and 'thighL' in BI and z.min() < hd['skirtF'][2] and P[:, 2].mean() < hd['chest'][2] and (bone[:5] == 'skirt' or not own):   # oben Huefte, unten Rock und Bein der jeweiligen Seite
        zt = hd['skirtF'][2]; d = ss(zt, zt - .34 * k, z); sd = ss(-.07 * k, .07 * k, y); v = ss(-.05 * k, .05 * k, x); be = .55 * d * ss(0, .06 * k, np.abs(y) + .02 * k)
        if bone[:5] != 'skirt' and z.max() > zt: a, b = hd['spine'][2], hd['chest'][2]; w = ss(a - .02 * k, b + .05 * k, z) * (bone == 'chest'); h = ss(zt - .02 * k, a + .02 * k, z) * (bone != 'hips'); put('chest', w); put('spine', (1 - w) * h); put('hips', (1 - w) * (1 - h) - d)
        else: put('hips', 1 - d)
        r = d - be; put('skirtF', r * v); put('skirtB', r * (1 - v)); put('thighL', be * sd); put('thighR', be * (1 - sd))
    elif bone[:-1] in ('arm', 'thigh') and bone[-1] in 'LR':  # lange Teile gehen am Gelenk in den naechsten Knochen ueber
        s = bone[-1]; nx = {'arm': ('fore', 'hand'), 'thigh': ('shin', 'foot')}[bone[:-1]]; a, m, e = hd[bone], hd[nx[0] + s], hd[nx[1] + s]
        t = (m - a) / np.linalg.norm(m - a); u = (e - m) / np.linalg.norm(e - m); c = t + u; c /= np.linalg.norm(c); w = ss(-.022 * k, .022 * k, (P - m) @ c); put(nx[0] + s, w); put(bone, 1 - w)
    elif bone == 'chest' and 'spine' in BI:             # Rumpf biegt sich weich, Tuch auf der Schulter geht etwas mit
        a, b = hd['spine'][2], hd['chest'][2]; w = ss(a - .02 * k, b + .05 * k, z)
        for s, sg in (('L', 1), ('R', -1)):
            if 'arm' + s in BI: q = .38 * ss(-.04 * k, .12 * k, y * sg - abs(hd['arm' + s][1])) * ss(-.22 * k, -.08 * k, z - hd['arm' + s][2]); put('arm' + s, q); w = w - q
        h = np.clip(w, 0, 1); put('chest', h); put('spine', 1 - W.sum(1))
    else: put(bone, 1)
    W = np.clip(W, 0, None); W /= W.sum(1, keepdims=True); W[W < .03] = 0
    if (W > 0).sum(1).max() > 3: t = np.sort(W, 1)[:, -3][:, None]; W[W < t] = 0
    return W / W.sum(1, keepdims=True)

# ------------------------------------------------------------------------------------------------ Netzhilfen
def netz(nm, v, f, mi=None, uv=None):
    me = bpy.data.meshes.new(nm); n = len(f); me.vertices.add(len(v)); me.vertices.foreach_set('co', np.asarray(v, np.float32).ravel()); me.loops.add(n * 3); me.loops.foreach_set('vertex_index', np.asarray(f, np.int32).ravel())
    me.polygons.add(n); me.polygons.foreach_set('loop_start', np.arange(0, n * 3, 3, dtype=np.int32))
    if mi is not None: me.polygons.foreach_set('material_index', np.asarray(mi, np.int32))
    me.update(calc_edges=True); me.shade_smooth(); return me
def lies(me):
    me.calc_loop_triangles(); n = len(me.loop_triangles); v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); f = np.empty(n * 3, np.int32); me.loop_triangles.foreach_get('vertices', f)
    p = np.empty(n, np.int32); me.loop_triangles.foreach_get('polygon_index', p); mi = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('material_index', mi); return v.reshape(-1, 3), f.reshape(-1, 3), mi[p]
def objekt(nm, me): o = bpy.data.objects.new(nm, me); bpy.context.scene.collection.objects.link(o); return o
def weg(*os_):
    for o in os_: d = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(d)
def kleiner(v, f, ziel, mi=None):
    """Netz auf etwa ziel Dreiecke verkleinern"""
    if len(f) <= ziel: return v, f, (np.zeros(len(f), int) if mi is None else mi)
    me = netz('t', v, f, mi)
    if mi is not None: [me.materials.append(None) for _ in range(int(mi.max()) + 1)]
    o = objekt('t', me); md = o.modifiers.new('d', 'DECIMATE'); md.ratio = ziel / len(f); md.use_collapse_triangulate = True
    e = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); r = lies(e); weg(o); bpy.data.meshes.remove(e); return r
def saeubern(v, f, *mehr):
    u, i = np.unique(f, return_inverse=True); return (v[u], i.reshape(-1, 3).astype(np.int32), u) + mehr
def inseln(n, f):
    k, l = connected_components(coo_matrix((np.ones(len(f) * 2, bool), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), shape=(n, n)), directed=False); return k, l
def schweissen(v, f):
    """Kanten ohne Laenge zusammenziehen: an Dreiecken ohne Flaeche bleibt der Verkleinerer haengen. Nur entlang von Kanten, sonst klebt Vorder- an Rueckseite"""
    e = f[:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2); e = e[np.linalg.norm(v[e[:, 0]] - v[e[:, 1]], axis=1) < 2e-5 * SC]
    if not len(e): return v, f
    k, g = connected_components(coo_matrix((np.ones(len(e), bool), (e[:, 0], e[:, 1])), shape=(len(v),) * 2), directed=False); rep = np.zeros(k, int); rep[g] = np.arange(len(v)); b = rep[g][f]
    return saeubern(v, b[(b[:, 0] != b[:, 1]) & (b[:, 1] != b[:, 2]) & (b[:, 0] != b[:, 2])])[:2]
def flaeche(v, f): return np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1) / 2
def vnormal(v, f):
    c = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); N = np.stack([sum(np.bincount(f[:, i], c[:, a], len(v)) for i in range(3)) for a in range(3)], 1); return N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12)
def raender(f):
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); _, i, c = np.unique(np.sort(e, 1), axis=0, return_inverse=True, return_counts=True); return e[c[i.ravel()] == 1]
def dick(v, f, th):
    N = vnormal(v, f); r = raender(f); n = len(v); a, b = r[:, 0], r[:, 1]
    return np.concatenate([v + N * th / 2, v - N * th / 2]), np.concatenate([f, f[:, ::-1] + n, np.stack([b, a, a + n], 1), np.stack([b, a + n, b + n], 1)]).astype(np.int32)

def aussen(P):
    """sdfkit.mesh liefert Netze mit den Vorderseiten nach innen: am Rauminhalt erkennen und umdrehen"""
    r = []
    for n, m, b, (v, f) in P:
        c = v.mean(0); vol = np.einsum('ij,ij->i', v[f[:, 0]] - c, np.cross(v[f[:, 1]] - c, v[f[:, 2]] - c)).sum(); r.append((n, m, b, (v, f if vol >= 0 else f[:, ::-1])))
    return r

# ------------------------------------------------------------------------------------------------ Verdecktes weglassen
RI = np.array([list(d) for d in kit.DIRS]); GR = lambda W: kit._groups(rig.names, W)
def sichtbar(v, f, W, rand=0., ecken=True, nur=None, glas=None):
    """Welche Dreiecke sieht man je? Nur was sich gemeinsam bewegt, darf einander verdecken. rand: Streifen neben Sichtbarem bleibt. glas: Dreiecke durchscheinender Teile, die nichts verdecken (SPIEL teile durch=True)"""
    g = GR(W); G = np.where((g[f[:, 0]] == g[f[:, 1]]) & (g[f[:, 1]] == g[f[:, 2]]), g[f[:, 0]], -1); C = v[f].mean(1); N = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
    ok = np.ones(len(f), bool); co = [tuple(p) for p in v.tolist()]; weit = 4 * SC
    for q in np.unique(G[G >= 0]):
        ix = np.nonzero(G == q)[0]; t = BVHTree.FromPolygons(co, f[ix if glas is None else ix[~glas[ix]]].tolist()); rc = t.ray_cast
        if nur is not None: ix = ix[np.isin(ix, nur)]
        for i in ix:
            n = N[i]; dr = RI[RI @ n > .08]; ps = [C[i]] + ([C[i] * .15 + v[j] * .85 for j in f[i]] if ecken else []); ok[i] = any(rc(p + n * .0015 * SC, d, weit)[0] is None for p in ps for d in dr)
    if rand and not ok.all(): ok |= cKDTree(C[ok]).query(C)[0] < rand
    return ok

# ------------------------------------------------------------------------------------------------ Skulptur -> Spielnetz
KEEP_K = dict(head=2.4, jaw=2.4, handL=1.8, handR=1.8, clavL=1.4, clavR=1.4, itemL=1.1, itemR=1.7); KEEP_M = dict(under=.35, cloth=1.25, purpur=1.25, flame=3., glow=2., wax=1.2, parch=1.3)
def opt(p, k, d): return TEILE.get(p[0], TEILE.get(p[0].removesuffix('_R'), {})).get(k, d)
def keep(p): return opt(p, 'keep', KEEP_K.get(p[2], 1.) * KEEP_M.get(p[1], 1.))
FLACH = []   # (Punkte, Abwicklung, ist Kante) der flachen Schuppen: eine Insel je Schuppe
MERK = {'vorn': [], 'hinten': [], 'futter': [], 'dicke': .004}   # Punkte der Tuecher und des Futters, fuer die leichteren Stufen
def bauen(P):
    """P: Teile. Gibt Spielnetz (v, f, Teil je Dreieck, Abstand der Backhuelle je Punkt) und die Liste der Skulpturstuecke (Teil, Gruppe, Netz)"""
    relief = {}; hoch, suppe, inst, tuch, KD, KI = [], [], [], {}, [], []; FLACH.clear(); [MERK[k].clear() for k in ('vorn', 'hinten', 'futter')]
    for i, p in enumerate(P): v = p[3][0][::25]; KD.append(v); KI.append(np.full(len(v), i))
    KD = cKDTree(np.concatenate(KD)); KI = np.concatenate(KI)
    class Fremd(dict):      # Punkte aller anderen Teile (ohne Tuch) in der Naehe von Teil i
        def __missing__(s, i):
            a, b = P[i][3][0].min(0) - .02 * SC, P[i][3][0].max(0) + .02 * SC; q, n = [np.zeros((1, 3)) + 99], [np.zeros(1, int)]
            for j, x in enumerate(P):
                if j == i or MATS[x[1]].get('sheen'): continue
                w = x[3][0]; w = w[((w > a) & (w < b)).all(1)][::3]; q.append(w); n.append(np.full(len(w), j))
            KFI[i] = np.concatenate(n); s[i] = cKDTree(np.concatenate(q)); return s[i]
    KF, KFI = Fremd(), {}
    for i, p in enumerate(P):
        v, f = p[3]; h = len(v) // 2; art = opt(p, 'art', None); d = np.linalg.norm(v[:h] - v[h:2 * h], axis=1) if len(v) % 2 == 0 else np.ones(1)
        if art == 'tuch' or (art is None and d.std() < .0002 and .0003 < d.mean() < .02 * SC):     # Tuch: nur die Mittelflaeche verkleinern
            tuch[i] = max(float(d.mean()) * 1.2, .0035 * SC); suppe.append((i, (v[:h] + v[h:2 * h]) / 2, f[(f < h).all(1)])); hoch.append((i, i, p[3])); continue
        k, l = inseln(len(v), f); c = np.bincount(l); m = np.bincount(c).argmax(); same = np.nonzero(c == m)[0]
        viele = len(same) * m > .7 * len(v) and art is None and 'emit' not in MATS[p[1]] and (len(same) * 14 > .25 * TRIS or (len(same) >= 60 and np.linalg.norm(np.ptp(v, 0)) < .16 * SC))
        if viele or art == 'nurbild':                   # Kettengeflecht, Haarstraehnen, Brauen: als Relief auf das Teil darunter backen
            mp_ = np.stack([np.bincount(l, v[:, a], k) for a in range(3)], 1) / c[:, None]; dd, jj = KF[i].query(mp_)
            if art == 'nurbild' or np.median(dd) < .02 * SC:
                wo = KFI[i][jj]; zf = wo[l[f[:, 0]]]; log('  ', p[0], k, 'Stuecke nur gebacken auf', [P[q][0] for q in np.unique(wo)], f'Abstand {np.median(dd) * 1000:.0f} mm')
                for q in np.unique(zf): a, b, _ = saeubern(v, f[zf == q]); hoch.append((i, int(q), (a, b))); relief[int(q)] = max(relief.get(int(q), 0), min(.03, float(np.percentile(dd, 80)) / SC + .010))
                continue
        if (art == 'instanz' or art is None) and len(same) >= 8 and len(same) * m > .7 * len(v):        # viele gleiche Stuecke: eins verkleinern, dann setzen
            od = np.argsort(l, kind='stable'); st = np.r_[0, np.cumsum(c)]; fl = l[f[:, 0]]; vs = [od[st[s]:st[s + 1]] for s in same]; s0 = same[0]; f0 = f[fl == s0]; mp = np.zeros(len(v), int); mp[vs[0]] = np.arange(m); f0 = mp[f0]; v0 = v[vs[0]]
            diag = np.linalg.norm(np.ptp(v0, 0)); a, b, _ = kleiner(v0, f0, opt(p, 'stueck', int(np.clip(.22 * TRIS / len(same), 8, 40 if diag > .03 * SC else 30)))); X = np.c_[v0, np.ones(m)]; Xi = np.linalg.pinv(X)
            fl_ = np.linalg.svd(v0 - v0.mean(0), full_matrices=False); achse = v[:].mean(0)
            if fl_[1][2] < .45 * fl_[1][1] and opt(p, 'ohneruecken', True):       # flache Schuppe: Rueckseite weg (zeigt zur Koerperachse)
                na = fl_[2][2]; aus_ = np.mean([np.sign(((Xi @ v[ix])[:3].T @ na)[:2] @ (v[ix].mean(0) - achse)[:2]) for ix in vs]); na = na * (1 if aus_ > 0 else -1)
                nn = np.cross(a[b[:, 1]] - a[b[:, 0]], a[b[:, 2]] - a[b[:, 0]]); nn /= np.linalg.norm(nn, axis=1, keepdims=True); b = b[nn @ na > -.55]; a, b, _ = saeubern(a, b)
                e1, e2 = fl_[2][0], np.cross(na, fl_[2][0]); q2 = np.stack([a @ e1, a @ e2], 1); tief_ = np.zeros(len(a), bool); tief_[np.unique(raender(b))] = True
                if tief_.all(): tief_[:] = False
                push = cKDTree(a[~tief_]).query(a)[0]; dq = q2 - q2[~tief_].mean(0); abw = q2 + dq / (np.linalg.norm(dq, axis=1, keepdims=True) + 1e-9) * (push * .9)[:, None]
            A1 = np.c_[a, np.ones(len(a))]; log('  ', p[0], len(vs), 'Stuecke zu', len(b), 'Dreiecken')
            flach = fl_[1][2] < .45 * fl_[1][1] and opt(p, 'ohneruecken', True)
            einzeln = [ix for ix in vs if np.abs(X @ (Xi @ v[ix]) - v[ix]).max() > .02 * SC]; einzeln = einzeln if len(einzeln) > .3 * len(vs) else []
            if einzeln:                                 # gleich viele Punkte, aber andere Form (Dachschiefer): jede Platte selbst verkleinern
                nt = opt(p, 'stueck', int(np.clip(.22 * TRIS / len(same), 8, 40))); vor = len(inst)
                for ix in vs:
                    w0 = v[ix]; u_ = np.linalg.svd(w0 - w0.mean(0), full_matrices=False); na = u_[2][2]; au = w0.mean(0) - achse; au[2] = 0; au = au / (np.linalg.norm(au) + 1e-9) + [0, 0, 1.]; na = na * (1 if na @ au > 0 else -1)
                    if p[1] == 'schindel':              # Dachplatte: sauberer Umriss, eine ebene Oberseite, eine Kante rundum
                        from scipy.spatial import ConvexHull
                        e1 = u_[2][0]; e2 = np.cross(na, e1); m0 = w0.mean(0); q2 = np.stack([(w0 - m0) @ e1, (w0 - m0) @ e2], 1); hz = (w0 - m0) @ na; r = list(q2[ConvexHull(q2).vertices])
                        while len(r) > 7:               # Ecke mit der kleinsten Flaeche faellt weg
                            fl2 = [abs((lambda x, y: x[0] * y[1] - x[1] * y[0])(r[j - 1] - r[j], r[(j + 1) % len(r)] - r[j])) for j in range(len(r))]; r.pop(int(np.argmin(fl2)))
                        r = np.array(r) * .985; ob = hz > np.median(hz); C_ = np.c_[q2[ob], np.ones(ob.sum())]; eb = np.linalg.lstsq(C_, hz[ob], rcond=None)[0]; o_ = np.c_[r, np.ones(len(r))] @ eb; di_ = max(.02, float(np.ptp(np.percentile(hz, [8, 92])))); m_ = len(r); O_ = m0 + r[:, :1] * e1 + r[:, 1:] * e2 + o_[:, None] * na; U_ = O_ - na * di_
                        a = np.concatenate([O_, U_]); j = np.arange(m_); n_ = (j + 1) % m_; b = np.concatenate([np.array([[0, x, x + 1] for x in range(1, m_ - 1)]), np.stack([j, j + m_, n_], 1), np.stack([n_, j + m_, n_ + m_], 1)]); inst.append((i, a.astype(np.float32), b)); continue
                    a, b, _ = kleiner(w0, f0, nt + 6); c0 = a.mean(0)
                    if np.einsum('ij,ij->i', a[b[:, 0]] - c0, np.cross(a[b[:, 1]] - c0, a[b[:, 2]] - c0)).sum() < 0: b = b[:, ::-1]
                    if u_[1][2] < .45 * u_[1][1]:
                        nn = np.cross(a[b[:, 1]] - a[b[:, 0]], a[b[:, 2]] - a[b[:, 0]]); nn /= np.linalg.norm(nn, axis=1, keepdims=True) + 1e-12; a, b, _ = saeubern(a, b[nn @ na > -.55])
                    inst.append((i, a.astype(np.float32), b))
                log('   einzeln', p[0], sum(len(x[2]) for x in inst[vor:]), 'Dreiecke'); vs = []
            for ix in vs:
                T = Xi @ v[ix]; q = A1 @ T; FLACH.append((q.astype(np.float32), abw, tief_)) if flach else None; inst.append((i, q.astype(np.float32), b if np.linalg.det(T[:3]) > 0 else b[:, ::-1]))
            hoch.append((i, i, p[3])); rest = ~np.isin(fl, same)
            if rest.any(): a, b, _ = saeubern(v, f[rest]); suppe.append((i, a, b))
            continue
        lo = np.full((k, 3), 9e9); hi = -lo; [(np.minimum.at(lo[:, a], l, v[:, a]), np.maximum.at(hi[:, a], l, v[:, a])) for a in range(3)]; klein = np.linalg.norm(hi - lo, axis=1) < opt(p, 'klein', .026 * SC)
        if 'emit' in MATS[p[1]] or klein.all(): klein[:] = False
        ziel = np.full(k, -1); mit = np.nonzero(~klein & (np.linalg.norm(hi - lo, axis=1) < .11 * SC))[0]
        if k > 1 and 'emit' not in MATS[p[1]]:
            for s in mit:                               # flache Zeichen (Krone, Leisten), die ganz auf einem anderen Teil liegen: auch nur gebacken
                ix = np.nonzero(l == s)[0]; ix = ix[::max(1, len(ix) // 200)]; dd, jj = KF[i].query(v[ix]); 
                if np.percentile(dd, 95) < .0095 * SC: klein[s] = True; ziel[s] = np.bincount(KFI[i][jj]).argmax()
        for s in np.nonzero(klein & (ziel < 0))[0]:                  # Nieten und Kruemel: nur gebacken, auf das Teil darunter
            ix = np.nonzero(l == s)[0]; dd, jj = KD.query(v[ix[::max(1, len(ix) // 24)]], k=60, distance_upper_bound=.02 * SC); w = np.isfinite(dd); hs = KI[jj[w]]; hw = 1 / (dd[w] + .002)
            fern = np.linalg.norm(KD.data[jj[w]] - v[ix].mean(0), axis=1) > np.linalg.norm(hi[s] - lo[s]) * .6     # nicht sich selbst
            if (fern & (hs == i)).any() or not fern.any(): ziel[s] = i
            else: ziel[s] = np.bincount(hs[fern], hw[fern]).argmax()
        fl = l[f[:, 0]]; gross = ~klein[fl]; a, b, _ = saeubern(v, f[gross]); suppe.append((i, a, b)); zf = np.where(gross, i, ziel[fl])
        for q in np.unique(zf): a, b, _ = saeubern(v, f[zf == q]); hoch.append((i, int(q), (a, b)))
    log('Stuecke gleich', len(inst), 'Dreiecke', sum(len(x[2]) for x in inst), '| Tuecher', len(tuch))
    # erste Stufe je Teil, dann Verdecktes weg
    fl = {i: flaeche(v, f).sum() for i, v, f in suppe}; tot = sum(fl[i] * keep(P[i]) ** .5 for i, _, _ in suppe); S1 = []
    for i, v, f in suppe: v, f = schweissen(v, f); a, b, _ = kleiner(v, f, int(max(600, 4.2 * TRIS * fl[i] * keep(P[i]) ** .5 / tot))); S1.append((i, a, b))
    log('erste Stufe', sum(len(x[2]) for x in S1))
    def alles(teile):
        o, vs, fs, ps = 0, [], [], []
        for i, v, f in teile: vs.append(v); fs.append(f + o); ps.append(np.full(len(f), i)); o += len(v)
        v, f, p = np.concatenate(vs).astype(np.float32), np.concatenate(fs), np.concatenate(ps); W = np.zeros((len(v), NB)); pv = np.zeros(len(v), int); pv[f.ravel()] = np.repeat(p, 3)
        for i in np.unique(pv): m = pv == i; W[m] = gewicht(P[i][0], P[i][2], v[m])
        return v, f, p, W
    v, f, p, W = alles(inst + S1); ni = sum(len(x[2]) for x in inst); GL = [i for i, x in enumerate(P) if opt(x, 'durch', False)]; ok = sichtbar(v, f, W, .012 * SC, False, glas=np.isin(p, GL)); ok[:ni] = sichtbar(v, f, W, nur=np.arange(ni))[:ni]; log('verdeckt', int((~ok).sum()), 'von', len(ok))
    tu = np.isin(p, list(tuch)); S = []
    for i in np.unique(p[ni:]):
        m = (p == i) & (np.arange(len(p)) >= ni) & (ok | tu)
        if m.any(): a, b, _ = saeubern(v, f[m]); S.append((int(i), a, b))
    mi = f[:ni]; mo = ok[:ni]; I = [(int(p[0]), *saeubern(v, mi[mo & (p[:ni] == i)])[:2]) if 0 else (int(i), *saeubern(v, mi[mo & (p[:ni] == i)])[:2]) for i in np.unique(p[:ni])]; NI = sum(len(x[2]) for x in I)
    if 'liste' in sys.argv: log(' '.join(f'{P[i][0]}:{len(b)}/{dict((x[0], len(x[2])) for x in S1)[i]}' for i, _, b in S))
    # zweite Stufe gemeinsam: gleicher Fehler ueberall, wichtige Teile werden dafuer vergroessert
    o, vs, fs, ms = 0, [], [], []
    for n, (i, a, b) in enumerate(S): vs.append(a * keep(P[i])); fs.append(b + o); ms.append(np.full(len(b), i)); o += len(a)
    v, f, m = np.concatenate(vs), np.concatenate(fs), np.concatenate(ms); nr = {i: n for n, (i, _, _) in enumerate(S)}; will = TRIS * 1.08 - NI; assert will > TRIS * .3, 'zu viele gleiche Stuecke: SPIEL teile stueck kleiner setzen'; ziel = min(will * .8, len(f))
    for _ in range(4):
        a, b, q = kleiner(v, f, int(ziel), m); ist = sum((q == i).sum() * (2.15 if i in tuch else 1) for i in nr); ziel = min(len(f), ziel * will / ist)
    ein = lambda i: opt(P[i], 'einziehen', .006 * SC if P[i][1] == 'under' and np.ptp(P[i][3][0], 0).max() > .3 * SC else 0)     # Futter sinkt etwas ein und kommt nicht durch
    aus = []
    for i, n in nr.items():
        c = q == i
        if not c.any(): continue
        x, y, _ = saeubern(a, b[c]); x = x / keep(P[i]); x = x - vnormal(x, y) * ein(i); 
        if i in tuch: n_ = len(x); x, y = dick(x, y, tuch[i]); x = x.astype(np.float32); MERK['vorn'].append(x[:n_]); MERK['hinten'].append(x[n_:]); MERK['dicke'] = tuch[i]
        elif ein(i): MERK['futter'].append(x.astype(np.float32))
        aus.append((i, x, y))
    v, f, p, W = alles(I + aus); ok = sichtbar(v, f, W, glas=np.isin(p, GL)); log('zweite Stufe', len(f), 'davon nie sichtbar', int((~ok).sum()))
    f, p = f[ok], p[ok]; g = flaeche(v, f) > 1e-10; f, p = f[g], p[g]; v, f, u = saeubern(v, f); W = W[u]
    ist = set(i for i, _, _ in I); hu = np.array([opt(p_, 'huelle', (.0035 if p_[1] in ('silver', 'iron') and np.ptp(P[i][3][0], 0).max() < .2 * SC else .006) if i in ist else .006 if i in tuch else .004 if p_[2][:4] == 'hand' else .009) + ein(i) / SC for i, p_ in enumerate(P)]); hu = np.array([max(x, relief.get(i, 0)) for i, x in enumerate(hu)]) * SC
    pv = np.zeros(len(v), int); pv[f.ravel()] = np.repeat(p, 3)
    for i in np.unique(p): log(f'   {P[i][0]:16s}{(p == i).sum():6d}') if 'liste' in sys.argv else None
    return v, f, p, W, hu[pv], hoch

def gruppen(L, W):
    for i, b in enumerate(rig.names):
        ix = np.nonzero(W[:, i] > 0)[0]
        if len(ix):
            g = L.vertex_groups.new(name=b)
            for j in ix: g.add([int(j)], float(W[j, i]), 'REPLACE')
def lesen(o):
    n = len(o.data.vertices); W = np.zeros((n, NB)); ix = [BI[g.name] for g in o.vertex_groups]
    for x in o.data.vertices:
        for g in x.groups: W[x.index, ix[g.group]] = g.weight
    v, f, _ = lies(o.data); uv = np.empty(len(o.data.loops) * 2, np.float32); o.data.uv_layers.active.data.foreach_get('uv', uv); N = np.empty(n * 3, np.float32); o.data.vertices.foreach_get('normal', N); return v, f, uv.reshape(-1, 3, 2), W, N.reshape(-1, 3)
def raster(v, f, uv, W, N, mi, ziel):
    """Verkleinern ohne Ruecksicht auf Loecher: Punkte einer Insel, die im selben Wuerfel liegen, fallen auf einen zusammen"""
    k, l = inseln(len(v), f); weit = np.linalg.norm(v - (np.stack([np.bincount(l, v[:, a]) for a in range(3)], 1) / np.bincount(l)[:, None])[l], axis=1)     # je Wuerfel bleibt der aeusserste Punkt, damit Spitzen stehen bleiben
    lo, hi, best = .0005 * SC, .15 * SC, None
    for _ in range(14):
        c = math.sqrt(lo * hi); _, g = np.unique(np.c_[l, np.floor(v / c).astype(int)], axis=0, return_inverse=True); g = g.ravel(); n = np.bincount(g);
        od = np.lexsort((-weit, g)); rep = od[np.r_[0, np.cumsum(n)[:-1]]][g]; b = rep[f]; ok = (b[:, 0] != b[:, 1]) & (b[:, 1] != b[:, 2]) & (b[:, 0] != b[:, 2])
        ix = np.nonzero(ok)[0]; q = b[ix]; q = np.take_along_axis(q, (q.argmin(1)[:, None] + np.arange(3)) % 3, 1); ix = ix[np.sort(np.unique(q, axis=0, return_index=True)[1])]
        if len(ix) > ziel: lo = c
        else: hi = c; best = (ix, b[ix])
    if best is None: return v, f, uv, W, N, mi
    a, b, u = saeubern(v, best[1]); return a, b, uv[best[0]], W[u], N[u], mi[best[0]]
def stufe(L, ziel, nr):
    """Leichtere Stufe nr 1..3. Tuch: Vorderseite verkleinern und die Rueckseite neu anlegen, so durchdringen sich die Lagen nicht.
    Ab Stufe 2 werden Schuppen zu flachen Vielecken, das Futter sinkt weiter ein; auf Stufe 3 fallen Ketten weg."""
    from scipy.spatial import ConvexHull
    v, f, uv, W, N = lesen(L); T = lambda l: cKDTree(np.concatenate(l)).query(v)[0] < 1e-6 if l else np.zeros(len(v), bool); m = np.zeros(len(f), int)
    vo, hi_, fu = T(MERK['vorn']), T(MERK['hinten']), T(MERK['futter']); m[fu[f].all(1)] = 2; m[(vo | hi_)[f].all(1)] = -1; m[vo[f].all(1)] = 1; ff, uu = [np.zeros((0, 3), int)], [np.zeros((0, 3, 2))]
    if nr > 1 and FLACH:
        d, j = cKDTree(np.concatenate([a for a, *_ in FLACH])).query(v); sv = d < 1e-6; fl = sv[f].all(1); m[fl] = -1; v2 = v.copy(); vu = np.zeros((len(v), 2)); vu[f[fl].ravel()] = uv[fl].reshape(-1, 2); k, l = inseln(len(v), f[fl]); us = np.unique(f[fl]); us = us[np.argsort(l[us], kind='stable')]
        for g in np.split(us, np.nonzero(np.diff(l[us]))[0] + 1):
            if len(g) < 3 or np.linalg.svd(vu[g] - vu[g].mean(0), compute_uv=False)[1] < 1e-5: continue
            h = g[ConvexHull(vu[g]).vertices]
            while len(h) > (6 if nr == 2 else 4): a, b, c = vu[np.roll(h, 1)], vu[h], vu[np.roll(h, -1)]; h = np.delete(h, np.argmin(abs((b - a)[:, 0] * (c - a)[:, 1] - (b - a)[:, 1] * (c - a)[:, 0])))
            t = np.stack([np.full(len(h) - 2, h[0]), h[1:-1], h[2:]], 1); c = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]).sum(0); t = t if c @ N[g].sum(0) > 0 else t[:, ::-1]; q = N[g].sum(0); q /= np.linalg.norm(q) + 1e-9; hh = v[g] @ q; v2[h] = v[h] + q * ((np.percentile(hh, 80) - v[h] @ q) * .8)[:, None]; N[h] = q; ff.append(t); uu.append(vu[t])
    ff, uu = np.concatenate(ff), np.concatenate(uu)
    if nr == 3: k, l = inseln(len(v), f); lo = np.full((k, 3), 9e9); hi = -lo; [(np.minimum.at(lo[:, a], l, v[:, a]), np.maximum.at(hi[:, a], l, v[:, a])) for a in range(3)]; m[(np.linalg.norm(hi - lo, axis=1) < .03 * SC)[l[f[:, 0]]]] = -1
    def klein_(w, z):       # Blenders Verkleinerer; gibt Punkte, Dreiecke, uv, Gewichte, Normalen, Art
        a, b, u = saeubern(v, f[w]); o = objekt('st', netz('st', a, b, m[w])); [o.data.materials.append(None) for _ in range(3)]; o.data.uv_layers.new(name='UVMap').data.foreach_set('uv', uv[w].astype(np.float32).ravel()); gruppen(o, W[u]); il = inseln(len(a), b)[1][b[:, 0]]; o.data.attributes.new('insel', 'INT', 'FACE').data.foreach_set('value', il.astype(np.int32))
        for _ in range(5):
            mi = lies(o.data)[2]; ist = len(mi) + (mi == 1).sum()
            if ist <= z * 1.03: break
            md = o.modifiers.new('d', 'DECIMATE'); md.ratio = max(.05, z / ist); md.use_collapse_triangulate = True; kit._active(o); bpy.ops.object.modifier_apply(modifier='d')
        r = (*lesen(o), lies(o.data)[2]); at = np.empty(len(r[1]), np.int32); o.data.attributes['insel'].data.foreach_get('value', at); weg(o); pi = np.zeros(len(r[0]), int); pi[r[1].ravel()] = np.repeat(at, 3)
        for g in np.unique(at):     # Ausreisser (Spitzen neben der Form) zurueck auf die Flaeche der eigenen Insel
            bv = BVHTree.FromPolygons(a.tolist(), b[il == g].tolist())
            for i in np.nonzero(pi == g)[0]:
                t = bv.find_nearest(r[0][i])
                if t[0] is not None and t[3] > .008 * SC: r[0][i] = t[0]
        return r
    # Ringe, Schluessel, Binden: Loecher lassen sich nicht zusammenziehen, und die Tuecher muessten dafuer buessen. Gibt es viele davon, getrennt verkleinern und sie im Raster verschmelzen
    w = np.nonzero(m >= 0)[0]; k, l = inseln(len(v), f[w]); fl = l[f[w][:, 0]]; e = np.unique(np.c_[np.repeat(fl, 3), np.sort(f[w][:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2), 1)], axis=0); chi = np.bincount(l, minlength=k) - np.bincount(e[:, 0], minlength=k) + np.bincount(fl, minlength=k)
    ring = np.zeros(len(f), bool); ring[w] = (chi[fl] <= 0) & (m[w] == 0); rest = (m >= 0) & ~ring; alle = ring.sum() + rest.sum() + (m == 1).sum(); z = ziel - len(ff); r = klein_(m >= 0, z); tuch_ = (r[5] == 1).sum() / max((m == 1).sum() * z / alle, 1)
    if len(r[5]) + (r[5] == 1).sum() > z * 1.1 or ((m == 1).any() and tuch_ < .3):     # zu viel uebrig oder Tuecher verhungert
        soll = z * ring.sum() / alle; r = klein_(rest, z - soll); x = raster(*klein_(ring, soll), soll); n = len(r[0])
        r = [np.concatenate([p_, q_ + n if i == 1 else q_]) for i, (p_, q_) in enumerate(zip(r, x))]
    a, b, ub, wa, na, mi = r; s = np.unique(b[mi == 2]); a[s] -= na[s] * (.003, .008, .012)[nr - 1] * SC; tb = b[mi == 1]; c, d, u2 = saeubern(a, tb[:, ::-1]) if len(tb) else (a[:0], tb, np.zeros(0, int)); c = c - na[u2] * MERK['dicke']
    e, g, u3 = saeubern(v2, ff) if len(ff) else (a[:0], ff, np.zeros(0, int)); me = netz('stufe', np.concatenate([a, c, e]), np.concatenate([b, d + len(a), g + len(a) + len(c)])); me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.concatenate([ub, ub[mi == 1][:, ::-1], uu]).astype(np.float32).ravel())
    me.normals_split_custom_set_from_vertices(np.concatenate([na, -na[u2], N[u3]]).tolist()); o = objekt('stufe', me); gruppen(o, np.concatenate([wa, wa[u2], W[u3]])); return o
def normalen_heilen(me):
    """Punkte ohne brauchbare Normale (entartete Dreiecke) bekommen die eines Nachbardreiecks oder nach aussen"""
    v, f, _ = lies(me); C = np.empty(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get('vector', C); C = C.reshape(-1, 3); x = np.linalg.norm(C, axis=1) < .5
    if not x.any(): return 0
    q = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); q /= np.linalg.norm(q, axis=1, keepdims=True) + 1e-20; q[np.linalg.norm(q, axis=1) < .5] = (0, 0, 1); C[x] = np.repeat(q, 3, 0)[x]; me.normals_split_custom_set(C.tolist()); return int(x.sum())

# ------------------------------------------------------------------------------------------------ Texturen
def stoff(mat):
    """Material aus studio.py mit eigenen Ausgaengen: farbe (ohne Licht), werte (Schatten, rau, metall), normal"""
    d = MATS[mat]; m = studio.material(mat, H, '#A6A6A6' if d.get('team') else None); nt = m.node_tree; N = nt.nodes; L = nt.links.new; out = next(n for n in N if n.type == 'OUTPUT_MATERIAL'); em = N.new('ShaderNodeEmission'); em.name = 'aus'; out.name = 'out'
    b = next((n for n in N if n.type == 'BSDF_PRINCIPLED'), None); mx = N.new('ShaderNodeCombineColor'); mx.name = 'werte'; ao = N.new('ShaderNodeAmbientOcclusion'); ao.samples = 4; ao.inputs['Distance'].default_value = .05 * SC; pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 1.2; L(ao.outputs['AO'], pw.inputs[0]); L(pw.outputs[0], mx.inputs[0])
    fa = N.new('ShaderNodeMixRGB'); fa.name = 'farbe'; fa.inputs[0].default_value = 0
    if b is None: e = next(n for n in N if n.type == 'EMISSION' and n.name != 'aus'); fa.inputs[1].default_value = e.inputs[0].default_value; mx.inputs[1].default_value = .5; b = N.new('ShaderNodeBsdfDiffuse')
    else:
        for s, t in (('Base Color', fa.inputs[1]), ('Roughness', mx.inputs[1]), ('Metallic', mx.inputs[2])):
            i = b.inputs[s]; L(i.links[0].from_socket, t) if i.is_linked else setattr(t, 'default_value', i.default_value)
    b.name = 'licht'
    for n in [n for n in N if n.type == 'TEX_COORD']:      # Muster haengen an der Ruhelage, nicht am Backplatz
        at = N.new('ShaderNodeAttribute'); at.attribute_name = 'ruhe'
        for l in list(n.outputs['Object'].links): L(at.outputs['Vector'], l.to_socket)
    return m
def kanal(ch):
    for m in bpy.data.materials:
        if not m.node_tree or 'aus' not in m.node_tree.nodes: continue
        n = m.node_tree.nodes; L = m.node_tree.links.new
        if ch == 'normal': L(n['licht'].outputs[0], n['out'].inputs[0])
        else: L(n[ch].outputs[0], n['aus'].inputs[0]); L(n['aus'].outputs[0], n['out'].inputs[0])
def bild(nm, a=None, size=SIZE):
    i = bpy.data.images.new(nm, size, size, alpha=a is not None, float_buffer=a is None); i.colorspace_settings.name = 'Non-Color'
    if a is not None: i.alpha_mode = 'CHANNEL_PACKED'; i.pixels.foreach_set(np.clip(a, 0, 1).astype(np.float32).ravel()); i.filepath_raw = os.path.join(kit.OUT, nm + '.png'); i.file_format = 'PNG'; i.save()
    return i
def rechnen():
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.use_denoising = False; c.use_adaptive_sampling = False; sc.render.threads_mode = 'AUTO'; r = sc.render.bake; r.margin = 0; r.use_clear = False; r.normal_g = 'NEG_Y'; return sc
def entpacken(L, P, p):
    kit._active(L); import abwickeln; log('abgewickelt, Stuecke / flach', *abwickeln.unfold(L, np.array([q[1] in ('purpur', 'cloth') for q in P])[p]))
    n = len(L.data.loops); uv = np.empty(n * 2, np.float32); lay = L.data.uv_layers.active.data; lay.foreach_get('uv', uv); di = np.array([opt(q, 'dichte', 1.5 if q[2] in ('head', 'jaw') else .45 if q[1] == 'under' else 1.) for q in P])[p]
    uv = uv.reshape(-1, 2).astype(float); v, f, _ = lies(L.data); d2 = lambda q: abs((q[:, 1, 0] - q[:, 0, 0]) * (q[:, 2, 1] - q[:, 0, 1]) - (q[:, 2, 0] - q[:, 0, 0]) * (q[:, 1, 1] - q[:, 0, 1])) / 2; T3 = uv.reshape(-1, 3, 2); fr = np.ones(len(f), bool)
    if FLACH:
        d, j = cKDTree(np.concatenate([a for a, *_ in FLACH])).query(v); ab = np.concatenate([b for _, b, _ in FLACH])[j]; fl = (d < 1e-6)[f].all(1); fr = ~fl
    k = math.sqrt(d2(T3[fr]).sum() / max(flaeche(v, f[fr]).sum(), 1e-9))
    if FLACH: T3[fl] = ab[f[fl]] * k
    lay.foreach_set('uv', (T3.reshape(-1, 2) * np.repeat(di, 3)[:, None]).astype(np.float32).ravel()); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(margin_method='FRACTION', margin=1.6 / SIZE, rotate=True, scale=True, shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT'); lay = L.data.uv_layers.active.data; lay.foreach_get('uv', u2 := np.empty(n * 2, np.float32)); q = u2.reshape(-1, 3, 2); log(f'Textur belegt {d2(q).sum():.0%}, Schuppen einzeln abgewickelt: {len(FLACH)}, Bereich {q.min():.3f} bis {q.max():.3f}')
HAUFEN = int(os.environ.get('HAUFEN', 100_000_000))      # Dreiecke der Skulptur je Backgang
def backen(P, L, p, W, hu, hoch):
    """Jedes Teil steht beim Backen allein auf eigenem Platz (nur in x, y verschoben, damit Hoehe und Muster stimmen)."""
    sc = rechnen(); L.hide_render = True; r = sc.render.bake; n = len(P); kz = math.ceil(math.sqrt(n)); st = 3.2 * SC; ort = np.array([[(i % kz - kz / 2) * st, (i // kz - kz / 2) * st, 0] for i in range(n)]); ms = {}
    if sc.world is None: sc.world = bpy.data.worlds.new('w')
    # alles in EIN Netz: sonst baut Cycles die Szene fuer jedes Teil neu auf. Sehr grosse Skulpturen (Kaserne 3) in mehreren Haufen, sonst reicht der Speicher nicht
    gr = {}
    for x in hoch: gr[x[1]] = gr.get(x[1], 0) + len(x[2][1])
    haufen, z = [set()], 0
    for g, k in sorted(gr.items(), key=lambda x: -x[1]):
        if z and z + k > HAUFEN: haufen.append(set()); z = 0
        haufen[-1].add(g); z += k
    log('Skulptur', sum(gr.values()), 'Dreiecke in', len(haufen), 'Haufen'); r.use_selected_to_active = True; r.use_cage = True; r.max_ray_distance = 0; aus = {}; bilder = {}
    v, f, _ = lies(L.data); pv = np.zeros(len(v), int); pv[f.ravel()] = np.repeat(p, 3); N = np.empty(len(v) * 3, np.float32); L.data.vertices.foreach_get('normal', N); N = N.reshape(-1, 3)
    gm = bpy.data.materials.new('back'); gm.use_nodes = True; tex = gm.node_tree.nodes.new('ShaderNodeTexImage'); gm.node_tree.nodes.active = tex
    def lauf(ch, spp, typ='EMIT', letzter=True):
        if ch not in bilder: im = bilder[ch] = bild('b_' + ch); im.pixels.foreach_set(np.full(SIZE * SIZE * 4, -9, np.float32)); im.update()
        im = bilder[ch]; tex.image = im; sc.cycles.samples = spp; bpy.ops.object.bake(type=typ)
        if not letzter: return None
        a = np.empty(SIZE * SIZE * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(SIZE, SIZE, 4).copy(); bpy.data.images.remove(im); del bilder[ch]; log('  gebacken:', ch); return a
    def nur(o, g):                      # vom leichten Netz bleiben die Teile dieses Haufens
        if len(haufen) == 1: return
        import bmesh
        ja = np.isin(p, list(g)); bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.nonzero(~ja)[0]], context='FACES'); bm.to_mesh(o.data); bm.free(); o.data.update()
    for hn, g_ in enumerate(haufen):
        vs, fs, mi, ru, o = [], [], [], [], 0
        for x in hoch:
            i, g, m = x
            if g not in g_: continue
            if P[i][1] not in ms: ms[P[i][1]] = stoff(P[i][1])
            vs.append((m[0] + ort[g]).astype(np.float32)); ru.append(m[0]); fs.append(m[1] + o); mi.append(np.full(len(m[1]), list(ms).index(P[i][1]))); o += len(m[0])
        me = netz('hoch', np.concatenate(vs), np.concatenate(fs), np.concatenate(mi)); me.attributes.new('ruhe', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', np.concatenate(ru).astype(np.float32).ravel()); [me.materials.append(x) for x in ms.values()]; HO = [objekt('hoch', me)]; del vs, fs, mi, ru; log('Haufen', hn, 'bereit')
        if hn == len(haufen) - 1: hoch.clear()
        l = objekt('l', L.data.copy()); l.data.vertices.foreach_set('co', (v + ort[pv]).astype(np.float32).ravel()); l.data.update(); c = objekt('huelle', L.data.copy()); c.data.vertices.foreach_set('co', (v + ort[pv] + N * hu[:, None]).astype(np.float32).ravel()); c.data.update(); nur(l, g_); nur(c, g_); c.hide_render = True
        [(x.data.materials.clear(), x.data.materials.append(gm)) for x in (l, c)]; r.cage_object = c
        for ch, spp in (('farbe', 10), ('werte', 10), ('normal', 4)):
            kanal(ch); kit._active(l, *HO); aus[ch] = lauf(ch, max(2, spp // 3) if FAST else spp, 'NORMAL' if ch == 'normal' else 'EMIT', hn == len(haufen) - 1)
        weg(*HO, l, c)
    bpy.data.materials.remove(gm)
    # am leichten Netz selbst: Schatten zwischen den Teilen (gespreizt, nichts Bewegliches brennt sich ein) und feste Werte je Teil
    r.use_selected_to_active = False; r.use_cage = False; A = kit.spread(moves).skin(); l = objekt('l', L.data.copy()); kit._pose(l.data, W, A); m = bpy.data.materials.new('selbst'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); K = nt.links.new; q = lambda k: nt.nodes.new('ShaderNode' + k)
    tex = q('TexImage'); nt.nodes.active = tex; e = q('Emission'); o = q('OutputMaterial'); K(e.outputs[0], o.inputs[0]); cc = q('CombineColor'); K(cc.outputs[0], e.inputs[0])
    for i, d in enumerate((.035, .17, .45)): ao = q('AmbientOcclusion'); ao.samples = 6; ao.inputs['Distance'].default_value = d * SC; K(ao.outputs['AO'], cc.inputs[i])
    l.data.materials.clear(); l.data.materials.append(m); kit._active(l); l.location = (0, 0, 0); aus['nah'] = lauf('nah', 4 if FAST else 8)
    at = l.data.color_attributes.new('team', 'FLOAT_COLOR', 'CORNER'); t = np.array([[MATS[x[1]].get('team', 0), 1. if 'emit' in MATS[x[1]] else 0, opt(x, 'glanz', 0), 1] for x in P], np.float32); at.data.foreach_set('color', np.repeat(t[p], 3, 0).ravel()); va = q('VertexColor'); va.layer_name = 'team'; K(va.outputs[0], e.inputs[0]); aus['fest'] = lauf('fest', 1); weg(l); L.hide_render = False; return aus
def texturen(name, a):
    ok = a['fest'][..., 0] > -5; gut = lambda k: (a[k][..., 0] > -5) & ok; leer = (ok & ~gut('farbe')).sum() / max(ok.sum(), 1); log(f'Flaeche genutzt {ok.mean():.0%}, ohne Treffer {leer:.2%}')
    F = kit._fill(a['farbe'][..., :3], gut('farbe')); O = kit._fill(a['werte'][..., :3], gut('werte')); NA = kit._fill(a['nah'][..., :3], gut('nah')); FE = kit._fill(a['fest'][..., :3], ok); n = a['normal'][..., :3]; NN = kit._fill(np.clip(n, 0, 1), gut('normal') & (n[..., 2] > .02))
    st = lambda x, u, w: (lambda t: t * t * (3 - 2 * t))(np.clip((x - u) / (w - u), 0, 1)); g = FE[..., 1:2]
    schmutz = (1 - st(NA[..., 0], .30, .95))[..., None] * .6 * (1 - g); F = F * (1 - schmutz) + F * np.array([.22, .19, .20]) * schmutz
    tief = 1 - (1 - np.clip(NA[..., 1:2] ** 1.35, 0, 1)) * .35 * (1 - g); F = F * tief                       # grosse Schatten, wie im Bausatz des Unreal-Teams leicht aufgemalt
    lum = F @ np.array([.2126, .7152, .0722]); braun = (F[..., 0] - F[..., 2]) / np.maximum(F.max(-1), 1e-4); team = FE[..., 0] * (1 - st(braun, .22, .42)); F = F * (1 - team[..., None]) + lum[..., None] * team[..., None]
    F = np.where(g > .5, F, np.clip(F, .004, .85)); srgb = np.where(F <= .0031308, F * 12.92, 1.055 * np.maximum(F, 1e-8) ** (1 / 2.4) - .055)
    ao = np.clip(O[..., 0] ** .8 * NA[..., 1] ** 1.1, 0, 1); ao = ao * (1 - g[..., 0]) + g[..., 0]
    return {'C': bild(f'T_{name}_C', np.dstack([srgb, team])), 'O': bild(f'T_{name}_O', np.dstack([ao, np.clip(O[..., 1], .05, 1), O[..., 2], FE[..., 1]])), 'N': bild(f'T_{name}_N', np.dstack([NN, np.ones(NN.shape[:2])]))}

# ------------------------------------------------------------------------------------------------ Bewegungen pruefen
def pruefen(L, W, M):
    v, _, _ = lies(L.data); top = np.argsort(-W, 1)[:, :3]; w = np.take_along_axis(W, top, 1); w /= w.sum(1, keepdims=True); fu = {s: (W[:, BI['foot' + s]] > .5) & (v[:, 2] < .03 * SC) for s in 'LR' if 'foot' + s in BI}
    def pose(fr): A = (M[fr][top] * w[..., None, None]).sum(1); return np.einsum('nij,nj->ni', A[..., :3], v) + A[..., 3]
    for c, (a, n) in kit.CLIPS.items():
        Q = [pose(a + i) for i in range(n)]; t = f'  {c:8s} tiefster Punkt {min(q[:, 2].min() for q in Q) * 100:6.1f} cm'
        if c in ('idle', 'walk', 'ready'): t += f'  Schleife {np.abs(Q[0] - Q[-1]).max() * 100:.2f} cm'
        for s, m in fu.items():
            if not m.any(): continue
            vor = getattr(moves, 'stride', 0) * 2 / .55 / (n - 1) if c == 'walk' else 0; r = 0; tf = 0
            for i in range(n - 1):
                x, y = Q[i][m], Q[i + 1][m]; b = (x[:, 2] < .006 * SC) & (y[:, 2] < .006 * SC); tf = min(tf, x[:, 2].min())
                if b.any(): r = max(r, np.median(np.linalg.norm((y - x)[b][:, :2] + (vor, 0), axis=1)))
            t += f' | Fuss {s}: rutscht hoechstens {r * 100:.1f} cm je Bild, sinkt {-tf * 100:.1f} cm ein'
        log(t)

def haltung(v, f, W, M):
    """Schnelle Probe der Bewegungen ohne Blender-Bild (Sekunden): out/<Name>_haltung.png, je Bewegung eine Zeile, von der Seite und schraeg von vorn"""
    from PIL import Image
    top = np.argsort(-W, 1)[:, :3]; w = np.take_along_axis(W, top, 1); w /= w.sum(1, keepdims=True); a = flaeche(v, f); rs = np.random.default_rng(1); t = rs.choice(len(f), 60000, p=a / a.sum()); q = rs.random((60000, 2)); q = np.where(q.sum(1, keepdims=True) > 1, 1 - q, q); c = np.stack([1 - q.sum(1), q[:, 0], q[:, 1]], 1)
    g = kit._groups(rig.names, W)[f[t, 0]]; farb = np.random.default_rng(4).uniform(.45, 1, (99, 3))[g]; px = 190; S = px / (H * 1.5); zeilen = []
    for cl, (st, n) in kit.CLIPS.items():
        for az, el in ((-90, 0), (-25, 25)):
            reihe = []
            for i in range(8):
                A = (M[st + round(i * (n - 1) / 7)][top] * w[..., None, None]).sum(1); p = np.einsum('nij,nj->ni', A[..., :3], v) + A[..., 3]; x = (p[f[t]] * c[..., None]).sum(1); N = np.cross(p[f[t, 1]] - p[f[t, 0]], p[f[t, 2]] - p[f[t, 0]]); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
                ca, sa, ce, se = math.cos(math.radians(az)), math.sin(math.radians(az)), math.cos(math.radians(el)), math.sin(math.radians(el)); d = np.array([ce * ca, ce * sa, se]); re = np.array([-sa, ca, 0]); o = np.cross(d, re); im = np.full((px, px, 3), .16); im[int(px * .86)] = .5 if el == 0 else .16
                U = (x @ re * S + px / 2).astype(int); Y = (px * .86 - x @ o * S).astype(int); k = np.argsort(x @ d); m = (U >= 0) & (U < px) & (Y >= 0) & (Y < px); k = k[m[k]]; im[Y[k], U[k]] = farb[k] * (.35 + .65 * np.clip(N[k] @ np.array([.3, -.4, .85]), 0, 1))[:, None]; reihe.append(im)
            zeilen.append(np.concatenate(reihe, 1))
    b = np.concatenate([np.concatenate(zeilen[:8]), np.concatenate(zeilen[8:] + [np.zeros_like(zeilen[0])] * (16 - len(zeilen)))], 1); Image.fromarray((b * 255).astype(np.uint8)).save(f'{B}/out/{name}_haltung.png'); log('Haltungen:', f'{B}/out/{name}_haltung.png')

# ------------------------------------------------------------------------------------------------ Vergleich mit der Skulptur
def vergleich(v, f, uv, ansichten=('dreiviertel', 'hinten34')):
    """Spielmodell in Ruhelage, gleiches Licht und gleiche Kamera wie pruef.py -> out/<Name>_spielvergleich.jpg (links Skulptur, falls vorhanden)"""
    studio.scene([], H); me = netz('spiel', v, f); me.uv_layers.new(name='UVMap').data.foreach_set('uv', uv); objekt('spiel', me); m = bpy.data.materials.new('s'); m.use_nodes = True; me.materials.append(m); nt = m.node_tree; b = nt.nodes['Principled BSDF']; K = nt.links.new; q = lambda k: nt.nodes.new('ShaderNode' + k); T = {}
    for k in 'CON': T[k] = q('TexImage'); i = bpy.data.images.load(f'{kit.OUT}/T_{name}_{k}.png', check_existing=False); i.colorspace_settings.name = 'Non-Color'; i.alpha_mode = 'CHANNEL_PACKED'; T[k].image = i
    g = q('Gamma'); g.inputs[1].default_value = 2.2; K(T['C'].outputs[0], g.inputs[0]); t = q('MixRGB'); t.blend_type = 'MULTIPLY'; K(T['C'].outputs[1], t.inputs[0]); K(g.outputs[0], t.inputs[1]); t.inputs[2].default_value = (*[min(3, x * 2.6) for x in kit.hexc(os.environ.get('FARBE', '#50405A'))], 1); K(t.outputs[0], b.inputs['Base Color'])
    s = q('SeparateColor'); K(T['O'].outputs[0], s.inputs[0]); K(s.outputs[1], b.inputs['Roughness']); K(s.outputs[2], b.inputs['Metallic']); K(t.outputs[0], b.inputs['Emission Color']); gl = q('Math'); gl.operation = 'MULTIPLY'; gl.inputs[1].default_value = 12; K(T['O'].outputs[1], gl.inputs[0]); K(gl.outputs[0], b.inputs['Emission Strength'])
    n = q('SeparateColor'); K(T['N'].outputs[0], n.inputs[0]); inv = q('Invert'); K(n.outputs[1], inv.inputs[1]); c = q('CombineColor'); K(n.outputs[0], c.inputs[0]); K(inv.outputs[0], c.inputs[1]); K(n.outputs[2], c.inputs[2]); nm = q('NormalMap'); K(c.outputs[0], nm.inputs[1]); K(nm.outputs[0], b.inputs['Normal']); ps = []
    for a in ansichten:
        p = f'{B}/out/{name}_spielvergleich_{a}.png'; F = getattr(fig, 'FORMAT', (900, 1200)); studio.shot(p, a, H, (int(F[0] * .75), int(F[1] * .75)), 16); h = f'{B}/out/{name}_{a}.png'; ps += ([h] if os.path.exists(h) else []) + [p]
    studio.strip(ps, f'{B}/out/{name}_spielvergleich.jpg'); log('Vergleich fertig')

# ------------------------------------------------------------------------------------------------ Ablauf
def main():
    kit.start(name); kit.SCALE = SC; stand = f'{B}/cache/{name}_spiel{"_fast" if FAST else ""}.pkl'
    if NUR:
        if not os.path.exists(stand): stand = stand.replace('_fast', '') if FAST else stand.replace('.pkl', '_fast.pkl')
        v, f, W, uv, fl = pickle.load(open(stand, 'rb')); FLACH[:] = fl[0]; MERK.update(fl[1])
        if NUR == 'vergleich': return vergleich(v, f, uv)
        if NUR == 'haltung': M = kit.bake_clips(moves); pruefen(objekt(name, netz(name, v, f)), W, M); return haltung(v, f, W, M)
        me = netz(name, v, f); me.uv_layers.new(name='UVMap').data.foreach_set('uv', uv); L = objekt(name, me); img = {}
        for k in 'CON': i = bpy.data.images.load(f'{kit.OUT}/T_{name}_{k}.png'); i.colorspace_settings.name = 'Non-Color'; i.alpha_mode = 'CHANNEL_PACKED'; img[k] = i
    else:
        P = pickle.load(open(f'{B}/cache/{name}_{D}.pkl', 'rb')); P = list(P.values()) if isinstance(P, dict) else list(P); P = aussen(skelett.mass(fig, P)); log('Skulptur DETAIL', D, '|', len(P), 'Teile', sum(len(p[3][1]) for p in P), 'Dreiecke')
        v, f, p, W, hu, hoch = bauen(P); L = objekt(name, netz(name, v, f)); entpacken(L, P, p); log('Spielnetz', len(f), 'Dreiecke,', len(v), 'Punkte')
        a = backen(P, L, p, W, hu, hoch); del hoch; img = texturen(name, a); uv = np.empty(len(L.data.loops) * 2, np.float32); L.data.uv_layers.active.data.foreach_get('uv', uv); pickle.dump((v, f, W, uv, (FLACH, MERK)), open(stand, 'wb'), protocol=4)
    gruppen(L, W); M = kit.bake_clips(moves); lv = [L] + [stufe(L, int(r * len(f)), e) for r, e in zip(SPIEL.get('stufen', (.45, .20, .14)), (1, 2, 3))]; log('Normalen geheilt', [normalen_heilen(o.data) for o in lv])
    kit._write(name, rig, lv, M); open(f'{kit.OUT}/{name}.txt', 'w').write(f'{name},{getattr(moves, "stride", 0) * 2 / .55:.3f},{v[:, 2].max():.2f}'); log('Stufen', [kit._tris(o) for o in lv]); pruefen(L, W, M)
    gm = bpy.data.materials.new('game'); gm.use_nodes = True; L.data.materials.clear(); L.data.materials.append(gm); [bpy.data.objects.remove(o) for o in lv[1:]]
    if 'ohnebild' not in sys.argv: rechnen(); kit.look(L, img, M, rig, name, team=os.environ.get('FARBE'), size=(1120, 630) if FAST else (1600, 900)); vergleich(v, f, uv)
    log('fertig')
if __name__ == "__main__" and "halt" not in sys.argv: main()
