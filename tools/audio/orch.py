"""Chor, Kriegstrommeln, Schlagwerk und Harmonielehre für die Partituren."""
import itertools
from sampler import *
import sampler
from functools import lru_cache
_c = {}
def choir(midi, dur, dyn=.6, vowel='a', att=.12, rel=.4, n=5, stab=False):
    """n Sänger: eigene Stimmbänder, Vibrato, Vokaltrakt; Einsatz leicht von unten, hinten hauchig. stereo"""
    r = np.random.default_rng(int(midi * 131 + dur * 1000 + ord(vowel[0])) % 99991); s = dur + rel; T = t_(s); o = np.zeros((len(T), 2)); fem = midi >= 58; dsp.rng = r
    for i in range(n):
        f = 440 * 2 ** ((midi - 69) / 12); vib = r.uniform(4.9, 6.1); dep = r.uniform(.12, .3) * np.clip((T - .25) / .5, 0, 1); slow = lp(r.standard_normal(len(T)), 2.5); slow /= slow.std() + 1e-9
        c = dep * np.sin(2 * np.pi * vib * T + r.uniform(0, 6.28)) + .07 * slow + r.normal(0, .07) - (.6 if not stab else .25) * np.exp(-T / .05)
        f0 = f * 2 ** (c / 12); sc = (r.uniform(1.12, 1.24) if fem else r.uniform(.94, 1.05)); src = glottis(f0, .003, .03, .62 + .1 * (1 - dyn), 0, .5 + .7 * dyn)
        br = bp(r.standard_normal(len(T)), 1200, 7000) * (.10 + .05 * (1 - dyn)); V = list(map(list, VOWELS[vowel]))
        # Sängerformant: 1. Formant folgt hohen Tönen
        y = np.zeros(len(T)); fx = [max(V[0][0] * sc, f * 1.03)] + [q * sc for q in V[0][1:]]
        for j in range(5): y += (-1) ** j * reson(src + br, fx[j], V[1][j] * 1.25) * db(V[2][j] + (3 if j in (2, 3) else 0) * dyn)
        d = r.uniform(0, .03); e = np.clip((T - d) / (att * r.uniform(.8, 1.3)), 0, 1) ** 1.4 * np.where(T > dur, np.exp(-5 * (T - dur) / rel), 1)
        if stab: e *= np.exp(-T * 2.2 / max(dur, .15)) 
        y = y / (np.sqrt((y ** 2).mean()) + 1e-9) * e; o += pan(y, (i / (n - 1) * 2 - 1) * .8)
    o = fade(o, .001, .05); return o / n ** .55 * .16 * db(-20 * (1 - dyn))
def choir_put(s, midis, beat, dur, dyn=.6, vowel='a', g=1., stab=False, att=.12):
    for m in midis:
        m += s.tr; key = (round(m, 2), round(dur * s.T, 3), round(dyn, 2), vowel, stab, att)
        if key not in _c: _c[key] = choir(m, dur * s.T * (1 if stab else 1.02), dyn, vowel, att, .18 if stab else .45, 5, stab)
        s.put('choirH' if m >= 60 else 'choirL', _c[key], s.t(beat) - (.03 if not stab else 0), g * 1.0); s.log.append((s.t(beat), s.t(beat + dur), m, dyn * .6))
# --- Trommeln: Aufnahme der großen Trommel + synthetisches Fell + Schlägel
_d = {}
def wardrum(p=0, dyn=.8, v=0, tr=0):
    """p: Halbtöne gegen die tiefe Trommel; das Fell wird auf den nächsten Ton D oder A gestimmt (tr = Transposition)"""
    k = (p, round(dyn, 1), v % 3, tr)
    if k in _d: return _d[k]
    I = sampler.I or load_all(); sampler.I = I; dsp.seed(hash(k) % 9999); smp = I['perc'][(['bdrum_mp_1', 'bdrum_mp_2'] if dyn < .5 else ['bdrum_ff_1', 'bdrum_fff_1', 'bdrum_fff_2'])[v % (2 if dyn < .5 else 3)]]
    a = rs(smp, 2 ** (p / 12)); a = a[:n_(2.2)]; a = a[np.argmax(np.abs(a).max(1) > .3 * np.abs(a).max()) - 60 if np.argmax(np.abs(a).max(1) > .3 * np.abs(a).max()) > 60 else 0:]
    f = min((36.7, 55, 73.42, 110, 146.8), key=lambda q: abs(np.log2(q / (58 * 2 ** (p / 12))))) * 2 ** (tr / 12); s = 1.3; t = t_(s); drop = f * (1 + .55 * np.exp(-t / .03)); y = np.zeros(len(t))
    for r_, d, g in [(1, .9, 1), (1.5, .4, .4), (2., .3, .3), (2.296, .16, .12), (2.65, .13, .12), (2.92, .12, .1), (3.5, .1, .1)]: y += g * np.exp(-6.91 * t / d) * np.sin(2 * np.pi * np.cumsum(drop * r_) / SR + rnd(0, 1))
    stick = bp(noise(.05), 900, 5200) * env(.05, .0005, .03) * (.25 + .5 * dyn); y = sat(mix((y, 0, .8), (stick, 0, .35)), 1.6)
    o = mix((a, 0, 1.), (np.stack([y, y], 1), .002, .42)); o = shelf(o, 2500, -10 + 12 * dyn); o = fade(norm(o, .8), .0003, .3) * db(-22 * (1 - dyn)); _d[k] = o; return o
def fieldsnare(dyn=.7, v=0, tight=False):
    k = ('s', round(dyn, 1), v % 4, tight)
    if k in _d: return _d[k]
    I = sampler.I or load_all(); sampler.I = I; dsp.seed(77 + v); a = rs(I['perc'][['snare_hit1', 'snare_hit2'][v % 2]], .74 * rnd(.97, 1.03)); b = bp(noise(.28), 500, 6000) * env(.28, .001, .16); m = modal(.25, [176, 293, 440], [.13, .07, .05], [.8, .4, .3])
    o = mix((a, 0, .8), (np.stack([b, bp(noise(.28), 500, 6000) * env(.28, .001, .16)], 1), 0, .1), (np.stack([m, m], 1), 0, .3)); o = shelf(o, 3000, -8 + 8 * dyn); _d[k] = fade(norm(o, .7), .0003, .06) * db(-15 * (1 - dyn)); return _d[k]
def anvil(dyn=.8, v=0):
    dsp.seed(501 + v); f = 640 * (1 + .03 * v); m = plate_modes(f, 14, .9, .02); y = modal(1.6, m, 1.4 / (1 + np.arange(14) * .16), .8 ** np.arange(14)); c = hp(noise(.02), 3000) * env(.02, .0002, .012)
    y = lp(mix((y, 0, .25), (c, 0, .5)), 9000); return fade(norm(y, .6), .0002, .3) * db(-20 * (1 - dyn))
def cym(s, kind, beat, g=1., align_end=False):
    I = sampler.I or load_all(); sampler.I = I; x = I['perc'][kind]; at = s.t(beat)
    if align_end: at -= np.argmax(follower(x)) / SR
    s.put('cym', fade(x, .001, .6), at, g)
def drums(s, beat, pat, p=0, dyn=.75, g=1., seat='drum', v0=0):
    """pat: [(16tel, Akzent 0..1)...]"""
    for i, (q, a) in enumerate(pat): d = np.clip(dyn * a + s.r.normal(0, .03), .1, 1); s.put(seat, pan(wardrum(p, d, i + v0 + int(beat), s.tr), s.r.uniform(-.2, .2)), s.t(beat + q / 4) + s.r.normal(0, .005), g)
def snares(s, beat, pat, dyn=.6, g=1.):
    for i, (q, a) in enumerate(pat): s.put('snare', fieldsnare(np.clip(dyn * a + s.r.normal(0, .04), .1, 1), i + int(beat)), s.t(beat + q / 4) + s.r.normal(0, .005), g)
def snareroll(s, beat, dur, g0=.2, g1=1.):
    I = sampler.I or load_all(); sampler.I = I; x = rs(I['perc']['snareRoll_roll1'], .8); n = n_(dur * s.T); 
    while len(x) < n: f = n_(.15); w = np.linspace(0, 1, f)[:, None]; x = np.concatenate([x[:-f], x[-f:] * (1 - w) + x[:f] * w, x[f:]])
    x = x[:n] * np.linspace(g0 ** .5, g1 ** .5, n)[:, None] ** 2; s.put('snare', fade(x, .02, .03), s.t(beat), .8)
# --- Harmonie
CH = {'Dm': (2, [2, 5, 9]), 'Bb': (10, [10, 2, 5]), 'F': (5, [5, 9, 0]), 'C': (0, [0, 4, 7]), 'Gm': (7, [7, 10, 2]), 'A': (9, [9, 1, 4]), 'Asus': (9, [9, 2, 4]), 'F/A': (9, [5, 9, 0]), 'Eb': (3, [3, 7, 10]), 'Eb/D': (2, [3, 7, 10]), 'C/D': (2, [0, 4, 7]),
      'Gm/D': (2, [7, 10, 2]), 'Dm/A': (9, [2, 5, 9]), 'D': (2, [2, 6, 9]), 'G': (7, [7, 11, 2]), 'Bbmaj': (10, [10, 2, 5, 9]), 'Dm/F': (5, [2, 5, 9]), 'D5': (2, [2, 9, 2])}
def voicelead(prog, center=62, n=3, spread=7):
    """Oberstimmen: engste Bewegung zum vorigen Akkord; Parallelen zum Bass werden bestraft"""
    prev = None; out = []; pb = None
    for c in prog:
        b, pcs = CH[c]; cand = []
        pool = [m for m in range(center - 12, center + 13) if m % 12 in pcs]
        for v in itertools.combinations(pool, n):
            if len({q % 12 for q in v}) < min(n, len(set(pcs))): continue
            cost = abs(np.mean(v) - center) * .5 + max(0, v[-1] - v[0] - 12) * 2
            if prev: 
                cost += sum(abs(x - y) for x, y in zip(v, prev)); db_ = ((b - pb + 6) % 12) - 6
                if db_: cost += sum(4 for x, y in zip(v, prev) if x - y == db_ and (x - b) % 12 in (0, 7))
            cand.append((cost, v))
        prev = min(cand)[1]; pb = b; out.append(prev)
    return out
def bass(c, lo=36): b = CH[c][0]; return lo + (b - lo) % 12
