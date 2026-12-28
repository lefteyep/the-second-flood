"""Third round for the Bronzehorn pictures: the felt becomes woven wool and the zigzag finer. Works on the finished game pictures, the shape file stays.
python3 gewebe.py <folder with the old bronzehorn_c|n|x.webp> <target folder>"""
import sys, numpy as np, cv2
from PIL import Image
alt, neu = sys.argv[1:3]; L = lambda k: np.asarray(Image.open(f'{alt}/bronzehorn_{k}.webp').convert('RGB')).astype(np.float32)/255
C, N, X = L('c').copy(), L('n').copy(), L('x').copy()
st = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
def rausch(S, f, seed, o=3):
    r = np.random.default_rng(seed); out = np.zeros(S, np.float32); a = 1.
    for k in range(o): out += a*cv2.resize(r.normal(0, 1, (int(f[0]*2**k)+3, int(f[1]*2**k)+3)).astype(np.float32), (S[1], S[0]), interpolation=cv2.INTER_CUBIC); a *= .55
    return out/1.2
def garn(a, b, seed, g=.034, ga=None, S=None):
    """soft 2/2 twill: a runs along the weft, b across it. Uneven, fuzzy yarn. Returns height 0..1, tone per yarn, weft number"""
    ga = ga or g; r = np.random.default_rng(seed); S = a.shape; w1, w2, fl = rausch(S, (S[0]/40, S[1]/40), seed+40, 2), rausch(S, (S[0]/40, S[1]/40), seed+41, 2), rausch(S, (S[0]/5, S[1]/5), seed+42, 2); a = a+.20*ga*w1; b = b+.22*g*w2; i = np.floor(a/ga).astype(int); j = np.floor(b/g).astype(int); fa = (a/ga) % 1; fb = (b/g) % 1; oben = (i+j) % 4 < 2
    q = ((i+j) % 4+fa)/2; p = ((i+j) % 4-2+fb)/2; h = np.where(oben, np.sqrt(np.clip(1-(2*fb-1)**2, 0, 1))*(.62+.38*np.sin(np.pi*np.clip(q, 0, 1))), .82*np.sqrt(np.clip(1-(2*fa-1)**2, 0, 1))*(.62+.38*np.sin(np.pi*np.clip(p, 0, 1)))); tj, ti = r.normal(0, 1, 4096), r.normal(0, 1, 4096); t = np.where(oben, tj[j % 4096], .5*ti[i % 4096]); h = cv2.GaussianBlur(h.astype(np.float32), (0, 0), 1.1)+.10*fl
    return h.astype(np.float32), t.astype(np.float32), j
def linie(d, w, weich): return st(w+weich, w-weich, np.abs(d))
def legen(s, c, h, x, m, mpp, k=1.):
    """c, h, x only where mask m; normal from the height"""
    gy, gx = np.gradient(cv2.GaussianBlur(h.astype(np.float32), (0, 0), .7)); n = np.stack([-gx/mpp*k, gy/mpp*k, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); m = m[..., None]; C[s] = C[s]*(1-m)+c*m; N[s] = N[s]*(1-m)+(n*.5+.5)*m; X[s] = X[s]*(1-m)+x*m
def stufig(ph, stufen): return np.round(np.abs(2*(ph % 1)-1)*stufen)/stufen*2-1          # stepped zigzag -1..1, one unbroken line
def zickzack(ph, stufen, breit):
    """lower and upper edge of a stepped zigzag line; the risers are filled, so it never breaks"""
    A_ = [stufig(ph+e, stufen) for e in np.linspace(-breit, breit, 5)]; return np.min(A_, 0), np.max(A_, 0)
def abstand(v, lo, hi): return np.maximum(np.maximum(lo-v, v-hi), 0)
def dach(x0, y0, n, m, hole, nz, seed, amp, dicke):
    s = np.s_[y0:y0+n, x0:x0+n]; mpp = 2*m/n; v, u = (np.mgrid[0:n, 0:n].astype(np.float32)+.5)*mpp-m; r = np.hypot(u, v); th = np.arctan2(v, u)
    alt_c, team = C[s].copy(), st(.2, .4, X[s][..., 2])*(X[s][..., 2] < .476); zone = st(hole*1.00, hole*1.03, r)*st(m*.985, m*.97, r); filz = np.median(alt_c[(team > .9)], 0); band = np.median(alt_c[(team < .1) & (r > hole*1.15) & (r < m*.9)], 0)
    # weave: weft runs around the roof, warp down it; the number of warp yarns doubles outward so that they keep their width
    lag = np.floor(np.log2(np.maximum(r, .05)/hole)*1.).clip(0, 4); nk = np.round(2*np.pi*hole*1.35/.040/2)*2*2**lag; h, t, j = garn(th/(2*np.pi)*nk, r, seed, .036, 1.); rg = np.random.default_rng(seed+3); streif = np.repeat(rg.normal(0, 1, 200), rg.integers(2, 6, 200))[:400]; w = streif[j % 400]
    alter = rausch((n, n), (7, 7), seed+1, 4); schatt = 1-.34*st(hole*1.55, hole, r); f = (.76+.30*h)*(1+.085*t+.075*w+.05*alter)*schatt; H = h*.010
    rm = hole+(m-hole)*.62; lo, hi = zickzack(th/(2*np.pi)*nz, 5, dicke*.8/(2*np.pi*rm/nz)); d = abstand(r, rm+amp*lo, rm+amp*hi); wei = mpp*.8; b = linie(d, dicke, wei)
    for q, dd in ((-1, .30), (1, .30)): b = np.maximum(b, linie(r-(rm+q*(amp+dd)), dicke*.42, wei)); 
    dunkel = np.maximum(linie(d, dicke+.035, wei), 0)-b; dunkel = np.clip(dunkel, 0, 1)
    c = filz*f[..., None]*1.06; c = c*(1-.42*dunkel[..., None]); c = c*(1-b[..., None])+band*((.80+.26*h)*(1+.07*t+.05*alter)*schatt)[..., None]*.94*b[..., None]; H = H+.006*b
    naht = np.zeros((n, n), np.float32); a = (th/(2*np.pi)*12) % 1; naht = np.exp(-(np.minimum(a, 1-a)*2*np.pi*r/12/.014)**2); c = c*(1-.10*naht*(1-b))[..., None]; H = H-.004*naht      # hardly visible: dark seams from the middle read as spokes
    x = np.stack([np.full((n, n), .94), np.zeros((n, n)), .451*(1-b)], -1).astype(np.float32); legen(s, c, H, x, zone, mpp, 1.); print('roof', x0, y0, 'felt', filz.round(2), 'band', band.round(2))
def fahne(x0, y0, w, h_, breit, seed, muster):
    s = np.s_[y0:y0+h_, x0:x0+w]; mpp = breit/w; v, u = (np.mgrid[0:h_, 0:w].astype(np.float32)+.5)*mpp; hoch = h_*mpp; team = (X[s][..., 2] > .2) & (X[s][..., 2] < .476); filz = np.median(C[s][team], 0); band = np.median(C[s][~team], 0) if (~team).mean() > .02 else filz*1.3
    h, t, j = garn(u, v, seed, .026); alter = rausch((h_, w), (6, 3), seed+1, 4); fa = np.sin(u*2*np.pi/.42+.8*rausch((h_, w), (2, 2), seed+2, 2)); f = (.76+.30*h)*(1+.08*t+.05*alter+.06*fa); b = np.zeros((h_, w), np.float32); wei = mpp*.8
    if muster:
        b = np.maximum(b, st(breit/2-.055-wei, breit/2-.055+wei, np.abs(u-breit/2))); b = np.maximum(b, np.maximum(st(.06+wei, .06-wei, v), st(hoch-.12-wei, hoch-.12+wei, v)))
        for y1 in (.42, .66, .90, 1.60, 1.84): lo, hi = zickzack((u-breit/2)/.27+.5, 4, .016/.27); b = np.maximum(b, linie(abstand(v, y1+.055*lo, y1+.055*hi), .017, wei))
        for y1 in (.27, 1.05, 1.45, 1.99): b = np.maximum(b, linie(v-y1, .010, wei))
    c = filz*f[..., None]*1.05*(1-b[..., None])+band*((.80+.26*h)*(1+.06*t+.04*alter))[..., None]*.94*b[..., None]; c = c*(1-.25*st(hoch-.6, hoch, v))[..., None]; x = np.stack([np.full((h_, w), .94), np.zeros((h_, w)), .451*(1-b)], -1).astype(np.float32); legen(s, c, h*.008+.02*fa*.5, x, np.ones((h_, w), np.float32), mpp, 1.)
dach(0, 0, 2048, 4.9, .36*4.9, 34, 17, .26, .052); dach(2048, 0, 1024, 3.4, .30*3.4, 26, 18, .21, .046); dach(3072, 0, 1024, 2.2, .12*2.2, 18, 19, .17, .038)
fahne(1024, 3072, 512, 1024, 1.2, 31, True); fahne(1920, 3584, 640, 256, 2.5, 32, False)
for k, a, q in (('c', C, 90), ('n', N, 88), ('x', X, 86)): Image.fromarray((np.clip(a, 0, 1)*255+.5).astype('u1')).save(f'{neu}/bronzehorn_{k}.webp', quality=q, method=2)
