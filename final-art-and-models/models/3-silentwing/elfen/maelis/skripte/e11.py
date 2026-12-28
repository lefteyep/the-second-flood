s=open('maelis.py').read()
def r(a,b,n=1):
    global s
    assert s.count(a)>=1,a[:60]; s=s.replace(a,b)
r("hexc('#aba7a2')","hexc('#a8a9aa')"); r("hexc('#b9ad9c')","hexc('#b2b0aa')"); r("hexc('#b9a88f')","hexc('#b6b1a6')"); r("hexc('#aa9f90')","hexc('#a9a69e')"); r("hexc('#29433a')","hexc('#2b3f36')"); r("hexc('#b3a995')","hexc('#b9a896')")
# bud
a=s.index("    for k, (q1, wmax, tip) in enumerate("); b=s.index("        er = nrm(X(s, np.cos(a), np.sin(a))-X(s, 0*a, 0*a)); C = X(s, ro*np.cos(a)+ox",a)
s=s[:a]+'''    B_ = ((.86, 13., 4., 0), (1.30, 14.5, 0., 1), (.74, 12., 5., 0), (1.02, 13.5, 2., -.6), (.80, 12.5, 5., 0), (.94, 13., 3., 0))
    for k, (q1, wmax, tip, curl) in enumerate(B_):          # living branches that close like a bud, with narrow gaps between them; the ends stay free
        m_ = max(60, int(760*ek.Q)); u = np.linspace(0, 1, m_); q = -.33+u*(q1+.33); s = SB+q*200; a = 2*np.pi*(k/6)+.4+2.7*np.clip(q, -.33, 1.0)+.30*np.sin(q*4+k*1.7); ro = prof(q)*(1+.05*np.sin(q*7+k*2))+tip*sst(.75, 1., u)**1.5*2; cu = sst(.70, 1., u)*curl; ox = cu*(9*np.sin(u*9.2-5.2)); oy = -7*cu
'''+s[b:]
r("[4., 5.5, wmax*.58, wmax*.90, wmax*.68, wmax*.34, wmax*.14, .4]","[4., 5., wmax*.62, wmax, wmax*.74, wmax*.44, wmax*.22, .4]"); r("[4., 5.5, 7.6, 5.4, .4]","[4., 5., 7.8, 5.6, .4]")
r("a = 2*np.pi*((k % 4)/4+.125)+.4+3.3*q+.35*np.sin(q*3+k)","a = 2*np.pi*((k+.5)/6)+.4+2.7*q+.30*np.sin(q*4+k*1.7)"); r("ro = prof(q)*(.80 if k < 4 else .3)","ro = prof(q)*.80")
# shoulder leaves
r("nv=5, th=2.7, tipup=0.):","nv=5, th=2.7, tipup=0., yaw=0., sink=0.):")
r("P = P3(xc+x+back, sg*d, y); lu, lv = arcs(P); e = edges(P); L = l[-1]","xx = xc+x+back; dd = d-46; ca, sa = math.cos(yaw), math.sin(yaw); xx, dd = (xx+6)*ca+dd*sa-6, dd*ca-(xx+6)*sa; y = y+sink*(1-.5*s); P = P3(xx, sg*(dd+46), y); lu, lv = arcs(P); e = edges(P); L = l[-1]")
r("            add(petal(m, W, dr, sg,","            add(petal(m, W, dr, sg,") if False else None
a=s.index("        for i, (m, W, dr, arm) in enumerate(Q_):"); b=s.index("# ------------------------------------------------------------------ arms",a)
s=s[:a]+'''        for i, (m, W, dr, arm) in enumerate(Q_):
            t = 1.-.03*(len(Q_)-1-i); c_ = np.asarray(m, float)
            if i == 4: add(petal(m, W, dr, sg, 40+i, None, t, arm, nv=4)); continue
            for j, (yw, sk, k_) in enumerate(((.78, 6., .90), (-.78, 6., .90), (.40, 3., .97), (-.40, 3., .97), (0., 0., 1.))):      # five narrow pointed leaves fan out round the shoulder in every row
                yw = yw+(.13 if i % 2 else -.05)*(1 if j else 1); q_ = c_.copy(); q_[1:] = c_[0]+(c_[1:]-c_[0])*k_; add(petal(q_, (W[0]*.50, W[1]*.50), dr*.42, sg, 40+i*7+j, None, t*(.96+.03*(j % 3)), arm, nv=4, th=2.2, yaw=yw, sink=sk-.8*j))
'''+s[b:]
# sleeve
r("4.2*(1-np.abs(np.sin(z*.062","1.7*(1-np.abs(np.sin(z*.045"); r("+2.4*(1-np.abs(np.sin(z*.105","+.7*(1-np.abs(np.sin(z*.085"); r("F1 = 5.2*np.sin(q*2*np.pi*7+1.2*np.sin(v*5))*sst(.25, .95, v)","F1 = 7.*np.sin(q*2*np.pi*6.5+1.0*np.sin(v*4)+.8*np.sin(q*17))*sst(.12, .8, v)")
# buckle tongue away
a=s.index("            p = tube(f(np.linspace(-12.5, 9.5, 9)"); b=s.index("\n",a); s=s[:a]+s[b+1:]
# hair
r("wl = rg.uniform(5.2, 6.8); ph = rg.uniform(-1.5, 1.5)+3*np.sin(b*5)+lay*2.1; amp = np.interp(y, [90, 130, 180, 430], [.3, 1.8, 3.6, 4.4])","wl = 8.6+.5*np.sin(b*7+lay); ph = rg.uniform(-.55, .55)+1.5*np.sin(b*3.1+.6)+lay*1.3; amp = np.interp(y, [90, 130, 180, 430], [.3, 2.4, 5., 6.2])*rg.uniform(.75, 1.15)")
r("wd = rg.uniform(2.0, 4.4)*(1 if lay else 1.05)","wd = rg.uniform(3.0, 5.6)")
r("wl = 7.0+.9*rg.random(); ph = rg.uniform(-3, 3)","wl = 8.8+.6*rg.random(); ph = 1.5*np.sin(b*3.1+.6)+rg.uniform(-.8, .8)")
open('maelis.py','w').write(s)
