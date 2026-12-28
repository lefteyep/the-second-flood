from bestie import *; import bestie as E_

I = NAMES.index
def eisen(v, sd, hell=1., rost=.05): c, ro, me = old_iron(v, K*.8, sd, rost); g = c.mean(1, keepdims=True); return np.clip((c*.45+g*.55)*1.55*hell, 0, 1), ro, me
def schale(F, off, ok, d, th, sd, rel=1.4, hell=1., mal=.8):
    """iron shell of the body, cut where d(q, n) = 0"""
    v, f = iso(F, off*K); q = S.px(v); f = f[ok(q)[f].all(1)]; v, f = pieces(v, f, .004); v, f = split4(v, f); n = vnorm(v, f); q = S.px(v); r = d(q, n); c, h = BL.farbe('eisen', v, n, glatt=.7, p=2.); v = v+n*(K*(rel*h+2.2*fbm(v, .12, 3, sd)-1.6*np.clip(1-r/4, 0, 1)))[:, None]; v2, f2 = clip(v, f, r); v2, f2 = pieces(v2, f2, .03); _, j = cKDTree(v).query(v2); v3, f3, inn, src = thick(v2, f2, th*K); j = j[src]; ci, ro, me = eisen(v3, sd, hell); g = c[j].mean(1, keepdims=True); col = ((c[j]*.4+g*.6)*mal+(1.05-mal)*ci)*hell; ed = np.clip(1.1-r[j]/2.6, 0, 1)*~inn; col = col*(1-ed[:, None]*.4)+.60*ed[:, None]*.4; col = np.where(inn[:, None], .10, col); return M(v3, f3, np.clip(col, 0, 1), np.clip(ro+.15, .4, .92), np.clip(me*.8, 0, .8), kind='metal')
def niete(p, d, r, h=.45): m = Wm.stud(p, d, r*K, np.array([h, h*.97, h*.95])); m.name = 'niete'; return m
def loft(rows, n=26, m=160, ch=.22, sd=1, cap=True):
    """chamfered block along u: rows (u, v oben, v unten, halbe breite)"""
    a = np.array(rows, float); t = np.linspace(0, 1, 90); x = np.linspace(0, 1, len(a)); R = np.stack([np.interp(t, x, a[:, i]) for i in range(4)], 1); th = np.linspace(0, 2*np.pi, m, endpoint=False); s, c = np.sin(th), np.cos(th); k = 1/np.maximum(np.maximum(np.abs(c), np.abs(s)), (np.abs(c)+np.abs(s))/(2-ch*2)); P = np.stack([np.repeat(R[:, :1], m, 1), (R[:, 1:2]+R[:, 2:3])/2+(R[:, 2:3]-R[:, 1:2])/2*(s*k), R[:, 3:4]*(c*k)], -1)
    q = [];
    for f_ in (0, -1): z = P[f_]; mid = z.mean(0); q.append(np.stack([mid+(z-mid)*w for w in np.linspace(0, 1, n)[:-1]]))
    P = np.concatenate([q[0], P, q[1][::-1]]); v = S(P.reshape(-1, 3)); return orient(v, grid_faces(m, 1) if 0 else np.concatenate([f for f in [ring_faces(len(P), m)]]))
def ring_faces(a, b): i, j = np.meshgrid(np.arange(a-1), np.arange(b), indexing='ij'); i, j = i.ravel(), j.ravel(); k = (j+1) % b; return np.concatenate([np.stack([i*b+j, i*b+k, (i+1)*b+k], 1), np.stack([i*b+j, (i+1)*b+k, (i+1)*b+j], 1)])
def quader(c, e, g, sd, r=.25):
    """worn iron box: centre (u, v, y), half sizes (u, v, y)"""
    n = 22; u = np.linspace(0, np.pi, n*2); w = np.linspace(0, 2*np.pi, n*4, endpoint=False); A, B = np.meshgrid(u, w, indexing='ij'); d = np.stack([np.cos(B)*np.sin(A), np.sin(B)*np.sin(A), np.cos(A)], -1); d = d/(np.abs(d)**7).sum(-1, keepdims=True)**(1/7); P = np.array(c)*[1, 1, g]+d.reshape(-1, 3)*np.array(e); v, f = orient(S(P), ring_faces(n*2, n*4)); nn = vnorm(v, f); v = v+nn*(K*.9*fbm(v, .06, 3, sd))[:, None]; co, ro, me = eisen(v, sd); return M(v, f, co, ro+.1, me, kind='metal', name='tuer')
def aussen(m, op, d):
    """cut the outer layer of a cloth where op > 0 and give it a new back: outer points first, as the game export expects"""
    h = len(m.v)//2; v, f = clip(m.v[:h], m.f[(m.f < h).all(1)], op[:h]); v, f = pieces(v, f, .02); v3, f3, inn, src = thick(v, f, d*K); return v3, f3
def dress(F, H):
    o = []; cl = []
    # eyes, tusks
    for g in (1, -1):
        c = project(F, S([(123, 555, g*38)]), -1.5*K)[0]; look = nrm(np.array([.7, .7*g, -.05])); a = nrm(np.cross([0, 0, 1.], look)); b = np.cross(look, a); u, w = np.meshgrid(np.linspace(0, np.pi, 40), np.linspace(0, 2*np.pi, 48, endpoint=False), indexing='ij'); v = c+(np.cos(u)[..., None]*look+np.sin(u)[..., None]*(np.cos(w)[..., None]*a+np.sin(w)[..., None]*b)).reshape(-1, 3)*6.5*K; q = u.ravel()[:, None]; col = np.where(q < .28, .012, np.where(q < .66, np.array([.85, .36, .07]), np.array([.10, .05, .035]))); o.append((M(*orient(v, grid_faces(40, 48, True)), col, .08, kind='eye', name='eye'), 'head', None))
        m = ivory(S([(136, 618, g*36), (133, 612, g*44), (130, 601, g*47), (133, 590, g*44)]), 9.5*K, 90, 40, seed=3+g, power=.6, col=((.55, .46, .32), (.80, .73, .58), (.30, .22, .15))); m.name = 'tusk'; o.append((m, 'jaw', None))
    # bone crest of the skull
    KP = [Part(S([(112, 462, 0), (112, 463, 26), (122, 462, 48), (150, 452, 58), (185, 440, 58)]), np.array([13, 13, 12, 13, 14])*K, 'head', (1, 1, 1), 14*K), Part(S([(142, 458, 0), (165, 446, 0), (196, 436, 0)]), np.array([24, 33, 35])*K, 'head', (1, 1.35, 1), 12*K)]+[Part(S([(u-4, 442, y*.95), (u+6, 420, y*1.02), (u+12, t, y*1.03)]), np.array([14, 7.5, 1.6])*K, 'head', (1, 1, 1), 13*K) for u, y, t in ((150, 0, 402), (152, 30, 398), (160, 49, 410), (180, 14, 402), (185, 42, 408), (128, 14, 432), (130, 36, 436))]
    v, f, N, c, h = haut(Field(KP, .007, pad=.04), BL, 'horn', .009, sub=1, glatt=.7, p=2., hp=5); o.append((M(v, f, np.clip((c*.7+c.mean(1, keepdims=True)*.3)*[.70, .64, .55]*(1+.5*h[:, None]), 0, 1), .62, kind='bone', name='horn'), 'head', None))
    # iron band and hammer block
    KF = Field([p for p in F.parts if p.j[0] in ('head',) and p.op != '-'] if hasattr(F, 'parts') else [p for p in body() if p.j[0] == 'head' and p.op != '-'], .007, pad=.10); KF2 = Field([Part(S([(196, 474, 0), (150, 494, 0), (108, 506, 0)]), np.array([76, 68, 56])*K, 'head', (1, .96, 1), 12*K)], .007, pad=.10); m = schale(KF2, 5, lambda q: (q[:, 1] < 530) & (q[:, 0] < 235), lambda q, n: np.minimum(np.minimum(ansicht_(q, n, BA, BF), q[:, 0]-113), q[:, 1]-(448-45*np.clip((np.abs(q[:, 2])-50)/9, 0, 1)))+1.0*noise3(q/40., .5, 3), 6, 11); m.name = 'band'; o.append((m, 'head', None))
    v, f = loft([(6, 492, 556, 55), (15, 479, 562, 65), (40, 466, 564, 70), (60, 463, 561, 70), (100, 461, 552, 69), (140, 466, 530, 65), (165, 478, 510, 60)], sd=5, n=70, m=420); n = vnorm(v, f); c, h = BL.farbe('eisen', v, n, glatt=.6, p=2.); kerb = np.clip((noise3(v, .045, 21)-.42)*2.2, 0, .8); v = v+n*(K*(.5*h+.7*fbm(v, .2, 3, 22)-5*kerb))[:, None]; ci, ro, me = eisen(v, 23); g = c.mean(1, keepdims=True); o.append((M(v, f, np.clip(((c*.4+g*.6)*.55+.75*ci)*(1-.45*kerb[:, None]), .03, 1), ro+.1, me*.8, kind='metal', name='hammer'), 'head', None))
    b_ = quader((104, 461, 0), (11, 9, 70), 1, 77); b_.name = 'band'; o.append((b_, 'head', None))
    for y in (-58, -36, -13, 13, 36, 58): o.append((niete(S([(94, 460, y)])[0], np.array([1., 0, .15]), 4.5), 'head', None))
    r = np.random.default_rng(4)
    for u, y in ((24, -40), (27, -22), (30, 6), (34, 24), (26, 44), (52, 58), (62, -57), (75, 50), (46, -10)): L = r.uniform(6, 24); C = S(np.stack([np.full(40, u)+2*np.sin(np.linspace(0, 3, 40)), np.linspace(546, 556+L, 40), np.full(40, y)], 1)); t = np.linspace(0, 1, 40); rr = K*(4*np.exp(-t*6)+1.3+1.1*np.exp(-((t-.9)/.09)**2))*np.clip((1-t)/.04, 0, 1)**.5; v, f = tube(C, np.maximum(rr, 1e-4), 18); ci, ro, me = eisen(v, 31, .7); o.append((M(v, f, ci, ro, me, kind='metal', name='hammer'), 'head', None))
    for u, v_, y, rr in ((196, 424, 72, 8), (160, 492, 74, 9), (122, 472, 60, 5.5)):
        for g in ((1, -1) if y else (1,)): p = S([(u, v_, y*g)]); p = project(KF2, p, 7*K)[0]; o.append((niete(p, nrm(KF2.grad(p[None], .01))[0], rr), 'head', None))
    FP = Field([p for p in body() if p.op != '-'], .0085, pad=.24)
    # plates over the spine, every one lies on the next
    UO = [(346, 422, 328, 336), (408, 478, 337, 350), (466, 526, 351, 371), (514, 564, 369, 385), (554, 602, 380, 396), (592, 636, 390, 400)]; LO = [(378, 299), (437, 308), (489, 328), (533, 347), (574, 362), (610, 377)]
    for i, (a, b, va, vb) in enumerate(UO):      # peaked scales: narrow in front, wider behind, pointed corners and a point in the middle
        t, s_ = np.meshgrid(np.linspace(0, 1, 170), np.linspace(-1, 1, 240), indexing='ij'); hw = (47-2.6*i)*(.74+.30*t); h_ = np.abs(s_); u = a-6+(b-a+8)*t+t**2*(15*np.clip(1-h_/.38, 0, 1)+9*np.clip((h_-.62)/.38, 0, 1)**1.3); y = s_*hw
        P = project(FP, S(np.stack([u, np.interp(u, [346, 408, 466, 514, 554, 592, 660], [292, 302, 318, 334, 350, 364, 392])+.10*np.abs(y), y], -1).reshape(-1, 3)), 6*K); N = nrm(FP.grad(P, .02)); auf = (8+15*(1-h_**1.3)+20*t**1.4-1.2*i).ravel(); v = P+N*(auf*K)[:, None]; v = v+np.array([0, 0, 1.])*(4*K*(1-h_.ravel()))[:, None]
        f = grid_faces(170, 240); v, f = orient(v, f); 
        if (vnorm(v, f)*N).sum() < 0: f = f[:, ::-1]
        n = vnorm(v, f); L_ = (b-a+14); r = np.minimum(np.minimum((1-h_)*hw, t*L_), (1-t)*L_).ravel()+1.6*np.minimum(0, noise3(v, .05, 60+i)+.15)*1.6+.4*noise3(v, .03, 70+i); loch = np.hypot((t-.60)*L_, y/1.0).ravel()-6.5; r = np.minimum(r-.6, loch); beul = fbm(v, .10, 3, 40+i); v = v+n*(K*(2.6*beul-1.8*np.clip(1-r/4, 0, 1)))[:, None]; v2, f2 = clip(v, f, r); v2, f2 = pieces(v2, f2, .4); _, j = cKDTree(v).query(v2); v3, f3, inn, src = thick(v2, f2, 7*K); j = j[src]; ci, ro, me = eisen(v3, 40+i, .85); ed = np.clip(1.15-r[j]/3., 0, 1)*~inn; tt = t.ravel()[j]; col = ci*(.80+.35*beul[j])[:, None]*(1-.5*np.clip(1-tt/.22, 0, 1))[:, None]; col = col*(1-.5*ed[:, None])+.55*.5*ed[:, None]; col = np.where(inn[:, None], .08, col); m = M(v3, f3, np.clip(col, 0, 1), np.clip(ro+.15, .4, .92), np.clip(me*.8, 0, .8), kind='metal', name='ruecken'); print('platte', i, len(m.v), S.px(m.v).min(0).round(), S.px(m.v).max(0).round()); o.append((m, 'nah', None))
    # doors on both flanks: plate, rim, slots, hinge, latch, chains
    for g in (1, -1):
        yo = max(np.abs(S.px(project(F, S([(503, 500, g*150)]), 0))[0, 2])+20, 140); cu, cv_ = 503, 512; rr, aa = np.meshgrid(np.linspace(0, 1, 150), np.linspace(0, 2*np.pi, 360, endpoint=False), indexing='ij'); R = 79*rr; hg = np.where(R > 63, 7.5, 2.5)+np.where((R > 60) & (R < 63), -2., 0)-7*np.clip((R-76)/3, 0, 1)**2; X = cu+R*np.cos(aa); Y = cv_+R*np.sin(aa); sl = np.zeros(X.shape)
        for x0 in (489, 503.5, 518): sl = np.maximum(sl, np.clip(1.5-np.maximum(np.abs(X-x0)/2.2, np.abs(Y-545)/9.5), 0, 1))
        p2 = np.stack([X/60, Y/60, 0*X+g], -1); riss = np.clip(1-np.abs(noise3(p2, .33, 51))/.05, 0, 1)*(noise3(p2, .8, 52) > -.05)*(R < 62); hg = hg-6*np.clip(sl*3, 0, 1)-2.2*riss+1.4*fbm(p2, .5, 4, 53)
        P = np.stack([X, Y, g*(yo+hg)], -1).reshape(-1, 3); v, f = orient(S(P), ring_faces(150, 360)); back = np.stack([X, Y, 0*X+g*(yo-9)], -1).reshape(-1, 3); 
        xi, yi = np.clip(X.ravel(), 0, 1671).astype(np.float32), np.clip(Y.ravel(), 0, 940).astype(np.float32); c = cv2.remap(cv2.GaussianBlur(BL.im, (0, 0), .7), xi.reshape(150, 360), yi.reshape(150, 360), cv2.INTER_LINEAR).reshape(-1, 3); ci, ro, me = eisen(v, 54); ge = c.mean(1, keepdims=True); col = np.clip((c*.5+ge*.5)*.75+ci*.3, 0, 1)*(1-.75*np.clip(sl*3, 0, 1).ravel()[:, None])*(1-.35*riss.ravel()[:, None]); N0 = len(P); k = np.arange(360)+149*360; k2 = np.roll(k, -1); vb = S(np.concatenate([P, back])); fb = np.concatenate([ring_faces(150, 360), ring_faces(150, 360)[:, ::-1]+N0, np.stack([k, k+N0, k2+N0], 1), np.stack([k, k2+N0, k2], 1)]); vb, fb = orient(vb, fb); j_ = 'flapL' if g > 0 else 'flapR'
        o.append((M(vb, fb, np.concatenate([col, col*0+.10]), np.r_[ro, ro]+.1, np.r_[me, me]*.8, kind='metal', name='tuer'), j_, None))
        for c_, e_, s_ in (((434, 480, yo+5), (24, 11, 6), 1), ((434, 535, yo+5), (24, 11, 6), 2), ((553, 508, yo+9), (31, 7, 3.5), 3), ((581, 510, yo+6), (7, 15, 8), 4), ((552, 508, yo+8), (4, 14, 5), 5)): o.append((quader(c_, e_, g, 60+s_), j_, None))
        C = S(np.stack([np.full(60, 434), np.linspace(462, 556, 60), np.full(60, g*(yo+9))], 1)); v, f = tube(C, np.full(60, 7.5*K), 40); ci, ro, me = eisen(v, 67); o.append((M(v, f, ci, ro, me, kind='metal', name='tuer'), j_, None))
        for a in np.linspace(0, 2*np.pi, 11, endpoint=False)+.2: o.append((niete(S([(cu+70*np.cos(a), cv_+70*np.sin(a), g*(yo+8))])[0], np.array([0, g, 0.]), 3.2, .42), j_, None))
        for (a, b) in (((408, 342), (450, 444)), ((546, 372), (553, 440))):
            C = S(np.stack([np.linspace(a[0], b[0], 60), np.linspace(a[1], b[1], 60), np.linspace(g*105, g*(yo+3), 60)], 1))
            for _ in range(14): C = C-F.grad(C, .01)*np.minimum(F(C)-13*K, 0)[:, None]*.8
            o.append((chain(gaussian_filter(C, (3, 0), mode='nearest'), K, 30, 20, 4.6, up=F.grad(C, .01), sd=70+g), 'tuerkette' if g > 0 else 'tuerkette', None))
        # shackles with torn chains
        for u0, v0, y0, ru, j_ in ((288, 681, 81, 54, 'pawL'), (650, 687, 74, 52, 'hockL')):
            j_ = j_ if g > 0 else j_[:-1]+'R'; a = np.linspace(0, 2*np.pi, 260, endpoint=False); pr = np.array([(-1, -17), (5, -17), (7.5, -14), (8, 0), (7.5, 14), (5, 17), (-1, 17), (-2, 0)], float); pr = np.concatenate([np.linspace(p, q, 7)[:-1] for p, q in zip(pr, np.roll(pr, -1, 0))]); r0 = np.stack([np.cos(a), np.sin(a)], 1); P = np.stack([u0+(ru+pr[:, None, 0])*r0[None, :, 0], v0+pr[:, None, 1]+(ru*r0[None, :, 0])*.13, g*(y0+(ru+1+pr[:, None, 0])*r0[None, :, 1])], -1); n_ = len(pr); v = S(P.reshape(-1, 3)); f = ring_faces(n_+1, 260) % (n_*260); v, f = orient(v, f); nn = vnorm(v, f); v = v+nn*(K*1.5*fbm(v, .08, 4, 81))[:, None]; ci, ro, me = eisen(v, 82, .85); o.append((M(v, f, ci, ro+.1, me, kind='metal', name='schelle'), j_, None))
            for b in (.9, 1.7, 2.5, 3.6, 4.6): o.append((niete(S([(u0+(ru+8)*np.cos(b), v0+ru*np.cos(b)*.13, g*(y0+(ru+9)*np.sin(b)))])[0], np.array([-np.cos(b), g*np.sin(b), 0]), 5, .42), j_, None))
            b = .75; p = np.array([u0+(ru+10)*np.cos(b), v0+3, y0+(ru+10)*np.sin(b)]); C = S(np.stack([p[0]+np.linspace(0, 14, 50), p[1]-6+np.linspace(0, 66, 50), g*(p[2]+np.linspace(2, 10, 50))], 1)); o.append((chain(C, K, 27, 18, 4.4, sd=90+g), j_, None))
    # torn cloth over the back
    from tuch import cloth
    n_ = lambda U, H: noise3(np.stack([U/50, np.abs(H)*1.6, 0*U+np.sign(H)], -1), .5, 41)
    def folds(U, H): h = np.abs(H); p = (U-400)*.036-1.6*h+.8*n_(U, H); a = ridge(p)**2; b = ridge(p*2.1+.9*n_(U*1.4, H*1.4))**2.2; return np.clip(.70*a+.30*b, 0, 1.05), 7*a*(.35+.65*np.clip(h/.8, 0, 1))+2*b
    hem = lambda u: np.interp(u, [250, 300, 345, 372, 392, 410, 450, 500, 560, 585, 605, 640, 680, 720], [400, 420, 450, 520, 600, 660, 690, 690, 640, 640, 560, 560, 600, 610]); front = lambda v, U: np.interp(v, [335, 352, 372, 390, 420, 500, 620], [236, 238, 262, 304, 336, 366, 392])
    m = cloth(F, S, np.linspace(236, 760, 620), np.linspace(-2.6, 2.6, 700), lambda u: 0*u+490, 5, folds, hem, front, 745, dip=5, tear=1.0, drop=.35, ulim=590, strip=85, lang=36, schraeg=.30, ab=24, dick=1.4, ende=650, mitte=60, wurf=6, fall=230); 
    for _ in range(4): m.v = m.v+F.grad(m.v, .01)*np.clip(9*K-F(m.v), 0, .05)[:, None]
    n = vnorm(m.v, m.f); c, h = BL.farbe('tuch', m.v, n, glatt=.6); st = m.c.mean(1); st = st/np.median(st); m.c = np.clip(c*.88*np.clip(st, .45, 1.35)[:, None]**.7, 0, 1); m.v = m.v+n*(h*1.5*K)[:, None]
    q = S.px(m.v); w_ = np.interp(q[:, 1], [476, 500, 540, 600, 680, 740], [0, 20, 42, 68, 92, 105]); st_ = 24*np.maximum(ridge(np.abs(q[:, 2])*.09+.4*noise3(m.v, .2, 5)), 0)**2; op_ = np.where((q[:, 0] > 560) & (q[:, 1] > 476), np.abs(q[:, 2])-w_+st_+6*noise3(m.v, .03, 6), 50); v2, f2 = aussen(m, op_, 1.4); _, j = cKDTree(m.v).query(v2); cl.append((M(v2, f2, m.c[j], .9, team=1., name='cloth'), 'cloth', None)); return o, cl
def ansicht_(q, n, ps, pf): w = np.stack([np.abs(n[:, 1]), np.clip(n[:, 0], 0, 1)*1.2+np.clip(n[:, 2], 0, 1)*.4], 1)**1.6+1e-4; w /= w.sum(1, keepdims=True); d = np.stack([poly(ps, q[:, 0], q[:, 1]), poly(pf, XF+q[:, 2], q[:, 1])], 1); return (np.clip(d, -40, 40)*w).sum(1)
def bind(m, n, px, T, J, W):
    if n == 'nah': _, j = T.query(m.v); D = np.zeros((len(px), len(NAMES))); mid = cKDTree(m.v); m.J, m.W = J[j].copy(), W[j].copy()
    elif n == 'tuerkette': s = np.where(px[:, 2] > 0, I('flapL'), I('flapR')); t = np.clip((px[:, 1]-355)/70, 0, 1); m.J = np.stack([np.full(len(px), I('spine')), s, 0*s], 1); m.W = np.stack([1-t, t, 0*t], 1)
    elif n == 'cloth':
        t = np.clip((px[:, 0]-430)/110, 0, 1); d = np.clip((px[:, 1]-430)/130, 0, 1)*.8; s = np.where(px[:, 2] > 0, I('flapL'), I('flapR')); D = np.zeros((len(px), len(NAMES))); k = np.arange(len(px)); D[k, I('chest')] = (1-t)*(1-d); D[k, I('spine')] = t*(1-d); D[k, s] += d; m.J, m.W = top3(D)
    else: m.rigid(I(n))
E_.dress = dress; E_.bind = bind
