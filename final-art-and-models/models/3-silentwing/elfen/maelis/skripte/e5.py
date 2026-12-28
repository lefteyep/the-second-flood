s=open('maelis.py').read()
def r(a,b):
    global s; assert s.count(a)>=1,a; s=s.replace(a,b)
r("[21, 20, 17.5, 15.5, 15.]","[18.5, 17.5, 15.3, 13.8, 13.4]"); r("[18.5, 18., 17.4, 15., 12.2, 11.2, 12.2]","[16.2, 15.9, 15.2, 13., 10.6, 9.9, 10.8]")
r("TW = [ 24,  27,  34,  44,  46,  46,  45, 42.5, 39,  36,  36,  40,","TW = [ 24,  27,  34,  44,  46,  46,  44.5, 41, 36.5, 33.5, 34,  38.5,"); r("SK_W = [ 38, 43,","SK_W = [ 35.5, 41.5,")
# right shoulder: broader leaves whose front face shows
r("(24, 25), 21, .74)","(29, 26), 27, .74)"); r("(27, 28), 21, .60)","(32, 29), 27, .60)"); r("(28, 29), 20, .46)","(33, 30), 25, .46)"); r("(27, 28), 19, .32)","(31, 29), 23, .32)")
# borders
r("bw = None","bw = None") if "bw = None" in s else None
r("('u0', 'u1', 'v1'), 11.5,","('u0', 'u1', 'v1'), 13.5,"); r("CEN, None, 16.)","CEN, None, 19., hem=20.)") if "CEN, None, 16.)" in s else None
r("def bordered(P, sides, bw, seed, twigs=(), dark=1., bone='hips', name='coat', th=2.2, c=None, relief=None, hem=None, per=15.):","def bordered(P, sides, bw, seed, twigs=(), dark=1., bone='hips', name='coat', th=2.2, c=None, relief=None, per=15., hem=None):")
r(", None, 14.); p.wf = 'coat'",", None, 19., 18.); p.wf = 'coat'"); r("('u0', 'v1'), 10.5, 77","('u0', 'v1'), 12.5, 77"); r("taper(16, .6, .42)","taper(16, .8, .55)"); r("2*np.pi*x/per)], 1), .62)]","2*np.pi*x/per)], 1), .85)]"); r("h*.42, .95, .3*sg)","h*.42, 1.2, .3*sg)")
r("strip(e-st, 10.5, lv, eb > 12); strip(e, 10.5, lv, np.ones(q.shape, bool)); strip(eb, 14., lu, (e > 10.5) | (eb < e*14/10.5))","strip(e-st, 13.5, lv, eb > 16); strip(e, 12.5, lv, np.ones(q.shape, bool)); strip(eb, 20., lu, (e > 12.5) | (eb < e*20/12.5))"); r("[28, 32, 52, 80]","[30, 38, 62, 98]"); r("S = vine(700, vh, 14.5, 5)","S = vine(700, vh, 19, 5)"); r("(15+k*0+x0, 30), (17+x0, 180), (22+x0, 330), (24+x0, 500)","(17+x0, 30), (20+x0, 180), (30+x0, 330), (38+x0, 500)")
# twigs
r("8.8, 15.5, 1.25","10.6, 17.5, 1.45"); r("8.8, 13.5, 1.15","10.6, 15., 1.3")
# scales
r("off = -2.2+2.7*b","off = -2.2+4.0*b"); r("sh = (.55+.45*sst(.25, .7, b))","sh = (.30+.75*sst(.22, .72, b))"); r("SCALE_*1.08*","SCALE_*1.2*"); r("hw = 5.0*np.sqrt(np.clip(1-np.clip((b-.42)/.58, 0, 1)**2.1","hw = 5.1*np.sqrt(np.clip(1-np.clip((b-.36)/.64, 0, 1)**2.0")
# legs closer
r("d=[31, 29, 28, 30, 34, 38, 44.5, 50.5, 53, 54.5]","d=[31, 28, 25, 24.5, 26.5, 30, 38, 47, 52, 54.5]")
# crown
r("((0., 57, 16, 0., 7)","((0., 57, 24, 0., 6)"); r("43, 12, 4., 5)","43, 18, 4., 4)"); r("37, 9, 6., 5)","37, 15, 6., 4)"); r("dr = nrm(T[i]*1.0+sd*q*.62)","dr = nrm(T[i]*1.0+sd*q*.85)")
# waves
r("wl = rg.uniform(6.4, 9.2)","wl = rg.uniform(5.2, 6.8)"); r("s*L/7.5+ph","s*L/5.8+ph")
# belts
r("((312., -7., 6.6, 5.4, 82), (324., 13.5, 7.2, 8.6, 83))","((313., -10., 6.2, 5.2, 82), (327., 20., 7.6, 8.8, 83))"); r("*(1 if j == 0 else 0)","*0"); r("(-9 if j else -3)*(1-np.cos(t))/2","(-12 if j else -4)*(1-np.cos(t))/2")
open('maelis.py','w').write(s)
t=open('rigm.py').read(); t=t.replace("P(4, 34*y, 571)","P(4, 26*y, 571)"); open('rigm.py','w').write(t)
