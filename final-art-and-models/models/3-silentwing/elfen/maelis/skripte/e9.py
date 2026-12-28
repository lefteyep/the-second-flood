s=open('maelis.py').read()
a=s.index("    for k, (Lk, wmax) in enumerate("); b=s.index("    for k in range(6):                # slim flames")
s=s[:a]+'''    prof = lambda q: 34*crv(q, [-.35, -.2, -.05, .08, .22, .36, .55, .75, .95, 1.27], [.09, .10, .20, .52, .88, 1., .90, .66, .40, .10])
    for k, (q1, wmax, tip) in enumerate(((.80, 25, 3.), (1.27, 27, 0.), (.70, 24, 4.), (.90, 26, 2.5))):          # four branches that close like a bud; three end as free points, the long one curls
        m_ = max(60, int(760*ek.Q)); u = np.linspace(0, 1, m_); q = -.33+u*(q1+.33); s = SB+q*200; a = 2*np.pi*(k/4)+.4+2.5*np.clip(q, -.33, .9)+.35*np.sin(q*3+k); ro = prof(q)+tip*sst(.75, 1., u)**1.5*2; cu = sst(.72, 1., u) if k == 1 else 0*u; ox = cu*(9*np.sin(u*9.2-5.2)); oy = -7*cu
        er = nrm(X(s, np.cos(a), np.sin(a))-X(s, 0*a, 0*a)); C = X(s, ro*np.cos(a)+ox, ro*np.sin(a)+oy); T = nrm(np.gradient(C, axis=0)); et = nrm(np.cross(T, er)); er2 = np.cross(et, T)
        w = crv(u, [0, .15, .30, .50, .70, .86, .95, 1.], [4., 5.5, wmax*.62, wmax, wmax*.74, wmax*.36, wmax*.14, .4]); h = np.minimum(w*.8, crv(u, [0, .2, .5, .8, 1.], [4., 5.5, 7.6, 5.4, .4])); p = oval(C, et, er2, w*K, h*K, 110, bone=bone, name='staff'); m2 = len(p.a)//m_; sr = np.repeat(s, m2); x = np.cos(p.a)*np.repeat(w, m2); gr = np.abs(np.sin(x*.62+.8*np.sin(sr*.04+k)+1.5*fbm(p.v, 9, 3, k)))**.6; push(p, (.95*(gr-.6))*np.repeat(np.clip(w/9, 0, 1), m2)); wood(p, 160+k, sr); p.col *= (.62+.45*gr)[:, None]; out = np.sum(p.normals()*np.repeat(er2, m2, 0), 1); inn = sst(.25, .9, -out)*np.repeat(sst(-.05, .15, q)*sst(.95, .6, q), m2); p.col = lerp(p.col, A(.95, .52, .22), (.55*inn)[:, None]); p.glow = .16*inn; add(p)
    for k in range(3):                 # thin tendrils that climb from the shaft over the bud
        m_ = max(50, int(500*ek.Q)); u = np.linspace(0, 1, m_); q = -.75+u*(1.25+.12*k); s = SB+q*200; a = 2*np.pi*k/3+1.1+(3.3+.5*k)*q; ro = np.maximum(prof(q)+6., 8.2)-2.2*sst(.85, 1, u); C = X(s, ro*np.cos(a), ro*np.sin(a)); r_ = np.interp(u, [0, .12, .6, 1], [.4, 1.7, 1.4, .2])*K; p = oval(C, np.broadcast_to(sd, (m_, 3)), np.broadcast_to(fr, (m_, 3)), r_, r_, 18, bone=bone, name='staff'); add(wood(p, 170+k, np.repeat(s, len(p.a)//m_)))
'''+s[b:]
a=s.index("        m_ = max(20, int(120*ek.Q)); u = np.linspace(0, 1, m_); q0 ="); b=s.index("; C = X(s, ro*np.cos(a), ro*np.sin(a)); T = nrm(np.gradient(C, axis=0)); er = nrm(X(s, np.cos(a)", a)
s=s[:a]+"        m_ = max(20, int(120*ek.Q)); u = np.linspace(0, 1, m_); q0 = (.18, .36, .28, .50, .12, .40)[k]; s = SB+200*(q0-.12+u*.34); q = (s-SB)/200.; a = 2*np.pi*((k % 4)/4+.125)+.4+2.5*q+.35*np.sin(q*3+k); ro = prof(q)*(.80 if k < 4 else .3)"+s[b:]
s=s.replace("w = 7.*np.sin(np.pi*u)**1.2+.15","w = 5.*np.sin(np.pi*u)**1.4+.12")
s=s.replace("s = np.linspace(0, SB+26, n)","s = np.linspace(0, SB+8, n)").replace("np.interp(s, [0, 25, 200, SG, SB, SB+26], [.30, .55, .85, 1., 1.12, 1.])","np.interp(s, [0, 25, 200, SG, SB-60, SB+8], [.30, .55, .85, 1., 1.05, .5])")
s=s.replace("HAIR = hexc('#b4a890')","HAIR = hexc('#b3a995')")
open('maelis.py','w').write(s)
open('stab.py','w').write('''import maelis, ek, bpy, rend, numpy as np, sys
from PIL import Image
ek.Q=.5; maelis.parts.clear(); maelis.staff(np.array([0,0,1.2]),(0,0,1),(0,1,0)); bpy.ops.wm.read_factory_settings(use_empty=True); rend.build(maelis.parts); rend.studio(.17); T=[]
for i,(y,z,h,w) in enumerate(((0,1.18,2.5,130),(0,2.02,.9,400),(120,2.02,.9,400),(0,1.2,.5,250))): f=f'/tmp/t_{i}.jpg'; rend.shot(f,y,z,h,1,(w,900)); T.append(Image.open(f).copy())
X=Image.new('RGB',(sum(t.width for t in T),900)); x=0
for t in T: X.paste(t,(x,0)); x+=t.width
X.save('d.jpg',quality=92)
''')
