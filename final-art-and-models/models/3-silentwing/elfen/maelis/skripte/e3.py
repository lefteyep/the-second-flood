s=open('maelis.py').read()
def r(a,b):
    global s; assert s.count(a)>=1,a; s=s.replace(a,b)
# --- head: file of the faces thread, level, moved by OFF
a=s.index("HC = dict("); b=s.index("def crown():")
s=s[:a]+'''OFF = A(-.027, 0, .072)
_kopf = np.load(os.path.join(HERE, 'kopf.npz')); _to = lambda v: np.stack([-v[:, 1], v[:, 0], v[:, 2]], 1)
KH = _to(_kopf['haut']); KC = A(.022, 0, 0)
def _skull(a, z):
    """radius of the bare skull round KC at angle a and height z (their space)"""
    P = KH[(np.abs(KH[:, 1]) < .086) & (KH[:, 2] > 1.70)]; an = np.arctan2(P[:, 1], P[:, 0]-KC[0]); R = np.hypot(P[:, 0]-KC[0], P[:, 1]); d, i = cKDTree(np.stack([np.cos(an)*.1, np.sin(an)*.1, P[:, 2]], 1)).query(np.stack([np.cos(a)*.1, np.sin(a)*.1, z], -1), k=6); w = 1/(d+1e-4); return (R[i]*w).sum(-1)/w.sum(-1)
_an = np.linspace(-np.pi, np.pi, 181); _bz = crv(np.abs(_an), [0, .10, .22, .5, 1., 1.5, 2.2, np.pi], [1.792, 1.799, 1.804, 1.804, 1.797, 1.786, 1.773, 1.765]); _br = _skull(_an, _bz)
_br = np.convolve(np.pad(_br[:-1], 8, 'wrap'), np.ones(9)/9, 'same')[8:-8]; _br = np.r_[_br, _br[:1]]
def bandline(a, out=.014):
    a = np.asarray(a, float); r = np.interp(a, _an, _br)+out; return np.stack([KC[0]+r*np.cos(a), r*np.sin(a), np.interp(a, _an, _bz)], -1)+OFF
'''+s[b:]
r("nrm(C-P3(-2, 0, 85)*[1, 1, 0]-C*[0, 0, 1])","nrm((C-KC-OFF)*[1, 1, 0])")
r("(.72, 43, 13, 5., 5), (-.72, 43, 13, 5., 5), (1.42, 38, 11, 8., 5), (-1.42, 38, 11, 8., 5)","(.78, 43, 12, 4., 5), (-.78, 43, 12, 4., 5), (1.5, 37, 9, 6., 5), (-1.5, 37, 9, 6., 5)")
a=s.index("def dummyhead():"); b=s.index("# ------------------------------------------------------------------ bow and arrow")
s=s[:a]+'''def stem():
    """slim neck under the head"""
    t, v = grid(300, 160, -np.pi, np.pi, wrap=True); z = lerp(1.70, 1.545, v); r = crv(v, [0, .3, 1], [.051, .0535, .060]); c = crv(v, [0, 1], [-.021, -.012]); p = sheet(np.stack([c+r*np.cos(t)*1.03, r*np.sin(t), z], -1), .003, None, wu=True, c=A(-.015, 0, 1.6), bone='neck', name='head'); p.col[:] = SKIN; p.rough[:] = .5; p.mat = 'skin'; p.wf = 'neck'; add(p)
def dummyhead():
    """stand-in until the finished head arrives: bare shape with a plain hair cap"""
    f = _kopf['dreiecke']; f = f[(KH[f][:, :, 2] > 1.605).all(1)]; p = Part(KH+OFF, np.c_[f, f[:, 2]], SKIN, bone='head', name='head'); p.rough[:] = .5; p.mat = 'skin'; add(p); e = _kopf['augen_dreiecke']; q = Part(_to(_kopf['augen'])+OFF, np.c_[e, e[:, 2]], hexc('#b9b7ae'), bone='head', name='head'); q.rough[:] = .2; q.mat = 'eye'; add(q)
    a, v = grid(700, 330, -np.pi, np.pi, wrap=True); lo = crv(np.abs(a), [0, .35, .8, 1.25, 1.6, 2.1, np.pi], [1.800, 1.792, 1.770, 1.735, 1.725, 1.705, 1.695]); z = lerp(1.8425, lo, v**1.6); R = _skull(a, z)*np.sqrt(np.clip((1.8440-z)/.0035, 0, 1).clip(0, 1)); R = R+lerp(.004, .011, sst(0, .4, v)); st = .0011*(np.sin(a*60+6*v)+.6*np.sin(a*97+3*v)); P = np.stack([KC[0]+(R+st)*np.cos(a), (R+st)*np.sin(a), z+.008*sst(1.80, 1.843, z)], -1)+OFF
    q = sheet(P, .004, None, wu=True, c=A(0, 0, 1.80), bone='head', name='hair'); q.a = np.r_[a.ravel(), a.ravel()]*8; hairpaint(q, 3); add(q)
'''+s[b:]
r("backhair=backhair, crown=crown)","backhair=backhair, crown=crown, stem=stem)")
# buckle: rounded square frame with a tongue
a=s.index("            c = np.stack([12.*np.sign"); b=s.index("            for sgn in (1, -1): lf, w_")
c=s.index("\n",b)
s=s[:a]+"""            c = np.stack([10.5*np.sign(np.cos(q))*np.abs(np.cos(q))**.62-2, 10.*np.sign(np.sin(q))*np.abs(np.sin(q))**.62], 1); p = tube(f(c[:, 0], c[:, 1], 4.), 1.5*K, 260, 18, bone='hips', name='buckle'); add(silver(p, 84, 1.1, np.full(len(p.v), .9)))
            p = tube(f(np.linspace(-12.5, 9.5, 9), 0*np.arange(9.), 4.6), [1.5*K, 1.2*K, .8*K], 80, 14, bone='hips', name='buckle'); add(silver(p, 85, 1.15, np.full(len(p.v), .8)))"""+s[c:]
# --- hair: broad flat locks with many fine grooves
a=s.index("def hairpaint("); b=s.index("def merge(L):")
s=s[:a]+'''def hairpaint(p, seed, tone=1.):
    s = p.v; a = getattr(p, 'a', 0*s[:, 0]); t = getattr(p, 't', 0*s[:, 0]); w = p.rmax/K if getattr(p, 'rmax', 0) else 3.; tw = 1.1*np.sin(t*7+seed); st = np.abs(np.sin(a*2.5+tw+seed))+.7*np.abs(np.sin(a*4.5+seed*2.1-tw))+.45*np.abs(np.sin(a*8+seed+t*9)); st = st/1.35-1.; g = np.clip(-st, 0, 1)
    push(p, .30*st*np.minimum(w/2.4, 2.)); p.col = HAIR*tone*np.clip(1.04+.20*st-.38*g*g+.10*fbm(s, 50, 3, seed), .25, 1.7)[:, None]*lerp(A(1, 1, 1), A(1.03, .98, .90), (.5+.5*np.sin(seed*3.7))); p.rough[:] = .52; p.metal[:] = 0; p.team[:] = 0; p.mat = 'hair'; return p
'''+s[b:]
r("p.rmax = ","p.rmax = ") if "p.rmax = " in s else None
r("n = 165","n = 120"); r("wd = rg.uniform(1.6, 3.3)*","wd = rg.uniform(2.6, 5.4)*"); r("300, 24, flat=.62","300, 44, flat=.50"); r("190, 22, flat=1.35","190, 24, flat=1.35"); r("700, 48, flat=.80","700, 60, flat=.80")
r("    for sg in (1, -1):                # loose waves","""    for j in range(110):              # single fine hairs over the locks
        b = rg.uniform(-1, 1); end = lerp(438, 270, abs(b)**1.5)-rg.uniform(0, 60); s = np.linspace(0, 1, 26); y = lerp(100+9*abs(b), end, s); f = HF(y)-3.8+np.abs(b)**2.6*np.interp(y, [90, 140, 200, 300, 430], [26, 33, 26, 18, 8]); wl = 7.0+.9*rg.random(); ph = rg.uniform(-1.4, 1.4)+b*6; amp = np.interp(y, [90, 130, 180, 430], [.4, 2., 4., 5.4]); d = b*(HW(y)+2)+amp*np.sin(y/wl+ph); f = f-amp*.6*np.cos(y/wl+ph); p = tube(P3(f, d, y), [.3*K, .62*K, .6*K, .1*K], 260, 6, name='hair', up=(0, 1, 0)); q.append(hairpaint(p, j, rg.uniform(1., 1.25)))
    for sg in (1, -1):                # loose waves""")
open('maelis.py','w').write(s)
