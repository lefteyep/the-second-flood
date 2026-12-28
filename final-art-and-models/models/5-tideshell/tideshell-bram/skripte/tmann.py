"""Gemeinsame Teile der Tideshell-Helden: Seil, Kettengeflecht, Platten mit Dicke, Riemen, Nieten, Seepocken (EINE kleine Öffnung), Haar- und Bartsträhnen, Beine, Stiefel, Hände.
Zahlen in Bildpunkten des Blatts: lat = nach links von ihm, fwd = nach vorn, y = Höhe im Bild. Rumpf und Glieder als Ringe, Farbe aus Vorder-, Seiten- und Rückansicht (blatt.py), Rahmen figur.py."""
import math, numpy as np, cv2
from figur import *
SEIL = np.array([.52, .415, .31]); EISEN = np.array([.27, .25, .235]); LEDER = np.array([.20, .165, .14]); MUSCHEL = np.array([.66, .59, .53]); ROST = np.array([.45, .29, .18]); un = lambda q: q/np.maximum(np.linalg.norm(q, axis=-1, keepdims=True), 1e-9)
def tuchteam(h, w, c, te): return np.clip((c[..., 1]-c[..., 0]-.035)/.05, 0, 1)      # nur blaugrünes Tuch trägt die Teamfarbe, helle Fäden und Flicken nicht
def rausch(h, w, r, *stufen):      # weiches Rauschen; Stufen = (Punkte je Kante, Stärke)
    return sum(a*cv2.resize(r.normal(size=(max(2, int(n*h/max(h, w))+2), max(2, int(n*w/max(h, w))+2))).astype('f4'), (w, h), interpolation=cv2.INTER_CUBIC) for n, a in stufen)
def flaechenrausch(h, w, mt, r, *st):      # Rauschen mit Zellgröße in Metern
    return sum(a*cv2.resize(r.normal(size=(max(3, int(h*mt/g)+2), max(3, int(w*mt/g)+2))).astype('f4'), (w, h), interpolation=cv2.INTER_CUBIC) for g, a in st)
def muscheltex(seed, ton=MUSCHEL):      # Muschelschale, wo keine Ansicht hinsieht: helle Flecken, braune Narben
    def f(h, w, mt): r = np.random.default_rng(seed); q = flaechenrausch(h, w, mt, r, (.05, .6), (.018, .5), (.006, .35)); n = np.clip(flaechenrausch(h, w, mt, r, (.014, .8), (.005, .5))-1.0, 0, 1)[..., None]; return np.clip(ton*1.04*np.exp(.20*q)[..., None]*(1-.75*n)+np.array([.42, .28, .17])*.75*n, .05, .8)
    return f
def ledertex(seed, ton=LEDER*1.15):      # altes Leder: Adern und Abrieb
    def f(h, w, mt): r = np.random.default_rng(seed); q = flaechenrausch(h, w, mt, r, (.05, .5), (.012, .5), (.004, .4)); a = np.abs(flaechenrausch(h, w, mt, r, (.03, .8), (.011, .5))); ad = (np.exp(-(a/.05)**2)*np.clip(flaechenrausch(h, w, mt, r, (.04, 1.))-.2, 0, 1))[..., None]; return np.clip(ton*np.exp(.16*q)[..., None]*(1-.6*ad)+ROST*.6*ad, .02, .8)
    return f
def ohne_tuch(c):      # gemalte Reste des Schurzes auf der Hose werden Leder
    t = np.clip((c[..., 1:2]-c[..., 0:1]-.004)/.02, 0, 1); t = np.maximum(cv2.GaussianBlur(t.astype('f4'), (0, 0), 5)[..., None]*1.6, t).clip(0, 1); L = c.mean(-1, keepdims=True); return c*(1-t)+np.minimum(L, .15)*np.array([1.12, 1., .88])*t
def schalenton(c): L = c.mean(-1, keepdims=True); z = np.where(L > .56, .56+(L-.56)*.65, L); return c*(z/np.maximum(L, .02))      # gemalte Glanzlichter zurücknehmen
class Held:
    def __init__(s, B, G): s.B, s.G, s.m = B, G, B.m; s.pock, s.niet, s.straehn = [], [], []
    def W(s, lat, fwd, y): return s.B.welt(lat, fwd, y)
    def add(s, nm, P, masken, art, gew, seite=None, ref=None, **k):
        n = normal(P); q = P-(P.mean(1, keepdims=True) if ref is None else ref); sg = seite or (1 if (n*q).sum() > 0 else -1); return s.G.add(nm, P, masken, art, gew, sg, **dict(dict(spiegel=False, team=0.), **k))
    def futter(s, t, ab=1.5, farbe=(.09, .08, .07), **k):      # Rückseite einer offenen Fläche
        return s.G.add(t.name+'_i', t.P-normal(t.P)*t.seite*ab*s.m, {}, 'futter', t.gew, -t.seite, **dict(dict(spiegel=False, farbe=farbe, dicht=.14, team=0.), **k))
    def platte(s, nm, P, masken, gew, dick=3., ref=None, seite=None, art='holz', wulst=0., breite=.05, innen=True, **k):
        """Platte mit Dicke: Rand umgeschlagen, Innenseite dunkel; wulst = erhöhter Rand (Bildpunkte)"""
        n = normal(P); q = P-(P.mean((0, 1), keepdims=True) if ref is None else ref); sg = seite or (1 if (n*q).sum() > 0 else -1); a, b = P.shape[:2]
        if wulst: v, u = np.linspace(0, 1, a)[:, None], np.linspace(0, 1, b)[None]; lv, lu = mass(P); d = np.minimum(np.minimum(v, 1-v)*lv, np.minimum(u, 1-u)*lu); P = P+n*sg*(wulst*s.m*np.exp(-(np.maximum(d-breite*.4, 0)/(breite*.35))**2))[..., None]; n = normal(P)
        R = lambda Q, N: Q-N*sg*dick*s.m; P2 = np.concatenate([R(P[:1], n[:1]), P, R(P[-1:], n[-1:])]); n2 = np.concatenate([n[:1], n, n[-1:]]); P2 = np.concatenate([np.concatenate([R(P2[:1, :1], 0*n2[:1, :1]), R(P[:, :1], n[:, :1]), P2[-1:, :1]]), P2, np.concatenate([P2[:1, -1:], R(P[:, -1:], n[:, -1:]), P2[-1:, -1:]])], 1)
        t = s.add(nm, P2, masken, art, gew, seite=sg, **dict(dict(rel=.55, dicht=1.15, ton=schalenton, kachel=muscheltex(len(nm))), **k))
        if innen: s.G.add(nm+'_i', P-n*sg*dick*.9*s.m, {}, 'futter', gew, -sg, spiegel=False, farbe=(.10, .09, .08), dicht=.16, team=0.)
        return t
    # ---- Seil: drei geschlagene Litzen als Relief auf einem Schlauch
    def seil(s, nm, pfad, r, gew, steig=5.2, farbe=SEIL, n=26, zu=(1, 1), hell=1., **k):
        p = np.asarray(pfad, float); sl = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; N_ = max(24, int(sl[-1]/(r*s.m*.30))); st = np.linspace(0, sl[-1], N_); p = np.stack([np.interp(st, sl, p[:, i]) for i in range(3)], -1); g = N_/40 if N_ > 60 else 1; p = np.concatenate([p[:1], g1(p, min(g, 2.5), axis=0, mode='nearest')[1:-1], p[-1:]]); t = un(np.gradient(p, axis=0)); q = np.zeros_like(p); v = un(np.cross(t[0], [.31, .2, .93])[None])[0]
        for i in range(N_): v = un((v-t[i]*(v@t[i]))[None])[0]; q[i] = v
        w = np.cross(t, q); a = np.linspace(-np.pi, np.pi, n); rr = np.full(N_, r*s.m); e = np.minimum(np.arange(N_), 4)/4.
        if zu[0]: rr *= np.sqrt(np.clip(.02+e, 0, 1))
        if zu[1]: rr *= np.sqrt(np.clip(.02+np.minimum(np.arange(N_)[::-1], 4)/4., 0, 1))
        P = p[:, None]+rr[:, None, None]*.93*(q[:, None]*np.cos(a)[None, :, None]+w[:, None]*np.sin(a)[None, :, None]); L = sl[-1]; T_ = steig*r*s.m; rg = np.random.default_rng(sum(map(ord, nm)))
        def litze(h, w_): S = np.linspace(0, L, h)[:, None]; A = np.linspace(-np.pi, np.pi, w_)[None]; ph = 1.5*(A-2*np.pi*S/T_); return S, A, np.abs(np.cos(ph)), ph
        def male(h, w_, mt): S, A, l, ph = litze(h, w_); fa = np.sin((A*1.0+2*np.pi*S/T_*1.0)*16+np.sin(S/T_*9)*.6); f = .40+.72*np.clip(l, 0, 1)**.55; q_ = 1+.17*fa*l+.13*rausch(h, w_, rg, (260, .7), (90, .5), (14, .6)); return np.clip(farbe*hell*(f*q_)[..., None], .02, .95)
        def mehr(h, w_, c): return r*(.30*litze(h, w_)[2]**.7-.13)
        return s.add(nm, P, {}, 'tuch', gew, ref=p[:, None], male=male, mehr=mehr, rel=.25, **dict(dict(dicht=1.05), **k))
    # ---- Kettengeflecht
    def kette(s, nm, P, gew, ring=3.4, **k):
        m = s.m; lv, lu = mass(P); nv, nu = max(3, round(lv/m/ring/.66)), max(4, round(lu/m/ring))
        def hoch(h, w):
            y, x = np.mgrid[0:h, 0:w].astype('f4'); y = y/h*nv; x = x/w*nu; z = np.zeros((h, w), 'f4')
            for v in (0, 1):      # versetzte Reihen, Ringe überlappen
                j = np.floor((y-v)/2)*2+v; u_ = x+.25*(v*2); fx = u_-np.floor(u_)-.5; fy = (y-j-1)/2*1.24; 
                for dx in (0,): d = np.hypot(fx, fy*1.0); an = np.arctan2(fy, fx); z = np.maximum(z, np.exp(-((d-.41)/.10)**2)*(.56+.44*np.cos(an+(2.2 if v else .9))))
            return z
        rg = np.random.default_rng(3)
        def male(h, w, mt): z = hoch(h, w); q = 1+.22*rausch(h, w, rg, (10, .8), (40, .6)); c = np.array([.055, .052, .05])+(np.array([.47, .455, .44])*q[..., None]-.05)*z[..., None]; rs = np.clip(rausch(h, w, rg, (12, .9))-.9, 0, 1)[..., None]*z[..., None]; return np.clip(c*(1-rs)+ROST*rs, .02, .9)
        return s.add(nm, P, {}, 'leder', gew, male=male, mehr=lambda h, w, c: .9*(hoch(h, w)-.4), rel=.1, glanz=(.38, .62), **dict(dict(dicht=1.35), **k))
    # ---- Riemen entlang eines Weges auf einer Fläche: Mitte p, Außenrichtung n
    def riemen(s, nm, p, n, breite, dick, gew, masken={}, farbe=LEDER, zu=False, art='leder', kante=True, loecher=0, **k):
        t = un(np.gradient(p, axis=0)); n = un(n-t*(n*t).sum(-1, keepdims=True)); q = np.cross(t, n); f = np.array([(-.5, 0), (-.5, .75), (-.44, 1.0), (-.36, .92), (0, 1.0), (.36, .92), (.44, 1.0), (.5, .75), (.5, 0)]); fi = np.linspace(0, len(f)-1, 41); f = np.stack([np.interp(fi, np.arange(len(f)), f[:, i]) for i in (0, 1)], -1)
        P = p[:, None]+q[:, None]*(f[None, :, :1]*breite*s.m)+n[:, None]*(f[None, :, 1:]*dick*s.m); rg = np.random.default_rng(sum(map(ord, nm)))
        def male(h, w, mt):
            u = np.linspace(0, 1, w)[None]; c = np.ones((h, w, 1), 'f4')*farbe*(1+.18*rausch(h, w, rg, (60, .7), (12, .8)))[..., None]; kn = np.exp(-((u-.20)/.022)**2)+np.exp(-((u-.80)/.022)**2); kn = (kn*(.5+.5*np.clip(rausch(h, w, rg, (40, .8))+.7, 0, 1.4)) if kante else kn*0)[..., None]; c = c*(1-.75*kn)+ROST*1.05*.75*kn; du = np.exp(-((u-.27)/.02)**2)+np.exp(-((u-.73)/.02)**2); return np.clip(c*(1-.45*du[..., None]), .02, 1)
        kw = {} if masken else dict(male=male); return s.add(nm, P, masken, art, gew, ref=p[:, None]-n[:, None]*.02, **{**kw, **dict(rel=1., dicht=1.1), **k})
    def schnalle(s, nm, c, u, v, a, b, r, gew, farbe=(.42, .31, .22), dorn=True, **k):
        """Rahmenschnalle: Mitte c, Achsen u (entlang des Riemens), v (quer), halbe Maße a, b in Bildpunkten, Stabdicke r"""
        u, v = un(np.array(u, float)[None])[0], un(np.array(v, float)[None])[0]; e = np.linspace(0, 2*np.pi, 73); q = 9.; X = np.sign(np.cos(e))*np.abs(np.cos(e))**(2/q)*a; Y = np.sign(np.sin(e))*np.abs(np.sin(e))**(2/q)*b; p = c+(X[:, None]*u+Y[:, None]*v)*s.m; s.add(nm, rohr(p, r*s.m, 12), {}, 'silber', gew, ref=p[:, None], farbe=farbe, dicht=1.2, **k)
        if dorn: p = c+(np.linspace(-a*.1, a, 12)[:, None]*u)*s.m+np.cross(u, v)*r*.5*s.m; s.add(nm+'_d', rohr(p, r*.6*s.m, 8), {}, 'silber', gew, ref=p[:, None], farbe=farbe, dicht=1.)
    # ---- Streuteile mit gemeinsamer Textur
    def auf(s, teil, ansicht, x, y):      # Punkt und Normale auf einem Teil unter einem Bildpunkt des Blatts
        t = next(t for t in s.G.T if t.name == teil); P = t.P; n = normal(P)*t.seite; lat, fwd, yy = s.B.pix(P); B = s.B; px, r, vor = dict(f=(B.cf+lat, n[..., 0], P[..., 0]), s=(B.cs-fwd, n[..., 1], P[..., 1]), b=(B.cb-lat, -n[..., 0], -P[..., 0]))[ansicht]; d = np.hypot(px-x, yy-y)+40*(r < .12); d = d-np.clip((vor-vor[d < d.min()+2].max())/s.m, -30, 0)*.3*0; i = np.unravel_index(d.argmin(), d.shape); return P[i], un(n[i][None])[0], t.gew(P[i][None, None])
    def pocke(s, p, n, r, W, hoch=.8): s.pock.append((np.asarray(p, float), np.asarray(n, float), r*s.m, W, hoch))
    def pocken(s, teil, ansicht, liste, hoch=.75):      # (x, y, Halbmesser) in Bildpunkten
        for x, y, r in liste: p, n, W = s.auf(teil, ansicht, x, y); s.pocke(p, n, r, W, hoch)
    def niete(s, p, n, r, W): s.niet.append((np.asarray(p, float), np.asarray(n, float), r*s.m, W, .62))
    def nieten(s, teil, ansicht, liste):
        for x, y, r in liste: p, n, W = s.auf(teil, ansicht, x, y); s.niete(p, n, r, W)
    def streu_netze(s, liste, prof, falten, stufen):
        prof = np.array(prof, float); namen = s.G.namen
        def fn(fein):
            aus = []; k, na = next((k, na) for f, k, na in stufen if fein < f); v = np.linspace(0, 1, len(prof)); vi = np.interp(np.linspace(0, 1, k), np.linspace(0, 1, len(prof)), v) if k < len(prof) else v; R, H = np.interp(vi, v, prof[:, 0]), np.interp(vi, v, prof[:, 1]); a = np.linspace(-np.pi, np.pi, na+1); gu, gv = np.meshgrid(np.linspace(.02, .98, na+1), .02+.96*vi); uv = np.stack([gu, gv], -1).reshape(-1, 2); F = gitter(len(vi), na+1)
            for j, (p, n, r, W, ho) in enumerate(liste):
                if r < fein*.42 and fein > .012: continue
                rg = np.random.default_rng(j+1); q = un(np.cross(n, [.3, .5, .81])[None])[0]; w = np.cross(n, q); f = 1+falten*np.cos(a*7+j)*np.interp(vi, [0, .55, .75, 1], [1, .6, .1, 0])[:, None]+(falten > 0)*.10*np.cos(a*2+j*1.7); dr = rg.uniform(-3, 3)*0; X = r*R[:, None]*f*np.cos(a+dr); Y = r*R[:, None]*f*np.sin(a+dr); Q = p+X[..., None]*q+Y[..., None]*w+n*(r*ho*H[:, None, None]); no = normal(Q); sg = 1 if (no[1]*(Q[1]-p)).sum() > 0 else -1; no = no*sg; no[:, 0] = no[:, -1] = un(no[:, 0]+no[:, -1]); G_ = F if sg > 0 else F
                Fq = F; Q_ = Q.reshape(-1, 3); g = np.cross(Q_[Fq[:, 1]]-Q_[Fq[:, 0]], Q_[Fq[:, 2]]-Q_[Fq[:, 0]]); Fq = Fq if (g*no.reshape(-1, 3)[Fq[:, 0]]).sum() > 0 else Fq[:, ::-1]; Fq = Fq[np.linalg.norm(g, axis=1) > 1e-13]; aus.append((Q_, Fq, uv[Fq], no.reshape(-1, 3), {k_: float(np.ravel(v_)[0]) for k_, v_ in W.items()}, False))
            return aus
        return fn
    def streuteile(s):
        h, w = 96, 128; v = np.linspace(0, 1, h)[:, None]; u = np.linspace(0, 2*np.pi, w)[None]; rg = np.random.default_rng(4); fl = lambda c: np.clip(c, .01, 1).astype('f4')
        if s.pock:
            rip = .5+.5*np.cos(u*7+1.3*np.sin(u*2)); f = np.interp(v, [0, .1, .45, .6, .66, .72, .85, 1], [.80, .88, .98, 1.05, 1.0, .60, .34, .22]); tn = getattr(s, 'pockton', 1.); f = f if tn == 1. else np.interp(v, [0, .1, .45, .6, .66, .72, .85, 1], [.70, .85, .98, 1.05, 1.0, .72, .55, .45]); c = np.array([.80, .69, .56])*tn*(f*(1-.22*(1-rip)*np.clip(1-v/.6, 0, 1))*(1+.08*rausch(h, w, rg, (24, .8))))[..., None]; br = np.clip(1-v/.22, 0, 1)[..., None]*.55; c = c*(1-br)+c*np.array([.85, .66, .48])*br; O = np.dstack([np.interp(v, [0, .1, .6, .72, 1], [.6, 1, 1, .5, .3])*np.ones((1, w)), np.full((h, w), .78), np.zeros((h, w))]); N = np.zeros((h, w, 3)); N[..., 2] = 1; N[..., 0] = .28*np.sin(u*7+1.3*np.sin(u*2))*np.clip(1-v[..., 0]/.6 if v.ndim == 3 else 1-v/.6, 0, 1); N = un(N)
            s.G.fremdes('pocken', (fl(c), N, O), s.streu_netze(s.pock, [(1.14, -.25), (1.04, .05), (.90, .30), (.72, .60), (.56, .84), (.46, .95), (.37, .98), (.29, .93), (.23, .74), (.19, .45), (.01, .35)], .035, ((.006, 11, 21), (.012, 9, 14), (.02, 6, 9), (.032, 5, 6), (9, 4, 5))), (h, w))
        if s.niet:
            c = np.array([.36, .30, .255])*(np.interp(v, [0, .15, .5, 1], [.45, .8, 1.05, 1.3])*(1+.12*rausch(h, w, rg, (20, .8))))[..., None]; O = np.dstack([np.interp(v, [0, .2, 1], [.5, 1, 1])*np.ones((1, w)), np.full((h, w), .62), np.full((h, w), .45)]); N = np.zeros((h, w, 3)); N[..., 2] = 1
            s.G.fremdes('nieten', (fl(c), N, O), s.streu_netze(s.niet, [(1.0, -.3), (1.0, .12), (.93, .45), (.72, .80), (.40, .98), (.01, 1.05)], 0., ((.006, 6, 13), (.012, 5, 9), (.02, 4, 6), (9, 3, 5))), (h//2, w//2))
    # ---- Haar: Strähnen (Weg, Halbmesser, Ton 0..1, Gewichte, ab welcher Gitterweite weg)
    def straehne(s, pfad, r, ton, gew, weg=9., flach=.55, quer=None): s.straehn.append((np.asarray(pfad, float), np.asarray(r, float)*s.m, ton, gew, weg, flach, quer))
    def haare(s, dunkel, hell, nm='haare'):
        sp, h = 64, 512; b = 16; w = sp*b; rg = np.random.default_rng(12); C = np.zeros((h, w, 3), 'f4'); H = np.zeros((h, w), 'f4'); x = np.linspace(0, 1, b)
        for i in range(sp):
            t = (i+.5)/sp; fa = cv2.resize(rg.normal(size=(5, b)).astype('f4'), (b, h), interpolation=cv2.INTER_CUBIC); rund = np.sin(np.pi*np.clip(x, .04, .96))**.45; v = np.linspace(0, 1, h)[:, None]; q = np.clip(np.interp(v, [0, .12, .5, .9, 1], [.42, .85, 1.05, 1.08, .95])*(.35+.65*rund)*np.exp(.20*fa), .15, 1.75); C[:, i*b:i*b+b] = (np.array(dunkel)*(1-t)+np.array(hell)*t)*q[..., None]; H[:, i*b:i*b+b] = fa*.5+rund*.8
        gx = np.gradient(H, axis=1); N = un(np.dstack([-gx*.9, 0*gx, np.ones_like(gx)])); O = np.dstack([np.interp(np.linspace(0, 1, h), [0, .15, 1], [.6, .95, 1])[:, None]*np.ones((1, w)), np.full((h, w), .62), np.zeros((h, w))])
        def netze(fein):
            aus = []; ns = 9 if fein < .006 else 6 if fein < .013 else 5 if fein < .02 else 4 if fein < .045 else 3; dl = max(.006, fein*1.15) if fein < .006 else fein*1.5
            grob = [q for q in s.straehn if fein <= q[4]]; voll = sum(q[1].max() for q in s.straehn); rest = sum(q[1].max() for q in grob); mehr = min((voll/max(rest, 1e-9))**.75, 3.6)
            for p, r, ton, gew, weg, fl_, quer in grob:
                L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; k = max(4, min(len(p), int(L[-1]/dl)+1)); si = np.linspace(0, L[-1], k); q = np.stack([np.interp(si, L, p[:, i]) for i in range(3)], -1); ri = np.interp(si, L, np.interp(np.linspace(0, 1, len(p)), np.linspace(0, 1, len(r)), r))*mehr; ri[-1] = ri[-1]*.4; P = rohr(q, ri, ns, fl_, quer=quer if quer is not None else (0, 1., 0)); n = normal(P); sg = 1 if (n*(P-q[:, None])).sum() > 0 else -1; n = n*sg; n[:, 0] = n[:, -1] = un(n[:, 0]+n[:, -1]); F = gitter(k, ns); Q = P.reshape(-1, 3); g = np.cross(Q[F[:, 1]]-Q[F[:, 0]], Q[F[:, 2]]-Q[F[:, 0]]); F = F if (g*n.reshape(-1, 3)[F[:, 0]]).sum() > 0 else F[:, ::-1]
                i = int(np.clip(ton, 0, .999)*sp); uu = np.abs(np.linspace(-1, 1, ns)); gu, gv = np.meshgrid((i+.06+.88*uu)/sp, .01+.98*si/L[-1]); uv = np.stack([gu, gv], -1).reshape(-1, 2); aus.append((Q, F, uv[F], n.reshape(-1, 3), {a: np.broadcast_to(v_, P.shape[:2]).ravel() for a, v_ in gew(P).items()}, False))
            return aus
        s.G.fremdes(nm, (np.clip(C, .01, 1), N, O), netze, (h, w))
    # ---- Glieder als Ringe
    def ring(s, a, y, prof, sg=1, ab=0., n=2.3):
        """prof = (innen, außen, vorn, hinten) als Tabellen über y; a: 0 = vorn, +90° = nach außen"""
        i, o, v, h = (ip(y, q) for q in prof); X, Y = np.cos(a), np.sin(a); e = 2/n; X = np.sign(X)*np.abs(X)**e; Y = np.sign(Y)*np.abs(Y)**e; return s.W(sg*((i+o)/2+((o-i)/2+ab)*Y), (v+h)/2+((v-h)/2+ab)*X, y)
    def hand(s, nm, seite, wo, schaft, handgelenk, unterarm, r, neig, knochen, gross_=1.06, farbe=(.56, .385, .315), nagel=(.64, .48, .40), handschuh=False, off_=True, richtung=None):
        """Hand um einen Schaft (hand.py); schaft = Richtung zur Daumenseite, handgelenk und unterarm = Punkte in Metern"""
        import hand; q, N, O = hand.hauttextur(farbe, nagel)
        H, Fo = np.asarray(handgelenk, float), np.asarray(unterarm, float); d = un(((H-Fo) if richtung is None else np.asarray(richtung, float))[None])[0]; Z = un(np.asarray(schaft, float)[None])[0]; X = un((d-Z*(d@Z))[None])[0]; Y = np.cross(Z, X)*seite; S = np.stack([X, Y, Z]); I = np.asarray(wo, float)
        def netze(fein):
            st = 3 if fein < .006 else 2 if fein < .011 else 0; P, F, ton, na, n, hw = hand.griff(neig, r, st, gross_) if r < .036 else hand.offen(r, stufen=st, gross=gross_, neig=neig); hw_ = I+hw@S; off = H-hw_; print(nm, 'Handgelenk daneben (cm)', (off*100).round(1)); P = I+P@S; g = np.clip((P-I)@-d/.07, 0, 1)[:, None]; P = P+off*g**1.5*off_; F_ = F; F = F if seite > 0 else F[:, ::-1]; uv = hand.hautuv(hand.RUHE, F_); uv = uv if seite > 0 else uv[:, ::-1]; return [(P, F, uv, n@S, {knochen: np.ones(len(P))}, False)]
        s.G.fremdes(nm, (q, N, O), netze, 420)
def wegmalen(B, polys, probe, weich=2.5, art='tuch'):
    """Verdeckendes (Seil, Arm, Klinge) aus dem Blatt nehmen: Fläche mit Stoffprobe füllen, Helligkeit weich von den Rändern"""
    x0, y0, x1, y1 = [int(q*K) for q in probe]; t = B.bild[y0:y1, x0:x1]; t = t/np.maximum(cv2.GaussianBlur(t, (0, 0), 30), .02); t = np.concatenate([t, t[:, ::-1]], 1); t = np.concatenate([t, t[::-1]], 0)
    for p in polys:
        P = np.array(p, 'f4')*K; a, b = np.maximum(P.min(0).astype(int)-60, 0), P.max(0).astype(int)+60; r = np.s_[a[1]:b[1], a[0]:b[0]]; sub = B.bild[r]; M = np.zeros(sub.shape[:2], 'u1'); cv2.fillPoly(M, [(P-a).round().astype('i4')], 1); M = cv2.dilate(M, np.ones((5, 5), 'u1')); kl = cv2.resize(sub, None, fx=.125, fy=.125, interpolation=cv2.INTER_AREA); mk = cv2.dilate(cv2.resize(M, kl.shape[1::-1], interpolation=cv2.INTER_NEAREST), np.ones((3, 3), 'u1')); tu = np.clip((kl[..., 1]-kl[..., 0]-.03)/.04 if art == 'tuch' else (kl.min(-1)-.40)/.08 if art == 'schale' else (.36-kl.max(-1))/.06, 0, 1)*(1-mk)+1e-5
        z, w = kl*0, tu*0
        for s in (2, 5, 12, 30): g = np.exp(-s/4.); w_ = cv2.GaussianBlur(tu.astype('f4'), (0, 0), s); z += g*cv2.GaussianBlur((kl*tu[..., None]).astype('f4'), (0, 0), s); w += g*w_
        f = cv2.resize(z/w[..., None], sub.shape[1::-1], interpolation=cv2.INTER_CUBIC); gx, gy = np.meshgrid(np.arange(sub.shape[1])+a[0], np.arange(sub.shape[0])+a[1]); n = f*t[gy % t.shape[0], gx % t.shape[1]]; q = cv2.GaussianBlur(M.astype('f4'), (0, 0), weich)[..., None]; B.bild[r] = sub*(1-q)+n*q
def bezier(pts, n=60):      # weiche Kurve durch Punkte (lat, fwd, y), Bogenlänge als Parameter
    p = np.array(pts, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; return CubicSpline(s, p, bc_type='natural')(np.linspace(0, s[-1], n)) if len(p) > 2 else p[0]+(p[1]-p[0])*np.linspace(0, 1, n)[:, None]
# ---- Zellen: Abplatzer der rauen Muschelplatten, Hammerschlag im Eisen
def zellen(h, w, mt, groesse, r):
    """Unregelmäßige Zellen: Nummer, Abstand zur Zellgrenze (0 = auf der Kante) und Lage in der Zelle"""
    from scipy.spatial import cKDTree; f = max(1, int(groesse/mt/14)); H, W_ = h//f+2, w//f+2; g = groesse/mt/f; n = max(4, int(H*W_/g**2)); S = np.stack([r.uniform(-g, H+g, n), r.uniform(-g, W_+g, n)], -1); y, x = np.mgrid[0:H, 0:W_]; q = np.stack([y, x], -1).reshape(-1, 2)+r.normal(size=(H*W_, 2))*0; wa = rausch(H, W_, r, (max(H, W_)/g*1.3, .22*g)); q = q+wa.reshape(-1, 1); d, i = cKDTree(S).query(q, k=2, workers=4); gr = lambda a, m=cv2.INTER_LINEAR: cv2.resize(a.reshape(H, W_).astype('f4'), (W_*f, H*f), interpolation=m)[:h, :w]
    return cv2.resize(i[:, 0].reshape(H, W_).astype('f4'), (W_*f, H*f), interpolation=cv2.INTER_NEAREST)[:h, :w].astype(int), gr((d[:, 1]-d[:, 0])/g), gr((q-S[i[:, 0]])[:, 0]/g), gr((q-S[i[:, 0]])[:, 1]/g), n
def schuppen(seed, ton=(.63, .595, .55), kratz=()):
    """Raue Muschelplatte: flache Abplatzer mit eigener Neigung, braune Ritzen; kratz = Schrammen (u0, v0, u1, v1, Breite in m); liefert (Farbe, Relief)"""
    def bau(h, w, mt):
        r = np.random.default_rng(seed); z = np.zeros((h, w), 'f4'); L = np.ones((h, w), 'f4'); ka = np.zeros((h, w), 'f4')
        for g, a in ((.019, .8), (.0075, .55)): i, e, u, v, n = zellen(h, w, mt, g, r); t = r.normal(size=(3, n)); z += a*(t[0][i]*.45+t[1][i]*u*1.0+t[2][i]*v*1.0-.55*np.exp(-(e/.07)**2)); L *= 1+a*.085*(t[0][i]*.7+t[1][i]*u*1.5); ka = np.maximum(ka, a*np.exp(-(e/.075)**2)*np.clip(.35+.7*flaechenrausch(h, w, mt, r, (.05, 1.)), 0, 1))
        q = flaechenrausch(h, w, mt, r, (.09, .5), (.03, .4), (.005, .35)); fl = np.clip(flaechenrausch(h, w, mt, r, (.045, .7), (.012, .4))-.75, 0, 1)[..., None]; c = np.array(ton)*(L*np.exp(.10*q))[..., None]; c = c*(1-.55*ka[..., None])+np.array([.36, .245, .155])*.55*ka[..., None]; c = c*(1-.55*fl)+np.array([.46, .33, .21])*.55*fl
        for u0, v0, u1, v1, br in kratz:
            k = np.linspace(0, 1, 40); a, b = np.array([u0*w, v0*h]), np.array([u1*w, v1*h]); l = np.linalg.norm(b-a); q_ = np.array([-(b-a)[1], (b-a)[0]])/l; p = a+(b-a)*k[:, None]+q_*(np.interp(k, np.linspace(0, 1, 8), r.normal(size=8))*.0022/mt)[:, None]
            for f, ti, fa in (((.44, .33, .24), .5, 1.9), ((.13, .09, .065), 2.2, .85)):
                M = np.zeros((h, w), 'f4'); [cv2.line(M, tuple(int(x*8) for x in p[i]), tuple(int(x*8) for x in p[i+1]), 1., max(1, int(round(br*fa/mt*np.sin(np.pi*(i+.5)/39)**.7))), cv2.LINE_AA, 3) for i in range(39)]; M = cv2.GaussianBlur(M, (0, 0), max(.5, .0006/mt)); c = c*(1-M[..., None])+np.array(f)*M[..., None]; z = z-ti*M
        return np.clip(c, .04, .82), z
    return bau
def eisentex(seed, ton=(.245, .226, .212), rost=1.):
    """Altes gehämmertes Eisen mit feinen Rostadern und Rostflecken; liefert (Farbe, Relief)"""
    def bau(h, w, mt):
        r = np.random.default_rng(seed); i, e, u, v, n = zellen(h, w, mt, .0095, r); t = r.normal(size=(2, n)); q = flaechenrausch(h, w, mt, r, (.06, .6), (.02, .4), (.004, .35)); ad = (np.exp(-(e/.10)**2)*np.clip(.30+.7*flaechenrausch(h, w, mt, r, (.05, 1.)), 0, 1))[..., None]; fl = np.clip(flaechenrausch(h, w, mt, r, (.07, .8), (.018, .5), (.005, .3))-1.15, 0, 1)[..., None]; c = np.array(ton)*(np.exp(.13*q)*(1+.10*t[0][i]))[..., None]; c = c*(1-.55*rost*ad)+ROST*.62*rost*ad; fl = np.clip(fl*rost, 0, 1); c = c*(1-.8*fl)+np.array([.50, .27, .13])*.8*fl; return np.clip(c, .02, .9), .22*t[1][i]*u-.22*np.exp(-(e/.12)**2)+.22*q
    return bau
def tuchkachel(B, probe, Lh, Lw, hell=1.):
    """Stoffprobe aus dem Blatt in wahrer Größe: Lh, Lw = Kantenlängen des Teils in Metern (auch für geschlossene Schleifen)"""
    x0, y0, x1, y1 = [int(v*K) for v in probe]; q = B.bild[y0:y1, x0:x1]; q = q/np.maximum(cv2.GaussianBlur(q, (0, 0), 12), .02)*q.mean((0, 1)); q = np.concatenate([q, q[:, ::-1]], 1); q = np.concatenate([q, q[::-1]], 0)
    def f(h, w, mt): gy = np.arange(h)[:, None]*Lh/h/B.m*K; gx = np.arange(w)[None]*Lw/w/B.m*K; return np.clip(q[(gy+0*gx).astype(int) % q.shape[0], (gx+0*gy).astype(int) % q.shape[1]]*hell, 0, 1)
    return f
def holztex(seed):
    def bau(h, w, mt):
        r = np.random.default_rng(seed); f = cv2.resize(r.normal(size=(max(4, int(h*mt/.10)+2), max(4, int(w*mt/.0035)+2))).astype('f4'), (w, h), interpolation=cv2.INTER_CUBIC); f2 = cv2.resize(r.normal(size=(max(4, int(h*mt/.16)+2), max(4, int(w*mt/.013)+2))).astype('f4'), (w, h), interpolation=cv2.INTER_CUBIC); ri = np.clip(np.exp(-(np.abs(f2)/.13)**2), 0, 1); c = np.array([.315, .235, .17])*np.exp(.20*f+.12*f2)[..., None]*(1-.62*ri[..., None]); return np.clip(c, .03, .8), .35*f-1.3*ri
    return bau
def male_mit(bau, st):      # aus (Farbe, Relief) die beiden Angaben für ein Teil machen
    m_ = {}
    def male(h, w, mt): m_[h, w] = bau(h, w, mt); return m_[h, w][0]
    def mehr(h, w, c): return st*m_[h, w][1] if (h, w) in m_ else np.zeros((h, w), 'f4')
    return dict(male=male, mehr=mehr)
