"""Die gefallene Kaserne der Nightsworn: Stufe 2, Stein fuer Stein zerlegt (Haufen und Bruchlinie wie in der alten Fassung). Gebaut im Spielraum."""
from nacht import *
F3 = ZQ/1.18
def rausch_(x, z): return .5*np.sin(x*1.7+z*.6+1)+.3*np.sin(x*3.9-z*3.1)+.2*np.sin(x*8.3+z*7.1)
def halde(x, z):
    a = 1.25*np.exp(-((x-.5)/1.9)**2-((z+.4)/2.6)**2); f = 1.0*np.exp(-((x-4.3)/1.5)**2-((z-1.9)/1.6)**2); h = .55*np.exp(-((x+3.9)/1.5)**2-((z+4.6)/1.3)**2); return np.maximum(a+f+h+.22*rausch_(x, z)*(a+f+h > .18)-.10, 0)
def bruch(x, z): a = np.arctan2(z, x); h = 2.95+.75*np.sin(a*2+2.4)+.45*np.sin(a*5+1)+.30*np.sin(a*13)+1.5*np.exp(-((x+3)/1.6)**2-((z+3.6)/1.8)**2); return h-2.6*np.exp(-((x-3.6)/1.9)**2-((z-1.9)/2.1)**2)
def dreh(ax, w): a = np.asarray(ax, float); a = a/np.linalg.norm(a); k = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); return np.eye(3)+np.sin(w)*k+(1-np.cos(w))*k@k
def neigung(x, z): e = .15; nx = (halde(x+e, z)-halde(x-e, z))/(2*e); nz = (halde(x, z+e)-halde(x, z-e))/(2*e); return dreh([nz, 0, -nx], min(np.arctan(np.hypot(nx, nz)), .75)) if abs(nx)+abs(nz) > .02 else np.eye(3)
WEG = ('flammen', 'fensterlicht', 'fenstergitter', 'wachslauf', 'wachs', 'mauerkern', 'dachgrund', 'giebelkern0', 'giebelkern1', 'turmkern', 'turmdachgrund', 'glockenjoch', 'deckel', 'giebelkrone', 'turmgrate')
def bau():
    m = Netz(); m.tuerme = []; m.jobs = []; r = np.random.default_rng(11); z_ = dict(steht=0, liegt=0, weg=0); m.satz = 0
    def ab(q, D, ziel, c): setze(m, q, r, 2, (D, np.asarray(ziel, float)-D@c))
    def stein_(o, R, w, h, d, t=1., insel='stein'): m.M = None; m.gruppe = 'schutt'; block(m, tuple(o), R.T, (w/2, h/2, d/2), r, t*r.uniform(.72, 1.15), .05, .02, insel)
    def streu(x, z):
        if x > 3.7: a, b = x+r.normal(-.1, 1.0), z+1.4+r.normal(0, 1.3)
        elif abs(x) > 4.5: a, b = x+np.sign(x)*r.uniform(-.9, .5), z+r.uniform(-.5, .5)
        elif r.random() < .72: a, b = x*.62+r.normal(.2, .9), z*.72+r.normal(-.2, 1.0)
        else: w = r.uniform(-.7, 1.3); a, b = 2.6+np.cos(w)*r.uniform(.3, 3.3), 1.0+np.sin(w)*r.uniform(.3, 3.6)
        return float(np.clip(a, -6.0, 6.4)), float(np.clip(b, -6.3, 5.9))
    def faellt(w, h, d, x, z, insel='stein', kipp=.35): a, b = streu(x, z); R = neigung(a, b)@dreh([0, 1, 0], r.uniform(0, 6.28))@dreh(r.normal(size=3), r.normal(0, kipp)); stein_((a, halde(a, b)+min(w, h, d)*.30, b), R, w, h, d, 1., insel); z_['liegt'] += 1
    for q in plan(2):
        n = q['teil']; c = ZQ@q['t']; x, y, z = c; art = q['art']; a = q['name'].split('_')[0] if art == 'stueck' else ''
        if n in WEG or art == 'roh': z_['weg'] += 1; continue
        if n in ('portalrahmen', 'portalsilber', 'tuerL', 'treppe', 'sarkophag', 'grabsteine'): setze(m, q, r, 2); continue
        if n == 'tuerR': c = A(-1.55, 2.4, 5.0); ab(q, dreh((0, 1, 0), .5)@dreh((1, 0, 0), 1.42), (-1.1, .72, 6.1), c); continue
        if n == 'wappenplatte': c = A(0, 5.3, 4.2); ab(q, dreh((0, 1, 0), -.5)@dreh((1, 0, 0), -1.15), (1.35, .95, 5.35), c); continue
        if n == 'glocke': c = A(4.9, 6.5, .65); ab(q, dreh((.3, 0, 1), 1.9), (4.6, float(halde(4.6, 3.1))+.42, 3.1), c); continue
        if n == 'tuerangeln' or n == 'ketten':
            if 'pts' not in q: continue
            if q['pts'][:, 1].mean() < -.4 and q['pts'][:, 2].max() < 3.2: setze(m, q, r, 2)
            continue
        if n == 'standarten' or art == 'tuch':
            p = ZQ@(q['X'].reshape(-1, 3).mean(0) if art == 'tuch' else q['pts'].mean(0) if art == 'rohr' else q['t'])
            if p[0] < -2 and p[1] < 4.8: setze(m, q, r, 2)
            continue
        if art != 'stueck': continue
        gang = n in ('kolonnade', 'standsaerge', 'saeulen', 'kolonnadengesims')
        if gang: steht = (x < -4.4 and z < .9) or (z < -5.2 and x < -1.9); steht = steht and not (n == 'kolonnadengesims' and not ((x < -4.4 and z < -1.5) or (z < -5.2 and x < -3.4)))
        elif x > 3.3 and -1.2 < z < 2.5 and n.startswith('turm'): steht = y < 1.25+.6*np.sin(x*5+z*3)
        elif n.startswith('turm'): steht = False
        elif n in ('sockel',): steht = True
        elif n in ('dach', 'dachgrate', 'fensterrahmen') or a in ('s', 'fiale', 'krone'): steht = a == 'fr' and x < -2 and z < -1
        else: steht = y+.12 < bruch(x, z) and not (x > 2.4 and z > .2 and y > .9)
        g = [1.18*(v if v is not None else w) for v, w in zip(q.get('mass', (None,)*3), (.62, .36, .52))]
        if steht:
            z_['steht'] += 1; R = dreh(r.normal(size=3), r.normal(0, .015+.03*(y > 1.6)))
            if a[0] == 'q' and a[1:].isdigit():            # Mauerstein mit Rueckseite: ganzer Quader
                B = F3@q['M']; B = B/np.linalg.norm(B, axis=0); stein_(c-B[:, 2]*.10, R@B, g[0]*.985, g[1]*.985, .52, 1., 'stein')
            else: ab(q, R, c, c)
            continue
        if a[0] == 'q' and a[1:].isdigit() or a == 'v':
            if r.random() < .34 and min(g[:2]) > .2: faellt(g[0]*r.uniform(.6, 1), g[1], r.uniform(.34, .5), x, z)
        elif a in ('g', 'sch', 'gr') and r.random() < .34: faellt((g[0] if g[0] < 2 else .9)*.8, .40, .46, x, z, 'werk')
        elif a == 'jo':
            for i in range(4): faellt(r.uniform(.4, .75), .42, .4, x, z, 'werk' if i % 2 else 'stein')
        elif a == 'saeule': 
            w = r.uniform(0, 6.28); D = dreh((np.cos(w), 0, np.sin(w)), 1.5); X, Z = float(np.clip(x*.93, -4.9, 4.9)), float(np.clip(z*.9+r.uniform(-.4, .6), -4.8, 4.2)); o = A(X, float(halde(X, Z))+.30, Z)-D@up*1.75
            if r.random() < .6: ab(q, D, o, c)
        elif a == 'fiale' and r.random() < .5: X, Z = streu(x, z); ab(q, dreh((0, 1, 0), r.uniform(0, 6))@dreh((1, 0, 0), 1.45), (X, float(halde(X, Z))+.16, Z), c)
        elif a == 's' and r.random() < .22:
            X, Z = streu(x, z); m.M = None; B = F3@q['M']; B = B/np.linalg.norm(B, axis=0); D = neigung(X, Z)@dreh((0, 1, 0), r.uniform(0, 6))@dreh((1, 0, 0), -pi/2+r.normal(0, .2))@B.T; ab(q, D, (X, float(halde(X, Z))+.06, Z), c)
        else: z_['weg'] += 1
    # Boden und Haufen
    m.M = None; m.gruppe = 'haufen'; sp = lambda x: np.abs((x % 2)-1)*.98+.01
    rand = lambda u, v: np.clip(np.minimum(np.minimum(u, 1-u), np.minimum(v, 1-v))*9, 0, 1); 
    def boden(u, v): x, z = -6.1+12.4*u, -6.6+12.4*v; k = rand(u, v); return np.stack([x+.25*np.sin(z*2.1)*(1-k), halde(x, z)*k+.09*k-.06*(1-k)+.03*rausch_(x*2, z*2)*k, z+.25*np.sin(x*2.3)*(1-k)], -1)
    m.fl(boden, 37, 37, 'erde', lambda u, v: (sp(u*13.4/4), sp(v*13/4)), aussen=up, ton=.75, minu=15, minv=15)
    for i in range(170):
        x, z = r.normal(.6, 2.3), r.normal(-.3, 2.6); x, z = (x, z) if r.random() < .7 else (4.4+r.normal(0, .9), 2.2+r.normal(0, 1.2))
        if abs(x) < 6.3 and abs(z) < 6.2: s = r.uniform(.10, .30); stein_((x, float(halde(x, z))+.10+s*.25, z), dreh(r.normal(size=3), r.uniform(0, 3)), s*1.4, s, s*1.1, .9, 'stein' if r.random() < .6 else 'werk')
    # Tuch: die Dachdecke liegt ueber dem Schutt, ein Banner unter der Treppe
    m.gruppe = 'tuch'
    def decke(cx, cz, w, L, W, sd, insel):
        rr = np.random.default_rng(sd); z1, z2, z3, z4 = zausel(rr, 81, .09, 6), zausel(rr, 81, .09, 6), zausel(rr, 41, .05, 4), zausel(rr, 41, .05, 4); R = dreh((0, 1, 0), w); hh = (0, 1) if insel == 'segel' else (1,)
        for h in hh:
            def f(u, v, d=0., h=h):
                s = (u-.5)*W*np.where(u < .5, z3(v), z4(v)); t = v*L/2*(z1 if h else z2)(u) if len(hh) > 1 else (v-.5)*L*np.where(v > .5, z1(u), 1); t = -t if h == 0 else t; P = A(cx, 0, cz)+s[..., None]*R[:, 0]+t[..., None]*R[:, 2]; x, z = P[..., 0], P[..., 2]
                H = np.max([halde(x+a, z+b) for a, b in ((0, 0), (.3, 0), (-.3, 0), (0, .3), (0, -.3))], 0); fa = .07*np.sin(s*5.5+1.3*np.sin(t*1.3)+sd)+.045*np.sin(s*11+t*2.2)+.05*np.sin(t*4+s*1.5); return np.stack([x, H+.33+fa-d, z], -1)
            LB = INSEL[insel][4]*INSEL[insel][3]/INSEL[insel][2]
            for d, sg in ((0., 1), (.024, -1)): m.fl(lambda u, v, d=d, f=f: f(u, v, d), 33, 23, insel, lambda u, v: (.01+.98*u, .005+.99*v*min(1, L/len(hh)/LB)), aussen=up*sg, ton=(.62 if insel == 'segel' else .85) if sg > 0 else .5, minu=11, minv=9, teil='tuch')
    decke(.1, -.5, .35, 6.6, 2.5, 5, 'segel'); decke(4.6, 3.6, -.7, 2.9, 1.5, 9, 'banner')
    # verbogene Lanzen des Firsts
    m.gruppe = 'eisen'
    for i in range(7): x, z = r.normal(.6, 1.4), r.normal(-.4, 1.8); d = nrm(A(r.normal(0, .5), 1, r.normal(0, .5))); o = A(x, float(halde(x, z))-.1, z); m.rohr(spl([o, o+d*.6, o+d*1.1+A(r.normal(0, .12), 0, r.normal(0, .12))]), lambda v: .035*(1-.8*v), 5, 5, 'eisen', breit=.9)
    print(z_); return m, dict(nr=2)
if __name__ == '__main__': m, _ = bau(); d = m.spiel(); print([len(i) for i in d['I']], len(d['P']), d['P'].min(0).round(2), d['P'].max(0).round(2))
