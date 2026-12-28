"""Grundgerüst für den Krieger des Abendhofs (Silentwing): schmaler Körper 1,98 m, Skelett, geteilter Waffenrock, der den Beinen folgt, Glefe und Schild.
Formen sind Platzhalter; die endgültigen kommen nach dem Vierseitenblatt. python hof.py -> aus/Hof.fig, T_Hof_*.png, lauf_Hof.npz"""
import sys, os, math, struct; import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.environ.get('GRUND', '/root/w/eu'), H]
import eule as E; from eule import kit, V, Rig, Pose, pitch, roll, yaw, rot, ease, keys, nrm, Netz, gitter, _teil
SEK = ('F', 'S', 'B'); PHI = np.radians([38, 95, 152]); GURT = 1.235; SCH = -.115      # GURT = Höhe der Gürtellinie; SCH = Abstand des Schildes zur Hand
Zs = [0, .30, .55, .80, 1.0, 1.13, 1.20, 1.26]; RX = [.215, .213, .208, .198, .178, .150, .128, .118]; RY = [.245, .243, .238, .226, .208, .182, .160, .148]
def rock(a, z, s, ab=0.): return np.stack([(np.interp(z, Zs, RX)+ab)*np.cos(a)-.005, s*(np.interp(z, Zs, RY)+ab)*np.sin(a), z+0*a], -1)
def rig():
    r = E.rig(); B = {b: (r.parent[b], r.head[b]) for b in r.names if b[:2] not in ('mF', 'mS', 'mB', 'nF', 'nS', 'nB')}      # 24 feste Knochen + Hals, statt des Federmantels der Rock
    for n, y in (('L', 1), ('R', -1)):
        for k, p in zip(SEK, PHI): B['r'+k+n] = ('hips', rock(p, np.array(GURT), y)); B['u'+k+n] = ('r'+k+n, rock(p, np.array(.80), y))
    return Rig(B)
def gewicht(a, z, s):
    n = 'L' if s > 0 else 'R'; g = 'R' if s > 0 else 'L'; f = np.interp(a, PHI, [0, 1, 2]); u = np.clip((.95-z)/.30, 0, 1); u = u*u*(3-2*u); fest = np.clip((z-1.17)/.06, 0, 1); W = {}
    for i, k in enumerate(SEK): w = np.clip(1-np.abs(f-i), 0, 1)*(1-fest); W['r'+k+n] = w*(1-u); W['u'+k+n] = w*u
    q = .5*np.clip((a-PHI[2])/(np.pi-PHI[2]), 0, 1)*np.clip((z-.62)/.3, 0, 1)      # hinten geschlitzt: nur oben halten beide Hälften zusammen
    for k in 'ru': W[k+'B'+g] = W[k+'B'+n]*q; W[k+'B'+n] = W[k+'B'+n]*(1-q)
    W['hips'] = fest; return W
def stueck(N, a0, a1, saum, s, ab, mat, na=26, nz=34, falten=.010, k=5):
    """Stoffbahn von Winkel a0 bis a1 (Grad), saum(u) = Saumhöhe quer über die Bahn, zwei Seiten"""
    u, v = np.meshgrid(np.linspace(0, 1, na), np.linspace(0, 1, nz)); a = np.radians(a0+(a1-a0)*u); zu = saum(u); z = 1.25+(zu-1.25)*v; f = falten*np.sin(u*np.pi*k)*np.clip(v*1.6-.2, 0, 1)
    for d in (0, -.006): P = rock(a, z, s, ab+f+d); F = gitter(nz, na); N.add(P.reshape(-1, 3), F if (s < 0) == (d == 0) else F[:, ::-1], gewicht(a.ravel(), z.ravel(), s), mat if d == 0 else 1)
def netz(r):
    N = Netz(r); E.koerper(N, r)
    for s in (1, -1):
        stueck(N, 16, 92, lambda u: .62-.10*np.clip(1-u*2.2, 0, 1)+.03*u, s, .016, 2); stueck(N, 95, 175, lambda u: .62-.10*u, s, .012, 2, k=6); stueck(N, 78, 177, lambda u: .34-.12*u+.04*np.sin(u*9), s, -.012, 1, k=7, falten=.014)
        sch = r.head['arm'+('L' if s > 0 else 'R')]      # Schulterplatten als Klötze: Platzprobe
        for j in range(3): b, l = np.meshgrid(np.linspace(-1.1, 1.1, 11), np.linspace(0, 1, 9)); R = .098-.006*j; w = .25+l*1.0+.28*j; P = np.stack([R*np.sin(b)*(1-.35*l**2)*1.05, s*(R*np.sin(w)*np.cos(b*.8)+.012), .012+R*np.cos(w)-.022*j], -1)+sch; F = gitter(9, 11); g = np.full(P[..., 0].size, .35+.18*j); N.add(P.reshape(-1, 3), F if s > 0 else F[:, ::-1], {'arm'+('L' if s > 0 else 'R'): g, 'chest': 1-g}, 3)
    v, u = np.meshgrid(np.linspace(0, 1, 16), np.linspace(-1, 1, 9), indexing='ij'); z = 1.20-.78*v; P = np.stack([np.interp(z, Zs, RX)-.022-.01*u*u, u*(.060+.03*v), z-.05*(1-u*u)*v], -1); w = np.clip(v.ravel()/.2, 0, 1); N.add(P.reshape(-1, 3), gitter(16, 9), {'hips': 1-w, 'skirtF': w}, 3)      # Schuppenbahn
    o = r.head['itemR']; al = np.linspace(0, 2*np.pi, 11); z = np.array([-1.0, -.96, .60, .62, .66, .80, .95, 1.09]); R = np.array([.003, .016, .014, .022, .016, .036, .030, .001]); fl = np.where(z > .63, .28, 1); P = np.stack([o[0]+R[:, None]*np.cos(al), o[1]+R[:, None]*np.sin(al)*fl[:, None], o[2]+z[:, None]+0*al], -1); N.add(P.reshape(-1, 3), gitter(len(z), 11), {'itemR': np.ones(P[..., 0].size)}, 5)      # Glefe 2,1 m
    o = r.head['handL']; v, u = np.meshgrid(np.linspace(0, 1, 26), np.linspace(-1, 1, 15), indexing='ij'); b = .175*np.clip(np.sin(np.pi*np.clip(v*.86+.10, 0, 1))**.62, 0, 1)*np.where(v > .45, np.clip((1-v)/.55, 0, 1)**.55, 1); 
    for d in (0, .016): P = np.stack([o[0]+u*b, o[1]-SCH-.035*u*u-d+.02*(1-(2*v-1)**2), o[2]+.50-1.09*v+.05*(1-np.abs(u))*(v < .5)*(1-2*v)], -1); F = gitter(26, 15); N.add(P.reshape(-1, 3), F if d == 0 else F[:, ::-1], {'itemL': np.ones(P[..., 0].size)}, 3 if d == 0 else 5)      # Schild 1,09 x 0,35 m
    return np.concatenate(N.P), np.concatenate(N.F), np.concatenate(N.W), np.concatenate(N.M)
class Hof(E.Eule):
    stride, lift, bounce, crouch, width = .27, .07, .010, .012, 0.
    def mantel(s, p, *a, wehen=0., t=0., **k): s.rock(p, a[2] if len(a) > 2 else wehen, a[3] if len(a) > 3 else t)
    def boden(s, p): pass
    def rock(s, p, wehen=0., t=0.):
        """Rock aus den Beinen gerechnet: jede Bahn wird so weit gehoben, dass Oberschenkel und Unterschenkel darunter bleiben"""
        Wh = p.world('hips')[0]; hg = _teil(Wh.T, .75)
        for n, y in (('L', 1), ('R', -1)):
            T = p.point('thigh'+n, s.rig.head['thigh'+n]); K = p.point('shin'+n, s.rig.head['shin'+n]); A = p.point('foot'+n, s.rig.head['foot'+n]); lok = lambda d: (Wh@hg).T@d; o, m = lok(K-T), lok(A-K); wx = lambda d: math.degrees(math.atan2(d[0], max(-d[2], .02))); wy = lambda d: math.degrees(math.atan2(y*d[1], max(-d[2], .02)))
            v1, v2 = np.clip(wx(o), -80, 88), np.clip(wx(m), -95, 80); hr = s.rig.head; se = np.clip(wy(o)-math.degrees(math.atan2(abs(hr['shinL'][1]-hr['thighL'][1]), hr['thighL'][2]-hr['shinL'][2]))-2, 0, 70)
            for i, (k, ph) in enumerate(zip(SEK, PHI)):
                d = V(math.cos(ph), y*math.sin(ph), 0); ax = np.cross(V(0, 0, -1), d); flat = 3*math.sin(2*math.pi*t-1.2*i-(y < 0))
                if k == 'F': h, u = max(0, v1-3)*.98+max(0, -wehen)*.4, max(0, v2)-max(0, v1)
                elif k == 'S': h, u = .32*abs(v1)+se+.35*abs(wehen), -.15*abs(v1)
                else: h, u = max(0, -v1)*.92+max(0, wehen), max(0, -v2)*.55-max(0, -v1)*.6
                p.R['r'+k+n] = hg@rot(ax, h+(flat*.3))@(rot(V(0, 1, 0), 0)); p.turn('u'+k+n, rot(ax, u+flat))
        vm = max([0]+[math.degrees(math.atan2(*(lambda d: (d[0], max(-d[2], .02)))((Wh@hg).T@(p.point('shin'+n, s.rig.head['shin'+n])-p.point('thigh'+n, s.rig.head['thigh'+n]))))) for n in 'LR']); p.R['skirtF'] = hg@pitch(-min(80, .8*vm+2)); p.R['skirtB'] = hg
    def schild(s, p, ort, richt=(1, .35, 0), kipp=0., bend=(-.5, 1, -.7)):
        """Schild am linken Unterarm: ort = Hand, richt = Außenseite des Schildes (Ruhelage zeigt nach links, +Y)"""
        w = math.degrees(math.atan2(richt[1], richt[0]))-90; p.reach('armL', 'foreL', 'handL', V(*ort), V(*bend), yaw(w)@pitch(kipp))
    def ruhe(s, p, w=0., bob=0.): s.griff(p, (.13, -.40, 1.12+bob), nrm(V(.02, -.05, 1))); s.schild(p, (.10, .33, 1.02+bob), (.55, 1, 0))
    def kampf(s, p, w=0., st=0.): _, T = p.world('chest'); s.griff(p, (T[0]+.02, -.36, T[2]-.10+.008*w), nrm(V(1, .10, -.05)), vor=.10); s.schild(p, (T[0]+.33, .16, T[2]-.22+.008*w), (1, .30, 0), 3)
    def lauf(s, p, t, S=.55, D=.40, hub=.20):
        E.Eule.lauf(s, p, t, S, D, hub); a = 2*math.pi*t; _, T = p.world('chest'); s.griff(p, (T[0]+.02+.10*math.cos(a), -.36, T[2]-.34+.02*math.cos(a)), nrm(V(1, .02, .22)), vor=.10); s.schild(p, (T[0]+.22-.04*math.cos(a), .27, T[2]-.26), (1, .75, 0), 8); s.rock(p, 16+4*math.sin(2*a), t*2)
    def attack(s, p, t, second=False):
        E.Eule.attack(s, p, t, second); k = lambda *q: float(keys(t, *q)); st = k((0, 0), (.28, -1), (.45, 1), (.62, .8), (1, 0)); vor, rue = max(st, 0), max(-st, 0); _, T = p.world('chest')
        if second: d = V(1, -1.5*rue+.75*vor+.10*(1-rue-vor), 1.0*rue-.45*vor-.05*(1-rue-vor)); o = (T[0]+.02-.12*rue+.40*vor, -.36-.10*rue+.22*vor, T[2]-.10+.24*rue-.10*vor)
        else: d = V(1, .10-.05*vor, -.05-.03*vor); o = (T[0]+.02-.26*rue+.50*vor, -.36+.12*vor, T[2]-.10+.08*rue)
        p.move['itemR'] = V(0, 0, 0); s.griff(p, o, nrm(d), vor=.10); s.schild(p, (T[0]+.33-.10*vor+.04*rue, .16+.16*vor, T[2]-.22), (1, .30+1.0*vor, 0), 3); s.rock(p, 8*vor, t)
    def cast(s, p, t):
        u = float(keys(t, (0, 0), (.42, 1), (.70, 1), (1, 0))); p.shift('hips', z=-.02+.01*u); p.turn('chest', pitch(-9*u)); p.turn('head', pitch(-9*u)); s.griff(p, (.13+.12*u, -.40+.06*u, 1.12+.62*u), nrm(V(.02+.10*u, -.05, 1))); s.schild(p, (.10+.12*u, .33+.10*u, 1.02+.10*u), (.55, 1, 0), -8*u); s.legs(p, (.05, 0, 0), (-.05, 0, 0)); s.rock(p, 5*u, t)
    def death(s, p, t):
        E.Eule.death(s, p, t); k1 = ease(t/.40); k2 = ease((t-.36)/.40)**1.4; o = s.rig.head['itemR']; tief = min(p.point('itemR', o+V(0, 0, z))[2] for z in (-1.0, 1.09)); W, _ = p.world('handR'); p.shift('itemR', *(W.T@V(0, 0, max(0, .03-tief))))
        p.R['skirtF'] = _teil(p.R['skirtF'], 1-k2)      # vordere Bahn liegt am Boden statt hindurchzuhängen
        W = p.world('foreL')[0]; p.R['handL'] = W.T@rot(V(1, 0, 0), 84*k2)@yaw(-25*(1-k2)); q = p.point('handL', s.rig.head['handL']); tief = min(p.point('itemL', s.rig.head['handL']+V(x, .12, z))[2] for x in (-.17, .17) for z in (-.59, .5)); p.shift('itemL', *(p.world('handL')[0].T@V(0, 0, max(0, .03-tief))))
        for n, y in (('L', 1), ('R', -1)):
            for i, (k, ph) in enumerate(zip(SEK, PHI)):
                for b, zs in (('r', (1.0, .85)), ('u', (.7, .5, .25 if i else .55))):
                    b = b+k+n; pts = [rock(q, np.array(z), y, .02) for q in (ph-.4, ph, min(ph+.4, np.pi)) for z in zs]
                    for _ in range(50):
                        if min(p.point(b, x)[2] for x in pts) > .03: break
                        T = p.world(b)[1]; e = p.point(b, rock(ph, np.array(zs[-1]), y))-T; h = V(e[0], e[1], 0); h = h if np.linalg.norm(h) > .05 else V(math.cos(ph), y*math.sin(ph), 0); Wp = p.world(s.rig.parent[b])[0]; p.R[b] = Wp.T@rot(np.cross(V(0, 0, -1), nrm(h)), 3)@Wp@p.R[b]
E.LAUF.update(S=.55, D=.40, T=.70)
FARBE = [('#6f7076', .62, 0, 0), ('#20332b', .92, 0, 0), ('#27402f', .85, 0, 0), ('#8f9191', .45, 110, 0), ('#8a3a3c', .90, 0, 255), ('#8d8472', .6, 0, 0), ('#8a3a3c', .9, 0, 255)]
if __name__ == '__main__':
    out = H+'/aus'; r = rig(); P, F, W, Mt = netz(r); J, w = E.oben(W); Nn = E.normalen(P, F); mv = Hof(r); M, L = E.alle(mv); print(len(P), 'Punkte', len(F), 'Dreiecke', len(r.names), 'Knochen'); E.FARBE = FARBE
    uv = np.stack([(Mt*36+18)/256, np.full(len(Mt), .5)], 1); uv = np.repeat(uv[:, None], 3, 1); uv += np.random.default_rng(0).uniform(-.02, .02, uv.shape)
    with open(out+'/Hof.fig', 'wb') as f:
        f.write(struct.pack('<4sIII', b'FIG1', 1, len(r.names), len(M))); f.write(struct.pack('<II', len(P), len(F)))
        for a, ty in ((P*(100, -100, 100), 'f4'), (J, 'f4'), (w, 'f4'), (F, 'i4'), (uv, 'f4'), (Nn[F]*(1, -1, 1), 'f4'), (E.fig(M), 'f4')): f.write(np.asarray(a).astype('<'+ty).tobytes())
    E.bilder(out, 'Hof'); v = 1.86*E.LAUF['S']/(E.LAUF['D']*E.LAUF['T']); np.savez(H+'/lauf_Hof.npz', A=E.fig(L).astype('f4'), sec=E.LAUF['T'], speed=v); g = 2*mv.stride/(.58*31/30); open(out+'/Hof.txt', 'w').write(f'Hof,{g:.3f},{P[:, 2].max():.2f}'); print('Gehen %.2f, Laufen %.2f m/s' % (g, v)); np.savez(out+'/netz.npz', P=P, F=F, J=J, w=w, Mt=Mt, M=M, L=L)
