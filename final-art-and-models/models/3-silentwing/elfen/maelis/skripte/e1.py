s=open('maelis.py').read()
def r(a,b,n=1):
    global s; assert s.count(a)>=1,a; s=s.replace(a,b)
r("[.62, .84, 1., .90, .56, .25, .0])","[.62, .84, 1., .90, .56, .25, .0]).clip(0)")
r("t, v = grid(500, 420, .30, 2*np.pi-.30); y = lerp(330., 694., v); P = skirt(t, y,","q, v = grid(500, 420, 0, 1); y = lerp(330., 694., v); a_ = ang(np.interp(y, [330, 500, 694], [30, 62, 80]), y); t = lerp(a_, 2*np.pi-a_, q); P = skirt(t, y,")
r("GOLD = hexc('#a8937a')","GOLD = hexc('#b9a88f')"); r("SILVER = hexc('#96938f')","SILVER = hexc('#aba7a2')"); r("GRIME = hexc('#3a3632')","GRIME = hexc('#56504a')"); r("GREEN = hexc('#22372d')","GREEN = hexc('#29433a')"); r("HAIR = hexc('#a69a88')","HAIR = hexc('#a89d8f')"); r("SCALE_ = hexc('#8e8d8c')","SCALE_ = hexc('#a19e9b')")
r("p.metal[:] = .72; p.team[:] = 0; p.mat = 'silver'","p.metal[:] = .55; p.team[:] = 0; p.mat = 'silver'"); r("p.metal = lerp(p.metal, .8, g[:, 0])","p.metal = lerp(p.metal, .6, g[:, 0])"); r("p.metal[:] = .72; p.team[:] = 0; p.mat = 'scale'","p.metal[:] = .55; p.team[:] = 0; p.mat = 'scale'")
# twigs: slimmer leaves that stand away from the stem
r("7.2, 14.5, 1.75, 31+sg, ang=27","8.8, 15.5, 1.25, 31+sg, ang=36"); r("7.2, 12.5, 1.55, 33+sg, ang=27","8.8, 13.5, 1.15, 33+sg, ang=36"); r("7.4, 13, 1.6, 41, ang=27","9, 14, 1.2, 41, ang=36"); r("7.6, 14, 1.7, 61+i, ang=27","9, 14.5, 1.2, 61+i, ang=36"); r("6.6, 12, 1.5, 51+sg","8, 12.5, 1.1, 51+sg"); r("6.6, 12, 1.5, 53+sg","8, 12.5, 1.1, 53+sg"); 
# cape
r("[36, 40, 50, 62]","[28, 32, 52, 80]")
a=s.index("    rg = np.random.default_rng(12); cs ="); b=s.index("    F1 = F1*(.18+.82*grow)")
s=s[:a]+"""    rg = np.random.default_rng(12); cs = -.93+np.cumsum(rg.uniform(.075, .125, 19)); cs = cs[cs < .93]
    for c in cs:            # soft tubes of cloth, some running the whole length, some starting lower
        a2 = rg.uniform(3.2, 6.6); w = rg.uniform(.026, .040); start = rg.choice([190, 250, 330]); c2 = c+rg.uniform(-.010, .010)*np.sin(y*.012+c*20); z = (q-c2)/(w*lerp(.75, 1.15, grow)); F1 = F1+a2*(np.exp(-z*z)-.42*np.exp(-((z-1.7)/.62)**2)-.30*np.exp(-((z+1.7)/.7)**2))*lerp(.25, 1., sst(start, start+190, y))
"""+s[b:]
r("F1 = F1*(.18+.82*grow)*sst(0, .05, s+.01)","F1 = F1*sst(-.02, .06, 1-np.abs(q))")
# loose braid ends and back hair: more and thinner locks
r("for j in range(26):","for j in range(48):"); r("wd = rg.uniform(1.5, 2.9)\n","wd = rg.uniform(.9, 1.9)\n"); r("amp = 3.1*sst(0, .3, s)","amp = 3.4*sst(0, .3, s)")
r("n = 84","n = 165"); r("wd = rg.uniform(3.0, 4.8)*","wd = rg.uniform(1.6, 3.3)*"); r("wl = 8.2+1.2*rg.random(); ph = rg.uniform(-.7, .7)+b*5","wl = 7.0+.9*rg.random(); ph = rg.uniform(-.9, .9)+b*6"); r("[.3, 1.3, 3.0, 3.6]","[.4, 2.0, 4.0, 4.6]")
open('maelis.py','w').write(s)
t=open('show.py').read()
t=t.replace("bpy.context.scene.view_settings.exposure=0\n","").replace("T.append(Image.open(f))","T.append(Image.open(f).copy())")
open('show.py','w').write(t)
