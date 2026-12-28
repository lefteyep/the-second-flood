import re
s=open('maelis.py').read()
def r(a,b):
    global s; assert s.count(a)>=1,a; s=s.replace(a,b)
a=s.index("        S += leafveins("); b=s.index("        ve = strokes(X, S); H = bust")
s=s[:a]+"""        if back: S += leafveins(214, 296, 6, lambda f: (lerp(26, 37, min(1, f*1.6)), lerp(270, 193, f**.85)), None, w=.95)
        else:
            L_ = [([(0, 214), (12.6, 201), (22, 192), (30, 186)], 1.25), ([(0, 221), (12, 208), (23, 199), (36, 194)], .9), ([(1, 240), (5, 231), (14, 217), (24, 210), (38, 206)], .9), ([(1, 278), (6, 264), (15, 245), (24, 232), (34, 224), (44, 221)], 1.), ([(1, 291), (9, 279), (19, 264), (30, 253), (42, 247)], .95), ([(15, 245), (20, 246), (26, 241), (29, 234)], .6), ([(1, 254), (6, 246), (8, 238), (13, 233)], .6), ([(36, 212), (24, 222), (18.5, 234), (19, 248), (27, 259), (37, 264)], .8), ([(19, 264), (23, 268), (30, 268), (36, 272)], .65), ([(9, 279), (15, 281), (23, 276), (30, 277)], .65), ([(6, 264), (12, 262), (17, 256)], .5)]
            for sg in (1, -1):
                for c, w in L_: c = spl2([(sg*d_, y_) for d_, y_ in c]); S.append((c, taper(len(c), w*1.1, w*.6)))
"""+s[b:]
r("H1, I1 = scales(a/(2*np.pi)*17, l*L/6.0, 6)","H1, I1 = scales(a/(2*np.pi)*21, l*L/4.9, 6)"); r("8, .85); p.wf = 'arm'","8, .78); p.wf = 'arm'")
# petals: long veins that run with the leaf
a=s.index("    for j in range(nv):\n        a = L*(.10"); b=s.index("    ve = strokes(X, S)*sst(1.6, 3., e); near")
s=s[:a]+"""    for j in range(nv):
        a = L*(.02+.60*j/nv); k = .35+.16*(j % 3)
        for q in (1, -1): b_ = a+(.05*L if q > 0 else 0); cc = spl2([(0, b_), (q*W[0]*k*.45, b_+L*.10), (q*W[0]*k*.95, b_+L*.24), (q*W[0]*k*1.1, min(b_+L*.42, L*.97))]); S.append((cc, taper(len(cc), .85, .35)))
"""+s[b:]
r(", tipup=2. if i == 4 else 0","")
r("([(35, 181), (50, 175), (64, 172), (76, 170.5), (86, 168)], (17, 18), 13, .16)","([(33, 182), (48, 175), (62, 171), (76, 170), (90, 172)], (19, 20), 12, .16)")
# braid
r("c = C+Y*(W*.60*np.sin(ph)*K)[:, None]+X*(W*.34*np.sin(2*ph)*K)[:, None]; r = W*.52*K","c = C+X*(W*.56*np.sin(ph)*K)[:, None]+Y*(W*.36*np.sin(2*ph)*K)[:, None]; r = W*.60*K")
r("per = 21.","per = 40."); r("620, 26, flat=.80, raw=False","700, 48, flat=.80, raw=False")
r("st = np.sin(a*5+seed)+.6*np.sin(a*9+seed*2.1+t*6)+.4*np.sin(a*17+seed+t*11); push(p, .16*st*(p.rmax/K/3.)); p.col = HAIR*tone*np.clip(1+.16*st","st = .8*np.sin(a*4+seed+t*3)+.6*np.sin(a*7+seed*2.1+t*6)+.5*np.sin(a*12+seed+t*9); push(p, .27*st*np.minimum(p.rmax/K/2.4, 1.6)); p.col = HAIR*tone*np.clip(1+.20*st")
r("190, 12, flat=1.35","190, 22, flat=1.35"); r("330, 16, flat=.62","300, 24, flat=.62")
# neck opening, yoke
r("y = lerp(168., 268., v)","y = lerp(200., 268., v)") if "y = lerp(168., 268., v)" in s else r("lerp(168., 268., v)","lerp(200., 268., v)")
r("vine(L, 11., 13., 3)","vine(L, 11., 21., 3)")
r("for k in range(7):\n        y0 = FL*(.90-.115*k)","for k in range(5):\n        y0 = FL*(.90-.155*k)")
r("for k in range(17):\n        y0 = 716-k*18.","for k in range(11):\n        y0 = 718-k*28.")
r("(q*5, y0-11), (q*14, y0-21), (q*25, y0-26), (q*36, y0-25), (q*47, y0-19)","(q*5, y0-17), (q*13, y0-33), (q*24, y0-43), (q*36, y0-46), (q*48, y0-41)")
open('maelis.py','w').write(s)
