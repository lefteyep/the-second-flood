s=open('maelis.py').read()
def r(a,b):
    global s
    assert a in s,a[:70]; s=s.replace(a,b)
r("hexc('#a9a69e')","hexc('#8b8a83')")
r("def velvet(p, seed=0, thread=None, dark=1., team=1.):","def velvet(p, seed=0, thread=None, dark=1., team=1., fold=None):")
r("push(p, .07*fbm(s, 220, 2, seed)+.07*her+.25*(crush-.5)); p.col = GREEN*dark*np.clip(.48+.80*crush+.50*nap+.20*her, .25, 2)[:, None]","pile = fbm(s*A(1, 1, .16), 75, 3, seed+8); push(p, .16*fbm(s, 220, 2, seed)+.05*her+.16*pile+.55*(crush-.5)); fo = np.zeros(len(s)) if fold is None else np.clip(fold, -1, 1); p.col = GREEN*dark*np.clip((.42+.72*crush+.45*nap+.12*her+.65*pile)*(1+.55*fo), .16, 2.6)[:, None]")
r("relief=None, per=15., hem=None):","relief=None, per=15., hem=None, fold=None):"); r("velvet(p, seed, two(g, 0), dark)\n","velvet(p, seed, two(g, 0), dark, 1., None if fold is None else two(fold, 0))\n")
r("H = .95*b+1.25*tw+.35*inside","H = .50*b+.70*tw+.18*inside"); r("(.95*T+1.2*tw+.3*band)","(.50*T+.70*tw+.18*band)"); r("vh = 10.; S = vine(max(lu.max(), lv.max())+4, vh, per, seed); r = 2.0;","bw = bw*.88; hem = hem*.88; vh = 10.; S = [(c_, np.asarray(w_)*.80) for c_, w_ in vine(max(lu.max(), lv.max())+4, vh, per, seed)]; r = 1.5;")
r("S = vine(700, vh, 19, 5); r = 1.9;","S = [(c_, np.asarray(w_)*.80) for c_, w_ in vine(700, vh, 19, 5)]; r = 1.5;")
# cape folds uneven
r("cs = -.93+np.cumsum(rg.uniform(.075, .125, 19))","cs = -.93+np.cumsum(rg.choice([.055, .075, .10, .14, .175], 24, p=[.25, .25, .2, .18, .12]))")
r("a2 = rg.uniform(6.2, 12.); w = rg.uniform(.026, .040); start = rg.choice([190, 250, 330])","a2 = rg.choice([3., 5.5, 9., 14.])*rg.uniform(.85, 1.15); w = rg.uniform(.018, .028)*(a2/6)**.45; start = rg.choice([190, 230, 300, 400, 480])")
r("c2 = c+rg.uniform(-.010, .010)*np.sin(y*.012+c*20)","c2 = c+rg.uniform(-.030, .030)*np.sin(y*.009+c*20)")
r("velvet(p, 100, two(g, 0), 1.)","velvet(p, 100, two(g, 0), 1., 1., two(F1/8., 0))")
# sleeves
r("; P = P+N*((F1+F2)*K)[..., None]","; F3 = (1.5*np.sin(q*2*np.pi*21+2.*np.sin(v*6)+3*np.sin(q*9))*sst(.2, .6, v)+2.2*(1-np.abs(np.sin(z*.13+2.*np.sin(q*4+1)+v)))**5*sst(.95, .5, v)*sst(.10, .3, v))*sst(.02, .2, low); F2 = F2+F3; P = P+N*((F1+F2)*K)[..., None]")
r("P3(-8, sg*125, 420), None, 14.)","P3(-8, sg*125, 420), None, 14., fold=(F1+F2)/8.)")
# shoulders: three or four flat close layers
a=s.index("        for i, (m, W, dr, arm) in enumerate(Q_):"); b=s.index("# ------------------------------------------------------------------ arms",a)
s=s[:a]+'''        for i, (m, W, dr, arm) in enumerate(Q_):
            t = 1.-.03*(len(Q_)-1-i); c_ = np.asarray(m, float)
            if i == 1: continue
            c_ = c_[0]+(c_-c_[0])*A(.80, .84)
            if i == 4: add(petal(c_, W, dr, sg, 40+i, None, t, arm, nv=4)); continue
            for j, (yw, sk, k_) in enumerate(((.60, 5., .93), (-.60, 5., .93), (0., 0., 1.))):      # three broad flat leaves lie close round the shoulder in every layer
                q_ = c_.copy(); q_[1:] = c_[0]+(c_[1:]-c_[0])*k_; add(petal(q_, (W[0]*.72, W[1]*.72), dr*.85, sg, 40+i*7, None, t*(.97+.02*j), arm, nv=5, th=1.9, yaw=yw+(.10 if i % 2 else -.04), sink=sk-1.*j))
'''+s[b:]
# bud
r("prof = lambda q: 34*crv","prof = lambda q: 27.5*crv"); r("ro = prof(q)*.80;","ro = prof(q)*.42;"); r("w = 5.*np.sin(np.pi*u)**1.4+.12","w = 4.6*np.sin(np.pi*u)**1.2+.12"); r("w*K, w*.55*K, 26","w*K, w*.9*K, 26")
r("((.86, 13., 4., 0), (1.30, 14.5, 0., 1), (.74, 12., 5., 0), (1.02, 13.5, 2., -.6), (.80, 12.5, 5., 0), (.94, 13., 3., 0))","((.90, 13., 1.5, 0), (1.30, 14., 0., 1), (.78, 12., 2., 0), (1.08, 13., 1., -.6), (.84, 12.5, 2., 0), (.98, 13., 1.5, 0))")
# crown lower and finer
r("(0., 57, 24, 0., 6), (.78, 43, 18, 4., 4), (-.78, 43, 18, 4., 4), (1.5, 37, 15, 6., 4), (-1.5, 37, 15, 6., 4)","(0., 50, 21, 0., 6), (.78, 38, 16, 3., 4), (-.78, 38, 16, 3., 4), (1.5, 31, 13, 4., 4), (-1.5, 31, 13, 4., 4)"); r("[2.5*K, 2.0*K, 1.6*K, 1.2*K, .8*K]","[2.0*K, 1.6*K, 1.3*K, 1.0*K, .6*K]"); r("[2.9*K, 3.8*K, 2.3*K]","[2.3*K, 2.9*K, 1.9*K]"); r("def bandline(a, out=.014):","def bandline(a, out=.0115):"); r("p = tube(c, 1.7*K, 900, 16, name='crown'","p = tube(c, 1.45*K, 900, 16, name='crown'")
open('maelis.py','w').write(s)
