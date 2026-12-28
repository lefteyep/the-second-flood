"""Trennt Haar, Silber, Schuppen, Birkenholz und Schaft in der Spielfassung: eigener Ton, Glanz und dunklere Fugen je Teil.
toene.py <Name> ; liest roh/T_<Name>_C/O.png (unverändert aus dem Bau) und <Name>/lage.json, schreibt <Name>/T_<Name>_C/O.png"""
import sys, os, json, re, cv2, numpy as np
H = os.path.expanduser('~/w/kr/'); g = lambda a, s: cv2.GaussianBlur(a, (0, 0), s) if s > .3 else a
# Art: Helligkeit, Farbstich (R,G,B), Fugenkraft, Rauheit, Metall
ART = dict(decke=(.80, (1.05, .995, .90), .95, .55, .06), silber=(.74, (.955, 1., 1.065), .85, .30, .50), helm=(.72, (.96, 1., 1.06), .9, .27, .52), schuppen=(.57, (.93, 1., 1.09), .9, .30, .52), platte=(.72, (1.035, 1., .935), .95, .40, .38), haar=(.97, (1.03, 1., .945), .75, .70, 0.),
           birke=(.80, (1.07, .99, .87), .9, .58, .04), holz=(.55, (1.13, .98, .80), .8, .66, 0.), klinge=(.84, (.95, 1., 1.07), .7, .24, .60), stiefel=(.68, (.97, 1., 1.04), .9, .34, .46))
def art(n, N):
    if re.match(r'(gesicht|ohr|hals|futter|.*_f$|sohle|sehne|kristall|quaste|band)', n): return None
    if re.match(r'(haar|str|zopf)', n): return 'haar'
    if n.startswith('schild'): return 'birke'
    if n == 'glefe' or re.match(r'(bogen|stab|zweig|schaft|schuss$|pf\d$|koecher)', n): return 'holz'
    if n in ('schwert', 'spitze'): return 'klinge'
    if n in ('helm', 'kamm', 'blatt', 'helmgrat', 'helmrand') or n.startswith('reif'): return 'helm'
    if n.startswith('schuppen') or n == 'blattbahn': return 'schuppen'
    if re.match(r'(platte|blatt\d|schulter)', n): return 'platte'
    if re.match(r'(brustplatte|kruppe|stirnplatte)$', n): return 'decke'
    if n in ('bein', 'schuh'): return 'stiefel'
    if n in ('rumpf', 'arm', 'stulpe', 'schnalle', 'armL', 'armR', 'vorn', 'hinten', 'unten', 'kragen', 'innenkragen'): return 'silber'
def mach(N):
    C = cv2.imread(f'{H}roh/T_{N}_C.png', -1).astype('f4')/255; O = cv2.imread(f'{H}roh/T_{N}_O.png', -1).astype('f4')/255; lage = json.load(open(f'{H}{N}/lage.json')); S = 4096/2048
    for n, (x, y, h, w) in lage.items():
        if N == 'StagRider' and n in ('rumpf', 'kragen'): continue
        a = art(n, N)
        if not a: continue
        sl = np.s_[max(0, y-3):y+h+3, max(0, x-3):x+w+3]; c, o = C[sl].copy(), O[sl].copy()
        if c.size == 0: continue
        f, t, k, r, me = ART[a]; F = np.full(c.shape[:2], f, 'f4'); Tn = np.broadcast_to(np.array(t[::-1], 'f4'), c.shape[:2]+(3,)).copy(); R = np.full_like(F, r); Me = np.full_like(F, me)
        if n == 'glefe':      # oberes Fünftel ist die Klinge
            q = np.clip((.225-np.linspace(0, 1, c.shape[0]))/.02, 0, 1)[:, None]; f2, t2, _, r2, m2 = ART['klinge']; F = F*(1-q)+f2*q; Tn = Tn*(1-q[..., None])+np.array(t2[::-1], 'f4')*q[..., None]; R = R*(1-q)+r2*q; Me = Me*(1-q)+m2*q
        L = c[..., :3].mean(-1); team = c[..., 3]; b = g(L, 14); fug = np.clip(L/np.maximum(b, .05), .3, 1.25)**k
        if a == 'haar': fug = np.clip(L/np.maximum(g(L, 9), .05), .4, 1.2)**1.5
        hell = np.clip((L-.20)/.10, 0, 1)*(1-np.clip(team*1.6, 0, 1)) if n in ('rumpf', 'vorn', 'hinten', 'unten', 'kragen', 'innenkragen') else 1-np.clip(team*1.6, 0, 1)
        if n in ('vorn', 'hinten', 'unten', 'kragen', 'innenkragen'): F[:] = .80; Tn[:] = np.array((.95, 1., 1.03)); fug = fug*0+1; R[:] = o[..., 1]; Me[:] = o[..., 0]      # Borten: nur etwas zurück
        neu = c[..., :3]*(F*fug)[..., None]*Tn; C[sl][..., :3] = c[..., :3]*(1-hell[..., None])+neu*hell[..., None]
        ao = np.clip(o[..., 2]*np.clip(L/np.maximum(b, .05), .45, 1)**.9, 0, 1); O[sl][..., 2] = o[..., 2]*(1-hell)+ao*hell; O[sl][..., 1] = o[..., 1]*(1-hell)+R*hell; O[sl][..., 0] = o[..., 0]*(1-hell)+Me*hell
    for k, a in (('C', C), ('O', O)): cv2.imwrite(f'{H}{N}/T_{N}_{k}.png', (a.clip(0, 1)*255+.5).astype('u1'))
if __name__ == '__main__': [mach(n) for n in sys.argv[1:]]
