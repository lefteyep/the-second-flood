import sys, pickle, time
from bau import *; import kopf
S = Sheet(.003, 320, 718); K = S.k
NAMES = 'root hips spine chest head jaw sailA sailB flapL flapR armL foreL pawL bladeL thighL shinL hockL armR foreR pawR bladeR thighR shinR hockR neck1 neck2 toesFL toesFR toesHL toesHR tail1 tail2 earL earR mouth'.split()
def body():
    P = []
    def A(rows, j, k=16, flat=(1, 1, 1)): a = np.array(rows, float); P.append(Part(S(a[:, [0, 1, 3]]), a[:, 2]*K, j, flat, k*K)); return P[-1]
    # rows u v r y
    A([(228, 412, 104, 0), (292, 416, 114, 0), (360, 422, 104, 0)], ['chest', 'chest', 'spine'], 20, (1, .74, 1)); A([(360, 416, 98, 0), (440, 408, 70, 0), (505, 415, 62, 0), (545, 432, 54, 0)], ['spine', 'spine', 'hips', 'hips'], 20, (1, .92, 1))
    A([(245, 388, 86, 0), (190, 368, 74, 0), (142, 362, 58, 0)], ['chest', 'neck1', 'neck2'], 20, (1, .92, 1))
    A([(262, 328, 40, 30), (300, 320, 36, 34)], 'bladeL', 24)                                  # withers
    A([(306, 345, 44, 56), (262, 410, 56, 68), (228, 468, 50, 78)], ['bladeL', 'bladeL', 'armL'], 18); A([(332, 400, 44, 58), (322, 470, 46, 76), (304, 522, 38, 86)], ['bladeL', 'armL', 'armL'], 16)
    A([(226, 470, 46, 80), (268, 505, 42, 87), (300, 526, 37, 90)], ['armL', 'armL', 'foreL'], 14); A([(298, 524, 35, 90), (274, 572, 26, 89), (242, 640, 19, 88)], ['foreL', 'foreL', 'foreL'], 12); A([(312, 538, 18, 90), (292, 590, 14, 91), (256, 640, 13, 91)], ['foreL'], 10) if 0 else None
    A([(242, 640, 19, 88), (226, 676, 21, 88), (212, 692, 20, 88)], ['pawL', 'pawL', 'toesFL'], 9, (1, 1.12, 1))
    A([(518, 420, 60, 42), (508, 468, 56, 62), (482, 538, 38, 79)], ['hips', 'thighL', 'thighL'], 18, (1, .85, 1)); A([(556, 446, 44, 44), (540, 510, 40, 66), (512, 565, 28, 80)], ['hips', 'thighL', 'thighL'], 16); A([(476, 538, 38, 82), (512, 580, 28, 88), (552, 612, 18, 90)], ['shinL'], 12) if 0 else None
    A([(476, 538, 35, 82), (512, 580, 26, 88), (552, 612, 18, 90)], ['shinL', 'shinL', 'shinL'], 12); A([(560, 606, 17, 90), (540, 648, 17, 90), (524, 678, 20, 90)], ['hockL', 'hockL', 'hockL'], 9)
    for x0, j in ((212, 'toesFL'), (516, 'toesHL')):
        y0 = 88 if x0 < 300 else 90
        A([(x0+6, 694, 18, y0), (x0-14, 700, 14, y0)], j, 8, (1, 1.4, .9))
        for i, (dy, fx) in enumerate(((-30, 10), (-10, 0), (10, 0), (30, 10))): q = y0+dy; A([(x0-6+fx, 690, 13, y0+dy*.8), (x0-24+fx, 691, 12, q), (x0-37+fx, 704, 11.2, q*1.0+dy*.06)], j, 4.5)
    A([(548, 412, 24, 0), (590, 428, 30, 0), (632, 472, 38, 0), (664, 532, 37, 0), (682, 592, 22, 0), (690, 628, 6, 0)], ['tail1', 'tail1', 'tail2', 'tail2', 'tail2', 'tail2'], 14)
    return P
def claws(x0, y0, j):
    o = []
    for dy, fx in ((-30, 10), (-10, 0), (10, 0), (30, 10)):
        y = y0+dy*1.06; C = curve(S([(x0-41+fx, 699, y), (x0-49+fx, 701, y), (x0-55+fx, 709, y), (x0-56+fx, 716, y)]), 16); t = np.linspace(0, 1, 16); r = 7.*K*np.maximum(1-t**1.7, .04); v, f = tube(C, np.stack([r*.72, r], 1), 14); c = np.array([.10, .075, .06])*(1+1.6*np.repeat(t, 14)[:, None]**2); o.append(M(v, f, np.r_[c, [[.1, .08, .06], [.3, .24, .18]]], .3, kind='claw').rigid(NAMES.index(j)))
    return o
# u v y  du dv dy  len lift  r g b : where the coat points, how long it is
G = [(112.0, 330.0, 0.0, 1.0, -0.25, 0.0, 12.0, 0.15, 0.855, 0.487, 0.233),
 (80.0, 352.0, 8.0, 1.0, -0.45, 0.1, 9.0, 0.12, 0.953, 0.572, 0.284),
 (45.0, 398.0, 0.0, 1.0, -0.5, 0.0, 3.0, 0.072, 0.904, 0.578, 0.334),
 (62.0, 412.0, 18.0, 1.0, -0.1, 0.2, 6.0, 0.15, 1.0, 0.722, 0.461),
 (95.0, 400.0, 30.0, 1.0, 0.15, 0.3, 15.0, 0.22, 1.0, 0.722, 0.463),
 (125.0, 385.0, 45.0, 1.0, 0.3, 0.4, 46.0, 0.55, 1.0, 0.675, 0.397),
 (140.0, 430.0, 35.0, 0.9, 0.8, 0.4, 50.0, 0.5, 0.928, 0.59, 0.334),
 (80.0, 440.0, 10.0, 0.8, 0.5, 0.0, 12.0, 0.2, 1.0, 0.717, 0.472),
 (150.0, 340.0, 40.0, 1.0, 0.0, 0.45, 72, 1.0, 0.953, 0.559, 0.271),
 (170.0, 300.0, 0.0, 1.0, -0.42, 0.0, 52, .8, 0.977, 0.569, 0.259),
 (215.0, 290.0, 0.0, 1.0, -0.3, 0.0, 54, .75, 0.928, 0.507, 0.221),
 (270.0, 300.0, 0.0, 1.0, -0.05, 0.0, 54, .75, 0.806, 0.412, 0.182),
 (205.0, 350.0, 60.0, 1.0, 0.25, 0.35, 74, .8, 0.953, 0.559, 0.271),
 (200.0, 430.0, 55.0, 0.8, 0.7, 0.1, 40.0, 0.3, 0.928, 0.548, 0.284),
 (160.0, 470.0, 0.0, 0.5, 1.0, 0.0, 40.0, 0.28, 0.953, 0.614, 0.36),
 (330.0, 310.0, 0.0, 1.0, 0.05, 0.0, 26.0, 0.28, 0.66, 0.346, 0.155),
 (420.0, 338.0, 0.0, 1.0, 0.1, 0.0, 24.0, 0.25, 0.623, 0.322, 0.142),
 (500.0, 362.0, 0.0, 1.0, 0.25, 0.0, 24.0, 0.25, 0.636, 0.334, 0.142),
 (300.0, 400.0, 90.0, 0.7, 0.8, 0.0, 30.0, 0.24, 0.855, 0.502, 0.258),
 (240.0, 480.0, 110.0, 0.5, 1.0, 0.0, 28.0, 0.22, 0.928, 0.562, 0.297),
 (330.0, 500.0, 100.0, 0.7, 1.0, 0.0, 32.0, 0.28, 0.831, 0.491, 0.258),
 (390.0, 420.0, 80.0, 1.0, 0.4, 0.0, 22.0, 0.22, 0.684, 0.369, 0.168),
 (400.0, 500.0, 50.0, 0.9, 0.4, 0.0, 20.0, 0.28, 0.855, 0.557, 0.322),
 (330.0, 520.0, 0.0, 0.8, 0.6, 0.0, 30.0, 0.25, 0.806, 0.521, 0.309),
 (460.0, 470.0, 70.0, 0.7, 0.9, 0.0, 28.0, 0.22, 0.831, 0.491, 0.246),
 (520.0, 430.0, 85.0, 0.6, 1.0, 0.0, 26.0, 0.2, 0.806, 0.451, 0.207),
 (560.0, 470.0, 70.0, 0.5, 1.0, 0.0, 34.0, 0.28, 0.782, 0.428, 0.194),
 (500.0, 530.0, 110.0, 0.5, 1.0, 0.0, 24.0, 0.2, 0.928, 0.561, 0.284),
 (535.0, 585.0, 100.0, 0.6, 1.0, 0.0, 17.0, 0.2, 0.953, 0.614, 0.347),
 (562.0, 612.0, 90.0, 0.3, 1.0, 0.0, 14.0, 0.2, 0.953, 0.627, 0.372),
 (530.0, 670.0, 105.0, 0.0, 1.0, 0.0, 15.0, 0.25, 1.0, 0.704, 0.45),
 (495.0, 695.0, 95.0, -0.8, 0.5, 0.0, 7.0, 0.12, 1.0, 0.697, 0.449),
 (290.0, 560.0, 110.0, 0.5, 1.0, 0.0, 22.0, 0.22, 0.977, 0.625, 0.347),
 (318.0, 560.0, 90.0, 0.7, 1.0, 0.0, 32.0, 0.3, 0.904, 0.55, 0.284),
 (250.0, 610.0, 110.0, 0.3, 1.0, 0.0, 13.0, 0.16, 1.0, 0.691, 0.426),
 (230.0, 665.0, 108.0, 0.0, 1.0, 0.0, 15.0, 0.25, 1.0, 0.71, 0.452),
 (190.0, 695.0, 95.0, -0.8, 0.5, 0.0, 7.0, 0.12, 1.0, 0.697, 0.436),
 (560.0, 420.0, 0.0, 0.7, 0.8, 0.0, 34.0, 0.3, 0.891, 0.594, 0.285),
 (600.0, 432.0, 12.0, 0.8, 0.7, 0.0, 50.0, 0.45, 0.96, 0.70, 0.42),
 (645.0, 500.0, 10.0, 0.45, 1.0, 0.0, 72.0, 0.5, 0.96, 0.70, 0.42),
 (686.0, 610.0, 4.0, 0.2, 1.0, 0.0, 60.0, 0.25, 0.96, 0.72, 0.46),
 (260.0, 590.0, 66.0, 0.4, 1.0, 0.0, 14.0, 0.16, 0.953, 0.641, 0.385),
 (500.0, 560.0, 58.0, 0.5, 1.0, 0.0, 18.0, 0.2, 0.904, 0.593, 0.347),
 (118.0, 392.0, 58.0, 1.0, 0.45, 0.6, 62.0, 0.75, 0.93, 0.671, 0.42),
 (105.0, 345.0, 42.0, 1.0, -0.1, 0.35, 20.0, 0.25, 0.92, 0.559, 0.28),
 (150.0, 415.0, 62.0, 0.8, 0.7, 0.8, 58.0, 0.8, 0.88, 0.576, 0.32)]
MASS = dict(hips=(530, 425), spine=(410, 400), chest=(290, 385), neck1=(235, 385), neck2=(180, 372), head=(118, 378), nose=(15, 430), blade=(285, 330), arm=(230, 470), fore=(302, 526), paw=(242, 640), toesF=(214, 701), thigh=(520, 440), shin=(478, 542), hock=(554, 612), toesH=(518, 701), tail=(555, 418))
LATERAL = dict(wf=88*K, wh=90*K, swing=22, girth=.29, rump=.20, skull=.13, taillen=.60, limb=.06, neckr=.20, ear=.2)
HEAD = dict(c=(102, 376), scale=1.30, pitch=20, hinge=(-4, 0, -24), open_=21, fc=.92, yc=1.10, mz=.74)
GOLD, LEA, BRZ, IRON = np.array([205, 122, 22])/255, np.array([89, 50, 19])/255, np.array([.62, .42, .17]), np.array([.17, .155, .15]); DARKC = np.array([.17, .095, .035])
def strap_(F, S, o, top, bot, hw, off, n=360, nm='strap', **k):
    prof = lambda a, s: 2.6*np.clip((1-np.abs(s))/.12, 0, 1)-1.1*(np.abs(np.abs(s)-.78) < .05)
    P, a, s = ring(F, S, top, bot, hw, off, n, 25, folds=prof, **k); A, Q = np.meshgrid(a, s, indexing='ij'); w = fbm(P, .03, 4, 3)[..., None]; col = LEA*(1+.35*w); ed = np.clip((np.abs(Q)-.82)/.18, 0, 1)[..., None]; col = col*(1-ed*.5)+np.array([.50, .31, .16])*ed*.5; stitch = ((np.abs(np.abs(Q)-.78) < .05) & ((A*90 % 1) < .55))[..., None]; col = np.where(stitch, [.55, .42, .26], col); v, f, c, u, inn = sheet_mesh(P, np.ones(A.shape, bool), 3*K, col); o.append((M(v, f, c, .55), nm, None)); return P, a, s
def dress(F, H):
    """wide neck cloth, two torn ends on the back, plain leather loop round each shoulder with a knot at the chest"""
    from tuch import cloth, leather, YEL, INK, HIDE
    FT = Field([p for p in body()[:3]], .008); o = []; cl = []
    # scarf: four soft coils wound round the neck, crossing each other
    for q, (t0, b0, hw, of, ph) in enumerate((((302, 296), (198, 496), 24, 13, .3), ((284, 290), (174, 484), 24, 19, 2.1), ((264, 292), (150, 466), 23, 15, 4.0), ((288, 292), (166, 492), 19, 31, 5.2))):
        tw = lambda a, s: s*(2.6+.5*np.sin(a+ph))+a*(.7 if q % 2 else -.6)+.8*np.sin(a*2+ph)+.35*np.sin(a*5+q)
        hf = lambda a, s: ridge(tw(a, s))**.8; h2 = lambda a, s: ridge(tw(a, s)*2.3+1+q)
        P, a, s = ring(FT, S, t0, b0, lambda a: hw+4*np.sin(a*2+ph)+3*np.sin(a*3+q), lambda a: of+3*np.sin(a*2+ph*2), 700, 90, bulge=10, folds=lambda a, s: 9*hf(a, s)-4+4*h2(a, s)-7*np.abs(s)**4, slide=lambda a: 8*np.sin(a+ph)+5*np.sin(2*a+ph*3))
        A, Q = np.meshgrid(a, s, indexing='ij'); r = np.clip(.62*hf(A, Q)+.30*h2(A, Q), 0, 1.1); ed_ = np.clip((1-np.abs(Q))/.25, 0, 1); col = YEL*(np.clip(.40+.62*r, 0, 1.1)*(.55+.45*ed_)*(1-.25*np.clip(fbm(P, .08, 4, 4+q)*1.5, 0, 1))*(1+.10*noise3(P, .005, 3)))[..., None]; v, f, c, u, inn = sheet_mesh(P, np.ones(A.shape, bool), 5*K, col); cl.append((M(v, f, c, .92, team=1.), 'scarf', None))
    n = lambda U, H: noise3(np.stack([U/70, H*1.5, 0*U], -1), .5, 41)
    def folds(U, H):   # long folds running from the neck to the torn ends
        h = np.abs(H); w = np.clip((U-262)/60, .35, 1); p = h*1.9-(U-262)*.0042+.55*n(U, H)+np.sign(H)*.25; a = (.5+.5*np.cos(2*np.pi*p))**1.3; b = .5+.5*np.cos(2*np.pi*(p*2.3+.8*n(U*1.4, H*1.4))); return np.clip(.34+.50*a+.18*b, 0, 1.05), w*(11*a+3*b)
    cl.append((cloth(F, S, np.linspace(252, 640, 620), np.linspace(-2.1, 2.1, 760), lambda u: 400+.06*(u-300), 7, folds, lambda u: np.interp(u, [250, 300, 345, 390, 440, 500, 550, 600, 640], [330, 342, 352, 400, 452, 500, 545, 590, 590]), lambda v, U: np.interp(v, [290, 330, 420], [262, 252, 252]), 618, gap=lambda u: np.interp(u, [490, 530, 562, 600], [0, .10, .30, .50]), ulim=562, dip=0, drop=.75, tear=.7, strip=62, lang=22, schraeg=.8, ab=30, fall=250, wurf=7), 'tail', None))
    from tuch import gurt, beschlag; m, (P, N, A_, w_) = gurt(cl[-1][0].grid, 432, 9, (-150, 150), seed=4, hoch=1.8, dick=3.4, n=360, m=19); cl.append((m, 'gurt', None))
    for g in (1, -1): k = int(np.argmin(np.abs(A_[:, 0]-g*62))); cl.append((beschlag(P[k, 9], N[k, 9], P[k+3, 9]-P[k-3, 9], 12, 12, K, 21+g), 'schnalle', None))
    for g in (1, -1):
        m, P, N, T, X = leather(F, S, [(a_, b_, g*y) for a_, b_, y in [(182, 516, -4), (200, 492, 30), (236, 440, 90), (280, 382, 112), (325, 353, 100), (356, 376, 100), (372, 432, 100), (366, 500, 80), (350, 545, 34), (344, 552, -4)]], 14.5, 8, thick=8.5); o.append((m, 'strap', None))
    c = P[0].mean(0)*[1, 0, 1]; c = project(F, c[None], 28*K)[0]; n_ = nrm(F.grad(c[None], .01)[0]*[1, 0, 1]); X = np.array([0, 1., 0]); up = nrm(np.cross(n_, X)); up = up*np.sign(up[2]); hide = lambda v, k: HIDE*(1.15+.6*fbm(v, .04, 4, k)[:, None])
    t = np.linspace(0, 2*np.pi, 72); C = c+(np.cos(t)[:, None]*X*21+np.sin(t)[:, None]*n_*9)*K; v, f = tube(C, np.tile([[4.2, 10.5]], (72, 1))*K, 28, up=np.tile(up, (72, 1))); o.append((M(v, f, hide(v, 3), .62), 'plate', None))
    for g in (1, -1): t = np.linspace(0, 1, 50)[:, None]; C = c+(X*g*(5+9*t)-np.array([0, 0, 1.])*(4+56*t)+n_*(8+3*np.sin(t*5)))*K; v, f = tube(C, np.stack([7.5+1.5*t[:, 0], 0*t[:, 0]+2.3], 1)*K, 24, up=np.tile(n_, (50, 1))); o.append((M(v, f, hide(v, 5+g), .65), 'plate', None))
    return o, cl
def stud(p, n, r, col): u, w = np.meshgrid(np.linspace(0, np.pi/2, 7), np.linspace(0, 2*np.pi, 14, endpoint=False), indexing='ij'); a = nrm(np.cross(n, [.3, .9, .1])); b = np.cross(n, a); v = p+(np.cos(u)[..., None]*n*.6+np.sin(u)[..., None]*(np.cos(w)[..., None]*a+np.sin(w)[..., None]*b)).reshape(-1, 3)*r; return M(*orient(v, grid_faces(7, 14, True)), col*1., .38, 1., kind='metal')
def plate(c, n, up, X, w, h, iron=IRON, rim=BRZ, dome=.35):
    """heater-shield form, hammered, with a raised rim"""
    r = np.linspace(0, 1, 40); a = np.linspace(0, 2*np.pi, 160, endpoint=False); R, A = np.meshgrid(r, a, indexing='ij'); x, y = np.cos(A), np.sin(A); shape = np.where(y > 0, 1/np.maximum((np.abs(x)**5+np.abs(y)**5)**(1/5), 1e-6)*.93, 1/np.maximum((np.abs(x)**1.45+np.abs(y)**1.45)**(1/1.45), 1e-6)); Xx, Yy = R*shape*x*w, R*shape*y*h; z = dome*w*(1-R**2)+w*.13*np.clip(1-np.abs(R-.90)/.09, 0, 1)**.5; P = c+X*Xx[..., None]+up*Yy[..., None]; z = z+w*.03*fbm(P, .035, 3, 6); P = P+n*z[..., None]; back = c+X*(Xx[-1]*1.)[:, None]+up*Yy[-1][:, None]-n*w*.12; v = np.concatenate([P.reshape(-1, 3), back]); f = grid_faces(40, 160, True); j = np.arange(160); k = (j+1) % 160; e = 39*160; f = np.concatenate([f, np.stack([e+j, e+k, 6400+k], 1), np.stack([e+j, 6400+k, 6400+j], 1)]); m = np.r_[(R > .80).ravel(), np.ones(160, bool)][:, None]; g = fbm(v, .03, 3, 2)[:, None]; col = np.where(m, rim*(1+.3*g), iron*(1+.4*g)); ru = np.clip(fbm(v, .045, 4, 11)*2+.35, 0, 1)[:, None]*.8; col = col*(1-ru)+np.array([.34, .15, .06])*(1+.5*g)*ru; v, f = orient(v, f); return M(v, f, np.clip(col, 0, 1), np.where(m[:, 0], .45, .55)+.3*ru[:, 0], 1-.8*ru[:, 0], kind='metal')
def knot(p, n, r):
    a = nrm(np.cross(n, [0, 1., .2])); b = np.cross(n, a); ms = []
    for q in (0, 1, 2): t = np.linspace(0, 2*np.pi, 40); d = np.cos(q*1.05)*a+np.sin(q*1.05)*b; e = np.cross(n, d); C = p+(np.cos(t)[:, None]*d*1.15+np.sin(t)[:, None]*n*.75+e*(q-1)*.35)*r; ms.append(M(*tube(C, np.full(40, r*.30), 10), LEA*1.05, .6))
    return join(ms)
KIND = 'wolf'; NH = 130000; HF_ = dict(dark=.85, jit=.12); FACE = dict(ohr=1, auge=.5, schnauze=.78, wmin=.55, lift=.55); WID = .042; NB = 200000; FUR = dict(dark=.62, sun=1.2, vary=.10, jit=.24, curl=.4, tuft=dict(kids=9, under=.45, long=1.25, k=dict(dark=.5, spread=.2))); COVER = ('scarf', 'tail', 'strap', 'plate'); VIEW = dict(c=(0, 0, .70), w=2.7, h=(.66, 0, 1.02), hw=.95)
def dens(q): return 1+1.6*np.clip((250-q[:, 0])/30, 0, 1)
def kurz(q): return np.where(q[:, 0] > 600, 1, np.interp(q[:, 1], [600, 690], [1, .6]))
def color(q, c, uv):
    """pale gold wolf: warmer back and brow, light cheeks, throat, belly and legs"""
    u, v, a = q[:, 0], q[:, 1], np.abs(q[:, 2]); st = lambda x0, x1, x: np.clip((x-x0)/(x1-x0), 0, 1); n = noise3(q, 26, 3)*.35; L = c.mean(1, keepdims=True)/.52
    top = np.interp(u, [60, 120, 200, 300, 420, 560], [345, 285, 285, 300, 335, 380]); d = st(90, 0, v-top+n*70); pale = np.exp(-(((u-92)/40)**2+((v-428)/26)**2))+.8*np.exp(-(((u-160)/60)**2+((v-450)/60)**2))+st(520, 640, v)*.35+.6*np.exp(-(((v-505)/28)**2))*st(300, 340, u); tail = .5*st(560, 590, u)*st(400, 440, v)*st(40, 25, a); pale = np.clip(pale+n-.6*tail, 0, 1); brow = np.exp(-(((u-75)/26)**2+((v-352)/14)**2))*.9+.5*np.exp(-((a/9)**2))*st(125, 60, u)*st(420, 380, v)
    global HF
    if HF is None: HF = kopf.HeadFrame(S, **HEAD)
    h = HF.inv(S(q)); x, y, z = h[:, 0], np.abs(h[:, 1]), h[:, 2]; near = st(150, 120, np.abs(x)); ear = st(38, 50, z)*st(22, 6, x)*st(14, 22, y)*near; ridge_ = st(2, 9, z)*st(24, 9, y)*st(30, 55, x)*near; side = st(4, -10, z)*st(40, 60, x)*near; tip = st(560, 640, v)*st(630, 650, u)*st(60, 40, a)
    k = np.clip(d*.34+.10*tail, 0, .85); k = np.maximum(k, .22*ridge_)[:, None]; p = np.maximum(pale, side)[:, None]; b = np.array([.96, .715, .44]); c = b*(1-p)+np.array([1.0, .83, .62])*p; c = c*(1-k)+np.array([.78, .50, .25])*k; e = np.clip(np.maximum(np.maximum(.42*ear, .45*tip), .22*brow), 0, .9)[:, None]; c = c*(1-e)+np.array([.26, .15, .085])*e; s_ = np.exp(-(((z-15-.45*(y-14))/5)**2+((x-40)/12)**2))*st(4, 9, y)*st(34, 28, y)*near; m_ = np.exp(-((y/5.5)**2+((x-34)/16)**2))*st(6, 10, z)*near; j = np.clip(1.0*s_+.55*m_, 0, .88)[:, None]; c = c*(1-j)+np.array([.24, .13, .07])*j   # scowl over the eyes, dark line on the brow
    c = c*L**.7; c = c*np.array([1, 1.0, .88]); return np.clip(c/np.maximum(c.max(1, keepdims=True), 1), 0, 1)
HF = None
def claw_list(): l = claws(212, 88, 'toesFL')+claws(516, 90, 'toesHL'); return l+[q.mirror(NAMES) for q in l]
def bind(m, n, px, T, J, W):
    I = NAMES.index
    if n == 'tail': t = np.clip((px[:, 0]-330)/110, 0, 1); a = np.clip((px[:, 0]-262)/45, 0, 1); m.J = np.tile([I('chest'), I('sailA'), I('sailB')], (len(px), 1)); m.W = np.stack([1-a, a*(1-t), a*t], 1)
    elif n in ('plate',): m.J = np.tile([I('chest'), 0, 0], (len(px), 1)); m.W = np.tile([1., 0, 0], (len(px), 1))
    else:
        _, j = T.query(m.v if n != 'stud' else np.repeat(m.v.mean(0)[None], len(m.v), 0), k=1); m.J, m.W = J[j].copy(), W[j].copy()
