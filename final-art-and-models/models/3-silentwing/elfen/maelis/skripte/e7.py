s=open('maelis.py').read()
def r(a,b):
    global s; assert s.count(a)>=1,a; s=s.replace(a,b)
# arm: tight green sleeve and a slim cuff; wide sleeve over it
a=s.index("def arm(sg):"); b=s.index("def hands(")
s=s[:a]+'''def arm(sg):
    n = 'L' if sg > 0 else 'R'; fl = lambda P: P*[1, sg, 1]
    for a_, b_, ra, c0, dens in ((SH, EL, [17., 16., 14.2, 13., 12.8], .5, 420), (EL, WR_, [12.8, 12.6, 11.6, 10.4, 9.6], .5, 420)):
        a, v = grid(420, dens, -np.pi, np.pi, wrap=True); l = lerp(-.02, 1.02, v); r = crv(l, [-.02, .15, .5, .85, 1.02], ra); Lg = np.linalg.norm(m3(b_)-m3(a_))/K; fold = .8*np.sin(l*Lg*.40+1.7*np.cos(a))+.4*np.sin(l*Lg*.7+2*np.sin(a)); P = fl(limb(a_, b_, a, l, r, r)); p = sheet(P, 1.6*K, fold*K, wu=True, c=m3(lerp(a_, b_, .5))*[1, sg, 1], bone=['arm'+n, 'fore'+n], name='sleeve'); velvet(p, 9, None, .8); p.wf = 'arm'; add(p)
    FL = np.linalg.norm(m3(WR_)-m3(EL))/K; a, v = grid(460, 200, -np.pi, np.pi, wrap=True); l = lerp(.76-.03*np.exp(-(a/.6)**2), 1.03, v); r = crv(l, [.7, .85, .97, 1.05], [14., 12.6, 11.4, 12.6]); P = fl(limb(EL, WR_, a, l, r, r)); e = edges(P, True); X = np.stack([a*12, l*FL], -1); S = []
    for k in range(9): x0 = (k-4)*2*np.pi*12/9; S += [leaf((x0-3, FL*.97), (.35, -1), 15, 1.6, .25), leaf((x0+3, FL*.84), (-.35, -1), 9, 1.1, .25)]
    ve = strokes(X, S)*(e > 2.6); p = sheet(P, 2.4*K, (rim(e, 2.6, 1.5)+.9*ve)*K, wu=True, c=m3(lerp(EL, WR_, .9))*[1, sg, 1], bone='fore'+n, name='cuff'); add(silver(p, 62, 1.02, two(np.maximum(rimmask(e, 2.6), ve*.9), 0)))
def loop(K_, q):
    """closed curve through the given points, q 0..1"""
    A_ = np.asarray(K_, float); n = len(A_); x = q*n; i = np.floor(x).astype(int); t = (x-i)[..., None]; g = lambda j: A_[(i+j) % n]; p0, p1, p2, p3 = g(-1), g(0), g(1), g(2); return .5*(2*p1+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3)
MOUTH = [(-3, 146, 352), (12, 138, 372), (22, 123, 418), (25, 107, 466), (18, 98, 510), (2, 108, 562), (-26, 127, 612), (-38, 149, 580), (-39, 162, 508), (-33, 164, 440), (-20, 156, 384)]      # hem of the wide sleeve (f, d, y): front edge cut back, the tip hangs behind
ROOT_ = [(-6, 55, 183), (9, 57, 190), (17, 58, 206), (18, 58, 226), (14, 58, 246), (4, 60, 262), (-10, 62, 268), (-22, 64, 258), (-29, 64, 238), (-28, 62, 214), (-20, 58, 192)]
def widesleeve(sg):
    n = 'L' if sg > 0 else 'R'; q, v = grid(1500, 900, 0, 1); A0, A1 = loop(ROOT_, q), loop(MOUTH, q); low = np.sin(np.pi*q)**2; t = v[..., None]; w = lerp(v, v**1.35, low)[..., None]; X = A0*(1-w)+A1*w; el = np.sin(np.pi*np.clip(v, 0, 1)); X[..., 0] += -5*el*(1-low); X[..., 2] += 13*el*low
    X[..., 2] += -6*el*(1-low)*.6; P = P3(X[..., 0], X[..., 1], X[..., 2]); N = gnormals(P); c = P.mean((0, 1)); N = N*np.sign((N*(P-c)).sum())
    # hanging folds: long ones from the shoulder to the hem, curved ones that sag between shoulder and wrist
    y = X[..., 2]; h = np.clip((y-(200+165*v))/170, 0, 1); F1 = 3.6*np.sin(q*2*np.pi*7+1.2*np.sin(v*5))*sst(.25, .95, v)*sst(.02, .25, low)+2.2*np.sin(q*2*np.pi*12+2+v*2)*sst(.5, 1., v)*sst(.05, .3, low); z = y+26*np.cos((v-.55)*3.); F2 = 2.6*(np.abs(np.sin(z*.105+.6*np.sin(q*9)))**1.4-.5)*sst(.10, .32, v)*sst(1., .72, v)*(1-.4*h); P = P+N*((F1+F2)*K)[..., None]; P = P*[1, sg, 1]
    tw = lambda lu, lv, U, V: strokes(np.stack([lu, V], -1), willow([(18+0*lu[-1].max(), 17), (120, 18), (230, 17), (lu[:, -1].max()*.47, 18)], 10., 14., 1.5, 91, ang=40)+willow([(lu[:, -1].max()-18, 17), (lu[:, -1].max()*.75, 18), (lu[:, -1].max()*.56, 18)], 10., 14., 1.5, 92, ang=40))
    p = bordered(P, ('v1',), 9., 110+sg, tw, 1., 'fore'+n, 'wide', 2.2, P3(-8, sg*125, 420), None, 14.); p.wf = 'wide'; p.sg = sg; add(p)
STD = 35.
def frontf(d, y):
    d, y = np.broadcast_arrays(np.abs(np.asarray(d, float)), np.asarray(y, float)); e = 2.3; ft = crv(y, TY, TF)*(1-np.clip(d/crv(y, TY, TW), 0, .97)**2.25)**(1/2.25); fs = crv(np.maximum(y, 300), SK_Y, SK_F)*(1-np.clip(d/crv(np.maximum(y, 300), SK_Y, SK_W), 0, .97)**2.35)**(1/2.35); u = sst(292, 330, y); return lerp(ft, fs, u)
def stole():
    for sg in (1, -1):
        u, v = grid(260, 1500, -1, 1); y = lerp(182., 558., v); hw = lerp(11.5, 15.5, v); dc = np.interp(y, [182, 230, 300, 360, 558], [33, 37, 32, 32, 36]); d = dc+u*hw; f0 = frontf(np.minimum(d, 42+0*d), y); fmin = frontf(np.maximum(dc-hw*.8, 5), y); lift = 5.+9.5*np.exp(-((y-322)/30)**2)+4*sst(200, 240, y)*sst(300, 262, y); f = lerp(f0, fmin, .62)+lift+1.0*np.sin(y*.045+sg)+.8*u*np.sin(y*.03); f = np.maximum(f, np.interp(y, [330, 420, 558], [55, 62, 71])*sst(330, 420, y)); P = P3(f, sg*d, y)
        lu, lv = arcs(P); W = lu[-1].mean(); e = edges(P); tw = willow([(W/2, 8), (W/2+1.5, 90), (W/2-1.5, 180), (W/2+1, 270), (W/2, lv.max()-12)], 9.5, 13.5, 1.6, 131+sg, ang=38); ve = strokes(np.stack([lu, lv], -1), tw)*(e > 3.4); m = rimmask(e, 2.2); wv = np.sin(lu*2.6)*np.sin(lv*2.6); p = sheet(P, 2.4*K, (rim(e, 2.4, 1.2)+1.35*ve+.10*wv)*K, c=P3(0, 0, 370), bone='chest', name='stole'); n = len(p.v)//2; s_ = p.v; g = two(np.maximum(m, ve), 0); base = hexc('#8f8a82'); p.col = lerp(base*np.clip(1+.22*fbm(s_, 30, 4, 7)+.10*two(wv, 0), .5, 1.5)[:, None], PALE*1.02*np.clip(1+.2*fbm(s_, 60, 3, 3), .6, 1.4)[:, None], (g*.92)[:, None]); near = np.clip(two(strokes(np.stack([lu, lv], -1), [(c, np.asarray(w)+1.6) for c, w in tw])-ve, 0), 0, 1); p.col *= (1-.42*near)[:, None]; p.col[n:] *= .5; p.rough = lerp(.72, .42, g); p.metal = .25+.35*g; p.team[:] = 0; p.mat = 'silver'; p.wf = 'stole'; add(p)
'''+s[b:]
r("hands((1., 0.) if hands_ == 'game' else (0., 0.))","hands((0., 1.) if hands_ == 'game' else (0., 0.))")
r("arms=lambda: (arm(1), arm(-1))","arms=lambda: (arm(1), arm(-1), widesleeve(1), widesleeve(-1)), stole=stole")
# both shoulders alike on the new sheet
a=s.index("    L = [([(40, 208)"); b=s.index("    for sg, Q_ in ((-1, R), (1, L)):"); s=s[:a]+"    L = R\n"+s[b:]
# bordered: free function for the twigs
r("tw = strokes(np.stack([lu, lv], -1), list(twigs))*(dm > 1.05) if len(twigs) else 0*lu","tw = twigs(lu, lv, E['u1'], E['v1'])*(dm > 1.05) if callable(twigs) else strokes(np.stack([lu, lv], -1), list(twigs))*(dm > 1.05) if len(twigs) else 0*lu")
# staff instead of bow and arrow
a=s.index("# ------------------------------------------------------------------ bow and arrow"); b=s.index("# ------------------------------------------------------------------\ndef make(")
s=s[:a]+'''# ------------------------------------------------------------------ staff of living white willow
def oval(C, E1, E2, w, h, m=40, **k):
    """closed tube along C with half widths w along E1 and h along E2"""
    m = max(8, int(m*ek.Q)+6); a = np.linspace(0, 2*np.pi, m, endpoint=False); n = len(C); V = C[:, None]+E1[:, None]*(np.asarray(w)[:, None]*np.cos(a))[..., None]+E2[:, None]*(np.asarray(h)[:, None]*np.sin(a))[..., None]; p = Part(V.reshape(-1, 3), grid_f(n, m, False, True, True), (.5,)*3, **k).orient(); p.t = np.repeat(np.linspace(0, 1, n), m); p.a = np.tile(a, n); p.rmax = float(np.max(w)); return p
SG, SB, SL = 440., 612., 865.        # pixels from the foot: grip, begin of the bud, end
def wood(p, seed, s_):
    a = p.a; gr = np.sin(a*7+1.6*np.sin(s_*.05+seed)+fbm(p.v, 14, 3, seed)*3); fi = np.sin(a*17+s_*.03+fbm(p.v, 20, 3, seed+1)*5); push(p, .22*gr+.10*fi); p.col = hexc('#aba398')*np.clip(1+.17*gr+.10*fi+.20*fbm(p.v, 24, 4, seed+2), .4, 1.5)[:, None]; p.rough[:] = .55; p.metal[:] = .06; p.team[:] = 0; p.mat = 'wood'; p.wear(PALE*1.1, .5, 3., .45, .7, 40); p.wf = 'staff'; return p
def staff(at, up, side, bone='itemR'):
    """at = middle of the grip"""
    up = nrm(np.asarray(up, float)); sd = nrm(np.asarray(side, float)-up*(np.asarray(side, float)@up)); fr = np.cross(up, sd); X = lambda s, a, b: at+up*((np.asarray(s, float)-SG)*K)[..., None]+sd*(np.asarray(a, float)*K)[..., None]+fr*(np.asarray(b, float)*K)[..., None]
    n = max(80, int(1100*ek.Q)); s = np.linspace(0, SB+26, n); th = 2*np.pi*(s/235.)+.5*np.sin(s*.016); wob = np.stack([1.3*np.sin(s*.019), 1.1*np.sin(s*.026+1)], 1)*sst(0, 60, np.abs(s-SG))[:, None]; tap = np.interp(s, [0, 25, 200, SG, SB, SB+26], [.30, .55, .85, 1., 1.12, 1.])
    for k in range(3):
        a = th+k*2*np.pi/3; R_ = 2.9*tap; r_ = np.array([4.3, 3.9, 3.5])[k]*tap; add(wood(oval(X(s, wob[:, 0]+R_*np.cos(a), wob[:, 1]+R_*np.sin(a)), np.broadcast_to(sd, (n, 3)), np.broadcast_to(fr, (n, 3)), r_*K, r_*K, 44, bone=bone, name='staff'), 150+k, np.repeat(s, max(8, int(44*ek.Q)+6))))
    for k, (Lk, wmax) in enumerate(((205, 19), (SL-SB, 21), (188, 18), (222, 20))):          # four branches that close like a bud
        m_ = max(50, int(620*ek.Q)); u = np.linspace(0, 1, m_); s = SB-6+u*(Lk+6); q = (s-SB)/200.; a = 2*np.pi*(k/4)+.4+2.7*q; ro = 2.8+34*np.clip(np.sin(np.pi*np.clip(q, 0, 1)**.82), 0, 1)**.95; cu = sst(.72, 1., u)**1.3; ro = ro*(1-.55*cu)+(16 if k == 1 else 6)*cu; er = X(s, np.cos(a), np.sin(a))-X(s, 0*a, 0*a); er = nrm(er); C = X(s, ro*np.cos(a), ro*np.sin(a)); T = nrm(np.gradient(C, axis=0)); et = nrm(np.cross(T, er)); er2 = np.cross(et, T)
        w = 3.6+(wmax-3.6)*np.sin(np.pi*np.clip(u*1.02, 0, 1)**.85)**1.1; w = w*np.sqrt(np.clip((1-u)/.05, 0, 1)).clip(.03); h = np.minimum(w, 3.6+3.6*np.sin(np.pi*u))*np.clip((1-u)/.15, 0, 1).clip(.05)**.4; p = oval(C, et, er2, w*K, h*K, 70, bone=bone, name='staff'); m2 = len(p.a)//m_; wood(p, 160+k, np.repeat(s, m2)); inn = sst(.15, .8, -np.sum((p.normals())*np.repeat(er2, m2, 0), 1))*np.repeat(np.sin(np.pi*np.clip(q, 0, 1)), m2); p.col = lerp(p.col, A(1., .62, .30), (.7*inn)[:, None]); p.glow = .45*inn; add(p)
    for k in range(6):                # slim flames of warm light in the gaps, no ball
        m_ = max(20, int(120*ek.Q)); u = np.linspace(0, 1, m_); q0 = (.20, .42, .30, .55, .36, .50)[k]; s = SB+200*(q0-.13+u*.42); q = (s-SB)/200.; a = 2*np.pi*((k % 4)/4+.125)+.4+2.7*q+(.25 if k > 3 else 0); ro = 34*np.sin(np.pi*np.clip(q, 0, 1)**.82)*(.62 if k < 4 else .25); C = X(s, ro*np.cos(a), ro*np.sin(a)); T = nrm(np.gradient(C, axis=0)); er = nrm(X(s, np.cos(a), np.sin(a))-X(s, 0*a, 0*a)); et = nrm(np.cross(T, er)); w = 7.*np.sin(np.pi*u)**1.2+.15; p = oval(C, et, np.cross(et, T), w*K, w*.55*K, 26, bone=bone, name='light'); p.col[:] = A(1., .74, .42); p.glow = np.ones(len(p.v)); p.rough[:] = .6; p.metal[:] = 0; p.team[:] = 0; p.mat = 'light'; p.wf = 'staff'; add(p)
def gripframe():
    """middle and direction of the shaft in the closed right hand (build pose); the bud points to the thumb"""
    w = m3(WR_)+nrm(m3(WR_)-m3(EL))*.012; ax = nrm(m3(FI)-w); back = nrm(A(0, 1, 0)-ax*ax[1]); fw = np.cross(back, ax); fw = fw if fw[0] > 0 else -fw; k_ = iva_K*.92*1.04; c = w+(ax*47-back*13)*k_; return c*[1, -1, 1], fw*[1, -1, 1]
'''+s[b:]
r("    for k, f in steps.items():\n        if only is None or k in only: f()","    if weapon: steps['staff'] = lambda: staff(*(gripframe() if weapon is True else weapon), (0, 1, 0))\n    for k, f in steps.items():\n        if only is None or k in only: f()")
s=s.replace("def make(q=.5, only=None, hands_='game', head=True, weapon=True)","def make(q=.5, only=None, hands_='game', head=True, weapon=False)")
open('maelis.py','w').write(s)
t=open('sheetview.py').read()
t=t.replace("P = maelis.make(q, None, 'sheet')","P = maelis.make(q, None, 'sheet', weapon=(np.array([0, -1.25, 1.2]), np.array([0, 0, 1.])))")
t=t.replace("Image.open('silentwing-a-2-koenigin.png').convert('RGB').crop((40, 0, 1600, 793))","Image.open('magierin.png').convert('RGB').crop((70, 60, 1820, 724))")
t=t.replace("(int(R*w_), R)); T.append","(int(R*w_), R)); T.append")
open('sheetview.py','w').write(t)
