"""Neutrale Grundlage für das Eulenvolk: großer, schmaler Körper, ruhige Haltung, Federmantel mit zwölf eigenen Knochen.
Kein Entwurf: Kopf, Gesicht, Farbe und Schmuck fehlen absichtlich. python eule.py -> aus/Eule.fig, T_Eule_*.png, lauf_Eule.npz"""
import sys, os, math, struct; import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); ES = os.environ.get('ELFEN', '/root/w/es'); sys.path[:0] = [os.environ.get('STUB', '/tmp/stub'), ES, ES+'/ref']
sys.argv = sys.argv[:1]; import kit; from kit import V, Rig, Pose, Biped, biped, pitch, roll, yaw, rot, ease, keys, CLIPS
from skimage.measure import marching_cubes; from PIL import Image
SEK = ('F', 'S', 'B'); PHI = np.radians([40, 95, 150]); PIV = V(-.01, .085, 1.63); GROSS = 2.02
# ---------------------------------------------------------------- Mantelfläche: a = Winkel ab vorn, s = Seite
Zs = [0, .15, .6, 1.0, 1.3, 1.44, 1.55, 1.63, 1.70]; RY = [.165, .172, .225, .285, .318, .315, .262, .170, .078]; RX = [.200, .200, .230, .255, .262, .245, .195, .125, .074]
def flaeche(a, z, s, lift=0.): return np.stack([(np.interp(z, Zs, RX)+lift)*np.cos(a)-.015, s*(np.interp(z, Zs, RY)+lift)*np.sin(a), z+0*a], -1)
def rig():
    r = biped(GROSS, .165, .085); h = r.head
    for n, y in (('L', 1), ('R', -1)): h['arm'+n] = V(0, y*.165, 1.585); h['fore'+n] = V(-.015, y*.205, 1.285); h['hand'+n] = V(.045, y*.215, 1.015); h['item'+n] = V(.06, y*.215, .945)
    h['head'] = V(.015, 0, 1.755); h['jaw'] = V(.07, 0, 1.79); B = {b: (r.parent[b], h[b]) for b in r.names}; B['neck'] = ('chest', V(-.005, 0, 1.64)); B['head'] = ('neck', h['head'])
    for n, y in (('L', 1), ('R', -1)):
        for k, p in zip(SEK, PHI): B['m'+k+n] = ('chest', PIV*[1, y, 1]); B['n'+k+n] = ('m'+k+n, flaeche(p, np.array(1.0), y))
    return Rig(B)
# ---------------------------------------------------------------- Netz
class Netz:
    def __init__(s, r): s.r = r; s.P = []; s.F = []; s.W = []; s.M = []; s.n = 0
    def add(s, P, F, W, mat):
        s.P.append(np.asarray(P, float)); s.F.append(np.asarray(F, int)+s.n); w = np.zeros((len(P), len(s.r.names)))
        for b, v in W.items(): w[:, s.r.names.index(b)] += v
        s.W.append(w); s.M.append(np.full(len(F), mat)); s.n += len(P)
def gitter(m, n): i = np.arange(m-1)[:, None]*n+np.arange(n-1); return np.concatenate([np.stack([i, i+1, i+n+1], -1).reshape(-1, 3), np.stack([i, i+n+1, i+n], -1).reshape(-1, 3)])
def koerper(N, r):
    h = r.head; K = []
    def kap(a, b, ra, rb, bone, q=(1, 1)): K.append((V(*a), V(*b), ra, rb, bone, q))
    kap((0, .045, 1.10), (0, -.045, 1.10), .098, .098, 'hips'); kap((0, .012, 1.14), (0, -.012, 1.32), .096, .098, 'spine'); kap((0, .055, 1.44), (0, -.055, 1.44), .095, .095, 'chest'); kap((0, .13, 1.565), (0, -.13, 1.565), .060, .060, 'chest')
    kap((-.01, 0, 1.58), (.01, 0, 1.76), .047, .042, 'neck'); kap((.02, 0, 1.845), (.008, 0, 1.93), .076, .088, 'head'); kap((.05, 0, 1.80), (.03, 0, 1.86), .048, .066, 'head')
    for n, y in (('L', 1), ('R', -1)):
        a, f, d, t, s, o = (h[x+n] for x in ('arm', 'fore', 'hand', 'thigh', 'shin', 'foot'))
        kap(a, f, .050, .038, 'arm'+n); kap(f, d, .039, .027, 'fore'+n); kap(d, d+V(.02, 0, -.10), .027, .020, 'hand'+n); kap(t, s, .082, .052, 'thigh'+n); kap(s+V(-.012, 0, -.09), o+V(0, 0, .02), .056, .034, 'shin'+n); kap(o+V(-.02, 0, -.05), o+V(.15, y*.015, -.075), .035, .028, 'foot'+n)
    g = .0085; ax = [np.arange(l, u, g) for l, u in ((-.2, .32), (-.36, .36), (-.03, 2.07))]; X = np.stack(np.meshgrid(*ax, indexing='ij'), -1).astype('f4')
    def dist(X):
        D = []
        for a, b, ra, rb, _, _ in K: d = b-a; t = np.clip(((X-a)@d)/(d@d), 0, 1); D.append(np.linalg.norm(X-a-t[..., None]*d, axis=-1)-(ra+(rb-ra)*t))
        return np.stack(D, -1)
    D = dist(X); k = .022; f = -k*np.log(np.exp(-np.clip(D, -.2, .5)/k).sum(-1)); P, F, _, _ = marching_cubes(f, 0); P = P*g+[a[0] for a in ax]; D = dist(P); w = np.exp(-(D-D.min(1, keepdims=True))/.012); w /= w.sum(1, keepdims=True); W = {}
    for i, x in enumerate(K): W[x[4]] = W.get(x[4], 0)+w[:, i]
    N.add(P, F, W, 0)
def sektor(a, z, s):
    """Gewichte einer Stelle: Fächer zwischen den drei Sektoren, unten nachschwingend, am Kragen fest"""
    n = 'L' if s > 0 else 'R'; f = np.interp(a, PHI, [0, 1, 2]); u = np.clip((1.22-z)/.5, 0, 1); u = u*u*(3-2*u); W = {}
    fest = np.clip((z-1.60)/.06, 0, 1)
    for i, k in enumerate(SEK): w = np.clip(1-np.abs(f-i), 0, 1)*(1-fest); W['m'+k+n] = w*(1-u); W['n'+k+n] = w*u
    q = .5*np.clip((a-PHI[2])/(np.pi-PHI[2]), 0, 1); g = 'R' if n == 'L' else 'L'      # Rückennaht: beide Hälften halten zusammen
    for k in 'mn': W[k+'B'+g] = W[k+'B'+n]*q; W[k+'B'+n] = W[k+'B'+n]*(1-q)
    W['chest'] = fest; return W
def mantel(N):
    rng = np.random.default_rng(3); RE = [(.80, .66, .150, 0), (1.05, .52, .140, 1), (1.27, .40, .128, 2), (1.43, .30, .112, 3), (1.55, .22, .094, 4), (1.64, .155, .076, 5), (1.715, .11, .052, 6)]   # Oberkante, Länge, Breite, Lage
    for s in (1, -1):
        a, z = np.meshgrid(np.linspace(np.radians(12), np.pi, 26), np.linspace(1.70, .24, 28)); P = flaeche(a, z, s, -.012); Fm = gitter(28, 26); N.add(P.reshape(-1, 3), Fm if s < 0 else Fm[:, ::-1], sektor(a.ravel(), z.ravel(), s), 1)      # Futter
        for zt, L, B, lage in RE:
            um = np.pi*(np.interp(zt-L*.5, Zs, RY)+np.interp(zt-L*.5, Zs, RX))/2; n = max(5, int(round(um/(B*.56)))); A = np.radians(11)+(np.arange(n)+(.5 if lage % 2 else .12))/n*np.radians(170)
            for a0 in A:
                l = L*rng.uniform(.95, 1.04)*(1+.05*math.cos(a0*2)); u, v = np.meshgrid(np.linspace(-1, 1, 7), np.linspace(0, 1, 9)); br = B/2*np.clip(1-np.clip((v-.62)/.40, 0, 1)**2.4, 0, 1)**.5*(.80+.20*np.clip(v/.4, 0, 1))
                zz = zt-l*v; Rr = np.interp(zz, Zs, RY)*np.sin(a0)**2+np.interp(zz, Zs, RX)*np.cos(a0)**2; a = a0+u*br/Rr
                P = flaeche(np.clip(a, 0, 1.03*np.pi), np.clip(zz, .03, 9), s, .004+.0065*lage+.012*v+.006*(1-u*u)-.004*np.abs(u)*v); w = sektor(np.full(v.size, a0), zz.ravel(), s); Fm = gitter(9, 7); N.add(P.reshape(-1, 3), Fm if s < 0 else Fm[:, ::-1], w, 6 if lage == 5 else 2+lage % 2)
def tuch(N):
    for s, b in ((1, 'skirtF'), (-1, 'skirtB')):
        u, v = np.meshgrid(np.linspace(-1, 1, 9), np.linspace(0, 1, 14)); z = 1.13-.80*v; P = np.stack([s*(.105+.055*v-.012*u*u), u*(.085+.045*v), z], -1); Fm = gitter(14, 9); w = np.clip(v.ravel()/.25, 0, 1); N.add(P.reshape(-1, 3), Fm if s > 0 else Fm[:, ::-1], {'hips': 1-w, b: w}, 4)
def stab(N, r):
    o = r.head['itemR']; a = np.linspace(0, 2*np.pi, 9); z = np.array([-.95, -.93, 1.05, 1.06, 1.12, 1.36]); R = np.array([.004, .014, .014, .03, .034, .001]); P = np.stack([o[0]+R[:, None]*np.cos(a), o[1]+R[:, None]*np.sin(a)*np.where(z > 1.05, .35, 1)[:, None], o[2]+z[:, None]+0*a], -1); N.add(P.reshape(-1, 3), gitter(6, 9), {'itemR': np.ones(54)}, 5)
# ---------------------------------------------------------------- Bewegungen
class Eule(Biped):
    stride, lift, bounce, crouch, width = .25, .07, .010, .012, 0.
    def mantel(s, p, auf, heb, wehen=0., t=0., haengt=None):
        """auf 0..1: von vorn nach hinten schwingen; heb 0..1: Fächer anheben; wehen: Grad, um die der Saum nach hinten steht"""
        for n, y in (('L', 1), ('R', -1)):
            au, he = (auf, heb) if np.isscalar(auf) else ((auf[0], heb[0]) if y > 0 else (auf[1], heb[1]))
            for i, (k, ph) in enumerate(zip(SEK, PHI)):
                g = (82, 46, 12)[i]*au; th = (74, 54, 30)[i]*he+(3 if i == 0 else 0)*au; al = ph+math.radians(g); d = V(math.cos(al), y*math.sin(al), 0); ax = np.cross(V(0, 0, -1), d); c = p.world('chest')[0]
                # im Raum gerechnet und in den Brustkorb zurückgenommen, damit der Mantel bei Neigung senkrecht hängt
                frei = 1-.55*min(1, he*1.4) if haengt is None else haengt; Rk = c.T; p.R['m'+k+n] = _teil(Rk, frei)@rot(ax, th)@yaw(y*g)
                p.turn('n'+k+n, rot(ax, -.28*th*(1 if he < .8 else .7)), pitch(wehen*(.5+.25*i)), rot(ax, 2.2*math.sin(2*math.pi*t-1.1*i-.6)))
                if wehen: p.R['m'+k+n] = p.R['m'+k+n] if False else pitch(wehen*(.45+.2*i))@p.R['m'+k+n]
    def griff(s, p, ort, richt, links=None, bend=(-.6, -1, -.6), vor=0.):      # vor: Speer nach vorn geschoben, damit das Ende nicht durch den Mantel sticht
        p.shift('itemR', z=vor)
        Q = kit.between((0, 0, 1), richt); o = s.rig.head['itemR']-s.rig.head['handR']; p.reach('armR', 'foreR', 'handR', V(*ort)-Q@o, V(*bend), Q)
        if links is not None: q = p.point('itemR', s.rig.head['itemR']+V(0, 0, links-vor)); p.reach('armL', 'foreL', 'handL', q-V(0, .02, 0), V(-.5, 1, -.7), kit.between((.2, 0, -1), nrm(V(.5, -.8, -.1))))
    def ruhe(s, p, w=0., bob=0.):      # Speer steht senkrecht vor der Mitte, linke Hand bleibt unter dem Mantel
        s.griff(p, (.285, -.075, 1.18+bob), (0, .0, 1)); p.reach('armL', 'foreL', 'handL', V(.145, .075, 1.13), V(-.5, 1, -.5), kit.between((0, 0, -1), nrm(V(.3, -1, -.1))))
    def kampf(s, p, w=0.): _, T = p.world('chest'); s.griff(p, (T[0]+.12, -.27, T[2]-.24+.008*w), nrm(V(1, .16, -.10)), .46, vor=.42)
    def idle(s, p, t):
        w = math.sin(2*math.pi*t); p.shift('hips', z=-.006-.004*w); p.turn('chest', pitch(-1.5+.8*w)); p.turn('neck', pitch(1.5)); p.turn('head', yaw(9*math.sin(2*math.pi*t)), pitch(1)); s.ruhe(p, w); s.legs(p, (.03, 0, 0), (-.03, 0, 0)); s.mantel(p, (.0, .10), (.015+.012*w, .02+.012*w), 0, t)
    def walk(s, p, t):
        a = 2*math.pi*t; S = s.stride
        def foot(ph):
            x = ph % 1
            if x < .58: q = x/.58; return V(S*(1-2*q), 0, 0), 20*max(0, q-.7)/.3-9*max(0, .15-q)/.15
            q = (x-.58)/.42; return V(S*(2*ease(q)-1), 0, s.lift*math.sin(math.pi*q)), 24*math.sin(math.pi*min(1, q*1.3))-9*ease(q)
        (fl, tl), (fr, tr) = foot(t), foot(t+.5); p.shift('hips', z=-.022-s.bounce*math.cos(2*a), y=.010*math.sin(a)); p.turn('hips', yaw(-5*math.cos(a))); p.turn('spine', pitch(3)); p.turn('chest', yaw(6*math.cos(a))); p.turn('head', yaw(-1*math.cos(a)), pitch(-3))
        s.ruhe(p, 0, .01*math.cos(2*a)); s.legs(p, fl, fr, tl, tr); p.turn('skirtF', pitch(-13*abs(math.cos(a))-4)); p.turn('skirtB', pitch(12*abs(math.cos(a))+4)); s.mantel(p, (.05, .13), (.05+.015*math.sin(2*a), .06+.015*math.sin(2*a)), 9+2.5*math.sin(2*a), t*2)
    def lauf(s, p, t, S=.52, D=.40, hub=.20):
        a = 2*math.pi*t
        def foot(ph):
            x = ph % 1
            if x < D: q = x/D; return V(S*(.86-1.86*q), 0, .035*max(0, q-.75)/.25), 34*max(0, q-.55)/.45-8*max(0, .18-q)/.18
            q = (x-D)/(1-D); return V(S*(-1+1.86*ease(q)), 0, .035*(1-q)+hub*math.sin(math.pi*q)**.9*(1.25-.5*q)), 34+34*math.sin(math.pi*min(1, q*1.25))-42*ease(q)
        (fl, tl), (fr, tr) = foot(t), foot(t+.5); up = math.cos(2*a-4*math.pi*(D/2+.25)); p.shift('hips', x=.02, z=-.06+.035*up); p.turn('hips', yaw(-9*math.cos(a)), pitch(4)); p.turn('spine', pitch(9)); p.turn('chest', pitch(4), yaw(12*math.cos(a))); p.turn('head', pitch(-14), yaw(-3*math.cos(a)))
        _, T = p.world('chest'); s.griff(p, (T[0]+.05+.05*math.cos(a), -.27, T[2]-.36), nrm(V(1, .05, .16)), vor=.42); p.turn('armL', pitch(24*math.cos(a)-4)); p.turn('foreL', pitch(-46)); s.legs(p, fl, fr, tl, tr); p.turn('skirtF', pitch(-20*abs(math.cos(a))-8)); p.turn('skirtB', pitch(24*abs(math.cos(a))+14))
        s.mantel(p, .92, .20+.05*up, 34+5*math.sin(2*a), t*2)
    def ready(s, p, t):
        w = math.sin(4*math.pi*t); p.shift('hips', z=-.075-.008*w, x=.01); p.turn('hips', yaw(-14)); p.turn('spine', pitch(5)); p.turn('chest', yaw(-10), pitch(1.2*w)); p.turn('head', yaw(22), pitch(-5)); s.kampf(p, w); s.legs(p, (.20, .02, 0), (-.20, -.03, 0), 0, 6); p.turn('skirtF', pitch(-12)); p.turn('skirtB', pitch(10)); s.mantel(p, .95, .34+.03*w, 3, t*2)
    def attack(s, p, t, second=False):
        k = lambda *q: float(keys(t, *q)); st = k((0, 0), (.28, -1), (.45, 1), (.62, .8), (1, 0)); vor = max(st, 0); rue = max(-st, 0)
        p.shift('hips', x=.01-.07*rue+.17*vor, z=-.075-.055*vor); p.turn('hips', yaw(-14-10*rue+20*vor)); p.turn('spine', pitch(5-6*rue+12*vor)); p.turn('chest', yaw(-10-16*rue+26*vor), pitch(5*vor)); p.turn('head', yaw(22+24*rue-40*vor), pitch(-5-9*vor))
        _, T = p.world('chest'); d = V(1, .16, -.10) if not second else V(1, 1.1*rue-.55*vor+.16, .55*rue-.32*vor-.1); s.griff(p, (T[0]+.12-.24*rue+(.36 if not second else .30)*vor, -.26+.08*vor, T[2]-.24+.06*rue+.05*vor), nrm(d), .46, vor=.42)
        s.legs(p, (.20+.20*vor, .02, k((0, 0), (.33, .06), (.45, 0), (1, 0))), (-.20, -.03, 0), 0, 6+24*vor); p.turn('skirtF', pitch(-12-14*vor)); p.turn('skirtB', pitch(10+8*vor)); h = k((0, .34), (.28, .82), (.45, .40), (.62, .30), (1, .34)); s.mantel(p, .95, h, 3+k((0, 0), (.3, -4), (.52, 22), (1, 0)), t)
    def cast(s, p, t):
        u = float(keys(t, (0, 0), (.42, 1), (.70, 1), (1, 0))); p.shift('hips', z=-.02+.02*u); p.turn('chest', pitch(-9*u)); p.turn('head', pitch(-7*u)); s.griff(p, (.285-.10*u, -.075-.20*u, 1.18+.42*u), nrm(V(.12*u, -.10*u, 1)))
        p.reach('armL', 'foreL', 'handL', s.rig.head['handL']*(1-u)+V(.20, .42, 1.62)*u, V(-.5, 1, -.7)); s.legs(p, (.04, 0, 0), (-.04, 0, 0)); s.mantel(p, .02+.96*u, .02+1.02*u, 0, t)
    def death(s, p, t):      # sinkt auf die Knie, fällt nach vorn, der Mantel legt sich wie gefaltete Flügel über die Figur
        k1 = ease(t/.40); k2 = ease((t-.36)/.40)**1.4; hz = s.rig.head['hips'][2]; z = hz+(.60-hz)*k1+(.21-.60)*k2; x = -.06*k1+.30*k2
        p.shift('hips', z=z-hz, x=x); p.turn('hips', pitch(8*k1+78*k2)); p.turn('spine', pitch(10*k1-8*k2)); p.turn('chest', pitch(8*k1-7*k2)); p.turn('neck', pitch(8*k1-8*k2)); p.turn('head', pitch(10*k1-26*k2), yaw(38*k2))
        for n, y in (('L', 1), ('R', -1)):
            fz = s.rig.head['foot'+n]; steh = V(0, y*.085, fz[2]); knie = V(-.52, y*.11, .09); lang = V(x-.93, y*(.12+.04*(y > 0)), .10); q = steh*(1-k1)+knie*k1; q = q*(1-k2)+lang*k2; q[2] += .05*math.sin(math.pi*k2)
            p.reach('thigh'+n, 'shin'+n, 'foot'+n, q, V(1-.9*k2, y*(.25+.5*k2), -.25-.6*k2), pitch(70*k1+12*k2)); R, T = p.world('arm'+n); c = p.world('chest')[0]; h = T+c@V(.16*k1+.04, y*.05, -.52+.10*k1); h[2] = max(h[2], .06); p.reach('arm'+n, 'fore'+n, 'hand'+n, h, c@V(-.5, y, -.2))
        Q = kit.between((0, 0, 1), nrm(V(.55*k2+.02, -.95*k2, 1-1.0*k2+.001))); p.R['itemR'] = p.world('handR')[0].T@Q; p.turn('skirtF', pitch(-50*k1*(1-k2))); p.turn('skirtB', pitch(12*k1*(1-k2)))
        s.mantel(p, float(keys(t, (0, 0), (.3, .45), (.75, .62), (1, .62))), float(keys(t, (0, .02), (.38, .62), (.76, .26), (1, .26))), 0, 0, 1-k2); s.boden(p)
    def boden(s, p):      # Speer rutscht durch die Hand, Federn legen sich auf den Boden
        o = s.rig.head['itemR']; tief = min(p.point('itemR', o+V(0, 0, z))[2] for z in (-.95, 1.36))
        if tief < .03: W, _ = p.world('handR'); a = p.world('itemR')[0]@V(0, 0, 1); d = (.03-tief)/a[2] if a[2] > .35 else 0; p.shift('itemR', *(W.T@(a*d if d else V(0, 0, .03-tief))))
        for n, y in (('L', 1), ('R', -1)):
            for i, (k, ph) in enumerate(zip(SEK, PHI)):
                for b, zs in (('m', (1.45, 1.25, 1.0)), ('n', (.8, .5, .2, .02))):
                    pts = [flaeche(q, np.array(z), y, .05) for q in (ph-.45, ph, min(ph+.45, np.pi)) for z in zs]; b = b+k+n
                    for _ in range(45):
                        if min(p.point(b, x)[2] for x in pts) > .03: break
                        T = p.world(b)[1]; e = p.point(b, flaeche(ph, np.array(zs[-1]), y))-T; h = V(e[0], e[1], 0)+.15*(T-p.world('hips')[1])*V(1, 1, 0); h = h if np.linalg.norm(h) > .05 else V(math.cos(ph), y*math.sin(ph), 0)
                        W = p.world(s.rig.parent[b])[0]; p.R[b] = W.T@rot(np.cross(nrm(h), V(0, 0, -1))*-1, 3)@W@p.R[b]
nrm = lambda v: np.asarray(v, float)/np.linalg.norm(v)
def _teil(R, k):      # Bruchteil einer Drehung
    w = math.acos(np.clip((np.trace(R)-1)/2, -1, 1))
    if w < 1e-5: return np.eye(3)
    return rot(V(R[2, 1]-R[1, 2], R[0, 2]-R[2, 0], R[1, 0]-R[0, 1]), math.degrees(w)*k)
FARBE = [('#6f7076', .62, 0, 0), ('#77777a', .95, 0, 255), ('#8f9191', .80, 0, 0), ('#83868a', .80, 0, 0), ('#d8d8d8', .90, 0, 255), ('#8b8d92', .45, 120, 0), ('#d0d0d0', .9, 0, 255)]   # neutral, 4 = Teamtuch
def bilder(out, name):
    n = len(FARBE); C, O = np.zeros((256, 256, 4), 'u1'), np.zeros((256, 256, 4), 'u1')
    for i, (c, r, m, t) in enumerate(FARBE): x = slice(i*36, i*36+36); C[:, x] = [int(c[j:j+2], 16) for j in (1, 3, 5)]+[t]; O[:, x] = [255, int(r*255), m, 0]
    N = np.zeros((256, 256, 4), 'u1'); N[:] = (128, 128, 255, 255); [Image.fromarray(a).resize((1024, 1024), 0).save(f'{out}/T_{name}_{k}.png') for a, k in ((C, 'C'), (O, 'O'), (N, 'N'))]
def fig(M): S = np.diag([1, -1, 1.]); A = M.copy(); A[..., :3] = S@M[..., :3]@S; A[..., 3] = M[..., 3]*(100, -100, 100); return A
def netz(r): N = Netz(r); koerper(N, r); mantel(N); tuch(N); stab(N, r); return np.concatenate(N.P), np.concatenate(N.F), np.concatenate(N.W), np.concatenate(N.M)
def oben(W): W = W/W.sum(1, keepdims=True); t = np.argsort(-W, 1)[:, :3]; w = np.take_along_axis(W, t, 1); return t, w/w.sum(1, keepdims=True)
def normalen(P, F): g = np.cross(P[F[:, 1]]-P[F[:, 0]], P[F[:, 2]]-P[F[:, 0]]); N = np.zeros_like(P); [np.add.at(N, F[:, i], g) for i in range(3)]; return N/np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
LAUF = dict(S=.52, D=.40, T=.70)
def alle(mv):
    M = kit.bake_clips(mv); n = int(round(LAUF['T']*30))+1; L = []
    for i in range(n): p = Pose(mv.rig); mv.lauf(p, i/(n-1), LAUF['S'], LAUF['D']); L.append(p.skin())
    return M, np.array(L)
if __name__ == '__main__':
    out = H+'/aus'; r = rig(); P, F, W, Mt = netz(r); J, w = oben(W); Nn = normalen(P, F); mv = Eule(r); M, L = alle(mv); print(len(P), 'Punkte', len(F), 'Dreiecke', len(r.names), 'Knochen')
    uv = np.stack([(Mt*36+18)/256, np.full(len(Mt), .5)], 1); uv = np.repeat(uv[:, None], 3, 1); uv += np.random.default_rng(0).uniform(-.02, .02, uv.shape)
    with open(out+'/Eule.fig', 'wb') as f:
        f.write(struct.pack('<4sIII', b'FIG1', 1, len(r.names), len(M))); f.write(struct.pack('<II', len(P), len(F)))
        for a, ty in ((P*(100, -100, 100), 'f4'), (J, 'f4'), (w, 'f4'), (F, 'i4'), (uv, 'f4'), (Nn[F]*(1, -1, 1), 'f4'), (fig(M), 'f4')): f.write(np.asarray(a).astype('<'+ty).tobytes())
    bilder(out, 'Eule'); v = 1.86*LAUF['S']/(LAUF['D']*LAUF['T']); np.savez(H+'/lauf_Eule.npz', A=fig(L).astype('f4'), sec=LAUF['T'], speed=v); g = 2*mv.stride/(.58*31/30); open(out+'/Eule.txt', 'w').write(f'Eule,{g:.3f},{P[:, 2].max():.2f}'); print('Gehen %.2f, Laufen %.2f m/s' % (g, v)); np.savez(out+'/netz.npz', P=P, F=F, J=J, w=w, Mt=Mt, M=M, L=L)
