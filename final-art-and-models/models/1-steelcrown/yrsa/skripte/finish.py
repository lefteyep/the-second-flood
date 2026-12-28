"""python finish.py DIR [size=2048] : last painting pass in texture space, in the terms of the browser game (materials.js).
Knows for every texel where it lies on the figure, so wool, dirt, worn edges and scratches are painted without a new export. Writes DIR/T_Yrsa_{C,O,N}_spiel<size>.png"""
import sys, json, struct, numpy as np; sys.path.append('/mnt/project-files/footmen/modelle/methode')
from PIL import Image
from scipy.ndimage import gaussian_filter as gf, distance_transform_edt
from scipy.spatial import cKDTree
Image.MAX_IMAGE_PIXELS = None
D = sys.argv[1]; SZ = int(sys.argv[2]) if len(sys.argv) > 2 else 2048; rg = np.random.default_rng(7)
lin = lambda c: np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4); srgb = lambda c: np.where(c <= .0031308, c*12.92, 1.055*np.maximum(c, 1e-9)**(1/2.4)-.055)
ss = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1)); Y3 = np.array([.2126, .7152, .0722]); hx = lambda *c: lin(np.array(c)/255.)
def load(ch, mode): im = Image.open(f'{D}/T_Yrsa_{ch}.png').convert(mode); return np.dstack([np.asarray(c.resize((SZ, SZ), Image.LANCZOS) if im.width != SZ else c) for c in im.split()]).astype(np.float32)/255
# ---- mesh and position map
d = open(f'{D}/glb/Yrsa_voll.glb', 'rb').read(); n = struct.unpack('<I', d[12:16])[0]; j = json.loads(d[20:20+n]); B = d[28+n:]; CT = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; NC = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)
def acc(i): a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; return np.frombuffer(B, CT[a['componentType']], a['count']*NC[a['type']], v.get('byteOffset', 0)+a.get('byteOffset', 0)).reshape(a['count'], -1)
p = j['meshes'][0]['primitives'][0]; A = p['attributes']; g = acc(A['POSITION']); V = np.c_[g[:, 2], g[:, 0], g[:, 1]].astype(np.float32); g = acc(A['NORMAL']); NV = np.c_[g[:, 2], g[:, 0], g[:, 1]].astype(np.float32); UV = acc(A['TEXCOORD_0']).astype(np.float64); F = acc(p['indices']).reshape(-1, 3).astype(int); J = acc(A['JOINTS_0']).astype(int); W = acc(A['WEIGHTS_0']).astype(np.float32); W = W/W.sum(1, keepdims=True)
NM = 'root hips spine chest head jaw capeA capeB skirtF skirtB armL foreL handL itemL thighL shinL footL armR foreR handR itemR thighR shinR footR neck capeC capeL capeR braid padL padR braid2'.split(); jw = lambda *q: sum((W*(J == NM.index(x))).sum(1) for x in q)
cape = jw('capeA', 'capeB', 'capeC', 'capeL', 'capeR')
# valleys of the cloak: how far a point lies under the smoothed cloth around it, for wide folds and for creases
ci = np.flatnonzero(cape > .02); vd = np.zeros((len(V), 2), np.float32)
if len(ci):
    q = V[ci]; nn = NV[ci]; out = nn[:, 0] < 0; t = cKDTree(q[::3]); 
    for k, r in enumerate((.055, .018)):
        kd = 60 if k == 0 else 16; dd, ii = t.query(q, k=kd*6 if k == 0 else 24, distance_upper_bound=r, workers=-1); ok = np.isfinite(dd); Q = q[::3][np.where(ok, ii, 0)]; same = (np.einsum('nkj,nj->nk', nn[::3][np.where(ok, ii, 0)], nn) > -.2)&ok; m = (Q*same[..., None]).sum(1)/np.maximum(same.sum(1), 1)[:, None]; vd[ci, k] = np.where(same.sum(1) > 3, ((q-m)*nn).sum(1), 0)
AT = np.c_[V, NV, cape, vd, jw('chest', 'spine'), jw('skirtF', 'skirtB'), jw('itemR')].astype(np.float32); M = np.zeros((SZ, SZ, AT.shape[1]), np.float32); hit = np.zeros((SZ, SZ), bool)
P = UV[F]*SZ-.5; lo = np.floor(P.min(1)).astype(int); hi = np.ceil(P.max(1)).astype(int); ext = (hi-lo+1).max(1); e1, e2 = P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]; det = e1[:, 0]*e2[:, 1]-e1[:, 1]*e2[:, 0]; good = np.abs(det) > 1e-9
for lim0, lim in ((0, 4), (4, 8), (8, 16), (16, 32), (32, 64), (64, 160), (160, 420), (420, 1100), (1100, 4200)):
    S = np.flatnonzero((ext > lim0) & (ext <= lim) & good); a, b = np.meshgrid(np.arange(lim), np.arange(lim)); off = np.stack([a.ravel(), b.ravel()], 1)
    for s in np.array_split(S, max(1, len(S)*lim*lim//4000000+1)):
        if not len(s): continue
        X = lo[s][:, None]+off[None]; q = X-P[s, 0][:, None]; w1 = (q[..., 0]*e2[s, 1][:, None]-q[..., 1]*e2[s, 0][:, None])/det[s][:, None]; w2 = (e1[s, 0][:, None]*q[..., 1]-e1[s, 1][:, None]*q[..., 0])/det[s][:, None]; w0 = 1-w1-w2; tol = -1e-4; ok = (w0 >= tol) & (w1 >= tol) & (w2 >= tol) & (X >= 0).all(-1) & (X < SZ).all(-1); r, c = np.nonzero(ok); f = F[s[r]]; x = X[r, c]; w = np.stack([w0[r, c], w1[r, c], w2[r, c]], 1).astype(np.float32)
        M[x[:, 1], x[:, 0]] = np.einsum('nk,nkj->nj', w, AT[f]); hit[x[:, 1], x[:, 0]] = True
ix = distance_transform_edt(~hit, return_distances=False, return_indices=True); M = M[ix[0], ix[1]]; pos, nor, cp, val, crs, che, skr = M[..., :3], M[..., 3:6], M[..., 6], M[..., 7], M[..., 8], M[..., 9], M[..., 10]; print('covered', hit.mean().round(2), 'largest triangle', ext.max())
# ---- smooth 3D noise without seams
def noise(q, f, s):
    r = np.random.default_rng(s).random((32, 32, 32), np.float32); x = q*f; i = np.floor(x).astype(np.int32); t = x-i; t = t*t*(3-2*t); i &= 31; k = (i+1) & 31; o = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): o = o+r[(k if a else i)[..., 0], (k if b else i)[..., 1], (k if c else i)[..., 2]]*(t[..., 0] if a else 1-t[..., 0])*(t[..., 1] if b else 1-t[..., 1])*(t[..., 2] if c else 1-t[..., 2])
    return o
def turn(s): return np.linalg.qr(np.random.default_rng(900+s).normal(size=(3, 3)))[0].astype(np.float32)
def fbm(q, f, s, o=4): return sum(noise(q@turn(s+k)+3.7*k, f*2.03**k, s+k)*.5**k for k in range(o))/sum(.5**k for k in range(o))      # every octave turned, or the grid shows as a print on the cloth
C = load('C', 'RGBA'); O = load('O', 'RGB'); N = load('N', 'RGB'); N = N.copy(); N[..., 1] = 1-N[..., 1];      # the bake (egame.py) writes green down, the browser wants green up
from ygemalt import TEAM, MUTE
col = lin(C[..., :3]); b0 = np.clip(C[..., 3]/MUTE, 0, 1)[..., None]; col = col*(1-b0*MUTE+b0*MUTE*TEAM); L0 = col@Y3; metal = O[..., 2]; occ = O[..., 0]; me = metal > .05     # the painted colours as they are meant to look
Z = pos[..., 2]; D_ = pos[..., 1]; cl = cp > .02; cl &= ~me; team = (b0[..., 0] > .2) & ~me; roll = (np.hypot(pos[..., 0]+.09, 0) < .2) & (Z > 1.5) & ~cl & (che > .5) & team; from scipy.ndimage import binary_closing; panel = (skr > .3) & ~me & binary_closing(team, iterations=6) & ~cl
base = np.empty_like(col); mask = np.zeros((SZ, SZ), np.float32); rough = O[..., 1].copy(); hgt = np.zeros((SZ, SZ), np.float32)
base[:] = col
# ---- wool: dark, heavy, woven; g = brightness before the team colour, mask .8 gives the hue of the model sheet
def wool(m, zh, seed, g0, sharp=1.):
    q = pos[m]; u = q[:, 1]+.35*q[:, 0]; z = q[:, 2]; paint_ = L0[m]/np.median(L0[m]); f1 = fbm(q, 9, seed); f2 = fbm(q, 42, seed+10); f3 = fbm(q*[1, 1, .35], 130, seed+20, 3)
    weave = .5+.25*np.sin(u*2*np.pi/.0068+1.5*noise(q, 60, seed+3))+.25*np.sin(z*2*np.pi/.0068+1.5*noise(q, 60, seed+4)); hgt[m] = weave*.5+f3*1.9
    fold = 1-.62*sharp*ss(.002, -.012, val[m])-.40*sharp*ss(.0005, -.0035, crs[m])+.75*sharp*ss(.001, .013, val[m]); g = g0*np.clip(fold, .24, 1.8)*(.72+.56*f1)*(.55+.90*f3)*(.84+.32*weave)*np.clip(paint_, .55, 1.7)**.55*(.55+.45*ss(.25, .95, occ[m]))
    worn = ss(.004, .014, val[m])*ss(.50, .62, f2)*.8                              # rubbed ridges
    wornr = ss(.002, .012, val[m]); h = np.clip((z-zh)/.95, 0, 1); f4 = fbm(q*[1, 1, .7]+.012*np.stack([f2, f1, f3], 1), 210, seed+30, 4); dirt = ss(.63, .79, f4*.62+f3*.24+f1*.18+.23*np.exp(-h/.08)+.055*np.exp(-h/.35)+.05*wornr)*(.38+.62*np.exp(-h/.35)); dust = .75*np.exp(-h/.06)*ss(.45, .75, f2+.3*(f1-.5)); return g, np.clip(dirt*.9+dust*(1-dirt), 0, .95), worn, f3, f2
RUST, DUST = hx(98, 84, 69), hx(90, 82, 72); TT = np.array([.0369, .1010, .3014])*1.32
def cloth(m, zh, seed, g0, k, sharp=1., soil=1.):
    g, di, wo, f3, f2 = wool(m, zh, seed, g0, sharp); di = di*soil; mk = k*(1-di)*(1-.35*wo); b = np.repeat((g*(1+.55*wo))[:, None], 3, 1); dc = (RUST*(.55+.9*f3)[:, None]*.6+DUST*.4*(.6+.8*f2)[:, None])*np.clip(g/g0, .35, 1.3)[:, None]; base[m] = b*[.80, 1.03, 1.08]*(1-di[:, None])+dc*di[:, None]; mask[m] = mk; rough[m] = np.clip(.93+.05*di, 0, 1)
if cl.any():
    hem = np.percentile(Z[cl], .5); G0 = float(json.loads(sys.argv[3])['wool']) if len(sys.argv) > 3 else .038; cloth(cl, hem, 11, G0*1.25, .88, 1., .55)
    # woven band in the team colour along both side edges: shows the outline of the cloak in a crowd
    hw = np.interp(pos[..., 2], [.04, .14, .28, .53, .78, 1.03, 1.16, 1.28, 1.36], [.345, .341, .328, .299, .272, .2445, .226, .211, .1985]); e = np.abs(D_)/hw; band = cl & (e > .945); zz = Z[band]; w = .75+.25*np.sign(np.sin(zz*2*np.pi/.05+3*np.sign(np.sin(e[band]*60)))); edge = 1-.7*ss(.012, .0, np.abs(e[band]-.95)); live = np.clip(mask[band]/.66, 0, 1); lum = base[band]@Y3
    base[band] *= (1+1.1*live*edge*w)[:, None]; mask[band] = lerp_ = mask[band]*(1-live)+.93*live
    inner = cl & (nor[..., 0] > .15); base[inner] *= 1.15; mask[inner] = np.maximum(mask[inner], .9*(mask[inner] > .4))
if panel.any(): cloth(panel, np.percentile(Z[panel], 1), 31, .070, .90, .6, .55)
if roll.any(): cloth(roll, 0, 51, .052, .82, .8)
# ---- armour: dark grime in the depth, bright scraped edges and ridges, broad stains, scratches
arm = me & (che > .5) & (skr < .3) & (cp < .1); big = arm & (Z < 1.52) & (Z > 1.08) & (np.abs(D_) < .26)
Ls = gf(np.where(me, L0, 0), 14*SZ/2048)/np.maximum(gf(me*1., 14*SZ/2048), 1e-3); q = pos[me]; f1 = fbm(q, 14, 71); f2 = fbm(q, 55, 81); f3 = fbm(q, 190, 91, 3); fine = np.clip(L0[me]/np.maximum(Ls[me], 1e-3), .35, 2.4)
pl = np.where(big[me], 1., .45); k = (1+pl*(.38*(f1-.5)+.30*(f2-.5)+.30*(f3-.5)))*np.where(big[me], fine**.65, fine**.8); grime = ss(.80, .30, occ[me])*np.where(big[me], .6, .35)+pl*ss(.62, .72, f2*.6+f1*.4)*.28; scr = np.zeros(len(q), np.float32)
for s in range(90):                                              # scratches: thin bright lines on the breastplate
    c = np.array([.12*rg.random(), rg.uniform(-.17, .17), rg.uniform(1.12, 1.46)]); a = rg.uniform(.3, 1.4)*rg.choice([-1, 1]); v = np.array([np.cos(a), np.sin(a)]); r = np.c_[q[:, 1]-c[1], q[:, 2]-c[2]]; l = r@v; w = np.abs(r@np.array([-v[1], v[0]])+.004*np.sin(l*60)); le = rg.uniform(.012, .05); scr = np.maximum(scr, (w < .0011)*ss(le, le*.6, np.abs(l))*rg.uniform(.4, 1)*(q[:, 0] > 0))
kante = ss(.0015, .009, val[me]); print('edge wear', kante.mean().round(3), np.percentile(val[me], [5, 50, 90, 99]).round(4)); k = k*(1+.75*kante-.30*ss(-.002, -.010, val[me])); scr *= big[me]; steel = L0[me]*np.clip(k, .25, 2.6)*(1-.70*np.clip(grime, 0, 1)); tone = np.where((f1 > .5)[:, None], hx(145, 133, 120), hx(131, 124, 115)); tone = tone/(tone@Y3)[:, None]; warm = hx(120, 92, 68)/(hx(120, 92, 68)@Y3); mix = np.clip(grime, 0, 1)[:, None]*.6
base[me] = (steel*(1+.7*scr))[:, None]*(tone*(1-mix)+warm*mix); rough[me] = np.clip(.40-.30*(f1-.35)*pl*.5+.45*np.clip(grime, 0, 1)-.15*scr+.12*(f3-.5), .12, .95); hgt[me] = (f2*.9+f3*.7)*pl-.45*scr; metal = metal.copy(); metal[big] = np.clip(1-.5*np.interp(0, [0], [0]), 0, 1)
swo = M[..., 11] > .5; base[me] *= np.where(swo[me], 1.5, 1.)[:, None]*np.where(big[me], 1.08, np.where((skr > .3)[me], 1.70, .40))[:, None]
# ---- leather: dark and greasy, polished on the ridges, dull in the creases
lea = hit & ~me & ~cl & ~panel & ~roll; q = pos[lea]; f1 = fbm(q, 16, 171); f3 = fbm(q, 150, 191, 3); Ll = gf(np.where(lea, L0, 0), 20*SZ/2048)/np.maximum(gf(lea*1., 20*SZ/2048), 1e-3); fi = np.clip(L0[lea]/np.maximum(Ll[lea], 1e-4), .3, 2.4)
glove = (np.abs(q[:, 1]) > .27) & (q[:, 2] > .7); gl_ = Ll[lea]*np.where(glove, .52, np.where(q[:, 2] > .9, .50, .72))*fi**1.5*(.65+.7*f1)*(.7+.6*f3); tn = base[lea]/np.maximum(base[lea]@Y3, 1e-5)[:, None]; tw = hx(84, 72, 63)/(hx(84, 72, 63)@Y3); base[lea] = gl_[:, None]*(.45*tn+.55*tw); rough[lea] = np.clip(.52-.16*(fi-1)+.35*(f1-.5)+.2*(f3-.5), .34, .9)
base = base/(1-.34*-.5*metal*(~big))[..., None]
# ---- relief of weave, dents and scratches into the normals (green up)
gy, gx = np.gradient(hgt); st = np.where(cl | panel | roll, .10, np.where(me, .16, 0)); n = N*2-1; n[..., 0] -= np.clip(gx*st, -.35, .35); n[..., 1] += np.clip(gy*st, -.35, .35); n /= np.linalg.norm(n, axis=2, keepdims=True)
def fill(a): return a[ix[0], ix[1]]
u8 = lambda a: np.rint(np.clip(a, 0, 1)*255).astype('u1')
Image.fromarray(np.dstack([u8(srgb(np.clip(fill(base), 0, 1))), u8(fill(mask))]), 'RGBA').save(f'{D}/T_Yrsa_C_spiel{SZ}.png', compress_level=1); Image.fromarray(np.dstack([u8(occ), u8(fill(rough)), u8(metal)])).save(f'{D}/T_Yrsa_O_spiel{SZ}.png', compress_level=1); Image.fromarray(u8(n*.5+.5)).save(f'{D}/T_Yrsa_N_spiel{SZ}.png', compress_level=1); print('cloak', cl.mean().round(3), 'panel', panel.mean().round(3), 'roll', roll.mean().round(4), 'breast', big.mean().round(3))
