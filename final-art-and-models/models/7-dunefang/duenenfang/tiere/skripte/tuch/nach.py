"""second round after the outside critique: colours for the arena sun, claws, eyes, ears, tail and leg fur on the finished pieces; cracks of the tusks painted onto the texture"""
import numpy as np; from scipy.spatial import cKDTree; from bau import noise3, fbm, vnorm, nrm, curve; import kopf
lin = lambda c: np.where(c <= .04045, c/12.92, ((np.clip(c, 0, 1)+.055)/1.055)**2.4); srgb = lambda x: np.where(x <= .0031308, x*12.92, 1.055*np.maximum(x, 1e-8)**(1/2.4)-.055)
st = lambda a, b, x: np.clip((x-a)/(b-a), 0, 1)
def maehne(q):
    """hyena: 1 on the crest from the nape to the rump"""
    return st(-16, 14, np.interp(q[:, 0], [165, 200, 250, 330, 400, 600], [282, 296, 300, 296, 310, 392])-q[:, 1])*st(66, 40, np.abs(q[:, 2]))*st(160, 185, q[:, 0])
def schwanz(q, name): u0 = 604 if name == 'hyaene' else 575; return st(u0, u0+14, q[:, 0])*st(44, 30, np.abs(q[:, 2]))
def stuecke(D, A, name):
    S, K = A.S, A.S.k; hf = kopf.HeadFrame(S, **A.HEAD) if A.HEAD else None; D['gew'] = None
    for m in D['m']:
        if m.kind == 'claw' and name != 'mastodon': c = m.v.mean(0); m.v = (m.v-c)*[1.1, 1.22, 1.2]+c-[7*K, 0, -2.5*K]; m.c = m.c*.9
        if m.kind == 'eye': c = m.v.mean(0); m.v = (m.v-c)*(1.22 if name != 'mastodon' else 1.15)+c; m.c = np.clip(m.c*[1.35, 1.3, 1.1], 0, 1)
        if m.kind == 'fur' or m.name in ('body', 'head'):
            q = S.px(m.v); nz = np.clip((m.n if m.n is not None else vnorm(m.v, m.f))[:, 2], 0, 1); c = lin(np.clip(m.c, 0, 1)); w = np.ones(len(q))*{'wolf': .74, 'hyaene': .84, 'mastodon': .95}[name]
            w *= 1-{'wolf': .30, 'hyaene': .26, 'mastodon': .30}[name]*nz      # the low sun burns out what faces up
            for e in [x.v.mean(0) for x in D['m'] if x.kind == 'eye']: w *= 1-.62*np.exp(-(np.linalg.norm(m.v-e, axis=1)/((13 if name != 'mastodon' else 12)*K))**4)
            if name == 'hyaene':
                k = np.maximum(maehne(q) if m.name in ('coat', 'body') else maehne(q)*.8, schwanz(q, name)); w = w*(1-.72*k); c = c*(1-.45*k[:, None])+c.mean(1, keepdims=True)*[1.12, .98, .90]*.45*k[:, None]
            if m.name in ('head', 'headcoat') and hf is not None:
                h = hf.inv(m.v); x, y, z = h[:, 0], np.abs(h[:, 1]), h[:, 2]
                if name == 'hyaene': ohr = st(44, 54, z)*st(24, 34, y)*st(45, 30, np.abs(x)); w *= 1-ohr*(.60*st(4, -3, x)+.30*st(.78, .98, np.hypot((y-59)/34, (z-76)/36))*st(-3, 4, x)); nak = st(12, -8, x)*st(18, 34, z)*st(30, 20, y); w *= 1-.55*nak
                if name == 'wolf': w *= 1+.55*st(52, 62, z)*st(84, 76, z)*st(20, 14, np.abs(x-6))
            m.c = srgb(np.clip(c*w[:, None], 0, 1))
        if m.name == 'coat':
            X = m.v.reshape(-1, 5, 3, 3); r = X[:, :1, 1:2].copy(); q = S.px(r[:, 0, 0]); g = np.ones(len(q)); s = g.copy()
            if name != 'mastodon': t = schwanz(q, name); s += (1.0 if name == 'hyaene' else .15)*t; g += (5. if name == 'hyaene' else 1.5)*t; g += .8*maehne(q) if name == 'hyaene' else 0
            else:
                bein = st(400, 455, q[:, 1])*st(574, 540, q[:, 1]); bauch = st(395, 425, q[:, 1])*st(500, 520, q[:, 0])*st(690, 660, q[:, 0]); kopf_ = st(268, 238, q[:, 1])*st(425, 400, q[:, 0]); s += .42*np.maximum(bein, bauch); g += 2.2*np.maximum(bein, bauch)+1.2*kopf_
            X = r+(X-r)*s[:, None, None, None]; X[..., 2] = np.maximum(X[..., 2], .02); m.v = X.reshape(-1, 3); D['gew'] = g
def hauer(L, tex, teile, D, A, size, log=print):
    """dry ivory: long cracks between plates stretched along the tusk, dark stained root, darker grooves beside the iron bands"""
    from weben import texel
    K = A.S.k; ms = [m for m in D['m'] if m.name == 'tusk']
    for name, V, F, px in teile:
        if name != 'tusk': continue
        R, C, I, B = texel(F, px, size); P = (V[F[I]]*B[..., None]).sum(1)
        for g in (1, -1):
            w = np.sign(P[:, 1]) == g; p = P[w]; T = [(326, 418, 40), (296, 466, 62), (248, 503, 96), (185, 519, 128), (118, 503, 150), (62, 452, 160), (32, 375, 154), (36, 295, 130), (68, 238, 94), (104, 206, 52)]; q = curve(A.S([(a, b, g*y) for a, b, y in T]), 900); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]/K; _, j = cKDTree(q).query(p); al = s[j]; e = (p-q[j])/K; d = nrm(np.gradient(q, axis=0))[j]; e = e-d*(e*d).sum(1, keepdims=True); rad = np.linalg.norm(e, axis=1)
            n1 = noise3(p, 16*K, 3+g); n2 = noise3(p, 6*K, 9+g); r = np.random.default_rng(5+g); f = (e+2.2*np.stack([n1, n2, n1*n2], 1))/5.2+d*0      # cross-section keeps its place, length is squeezed: long plates
            Q = np.c_[(al+5*n1)/44., f]; idx = r.integers(0, len(Q), 1500); Z = Q[idx]; z, i = cKDTree(Z).query(Q, k=2); kante = (z[:, 1]**2-z[:, 0]**2)/(2*np.linalg.norm(Z[i[:, 0]]-Z[i[:, 1]], axis=1)+1e-6); br = .045+.065*st(.1, .8, noise3(p, 30*K, 12)); riss = st(br, br*.3, kante)*st(-.55, -.05, noise3(p, 26*K, 17)); hof = np.exp(-(kante/.24)**2)*.35
            ton = .84+.22*(noise3(np.c_[al/14, f[:, 0]*.6, f[:, 1]*.6+f[:, 2]*.6], 1., 21))+.10*n2; wz = st(120, 15, al)*.62; fleck = .30*st(.25, .7, fbm(p, 40*K, 4, 23)); c = np.array([.47, .375, .235])*ton[:, None]*(np.linspace(1, 1, 1)); sp = st(s[-1]-150, s[-1], al)[:, None]; c = c*(1+.10*sp); dk = np.clip(wz+fleck+hof, 0, .85)[:, None]; c = c*(1-dk)+np.array([.150, .088, .042])*dk; c = c*(1-riss[:, None]*.92)+np.array([.030, .019, .012])*riss[:, None]*.92; ao = tex['O'][R[w], C[w], 0][:, None]; L[R[w], C[w]] = np.clip(c*(.35+.65*ao), 0, 1); o = tex['O'][R[w], C[w]]; o[:, 1] = np.clip(.66+.2*riss+.12*dk[:, 0], 0, 1); o[:, 2] = 0; tex['O'][R[w], C[w]] = o
            H = np.zeros((size, size), np.float32); M_ = np.zeros((size, size), bool); H[R[w], C[w]] = -2.2*riss-.5*hof; M_[R[w], C[w]] = True; gy = np.zeros_like(H); gx = gy.copy(); ok = M_[2:, 1:-1] & M_[:-2, 1:-1] & M_[1:-1, 2:] & M_[1:-1, :-2]; gy[1:-1, 1:-1] = (H[2:, 1:-1]-H[:-2, 1:-1])/2*ok; gx[1:-1, 1:-1] = (H[1:-1, 2:]-H[1:-1, :-2])/2*ok; N = tex['N'][R[w], C[w]]*2-1; N[:, 0] -= gx[R[w], C[w]]; N[:, 1] -= gy[R[w], C[w]]; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-6); tex['N'][R[w], C[w]] = N*.5+.5
        log('tusks painted, texels', len(R), 'cracks', round(float(riss.mean()), 3))
