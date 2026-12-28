"""Yrsa, hero of the Humans, measured from bilder/v3/menschen-yrsa-modellblatt.png.
All numbers are pixels of that sheet: d = distance from the middle axis (+ = her left), x = position in the side view (she looks
towards smaller x), y = height in the picture (910 = ground). Figure space: metres, Z up, faces +X, left = +Y."""
import json, struct, io, os, numpy as np, ek
from PIL import Image
from scipy.ndimage import map_coordinates
from ek import *

HERE = os.path.dirname(os.path.abspath(__file__))
HEAD = os.environ.get('YRSA_HEAD', '/mnt/project-files/footmen/modelle/probe-gesicht/browser/')
K = .00209; GROUND = 910.; XS0 = 618.; FRONT = 261.; BACK = 967.; HEAD_AT = A(.0075, 0, 1.698)
parts = []
g_ = lambda x, w: np.exp(-(x/w)**2)

def px(x, d, y):
    x, d, y = np.broadcast_arrays(*[np.asarray(a, float) for a in (x, d, y)])
    return np.stack([(XS0-x)*K, d*K, (GROUND-y)*K], -1)
def add(*ps):
    for p in ps: parts.append(p)
def both(*ps):
    for p in ps: add(p, p.mirror())
def grid(nu, nv, u0=0., u1=1., v0=0., v1=1., wrap=False):
    return np.meshgrid(np.linspace(u0, u1, int(nu*ek.Q)+6, endpoint=not wrap), np.linspace(v0, v1, int(nv*ek.Q)+6), indexing='ij')
def two(a): return np.r_[np.ravel(a), np.ravel(a)]          # value for outer and inner side of a sheet
def edges(P, wu=False, sides='uv'):
    """distance to the border of a surface, in sheet pixels"""
    lu = np.r_[np.zeros((1, P.shape[1])), np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=-1), 0)]
    lv = np.c_[np.zeros((P.shape[0], 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=-1), 1)]
    e = np.full(P.shape[:2], 1e3)
    if 'v' in sides: e = np.minimum(e, np.minimum(lv, lv[:, -1:]-lv))
    if 'u' in sides and not wu: e = np.minimum(e, np.minimum(lu, lu[-1:]-lu))
    return e/K
def rolled(e, w=3.2, h=1.5): return h*np.sqrt(np.clip(1-((e-w/2)/(w/2))**2, 0, 1))-.7*g_(e-w-.9, .8)   # rolled steel edge with a groove
def push(p, h): p.v = p.v+p.normals()*np.asarray(h)[:, None]; return p

# ------------------------------------------------------------------ surfaces: painted tiles + wear
_tiles = {}
def tile(name):
    if name not in _tiles:
        a = (np.asarray(Image.open(f'{HERE}/mat/{name}.png').convert('RGB')).astype(np.float32)/255)**2.2
        _tiles[name] = a/a.mean((0, 1))
    return _tiles[name]
def paint(p, name, size=.30, seed=0):
    """triplanar colour deviation (mean 1) of a painted tile; size = metres per tile"""
    T = tile(name); n = T.shape[0]; N = np.abs(p.normals())**4; N /= N.sum(1, keepdims=True); o = np.random.default_rng(seed).random(6)*n; out = 0
    for i, (a, b) in enumerate(((1, 2), (0, 2), (0, 1))):
        c = [p.v[:, b]/size*n+o[i], p.v[:, a]/size*n+o[i+3]]
        out = out+N[:, i:i+1]*np.stack([map_coordinates(T[..., k], c, order=1, mode='grid-wrap') for k in range(3)], 1)
    return out
STEEL = hexc('#5f5953'); EDGE = hexc('#a89a89'); GRIME = hexc('#2b231c'); LEA = hexc('#38291f'); BROWN = hexc('#3d2d24'); BLUE = hexc('#2b3a55'); HEM = hexc('#77685a'); DARK = hexc('#1b1917')
def steel(p, seed=0, tone=1., dents=1., blot=1., edge=None):
    """worn field steel: warm grey, dark blotches, brown film, bright rubbed edges"""
    s = p.v; big = fbm(s, 9, 4, seed); mid = fbm(s, 26, 4, seed+3); pit = sst(.35, .7, fbm(s, 70, 3, seed+5))*sst(-.1, .4, fbm(s, 12, 3, seed+6))
    push(p, (.0006*fbm(s, 24, 3, seed+8)*dents-.0004*pit))
    t = paint(p, 'stahl', .26, seed)**1.5*paint(p, 'schlacke-eisen', .34, seed+1)**.75
    p.col = STEEL*tone*np.clip(1+(.55*big+.40*mid)*blot, .3, 1.8)[:, None]*t
    film = sst(.02, .45, fbm(s, 7, 4, seed+9)+.3*mid); p.col = lerp(p.col, p.col*A(.95, .80, .66), (.6*film)[:, None])
    p.col = lerp(p.col, GRIME, (.55*pit)[:, None]); p.rough = np.clip(.46+.14*mid+.18*film+.25*pit, .3, .95); p.metal[:] = .72-.35*np.clip(film*.6+pit, 0, 1); p.mat = 'steel'
    return p.wear(EDGE, .75, 4.2 if edge is None else edge, .34, .75, 40)
def leather(p, col=LEA, seed=0, k=1., f=.16):
    s = p.v; c = fbm(s, 14, 4, seed); p.col = np.asarray(col)*k*np.clip(1+.55*c, .4, 1.8)[:, None]*(paint(p, 'leder', f, seed)/A(1.05, 1, .92))**.9
    push(p, -.00022*sst(.62, .9, ridged(s, 110, 3, seed))); p.rough = np.clip(.44+.20*fbm(s, 30, 3, seed+2)+.12*c, .28, .85); p.metal[:] = 0; p.mat = 'leather'
    return p.wear(hexc('#7a6049'), .55, 3.6, .38, .75, 50)
def cloth(p, col=BLUE, seed=0, team=1., weave=.10):
    s = p.v; c = fbm(s, 6, 4, seed); t = paint(p, 'wolltuch-grau', weave, seed).mean(1); push(p, .00035*(t-1)*2)
    p.col = np.asarray(col)*np.clip((1+.45*c)*t**1.6, .3, 2)[:, None]; p.rough = np.full(len(s), .92); p.metal[:] = 0; p.team = np.full(len(s), float(team)); p.mat = 'cloth'; return p
def soil(p, m, col=HEM):
    """earth and bleached threads where m > 0"""
    m = np.clip(m, 0, 1)*(.55+.45*sst(-.2, .3, fbm(p.v, 60, 3, 3))); p.col = lerp(p.col, col*np.clip(1+.6*fbm(p.v, 40, 3, 9), .4, 1.6)[:, None], m[:, None]); p.team = p.team*(1-m); return p
def studs(C, N, r=2.4, bone='chest', seed=0, tone=1.15):
    nu, nv = max(10, int(26*ek.Q)), max(5, int(12*ek.Q)); u, v = np.meshgrid(np.linspace(0, 2*np.pi, nu, endpoint=False), np.linspace(0, 1, nv), indexing='ij'); ph = v*1.7; V = []; F_ = []
    for i, (c, n) in enumerate(zip(np.atleast_2d(C), np.atleast_2d(N))):
        n = nrm(np.asarray(n, float)); a = nrm(np.cross(n, A(.3, .2, .9))); b = np.cross(n, a)
        V.append((c+(a*(np.sin(ph)*np.cos(u))[..., None]+b*(np.sin(ph)*np.sin(u))[..., None])*r*K+n*(np.cos(ph)*r*.75*K)[..., None]).reshape(-1, 3)); F_.append(grid_f(nu, nv, True, o=i*nu*nv, flip=True))
    p = Part(np.concatenate(V), np.concatenate(F_), (.5,)*3, .4, 1., bone=bone, name='rivets')
    if p.normals()[0]@nrm(np.atleast_2d(N)[0].astype(float)) < 0: p.f = p.f[:, ::-1]
    return steel(p, seed, tone, .2)

# ------------------------------------------------------------------ torso
TY = [130, 146, 152, 158, 166, 176, 190, 205, 225, 245, 262, 278, 293, 308, 323, 335, 350, 365, 385, 410]
TW = [ 30,  34,  42,  52,  58,  62,  65,  67,  70,  72,  72, 70.5, 67,  63,  60,  60,  64,  72,  80,  88]
TF = [ 31,  32,  34,  37,  41,  46,  55,  65,  75,  79,  78,  76,  72,  69,  66,  65,  65,  66,  68,  70]
TB = [ 31,  34,  40,  47,  52,  56,  60,  62,  63,  61,  58,  53,  47,  41,  36,  34,  36,  40,  45,  48]
def torso(t, y, o=0.):
    """t = angle, 0 front, pi/2 her left"""
    t, y = np.broadcast_arrays(np.asarray(t, float), np.asarray(y, float)); c, s = np.cos(t), np.sin(t)
    f = np.where(c > 0, crv(y, TY, TF), crv(y, TY, TB))+o; w = crv(y, TY, TW)+o; e = 2.3; r = (np.abs(c/f)**e+np.abs(s/w)**e)**(-1/e)
    return px(XS0-r*c, r*s, y)
def cuirass():
    for back in (0, 1):
        q, v = grid(900, 900, -1, 1); y = lerp(np.interp(np.abs(q), [0, .55, .9, 1], [164., 161, 159, 158] if back else [188., 179, 170, 168]), 334., v); yy = y
        T = np.interp(y, [150, 166, 192, 218, 236, 252, 262, 334], [1.02, 1.0, .93, .98, 1.18, 1.42, 1.60, 1.60]) if not back else np.interp(y, [150, 166, 192, 218, 236, 252, 262, 334], [1.1, 1.05, 1.0, 1.05, 1.22, 1.42, 1.60, 1.60])
        t = q*T; P = torso(np.pi-t if back else t, yy, 0.); d = np.abs(P[..., 1])/K
        bust = 0 if back else 6.4*g_(d-33, 23)*g_(y-243, 30)-2.5*g_(d, 9)*g_(y-240, 34)
        e = edges(P); trim = rolled(edges(P, sides='u'), 3.4, 1.5)*sst(262, 252, y)
        rib = 1.7*sst(2.3, 1.5, d)-1.2*g_(d-3.1, .6)                                   # centre rib with a fine groove
        dart = [34, 60] if not back else [44, 60]; da = 0.
        for k, (d0, tp) in enumerate(((36, 268), (57, 258))): da = da+(1.1*g_(d-(d0-(334-y)*(-.05+.10*k)), 1.0)-.7*g_(d-(d0-(334-y)*(-.05+.10*k))-2.2, .9))*sst(tp, tp+22, y)
        low = -1.0*g_(y-326, .8)+.8*sst(326, 328, y)
        p = sheet(P, 3.6*K, (bust+trim+rib*(y > 172)+da+low)*K, c=px(XS0, 0, 245), bone='chest', name='cuirass'); steel(p, 10+back, .95, 1.1, .9)
        add(p)
    # undersuit seen in the armholes and at the collar notch
    t, v = grid(400, 300, -np.pi, np.pi, wrap=True); p = sheet(torso(t, lerp(np.interp(np.abs(t), [0, .6, 1.2, np.pi], [182., 172, 158, 158]), 345., v), -4.5), 2*K, wu=True, c=px(XS0, 0, 245), bone='chest', name='under'); add(leather(p, DARK, 5, .8)); p.name = 'under'
def gorget():
    # flange: starts at the foot of the collar and lies on the chest, pointed at the front and back
    t, v = grid(1100, 300, -np.pi, np.pi, wrap=True); a = np.abs(t)
    lo = crv(a, [0, .25, .6, 1.0, 1.5, 2.2, 2.7, np.pi], [193.5, 189, 183, 174, 164, 163, 164.5, 168]); foot = COL_BOT(a); r0 = 34.5
    P = lerp(px(619-r0*np.cos(t), r0*np.sin(t), foot), torso(t, lo, 4.5), v[..., None]); d = np.abs(P[..., 1])/K; P = P+nrm(P-px(619, 0, 215))*((3.2*np.sin(np.pi*v))*K)[..., None]
    e = edges(P, True); p = sheet(P, 3.4*K, (rolled(e, 3.4, 1.5)*(v > .5)+(1.3*sst(1.9, 1.0, d)-.8*g_(d-2.7, .7))*(v < .93))*K, wu=True, c=px(XS0, 0, 215), bone='chest', name='gorget'); add(steel(p, 20, .98))
    # tall standing collar, close to the neck, open in a narrow V at the front
    for k in (1, -1):
        a, v = grid(620, 420, 0, 1); g0 = lerp(.235, .10, v**.9); th = g0+(np.pi+.01-g0)*a; t = k*th
        top = crv(np.minimum(th, np.pi), [0, .25, .7, 1.2, 1.8, 2.5, np.pi], [150, 148.5, 142.5, 136, 133, 132, 132]); y = lerp(top, COL_BOT(np.minimum(th, np.pi))+1.5, v)
        r = 32.+2.6*v**1.5+1.0*(1-v)**4; P = px(619-r*np.cos(t), r*np.sin(t), y); e = edges(P); eu = edges(P, sides='u'); e = np.where((a > .5) & (eu < 6), edges(P, sides='v'), e)
        p = sheet(P, 3.0*K, (rolled(e, 2.8, 1.3)*(v < .90)+.5*fbm(P, 30, 3, 8))*K, c=px(619, 0, 150), bone='chest', name='gorget'); add(steel(p, 21, .9))
    # dark padding inside the collar, closes the gap to the neck
    t, v = grid(400, 200, -np.pi, np.pi, wrap=True); r = lerp(30.3, 31., v); P = px(619-r*np.cos(t), r*np.sin(t), lerp(crv(np.abs(t), [0, .5, 1.2, np.pi], [153, 149, 139, 135]), 186., v)); add(leather(sheet(P, 2.*K, .4*np.sin(v*30)*K, wu=True, c=px(619, 0, 160), bone='chest', name='under'), DARK, 22, .9))
def COL_BOT(a): return crv(np.abs(a), [0, .5, 1.0, 1.6, 2.4, np.pi], [171.5, 168, 160, 154, 151.5, 151])
def strap_plates():
    """the plate over each shoulder that holds the feathers, with its two bolts"""
    C = np.array([(577, 50, 187), (584, 55, 168), (600, 58, 155), (622, 58.5, 150.5), (645, 56, 154), (667, 51, 166), (680, 45, 186)], float); s, u = grid(620, 150, -.012, 1.012, -1, 1); L = spline(px(C[:, 0], C[:, 1], C[:, 2]), 400)
    pos = np.stack([np.interp(s, np.linspace(0, 1, 400), L[:, k]) for k in range(3)], -1); T = nrm(np.gradient(pos, axis=0)); cen = px(630, 40, 205); N = nrm(pos-cen); N = nrm(N-T*(N*T).sum(-1, keepdims=True)); S = np.cross(T, N)
    w = 7.2*np.sqrt(np.clip(1-((np.abs(s-.5)-.46)/.055).clip(0, 1)**2, .0, 1)); P = pos+S*(u*w*K)[..., None]+N*((3.6-1.6*u**2)*K)[..., None]; e = edges(P)
    both(steel(sheet(P, 3.4*K, rolled(e, 2.8, 1.4)*K, c=cen, bone='chest', name='plate'), 30, 1.0))
    for k, i in enumerate((14, -15)): i = range(400)[i]; q = L[i]; n = nrm(q-cen); n = nrm(n*A(1, .4, .3)); both(studs([q+n*5.6*K], [n], 3.4, 'chest', 31+k))
def belt():
    B = 'hips'; t, v = grid(1500, 150, -np.pi, np.pi, wrap=True); P = torso(t, 344+0*t, 5.5)*[1, 1, 0]+px(XS0, 0, 332+23*v)*[0, 0, 1]; e = edges(P, True); st = np.sin(t*420)
    p = sheet(P, 4*K, (-1.*g_(e-2.6, .6)+.35*st*g_(e-2.6, 1.))*K, wu=True, c=px(XS0, 0, 344), bone=B, name='belt'); add(leather(p, BROWN, 40, 1.15))
    f = lambda d, y, o: px(XS0-(70.5+o)+.0045*np.asarray(d)**2, np.asarray(d, float), y)
    s, u = grid(260, 130, 0, 1, -1, 1); d = lerp(14, 47, s); hw = 8.6*np.where(s > .8, np.clip((1-s)/.2, 0, 1)**.75, 1.)+.05; P = f(d, 343.5+u*hw, 3.2); add(leather(sheet(P, 2.6*K, -.7*g_(edges(P)-2.2, .6)*K, c=px(XS0, 0, 344), bone=B, name='belt'), BROWN, 41, 1.3))
    q = np.array([[-13, -13], [13, -13], [13, 13], [-13, 13]], float); L = []
    for j in range(4):
        for k in np.linspace(.09, .91, 7): L.append(lerp(q[j], q[(j+1) % 4], k))
    L = np.array(L+[L[0]]); add(steel(tube(f(4+L[:, 0], 348+L[:, 1], 6.), 2.5*K, 260, 22, bone=B, name='buckle'), 42, 1.2)); add(steel(tube(f(np.linspace(-10, 13, 6), np.full(6, 347.), 8.5), 1.7*K, 60, 14, bone=B, name='buckle'), 43, 1.25))
    add(studs(f(A(-34, -22, 26, 38), A(344, 344, 344, 344.), 3.5), np.array([[1, 0, 0]]*4), 1.3, B, 44, .7))
SK_Y = [335, 356, 368, 383, 398, 413, 443, 473, 503, 533, 563, 593, 623, 653, 690]
SK_W = [ 60,  66,  71,  75.5, 80,  84,  89,  93,  96,  99, 101, 103, 105, 107, 109]
SK_F = [ 63,  64,  65,  65,  65,  65,  66,  66,  66,  66,  66,  66,  65,  65,  65]
SK_B = [ 33,  36,  39,  42,  44,  46,  49,  52,  55,  57,  59,  60,  61,  62,  63]
def skirt(t, y, o=0.):
    t, y = np.broadcast_arrays(np.asarray(t, float), np.asarray(y, float)); c, s = np.cos(t), np.sin(t); f = np.where(c > 0, crv(y, SK_Y, SK_F), crv(y, SK_Y, SK_B))+o; w = crv(y, SK_Y, SK_W)+o; e = 2.25
    r = (np.abs(c/f)**e+np.abs(s/w)**e)**(-1/e); return px(XS0-r*c, r*s, y)
def skirt_t(d, y, back=False):
    """angle on the skirt for a distance d from the middle"""
    a = np.linspace(0, 1.45, 200); w = np.interp(np.mean(y), SK_Y, SK_W); f = np.interp(np.mean(y), SK_Y, SK_B if back else SK_F); r = (np.cos(a)/f)**2.25+(np.sin(a)/w)**2.25; D = r**(-1/2.25)*np.sin(a); t = np.sign(d)*np.interp(np.abs(d), D, a); return np.pi-t if back else t
def fauld():
    # front: two plates; back: one plate with a point
    for s in (1, -1):
        d, v = grid(420, 330, 0, 1); dd = lerp(3.5+3*v, 60, d)
        bot = np.interp(dd, [3, 7, 20, 34, 44, 46.5, 49, 54, 60], [386, 386.5, 383.5, 384.5, 386.5, 381, 372, 363, 358]); y = lerp(350., bot, v); P = skirt(skirt_t(s*dd, 370.), y, 7.); e = edges(P); e = np.where(v < .5, np.minimum(e, 9e9), e)
        p = sheet(P, 3.4*K, rolled(e, 3., 1.5)*sst(.2, .4, v)*K, c=px(XS0, 0, 370), bone='hips', name='fauld'); add(steel(p, 50+s, 1.05)); C = skirt(skirt_t(s*A(11., 40.), 380.), A(380., 380.), 10.); add(studs(C, nrm((C-px(XS0, 0, 380))*[1, .6, 0]), 1.9, 'hips', 52))
    d, v = grid(760, 330, -1, 1); dd = 60*d; a = np.abs(dd); bot = np.interp(a, [0, 5, 16, 30, 42, 45, 48, 53, 60], [393, 389, 385, 384.5, 387, 381, 372, 363, 358]); y = lerp(350., bot, v); P = skirt(skirt_t(dd, 370., True), y, 7.); e = edges(P)
    add(steel(sheet(P, 3.4*K, (rolled(e, 3., 1.5)*sst(.2, .4, v)+(1.3*sst(2.4, 1.4, a)-.8*g_(a-3.2, .7))*(e > 4))*K, c=px(XS0, 0, 370), bone='hips', name='fauld'), 54, 1.05))
    # smooth steel at the hips, under the first feathers
    t, v = grid(600, 160, -np.pi, np.pi, wrap=True); add(steel(sheet(skirt(t, lerp(346., 380., v), 1.), 3*K, wu=True, c=px(XS0, 0, 360), bone='hips', name='fauld'), 55, .85))

# ------------------------------------------------------------------ steel feathers
def feather(surf, u0, v0, L, W, seed, lift=(1., 6.), cam=2.6, tone=1., bone='hips', cen=None, skew=0., name='feather', th=2.6, sh0=.36, curl=1.1, prof=(.72, .90, 1., .82, .47, .21, .0), rk=1.):
    """One forged feather on a surface surf(u, v, offset) -> points; u0, v0 = root, L = length along v, W = width in pixels.
    surf's u must be in pixels across, v in pixels along."""
    rg = np.random.default_rng(seed); u, v = grid(46, 190, -1, 1)
    w = W/2*crv(v, [0, .15, .50, .70, .84, .93, 1], prof); side = rg.choice([1, -1]); n1 = rg.uniform(.55, .8)
    if rg.random() < .55: w = w*(1-.16*g_(v-n1, .014)*(u*side > 0))                  # small notch in the vane
    bend = rg.uniform(-1.6, 1.6); x = u*w+(bend*np.sin(v*np.pi/2)+skew*v**1.5); off = lerp(lift[0], lift[1], v**curl)+cam*1.2*(1-np.abs(u)**1.35)*crv(v, [0, .5, 1], [.8, 1., .45])
    P = surf(u0+x, v0+L*v-.10*W*np.abs(u)**1.6*(1-v), off); e = edges(P); eu = np.abs(u*w)
    barb = np.sin((v*L-eu*.95)*1.55+2*np.sin(v*9+seed)); groove = .15*barb*sst(1.2, 2.4, eu)*sst(1.6, 2.8, e)
    rach = 1.35*rk*np.exp(-(eu/.62)**2)*sst(1. if rk == 1 else .9, .82 if rk == 1 else .6, v)-.60*rk*g_(eu-1.45, .45)*sst(1., .8, v); rim = .38*sst(1.7, 1.1, e)-.35*g_(e-2.2, .5)
    p = sheet(P, th*K, (groove+rach+rim)*K, c=cen, edge=.8*K, bone=bone, name=name); steel(p, seed % 97+200, tone*rg.uniform(.74, 1.24), .8, 1., 2.2)
    lum = two(1+.06*barb*sst(1.2, 2.4, eu)*sst(1.6, 2.8, e)+.40*sst(1.7, .6, e)*sst(.35, .7, v)*np.where(u*side > 0, 1., .25)+.30*np.exp(-(eu/.8)**2)-.12*g_(eu-1.7, .6)); shade = two(lerp(.30, 1.22, sst(sh0-.02, sh0+.26, v))); n = len(p.v)//2; shade[n:] = .4
    p.col = p.col*np.clip(lum*shade, .1, 2.2)[:, None]; p.col[:n] = lerp(p.col[:n], EDGE, (.25*sst(1.4, .5, e)*sst(.4, .8, v)*np.where(u*side > 0, 1., .3)).ravel()[:, None]); p.shade = shade; return p
def join(L):
    o = np.cumsum([0]+[len(q.v) for q in L]); p = L[0].copy(np.concatenate([q.v for q in L])); p.f = np.concatenate([q.f+k for q, k in zip(L, o)])
    for k in ('col', 'rough', 'metal', 'team', 'glow'): setattr(p, k, np.concatenate([getattr(q, k) for q in L]))
    return p
def skirt_feathers():
    cen = px(XS0, 0, 520)
    dens = np.linspace(-np.pi, np.pi, 1441)
    q0 = skirt(dens, 540.); ln = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q0, axis=0), axis=1))]/K; ln -= np.interp(0, dens, ln)         # arc length at y 540
    ang = lambda s: np.interp(s, ln, dens)
    W_ = lambda y: np.interp(y, SK_Y, SK_W)/99.
    surf = lambda u, y, o: skirt(ang(u), y, o)
    tot = np.interp(np.pi/2, dens, ln); n = 11; rows = []
    d_front = lambda y: np.interp(y, [380, 700], [36, 46]); L = []
    for k in range(17):
        tip = 392+k*18.6; y = tip
        for s in (1, -1):
            for back in (0, 1):
                # 11 columns from the front cloth to the back cloth on each side, every second one half a row lower
                if back: continue
                a0 = ang(0.)+skirt_t(d_front(tip)+4, tip); a1 = skirt_t(d_front(tip)+4, tip, True); u0, u1 = np.interp(a0, dens, ln), np.interp(a1, dens, ln)
                for c in range(n):
                    if (c+k) % 2: continue
                    rg = np.random.default_rng(1000+k*40+c+(500 if s < 0 else 0)); f = c/(n-1); uu = lerp(u0, u1, f)+rg.uniform(-1.5, 1.5); last = k >= 15
                    ln_ = np.interp(tip, [390, 470, 690], [48, 70, 88])+rg.uniform(-3, 3); ty = tip+rg.uniform(-7, 7); W = (u1-u0)/(n-1)*1.60*np.clip(W_(ty-15), .72, 1.04)*rg.uniform(.92, 1.06)
                    if c in (0, n-1): W *= .82
                    root = max(ty-ln_, 350.); L.append((k, feather(surf, s*uu, root, ty-root, W, 3000+k*40+c+(700 if s < 0 else 0), (.2+1.2*(k % 2), 7.4+1.5*(k % 2)), 2.3, 1.02, 'hips', cen, name='skirt', skew=rg.uniform(-3, 3), sh0=.42)))
    for k in range(17):
        r = [p for q, p in L if q == k]
        if r: p = join(r); p.wf = 'skirt'; add(p)
    t, v = grid(500, 420, -np.pi, np.pi, wrap=True); p = sheet(skirt(t, lerp(360., 610., v), lerp(-3., -9., v)+1.5*np.sin(t*16)*v), 2.4*K, wu=True, c=cen, bone='hips', name='lining'); cloth(p, DARK, 60, 0.); p.col *= .8; p.wf = 'skirt'; add(p)
# pauldron surface: sections from the strap (s=0) to the lowest tips (s=8): front edge (d, y, x), back x, outer (d, y)
PF = np.array([(50, 158, 600), (54, 184, 586), (60, 204, 584), (72, 226, 587), (84, 250, 593), (97, 281, 598), (118, 312, 606), (140, 334, 615), (152, 345, 620)], float)
PB = np.array([652, 671, 677, 675, 671, 667, 664, 659, 655], float)
PO = np.array([(54, 155), (85, 164), (106, 186), (119, 211), (128, 240), (141, 275), (156, 311), (172, 347), (180, 361)], float)
def pauldron(s, a, o=0.):
    """s 0..8 along the arm, a = angle (-pi/2 back, 0 outside, pi/2 front)"""
    s, a = np.broadcast_arrays(np.asarray(s, float), np.asarray(a, float)); i = np.arange(9); f = lambda T: crv(np.clip(s, 0, 8), i, T)
    d0, y0, xf, xb, dO, yO = f(PF[:, 0]), f(PF[:, 1]), f(PF[:, 2]), f(PB), f(PO[:, 0]), f(PO[:, 1]); ca, sa = np.cos(a), np.sin(a); e = .86; ca_, sa_ = np.sign(ca)*np.abs(ca)**e, np.sign(sa)*np.abs(sa)**e
    x = (xf+xb)/2-(xb-xf)/2*sa_; d = d0+(dO-d0)*ca_; y = y0+(yO-y0)*ca_; P = px(x, d, y)
    if np.ndim(o) or o:
        ax = nrm(px(0, 142., 274.)-px(0, 88., 160.)); N = np.stack([sa, ca*-ax[2], ca*ax[1]], -1); P = P+N*(np.asarray(o)*K)[..., None]
    return P
def shoulder():
    cen = px(636, 62, 235); a_ = np.linspace(-1.5, 1.5, 200); rows = [(0.1, 1.2, 18), (.35, 2.25, 18), (1.0, 3.35, 17), (1.95, 4.5, 16), (3.05, 5.7, 15), (4.2, 6.9, 13), (5.3, 8.0, 10)]; LIFT = (6.5, 8.5, 10.5, 12., 13., 14., 15.)
    for k, (s0, s1, n) in enumerate(rows):
        sm = lerp(s0, s1, .75); q = pauldron(np.full(200, sm), a_); arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]/K; arc -= arc[-1]/2; m = np.linalg.norm(np.diff(pauldron(np.linspace(s0, s1, 60), np.zeros(60)), axis=0), axis=1).sum()/K
        surf = lambda u, v, o, arc=arc, s0=s0, s1=s1, m=m: pauldron(s0+(s1-s0)*v/m, np.interp(u, arc, a_)+(np.maximum(u-arc[-1], 0)+np.minimum(u-arc[0], 0))*.03, o)
        tot = arc[-1]*2; W = tot/(n-1)*1.42; L = []
        for lay in (1, 0):                                      # every second feather lies on top
            for c in range(n):
                if c % 2 != lay: continue
                rg = np.random.default_rng(5000+k*40+c); u = lerp(arc[0]+W*.18, arc[-1]-W*.18, c/(n-1))+(W*.36 if k % 2 else -W*.02)*(.5 if c < n-1 else -.2); short = 1-.10*abs(c/(n-1)*2-1)
                L.append(feather(surf, u, 0., m*short*rg.uniform(.95, 1.04), W*rg.uniform(.94, 1.06), 5000+k*40+c, (.4+(1-lay)*1.4, (LIFT[k]+(1-lay)*2.2)*rg.uniform(.8, 1.2)), 2.4, 1.22, 'armL', cen, name='feather', skew=rg.uniform(-2.5, 2.5), curl=1.7, prof=(.80, .93, 1., .93, .72, .43, .0), rk=.45))
        p = join(L); p.wf = 'pad'; p.row = k; both(p)
    s, a = grid(300, 260, 0., 7.0, -1.5, 1.5); p = sheet(pauldron(s, a, -1.5), 2.2*K, c=cen, bone='armL', name='lining'); leather(p, DARK, 70, .7); p.name = 'lining'; p.wf = 'pad'; both(p)

# ------------------------------------------------------------------ arms
SH = px(634, 80, 190); EL = px(637, 145, 336); WR = px(618, 194, 436); FIN = px(612, 214, 505)
def arm():
    def slv(t, a): w = t*26+1.7*np.sin(a+.6+t*3)+.8*np.sin(a*2+1+t*7); return (3.4*(1-np.abs(np.sin(w)))**1.5*sst(.30, .62, t)+1.6*np.sin(a*3+t*9)*sst(.1, .5, t)-1.)*K
    C = [px(632, 70, 180), px(634, 88, 215), px(636, 107, 262), px(637, 125, 300), EL, px(633, 157, 360), px(629, 168, 384)]
    q = tube(C, [r*K for r in (25, 28, 28, 26.5, 25, 24, 21)], 900, 260, up=(1, 0, 0), bone='armL', name='sleeve', disp=slv); both(leather(q, hexc('#211e1b'), 80, .95))
    # long glove: cuff, wrapped forearm, creased wrist
    ax = nrm(WR-EL); f = nrm(A(1, 0, 0)-ax*ax[0]); sd = np.cross(f, ax); sd = sd if sd[1] > 0 else -sd; Lg = np.linalg.norm(WR-EL)/K
    a, s = grid(620, 760, -np.pi, np.pi, wrap=True); l0 = 16-5*np.cos(a-.2); l = lerp(l0, Lg+8, s); r = crv(l, [10, 24, 45, 70, 92, Lg, Lg+8], [25.5, 25, 23.8, 21, 18, 15.5, 15.5]); rf = r*lerp(1., .93, sst(60, 110, l))*(1-.22*sst(Lg+2, Lg+8, l))
    spir = (l+7*np.sin(a+.8)+4*np.sin(a*2)-27)/27.; ph = spir % 1; wrap_ = .25*(.5*ph**1.5-1.1*g_(ph-1., .05)-.6*g_(ph, .04))*sst(24, 30, l)*sst(92, 84, l); fo = folds(a, l, 51, .20); cr = 3.0*(fo-.35)*np.interp(l, [24, 45, 66, 84, 100, 108], [.03, .14, .5, 1., .9, .5])*(.85+.25*np.cos(a-1.2+l*.05))
    c0 = EL+ax*(l*K)[..., None]+px(XS0-1.5*0, 0, GROUND)*0; P = c0+(sd*(np.cos(a)*rf)[..., None]+f*(np.sin(a)*(rf*1.02))[..., None])*K; e = (s*(Lg+8-l0)); cuff = 1.4*sst(3.4, 2.4, e)-.9*g_(e-4.2, .7)+.5*sst(17, 16, e)-.8*g_(e-18, .6)
    p = sheet(P, 3.4*K, (wrap_+cr+cuff)*K, wu=True, c=lerp(EL, WR, .5), bone='foreL', name='glove'); leather(p, LEA, 82, .8); p.col *= two(lerp(1, np.clip(.45+1.05*fo, .4, 1.3), sst(40, 80, l)))[:, None]; both(p)
def hand(side, curl):
    """gloved hand from soft capsules; curl 0 = hanging open as on the sheet, 1 = closed round a grip"""
    w = WR; ax = nrm(FIN-WR); back = nrm(A(0, 1, .0)-ax*ax[1]); fw = np.cross(back, ax); fw = fw if fw[0] > 0 else -fw            # ax to the fingers, back of the hand outwards, fw to the thumb
    P = lambda l, t, h: w+(ax*l+fw*t+back*h)*K; g = G(w-A(.075, .10, .185), w+A(.085, .10, .045), .00095)
    g.add(g.cap(P(-10, 0, 0), P(8, 0, 0), 15.5*K, 14*K)); 
    for t, l in ((11, 33), (4, 35), (-4, 34), (-11, 31)): g.add(g.cap(P(6, t*.55, 0), P(l, t, 1.5), 8.6*K, 7.0*K), .012)
    JO = []
    for i, (t, l0, seg, r) in enumerate(((12.2, 33, (18, 12, 9), 5.0), (4.1, 35, (20.5, 13.5, 9.5), 5.2), (-4.2, 34, (18.5, 12.5, 9), 4.9), (-12., 31, (14.5, 9.5, 8), 4.4))):
        q = P(l0, t, 1.5); ang = 0.; base = np.radians([8+3*i, 16, 12]) if curl < .5 else np.radians([78, 95, 62]); spread = (t*.017)*(1-curl)
        for j, (sg, b) in enumerate(zip(seg, base)):
            ang += b; dr = nrm(ax*np.cos(ang)-back*np.sin(ang)+fw*spread); q2 = q+dr*sg*K; g.add(g.cap(q, q2, r*K*(1.04-.07*j), r*K*(.98-.08*j)), (.004 if j == 0 else .002))
            if j: g.add(g.ball(q)-(r*(1.0-.05*j))*K, .004)
            JO.append((q, dr, r*(1.02-.05*j), j)); q = q2
    if curl < .5: th = [P(8, 10, -2), P(20, 19, -6), P(33, 25, -9), P(45, 26, -12)]
    else: th = [P(8, 10, -4), P(22, 18, -13), P(36, 17, -23), P(45, 7, -28)]
    for j, r in enumerate((8.2, 6.3, 5.3)): g.add(g.cap(th[j], th[j+1], r*K, (6.4, 5.5, 4.4)[j]*K), .010 if j == 0 else .003)
    p = g.mesh(bone='handL', name='hand'); p.smooth(4); n = p.normals(); s_ = p.v; D = 0*s_[:, 0]; dk = 0*D
    for q, dr, r, j in JO+[(th[1], nrm(th[1]-th[0]), 7.6, 1), (th[2], nrm(th[2]-th[1]), 6.2, 2)]:                      # gathered leather at every knuckle, on both sides
        u = (s_-q)@dr/K; rad = np.linalg.norm(s_-q-np.outer((s_-q)@dr, dr), axis=1)/K; m = sst(r*1.75, r*1.2, rad)*g_(u, 4.2 if j else 6.); wv = u+.9*noise(s_, 120, 3); g3 = g_(wv, .75)+g_(wv-3., .7)+g_(wv+3., .7); m = m*sst(-.55, .25, noise(s_, 95, 21)+.25)*(1 if j else .35); D += m*(.10-.50*np.clip(g3, 0, 1)); dk = np.maximum(dk, m*np.clip(g3, 0, 1))
    l_ = (s_-w)@ax/K; tt = (s_-w)@fw/K; bb = (s_-w)@back/K; aa = np.arctan2(tt, bb); fo = folds(aa, l_, 61, .24); m = sst(20, 6, l_); D += 1.5*(fo-.4)*m; m2 = sst(12, 20, l_)*sst(42, 34, l_); pw = folds(aa*1.2, l_+.7*tt, 67, .20); D += .8*(pw-.45)*m2
    sm = np.abs(tt-(4+.28*l_))*(bb < 30); D += (.5*g_(sm-1.3, .9)-.9*g_(sm, .6))*sst(2, 8, l_)*sst(36, 30, l_)                              # thumb seam
    push(p, D*K); push(p, .0003*fbm(s_, 90, 3, 4)); leather(p, LEA, 84, .8); p.col *= (1-.45*dk)[:, None]*lerp(1, np.clip(.5+fo, .45, 1.3), m)[:, None]*lerp(1, np.clip(.65+.7*pw, .5, 1.2), m2)[:, None]
    return p if side == 'L' else p.mirror()

# ------------------------------------------------------------------ cloths
def ragged(q, seed, amp, n=24):
    """torn hem: teeth of different width and depth; q in -1..1 -> 0..amp"""
    rg = np.random.default_rng(seed); x = np.sort(rg.uniform(-1, 1, n)); x = np.r_[-1.02, x, 1.02]; y = rg.uniform(0, 1, len(x)); y[::2] *= .35; return amp*(np.interp(q, x, y)*.8+.2*np.abs(noise(np.stack([q*9, 0*q, 0*q+seed], -1), 5., seed)))
def panel(back):
    """long cloth at the front (with the braided band) and at the back"""
    q, v = grid(620, 1300, -1, 1); a = np.abs(q); cor, mid = (757., 797.) if back else (760., 804.); bot = lerp(mid, cor, a**1.15)-ragged(q, 7+back, 30., 40 if back else 36)-9*np.abs(noise(np.stack([q*22, 0*q, 0*q+back], -1), 1., 9)); y = lerp(362., bot, v)
    hw = np.interp(y, [362, 390, 560, 700, 800], [33, 34.5, 43, 49, 50] if back else [35, 37, 45, 49, 50.5]); d = q*hw+1.2*np.sin(y*.02+q)*v; o = np.interp(y, [362, 390, 540, 700, 800], [0, 3, 4, 2, 0] if back else [0, 4.5, 14, 20, 21])-np.interp(y, [362, 480, 800], [0, 3, 15])*q**2
    f = (2.6*np.sin(q*7.5+1.2*np.sin(v*2.6)+back*1.3)+1.4*np.sin(q*15+2*v+1)*(1-v*.4))*sst(.02, .3, v)*(1.15 if back else .75); P = skirt(skirt_t(d, 540., bool(back)), np.minimum(y, 690.), 0.); X = (P[..., 0]/K+(o+f)*(-1 if back else 1)); P = px(XS0-X, d, y)
    e = edges(P, sides='u'); ev = edges(P, sides='v'); band = np.abs(d+0.); disp = .8*sst(3.6, 2.4, e)-.6*g_(e-4.4, .7)
    if not back: disp = disp+1.3*sst(8.6, 7.6, band)-.7*g_(band-9.6, .8)-1.3*g_(band, .9)-.5*g_(band-6.6, .5)
    p = sheet(P, 2.4*K, disp*K, c=px(XS0, 0, 560), bone='skirtB' if back else 'skirtF', name='panel'); cloth(p, BLUE, 90+back); hem = bot-y
    m = sst(-.10, .30, fbm(p.v*[1, 1, .6], 22, 4, 91+back)*.9+np.interp(two(hem), [0, 25, 90, 190], [.42, .12, -.22, -.62])); soil(p, m*.95)
    if not back:
        b = two(sst(8.8, 8., band)); t = paint(p, 'schlacke-eisen', .16, 5).mean(1); c = hexc('#5c534b')*np.clip((1+.5*fbm(p.v, 30, 4, 93))*t**1.2, .3, 1.8)[:, None]; c = c*two(1-.65*g_(band, 1.1)-.45*g_(band-6.6, .7)-.5*g_(band-9.2, .9))[:, None]; p.col = lerp(p.col, c, b[:, None]); p.team = p.team*(1-b)
    p.col *= two(1-.35*g_(e-4.6, 1.))[:, None]; p.thr = None; add(p)
def cloak():
    """wool cloak on the back, gathered under two clasps; flat outline measured from the sheet (pixels, centre 1497).
    q follows the threads of the cloth: evenly spread at the hem, bunched at the clasps, so the folds fan out from them."""
    q, v = grid(1700, 1500, -1, 1); a = np.abs(q); sg = np.sign(q); rag = ragged(q, 21, 26., 30)+sum(d_*np.clip(1-np.abs(q-c_-.012*np.sin(v*30))/w_, 0, 1)**.8 for c_, w_, d_ in ((-.63, .055, 46), (-.21, .035, 26), (.33, .060, 50), (.72, .045, 34)))+38*sst(.50, .85, noise(np.stack([q*3.4, 0*q, 0*q+2.], -1), 1., 31)*.5+.5)+13*np.abs(noise(np.stack([q*30, 0*q, 0*q], -1), 1., 8))+9*np.abs(noise(np.stack([q*85, 0*q, 0*q+3], -1), 1., 9))**1.5; bot = np.interp(a, [0, .3, .5, .62, .75, 1.], [888, 880, 866, 852, 842, 822])-rag; top = np.interp(a, [0, .16, .30, .68, .82, 1], [238, 235, 229, 229, 236, 250]); Y = lerp(top, bot, v); y = 152+(Y-224)*.985
    dt = sg*np.interp(a, [0, .16, .30, .68, .82, 1], [0, 26, 50, 64, 74, 82]); hw = np.interp(Y, [224, 239, 254, 269, 299, 344, 404, 524, 644, 764, 830, 890], [60, 76, 88, 95, 101, 108, 117, 130, 143, 157, 163, 165]); k = np.interp(Y, [230, 270, 330, 450, 640, 860], [0, .22, .42, .66, .86, 1.]); D = lerp(dt, sg*hw*a**.92, k)
    # many narrow folds, each one drawn between two valleys that wander on their own; they are bunched under the clasps and open towards the hem
    rg = np.random.default_rng(int(os.environ.get('FSEED', '7'))); N_ = 20; c1 = np.cumsum(np.exp(rg.normal(0, .62, N_+1)).clip(.32, 2.6)); c1 = -1.04+2.08*(c1-c1[0])/(c1[-1]-c1[0]); c0 = c1+rg.normal(0, .018, N_+1); vv = v[0]
    ph = rg.uniform(0, 6.28, (N_+1, 3)); Cv = lerp(c0[:, None], c1[:, None], vv[None]**1.3)+.040*np.sin(2.6*vv+ph[:, :1])*vv+.018*np.sin(6.1*vv+ph[:, 1:2])*vv**.5
    for _ in range(3): Cv[1:-1] = np.maximum(Cv[1:-1], Cv[:-2]+.024); Cv[1:-1] = np.minimum(Cv[1:-1], Cv[2:]-.024)
    # strength of every valley along its length: some begin at the clasp, some only further down, a few run out before the hem
    g_a = np.abs(c1); st = np.where(g_a < .2, rg.uniform(.10, .42, N_+1), np.where(rg.random(N_+1) < .35, rg.uniform(.12, .5, N_+1), 0.)); en = np.where((rg.random(N_+1) < .22) & (g_a < .9), rg.uniform(.62, .85, N_+1), 9.)
    Ev = sst(st[:, None]-.03, st[:, None]+.30, vv[None]+(st[:, None] == 0)*.12)*sst(en[:, None]+.12, en[:, None]-.12, vv[None])*rg.uniform(.35, 1.45, (N_+1, 1))*(1+.22*np.sin(5*vv[None]+ph[:, 2:]))
    qq = q[:, 0]; I = np.stack([np.clip(np.searchsorted(Cv[:, n], qq, 'right')-1, 0, N_-1) for n in range(len(vv))], 1); J = np.arange(len(vv))[None].repeat(len(qq), 0); L_, R_ = Cv[I, J], Cv[I+1, J]; W = np.clip(R_-L_, .02, .3)
    t_ = np.clip((q-L_)/(R_-L_), 0, 1)**np.exp(rg.normal(0, .30, N_))[I]; kv = lambda d: (1-d)**2.1; El, Er = Ev[I, J], Ev[I+1, J]; wide = np.clip((W/.10)**.6, .45, 1.5); dl, dr = El*kv(t_), Er*kv(1-t_)
    val = dl+dr; h = np.clip(1.12-val*1.05, -.1, 1.15)          # 1 on the ridge, 0 in the valley (used for the shade)
    amp = np.interp(v, [0, .04, .14, .35, .7, 1.], [2.2, 6.5, 13., 19., 26., 32.])*lerp(1., sst(.12, .34, a), sst(.22, .05, v)*.85); roll_ = (.42*np.sin(q*6.1+1.2+1.8*v)+.30*np.sin(q*10.7-2.2*v+.4))*sst(.10, .65, v)*sst(1.02, .85, a)
    D = D+(dl*(1-t_)-dr*t_)*np.interp(v, [0, .2, 1], [0, .8, 2.4])*np.sign(np.sin(I*2.4+1))
    small = 1.5*noise(np.stack([q*16, v*2.2, 0*q], -1), 1., 14)*sst(.05, .3, v)+.8*noise(np.stack([q*34+6*v, v*4, 0*q], -1), 1., 15)*sst(.03, .2, v); swag = 1.6*np.sin((Y-238)*.105-((D/54.)**2)*2.2)*sst(.0, .05, v)*sst(.30, .10, v)*sst(58, 26, np.abs(D))
    fold = amp*(.42-1.25*np.tanh(val*wide/1.25)+roll_)+small+swag+3.*fbm(np.stack([q*2.2, v*2.4, 0*q], -1).reshape(-1, 3), 1.6, 3, 5).reshape(q.shape)*sst(.05, .4, v)
    base = np.interp(y, [150, 162, 176, 195, 260, 340, 420, 560, 720, 820], [57, 63, 70, 77, 80, 81, 88, 102, 121, 134]); B = base-np.interp(y, [330, 480, 820], [.0004, .0020, .0022])*D**2+(lambda f_, lo: lo+np.logaddexp(0, (f_-lo)/2.5)*2.5)(fold, -7.-26*v)
    P = px(XS0+B, D, y); e = edges(P)
    hole = np.zeros(D.shape)                                  # torn holes near the hem, as on the sheet
    for hx, hy, rx, ry in ((-109, 726, 5, 20), (72, 796, 5.5, 17), (121, 617, 4, 12)): hole = np.maximum(hole, 1.35-np.hypot((D-hx)/rx, (Y-hy)/ry)-.35*noise(np.stack([D*.2, Y*.2, 0*D], -1), 1., 4))
    p = sheet(P, 4.2*K, (1.3*sst(5.5, 3.2, e)-.7*g_(e-6.4, .9))*K, c=px(XS0-60, 0, 480), bone='capeA', name='cloak'); cloth(p, BLUE, 100, 1., .12)
    m = sst(.0, .30, fbm(p.v*[1, 1, .55], 30, 5, 101)*1.0+np.interp(two(bot-Y), [0, 25, 90, 220, 700], [.40, .10, -.16, -.34, -.44]))+.7*two(sst(-.6, .6, hole)); soil(p, m*.85)
    dead = two(hole) > .5; p.f = p.f[~dead[p.f].any(1)]; p.col *= two(lerp(.42, 1.12, np.clip(h, 0, 1)**.8)*lerp(1., .9, sst(.3, 0, a)))[:, None]; add(p)
    # rolled collar between the clasps and the clasps themselves
    t = np.linspace(-1, 1, 9); L = px(XS0+np.array([44, 52, 58, 61, 62, 61, 58, 52, 44])+1, t*47, 156+9*(1-t**2)); p = tube(L, [7.5*K, 9.5*K, 10*K, 9.5*K, 7.5*K], 420, 90, up=(0, 0, 1), bone='chest', name='cloakroll', disp=lambda s, a: 2.2*K*np.sin(a*3+s*9+.8*np.sin(s*17))); add(soil(cloth(p, BLUE, 103, 1.), sst(.25, .6, fbm(p.v, 18, 4, 104))*.6))
    for s in (1, -1):
        c = px(XS0+50, s*51, 160); n = nrm(A(-.62, s*.35, .72)); x = nrm(np.cross(n, A(0, 1, 0))); z = np.cross(n, x); r, th = grid(130, 260, 0, 1, 0, 2*np.pi); h = 4.2*(1-r**2)+1.8*g_(r-.86, .07)-1.*g_(r-.72, .05)+.55*noise(np.stack([r*np.cos(th)*3.2, r*np.sin(th)*3.2, 0*r+s], -1), 1., 61)*(r < .7)
        P = c+(x*(r*np.cos(th)*10.5)[..., None]+z*(r*np.sin(th)*12.5)[..., None]+n*(h+7.5)[..., None])*K; add(steel(sheet(P, 2.4*K, c=c-n*.05, bone='chest', name='clasp'), 105+s, 1.1))

# ------------------------------------------------------------------ legs and boots
def ring(cx, cd, rx, rd, t, y): return px(cx-rx*np.cos(t), cd+rd*np.sin(t), y)
def crease(t, y, seed, fy=.17):
    """soft, slanting folds of worn leather that cross each other and fade out, 0..1"""
    n = lambda f, k: noise(np.stack([np.cos(t)*f, np.sin(t)*f, y*.022*f], -1).reshape(-1, 3), 1., seed+k).reshape(t.shape)
    a = np.sin(y*fy+2.3*np.sin(t-.6+seed)+2.4*n(1., 0)); b = np.sin(y*fy*1.35-2.5*np.sin(t+.9+seed)+2.4*n(1.2, 5)+1); m = sst(-.35, .35, n(1.3, 9))
    return np.clip(a, 0, 1)**1.5*m+np.clip(b, 0, 1)**1.5*(1-m)
def folds(t, y, seed, fy=.24):
    """worn leather that buckles: narrow slanted ridges that meet in a zigzag, soft hollows between, 0..1"""
    n = lambda f, k: noise(np.stack([np.cos(t)*f, np.sin(t)*f, y*.03*f], -1).reshape(-1, 3), 1., seed+k).reshape(np.shape(t))
    w = 1.5*n(1.1, 0)+.7*n(2.4, 3); r = lambda x: (1-np.abs(np.sin(x)))**1.15; a = r(y*fy+1.25*np.sin(2*t+seed)+w); b = r(y*fy*.88-1.35*np.sin(2*t+seed+.6)+w*.8+1.1); c = r(y*fy*1.9+2.*np.sin(3*t+1)+2.2*n(1.7, 7))
    return np.clip((.86*np.maximum(a, b*.85)+.14*c)*(.55+.75*sst(-.6, .5, n(1.3, 11)))+.08*n(3.2, 13)+.08, 0, 1.3)
def polyline(l, h, L):
    """distance to a line drawn in the side view (l forward, h up)"""
    L = np.array(L, float); d = np.full(np.shape(l), 1e3)
    for p, q in zip(L[:-1], L[1:]): u = q-p; k = np.clip(((l-p[0])*u[0]+(h-p[1])*u[1])/(u@u), 0, 1); d = np.minimum(d, np.hypot(l-p[0]-k*u[0], h-p[1]-k*u[1]))
    return d
BO = (622., 97.); BA = np.radians(10)
def boot():
    """one closed form from the side and front outline of the sheet; l forward, s outward, h up, all in pixels"""
    from skimage.measure import points_in_poly
    g = G(px(662, 38, 914), px(515, 146, 704), .0013); X = g.X/K+XS0; X = BO[0]-(XS0-g.X/K); Dd = g.Y/K-BO[1]; h = GROUND-(GROUND-g.Z/K); ca, sa = np.cos(BA), np.sin(BA); l = (X*ca+Dd*sa).astype('f'); s = (-X*sa+Dd*ca).astype('f'); y = 910-h
    Y = [700, 710, 750, 774, 794, 810, 830, 850, 872, 910]; T = lambda v: crv(y, Y, v).astype('f')
    cx, rx, cd, rd = T([623, 623, 623.5, 623.5, 622.5, 621, 620.8, 621, 623, 624]), T([33.8, 33.5, 29.8, 26.5, 23.6, 22.2, 23., 24.5, 26, 26]), T([82.5, 82.5, 85.5, 88.5, 91.5, 93, 94, 95, 95, 95]), T([30.5, 30, 27.2, 24, 21.4, 19.6, 19., 19.5, 20, 20])
    def dist(f): q = np.gradient(f, g.vox); q = np.sqrt(q[0]**2+q[1]**2+q[2]**2); return f/np.maximum(q, 3.)
    shaft = np.sqrt(((X-(BO[0]-cx))/rx)**2+((Dd-(cd-BO[1]))/rd)**2)-1; shaft = np.maximum(dist(np.broadcast_to(shaft, g.n).astype('f')), ((h-201.5)*K)); shaft = np.maximum(shaft, (30-h)*K)
    LX = [-33.5, -31.5, -26, -14, 4, 22, 42, 60, 76, 88, 95, 98]; HW = [3, 11, 17.5, 20.2, 19.6, 19.4, 22.5, 25., 24., 18.5, 10, 3]; HT = [30, 60, 72, 80, 82, 77, 54.5, 38.5, 31.5, 27.5, 22, 16]; SS = [0, 0, 0, 0, 0, 0, 1.5, 2.5, 2.8, 2., 1., .5]
    w, H, m = [crv(l, LX, v).astype('f') for v in (HW, HT, SS)]; out = np.maximum(-33.5-l, l-98).clip(0); up = np.clip((h-13)/(H-13), 0, 4)
    foot_ = (np.abs((s-m)/(w*(1-.06*np.clip(1-(h-12)/10, 0, 1))))**2.35+up**2.5)**(1/2.4)-1+out*.9; foot_ = dist(np.broadcast_to(foot_, g.n).astype('f'))
    g.d = smin(shaft.astype('f'), foot_.astype('f'), .020); z1 = crv(l, LH, LZ1); g.d = np.maximum(g.d, ((z1-2.5-h)*K).astype('f')); g.d = np.maximum(g.d, (h-201.5)*K).astype('f')
    p = g.mesh(bone='shinL', name='boot'); p.smooth(3); v = p.v; X = BO[0]-(XS0-v[:, 0]/K); Dd = v[:, 1]/K-BO[1]; h = v[:, 2]/K; l = X*ca+Dd*sa; s = -X*sa+Dd*ca; y = 910-h; t = np.arctan2(Dd-(crv(y, [700, 750, 800, 850], [82.5, 85.5, 92, 95])-BO[1]), X-(BO[0]-622)); N = p.normals(); top = np.clip(N[:, 2], 0, 1)
    VA = [(33, 74), (27, 73.5), (23, 70), (22, 64), (24, 57), (22.5, 50), (15, 41.5), (5, 35.5), (-1, 31.5), (-6, 27)]; HE = [(-34, 60), (-27, 58.5), (-18, 53), (-10, 43.5), (-5, 32), (-3, 18)]; dv, dh = polyline(l, h, VA), polyline(l, h, HE)
    inv = points_in_poly(np.c_[l, h], VA+[(-5, 0), (120, 0), (120, 90), (33, 90)]); inh = points_in_poly(np.c_[l, h], HE+[(-3, 0), (-60, 0), (-60, 60)]); m_ = np.clip(np.minimum(dv, dh)/7, 0, 1)*~inv*~inh
    fo = folds(t, y, 31, .165); A_ = np.interp(h, [40, 60, 78, 100, 122, 145, 175], [1.4, 3.0, 4.6, 4.6, 3.2, 1.3, .3])*(.55+.6*sst(-.5, .4, noise(v, 11, 77)))*(m_ if 1 else 1); D = A_*(fo-.40)
    # ball of the foot: three flat creases; vamp and heel cap lie on top with a stitched edge
    for l0, a in ((44, .5), (51, .8), (57.5, .7), (63, .4)): u = l-l0-2.2*np.sin(s*.13+l0)+.012*s**2; D += a*(.75*g_(u-2.4, 1.8)-1.1*g_(u, .8))*sst(24, 32, h)*inv
    step = lambda ins, d: np.where(ins, .9*sst(0, 1.6, d), 0)+1.*g_(d-1., .8)*ins-.7*g_(d, .6)*~ins-.45*g_(d-3.2, .5)*ins
    D += step(inv, dv)+step(inh, dh)*(1-inv)
    seam = np.abs(X-(-5-.02*(h-100)))*(np.abs(np.sin(t)) > .55); D += (.9*g_(seam, 1.1)-1.3*g_(seam-1.7, .5))*sst(60, 72, h)*~inv; bs = np.abs(s)*(l < -20); D += (-.8*g_(bs, .6)+.4*g_(bs-1.6, .8))*inh*sst(24, 28, h)
    D += 1.5*sst(4.6, 3.6, 201.5-h)*(np.abs(N[:, 2]) < .6)-.7*g_(201.5-h-6, .7)
    push(p, D*K); push(p, .0005*fbm(v, 60, 3, 3)-.00035*sst(.62, .85, ridged(v, 75, 3, 5))); leather(p, LEA, 112, .62); sh = np.clip(.42+1.05*fo, .4, 1.35); p.col *= lerp(1, sh, np.clip(A_/4, 0, 1)*.9)[:, None]*(1-.45*g_(np.minimum(dv, dh), 1.1))[:, None]; both(muddy(p, .7))
LH = [-40, -4, 6, 14, 26, 60, 84, 104]; LZ1 = [20, 19.5, 16.5, 13.5, 11, 10.5, 11.5, 13.5]; LZ0 = [11, 11, 8, 4.8, 1.2, 0, .6, 3.4]
def sole():
    LX = [-33.5, -31.5, -26, -14, 4, 22, 42, 60, 76, 88, 95, 98.5]; HW = [2, 11, 17.5, 20.2, 19.2, 18.8, 22.5, 25., 24., 18.5, 10, 0.]; SS = [0, 0, 0, 0, 0, 0, 1.5, 2.5, 2.8, 2., 1., .5]; o = px(BO[0], BO[1], 910); fx, sx = A(np.cos(BA), np.sin(BA), 0), A(-np.sin(BA), np.cos(BA), 0)
    lx = np.linspace(-33.5, 98.5, 500); hw = crv(lx, LX, HW)+1.9*np.clip(np.minimum(lx+36, 101-lx)/9, 0, 1)**.5; mid = crv(lx, LX, SS)
    for x0, x1, nm in ((-34, 99, 0), (-34, 1.5, 1)):
        k = (lx >= x0) & (lx <= x1); O = np.r_[np.c_[lx[k], (mid+hw)[k]], np.c_[lx[k], (mid-hw)[k]][::-1]]; O = np.r_[O, O[:1]]; c = np.r_[0, np.cumsum(np.linalg.norm(np.diff(O, axis=0), axis=1))]; s, th = grid(1100, 170, 0, 1, 0, 1, wrap=True); q = np.stack([np.interp(s*c[-1], c, O[:, i]) for i in (0, 1)], -1)
        r_ = np.interp(th, [0, .36, .40, .43, .57, .60, .64, 1], [0, .965, .99, 1., 1., .99, .965, 0]); f = np.interp(th, [0, .40, .43, .57, .60, 1], [0, 0, .1, .9, 1, 1]); C = O.mean(0); L = np.where(r_ < .9, C[0]+(q[..., 0]-C[0])*r_, q[..., 0]-(1-r_)*30*np.sign(q[..., 0]-C[0])*.4); S_ = np.where(r_ < .9, C[1]+(q[..., 1]-C[1])*r_, q[..., 1]*r_)
        z = lerp(crv(L, LH, LZ1), crv(L, LH, LZ0), f) if not nm else lerp(crv(L, LH, LZ0)+1.5, 0*L, f); z = z-.5*g_(f-.45, .08)*0
        p = Part((o+(fx*L[..., None]+sx*S_[..., None]+A(0, 0, 1)*z[..., None])*K).reshape(-1, 3), grid_f(*s.shape, True, False), (.5,)*3, .8, bone='footL', name='sole').orient(); push(p, .0007*fbm(p.v, 40, 3, 7+nm)); both(muddy(leather(p, hexc('#2b231d'), 116+nm, .8), 1.))
def legs():
    t, v = grid(700, 800, -np.pi, np.pi, wrap=True); y = lerp(395., 742., v); Y = [395, 450, 560, 640, 676, 700, 742]
    cx, cd, rx, rd = [crv(y, Y, T) for T in ([612, 612, 615, 617, 619, 622.5, 623], [36, 46, 66, 77, 80, 82, 83], [30, 34, 39, 38.5, 36, 32, 27], [43, 42, 36, 31, 28.5, 28, 23])]
    n = noise(np.stack([np.cos(t)*1.2, np.sin(t)*1.2, y*.02], -1).reshape(-1, 3), 1., 12).reshape(t.shape); w = 3.2*(folds(t, y, 12, .11)-.4)*sst(600, 660, y)*sst(716, 700, y)+1.*np.sin(t*4+y*.03)*sst(712, 700, y)-3.*sst(698, 712, y); seam = -1.*g_(np.sin((t-np.pi/2)/2), .012)
    p = sheet(ring(cx, cd, rx+w, rd+w, t, y), 2.6*K, seam*K, wu=True, c=px(618, 80, 600), bone='thighL', name='trousers'); both(leather(p, LEA, 110, .75))
    g = G(px(690, -100, 470), px(560, 100, 350), .005); g.add(g.ell(px(610, 0, 415), (38*K, 62*K, 48*K))); p = g.mesh(bone='hips', name='under'); add(leather(p, DARK, 111))
    boot(); sole()
def muddy(p, k=1.):
    y = p.v[:, 2]; m = sst(.28, .0, y)*sst(-.35, .3, fbm(p.v, 13, 4, 6)); p.col = lerp(p.col, hexc('#5a4c3e')*np.clip(1+.5*fbm(p.v, 45, 3, 8), .5, 1.5)[:, None], (.24*k*m)[:, None].clip(0, .85)); p.rough = np.clip(p.rough+.25*m, 0, .97); return p

# ------------------------------------------------------------------ weapon and helmet (sheet: right part)
def sword(at, a, flat, bone='itemR'):
    """at = middle of the grip, a = blade direction, flat = normal of the blade's flat side. Grip 118..206, guard 212, blade to 842."""
    a = nrm(A(*a)); f = nrm(A(*flat)-a*(A(*flat)@a)); e = np.cross(a, f); O = 184.; W = lambda y, s, h: at+(a*(np.asarray(y, float)-O)[..., None]+e*np.asarray(s, float)[..., None]+f*np.asarray(h, float)[..., None])*K
    l, t = grid(1500, 150, 0, 1, 0, 2*np.pi, wrap=False); y = lerp(209, 842, l); w = crv(y, [209, 225, 400, 600, 740, 800, 830, 842], [14.2, 14.2, 13, 11, 9, 6.6, 3.6, .1]); c = np.cos(t); s = w*np.sign(c)*np.abs(c)**.9; q = np.abs(s)/np.maximum(w, .1); h = 4.6*(1-q**1.35)*crv(y, [209, 600, 842], [1., .85, .3]); fu = sst(4.0, 2.4, np.abs(s))*sst(700, 640, y); h = (h*(1-.42*fu))*np.sign(np.sin(t)+1e-9)
    p = Part(W(y, s, h).reshape(-1, 3), grid_f(*l.shape, False, False), (.5,)*3, .3, 1., bone=bone, name='blade').orient(); steel(p, 130, 1.25, .5, .8); p.col = lerp(p.col, EDGE*1.05, (sst(.82, .97, q)*.6).ravel()[:, None]); p.col *= (1-.45*g_(np.abs(s)-3.6, .8)*(y < 700)).ravel()[:, None]; p.rough = np.clip(p.rough-.12, .24, .9); add(p)
    z = np.linspace(-1, 1, 15); q = tube(W(212+6*np.abs(z)**2.2-1, z*50, 0*z), [K*r for r in (4.8, 5., 4.6, 4.5, 4.8, 5.6, 7.2, 8.4, 7.2, 5.6, 4.8, 4.5, 4.6, 5., 4.8)], 420, 60, flat=1.15, up=f, bone=bone, name='guard'); add(steel(q, 131, 1.1))
    add(leather(tube(W(np.linspace(110, 209, 5), np.zeros(5), np.zeros(5)), [6.6*K, 7.6*K, 9.2*K, 9.4*K, 10.*K], 520, 90, flat=.86, up=f, bone=bone, name='grip', disp=lambda t, b: K*(1.7*np.abs(np.sin(t*np.pi*8.5+b/2+.4*np.sin(b*2)))**.55-1.)), hexc('#4a3a34'), 132, 1.1))
    r, th = grid(260, 200, 0, 1, 0, 2*np.pi, wrap=False); y = np.interp(r, [0, .04, .2, .34, .42, .5, .66, .88, 1], [80, 80.2, 82, 87, 92, 96, 102, 109, 114]); R = np.interp(r, [0, .04, .2, .34, .42, .5, .66, .88, 1], [0, 3.5, 11, 16, 17, 15.5, 10.5, 7.6, 7.6]); R2 = np.interp(r, [0, .2, .42, .66, 1], [0, 6.2, 8., 7.4, 7.]); P = W(y, R*np.cos(th), np.minimum(R, R2)*np.sin(th)); p = Part(P.reshape(-1, 3), grid_f(*r.shape, False, False), (.5,)*3, .4, 1., bone=bone, name='pommel').orient(); add(steel(p, 133, 1.15))
def helmet():
    """not worn in the game picture; separate part. Rests on the head: sheet y 26 -> y 18 on the figure"""
    B = 'head'; dy = -9.; cx = 616.; Y = [26, 28, 36, 51, 71, 91, 111, 140, 165, 172, 197]; HW_ = [0, 13, 24, 43, 55, 60, 61.5, 57.5, 60, 61, 61]; HD = [0, 14, 28, 50, 63, 68, 70, 67, 71, 73, 74]
    def srf(t, y, o=0.): w, d = crv(y, Y, HW_)+o, crv(y, Y, HD)+o; return px(cx-d*np.cos(t), w*np.sin(t), y+dy)
    face = lambda t: np.interp(np.abs(t), [0, .70, .80, .92, 1.02, 1.12, 1.6, 2.2, np.pi], [104, 104, 118, 150, 197, 192, 172, 172, 172])
    t, v = grid(1300, 700, -np.pi, np.pi, wrap=True); y = lerp(26.5, face(t), v**.9); P = srf(t, y); e = edges(P, True, 'v'); comb = (np.abs(P[..., 1])/K); cr = (3.*sst(6.5, 4.5, comb)+1.2*g_(comb, 1.5))*(y < 93)*(np.abs(np.sin(t)) < 2); bd = 2.*sst(-1, 1, y-88-3*np.cos(t))*sst(1, -1, y-104-3*np.cos(t))
    add(steel(sheet(P, 3.4*K, (cr+bd+rolled(e, 3.2, 1.6)*(v > .5))*K, wu=True, c=px(cx, 0, 100+dy), bone=B, name='helm'), 140, .95))
    a = A(.25, .75, 1.3, 1.9, 2.5); a = np.r_[a, -a]; C = srf(a, 96+3*np.cos(a), 4.); add(studs(C, nrm((C-px(cx, 0, 96+dy))*[1, 1, 0]), 2.6, B, 141))

# ------------------------------------------------------------------ the head thread's head (placeholder until the final one)
def head_parts(step=1):
    b = open(HEAD+os.environ.get('HEADFILE', 'yrsa.glb'), 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20+n]); B = b[28+n:]; T = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; C = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}; out = []
    def acc(i): a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; o = v.get('byteOffset', 0)+a.get('byteOffset', 0); c = C[a['type']]; dt = np.dtype(T[a['componentType']]); assert not v.get('byteStride') or v['byteStride'] == dt.itemsize*c; q = np.frombuffer(B, dt, a['count']*c, o).reshape(-1, c); return q/np.iinfo(dt).max if a.get('normalized') else q
    im = {k: np.asarray(Image.open(HEAD+f).convert('RGB')).astype(float)/255 for k, f in dict(face='Face_C.webp', back='Back_C.webp', eyeL='Eye_C.webp', eyeR='Eye_C.webp', hair='Hair_C.webp').items()}
    for m in j['meshes']:
        p = m['primitives'][0]; at = p['attributes']; v = acc(at['POSITION']).astype(float); f = acc(p['indices']).reshape(-1, 3).astype(int); nm = m['name']; c = np.full((len(v), 3), .05)
        if nm in im and 'TEXCOORD_0' in at: a = im[nm]; uv = acc(at['TEXCOORD_0']); c = np.stack([map_coordinates(a[..., k], [(uv[:, 1] % 1)*a.shape[0]-.5, (uv[:, 0] % 1)*a.shape[1]-.5], order=1, mode='nearest') for k in range(3)], 1)**2.2
        if nm in ('hair', 'fein'):
            c = np.broadcast_to(hexc('#5a3322'), c.shape)*(c.mean(1, keepdims=True)/max(c.mean(), 1e-3) if nm == 'hair' else 1.)
            if 'COLOR_0' in at: q = acc(at['COLOR_0'])[:, :3].astype(float); q = q/(255 if q.max() > 1.01 else 1); l = q.mean(1, keepdims=True); c = hexc('#6e3a22')*np.clip(l/np.median(l), .35, 2.2)*np.clip(c.mean(1, keepdims=True)/c.mean(), .5, 1.8)
        out.append(Part(np.stack([v[:, 2], v[:, 0], v[:, 1]], 1)+HEAD_AT, f, c, .55 if nm not in ('eyeL', 'eyeR') else .15, bone='head', name='kopf_'+nm))
    return out

def make(q=.5, only=None, hands='game', cloak_on=True, head=False, helm=False, sheet_sword=False):
    """hands: 'game' = right fist on the sword, 'sheet' = both hanging, sword left out"""
    ek.Q = q; parts.clear(); steps = dict(cuirass=cuirass, gorget=gorget, strap=strap_plates, belt=belt, fauld=fauld, skirt=skirt_feathers, shoulder=shoulder, arm=arm, front=lambda: panel(0), back=lambda: panel(1), legs=legs)
    for k, f in steps.items():
        if only is None or k in only: f()
    if only is None or 'hand' in only:
        c = 1. if hands == 'game' else 0.; add(hand('L', c)); add(hand('R', c))
        if hands == 'game': sword(*grip())
    if cloak_on and (only is None or 'cloak' in only): cloak()
    if helm: helmet()
    if head: add(*head_parts())
    return list(parts)
def grip():
    ax = nrm(FIN-WR); back = nrm(A(0, 1, 0)-ax*ax[1]); fw = np.cross(back, ax); fw = fw if fw[0] > 0 else -fw; c = WR+(ax*46-back*15.5)*K; M = A(1, -1, 1); return c*M, (fw+ax*.05)*M, back*M
