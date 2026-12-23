"""Orchester aus CC0-Aufnahmen (VSCO 2 CE): Anschlagsstärken überblenden, Runden wechseln, Legato, Schwellkurven, Sitzordnung, Hall."""
import json, glob, os, re, pickle
import numpy as np
from dsp import *
import dsp
H = os.path.dirname(os.path.abspath(__file__)); C = H + '/.cache/'; M1, M2, TO = C + 'm1/package/VSCO-2-CE/', C + 'm2/package/VSCO-2-CE/', C + 'to/package/samples/'
PC = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
def nm(s):
    m = re.match(r'([A-G])([#sb]?)(-?\d)$', s); return PC[m[1]] + {'#': 1, 's': 1, 'b': -1, '': 0}[m[2]] + 12 * (int(m[3]) + 1)
def onset(x):
    a = np.abs(x).max(1); k = np.argmax(a > .06 * a.max()); return max(0, k - n_(.004))
def steady(x):
    s = x[n_(.3):n_(1.6)]; return np.sqrt((s ** 2).mean()) if len(s) > 100 else np.sqrt((x ** 2).mean())
class Inst:
    """layers: {midi: [ (dyn 0..1, [varianten]) ]}"""
    def __init__(s, sus): s.z = {}; s.sus = sus
    def add(s, midi, dyn, x, ref):
        x = x[onset(x):]; x = x / (ref(x) + 1e-9); s.z.setdefault(midi, {}).setdefault(dyn, []).append(x.astype(np.float32))
def load_all():
    p = C + 'inst.pkl'
    if os.path.exists(p): return pickle.load(open(p, 'rb'))
    I = {}; pk = lambda x: np.abs(x).max()
    def grp(name, pat, rx, dy, sus=True):
        I[name] = Inst(sus)
        for f in sorted(glob.glob(pat)):
            m = re.search(rx, os.path.basename(f))
            if not m or m[2] not in dy or 'A#1_v1_rr1' in f: continue
            x = read(f); x = hp(x, 25); I[name].add(nm(m[1]) + 12, dy[m[2]], x[:n_(9)], steady if sus else pk)
    grp('horn', M1 + 'Brass/F Horn/sus/*', r'sus_([A-G]#?\d)_v(\d)', {'1': .15, '2': .45, '3': .8, '4': 1.})
    grp('trombone', M1 + 'Brass/Tenor Trombone/sus/*', r'sus_([A-G]#?\d)_v(\d)', {'1': .2, '2': .55, '3': .95})
    grp('tuba', M1 + 'Brass/Tuba/sus/*', r'sus_([A-G]#?\d)_v(\d)', {'1': .2, '2': .55, '3': .95})
    grp('celli', M2 + 'Strings/Cello Section/susvib/*', r'susvib_([A-G]#?\d)_v(\d)', {'1': .25, '3': .85})
    grp('spic', M2 + 'Strings/Cello Section/spic/*', r'spic_([A-G]#?\d)_v(\d)', {'1': .3, '2': .85}, False)
    grp('violins', M2 + 'Strings/Violin Section/susVib/*', r'susVib_([A-G]#?\d)_v(\d)', {'1': .25, '2': .8})
    man = json.load(open(TO + 'manifest.json'))['instruments']
    for k in ['violas', 'basses', 'trumpet', 'flute', 'clarinet', 'oboe', 'bassoon', 'harp', 'violinsPizz', 'celliPizz', 'timpaniRoll', 'glockenspiel']:
        I[k] = Inst(man[k]['sustain'])
        for q in man[k]['samples']:
            x = read(TO + q['file']); 
            if q.get('tune'): x = rs(x, 2 ** (-q['tune'] / 1200))
            if q.get('loopEnd'):  # verlängern: Schleife mit Überblendung wiederholen
                a, b = n_(q['loopStart']), n_(q['loopEnd']); xf = n_(.18); y = x[:b].copy()
                for _ in range(4):
                    seg = x[a - xf:b].copy(); w = np.sin(np.linspace(0, np.pi / 2, xf))[:, None]; y[-xf:] = y[-xf:] * w[::-1] + seg[:xf] * w; y = np.concatenate([y, seg[xf:]])
                x = y
            I[k].add(q['midi'], q.get('vel', .8), x, steady if man[k]['sustain'] else pk)
    # Pauken: Grundton aus dem Spektrum
    I['timpani'] = Inst(False)
    for f in sorted(glob.glob(M2 + 'Percussion/Timpani/*')):
        x = read(f); s = x.mean(1)[n_(.05):n_(1.2)]; F = np.abs(np.fft.rfft(s * np.hanning(len(s)), 1 << 18)); fr = np.arange(len(F)) * SR / (1 << 18); w = (fr > 70) & (fr < 260); f0 = fr[w][F[w].argmax()]
        I['timpani'].add(round(69 + 12 * np.log2(f0 / 440), 2), .8, x[:n_(5)], pk)
    I['perc'] = {}
    for f in sorted(glob.glob(M2 + 'VSCO 1 Percussion/drums/bass/*')): x = read(f)[:n_(4)]; I['perc'][os.path.basename(f)[:-4]] = norm(x[onset(x):])
    for f in sorted(glob.glob(TO + 'cymbal/*') + glob.glob(TO + 'snare*/*') + glob.glob(TO + 'triangle/*') + glob.glob(TO + 'woodblock/*')):
        x = read(f); I['perc'][f.split('/')[-2] + '_' + os.path.basename(f)[:-4]] = norm(x[onset(x) if 'swell' not in f else 0:])
    pickle.dump(I, open(p, 'wb')); return I
I = None
_rr = {}
def note(inst, midi, dur, dyn=.6, legato=False, rel=.25, bright=0., swell=None, cents=0.):
    """einzelne Note, stereo. dur in s; swell: [(0..1, dB)...]"""
    global I
    I = I or load_all(); q = I[inst]; ks = np.array(sorted(q.z)); k = ks[np.argmin(np.abs(ks - midi) + (ks > midi) * .3)]
    r = 2 ** ((midi - k + cents / 100) / 12); lay = q.z[k]; ds = sorted(lay)
    def pick(d):
        v = lay[d]; key = (inst, k, d); _rr[key] = _rr.get(key, -1) + 1; return v[_rr[key] % len(v)].astype(float)
    hi = next((d for d in ds if d >= dyn), ds[-1]); lo = next((d for d in reversed(ds) if d <= dyn), ds[0]); w = 0 if hi == lo else (dyn - lo) / (hi - lo)
    need = n_((dur + rel + .3) * r) + 10
    st = n_(.09 * r) if (legato and q.sus) else 0
    y = pick(lo if w < .5 else hi)[st:st + need]  # nur eine Schicht spielt (zwei Schichten ergäben Schwebungen), Klangfarbe wird per Neigung angeglichen
    y = rs(y, r); near = lo if w < .5 else hi; tilt = (dyn - near) * 9 + bright
    if abs(tilt) > .3: y = shelf(y, 1800, tilt)
    if q.sus:
        L = min(len(y), n_(dur + rel)); y = y[:L].copy(); a = n_(.05) if legato else n_(.004); y[:a] *= np.sin(np.linspace(0, np.pi / 2, a))[:, None] ** 2
        R = min(n_(rel), L); t = np.linspace(0, 1, R)[:, None]; y[-R:] *= (np.exp(-4.5 * t) * (1 - t)); 
        if swell: s_ = np.interp(np.linspace(0, 1, L), [p[0] for p in swell], [p[1] for p in swell]); y *= db(s_)[:, None]
    else:
        L = min(len(y), n_(max(dur, .08) + rel * 2)); y = fade(y[:L], .0005, min(rel * 1.6, L / SR * .7))
    return y * db(-26 * (1 - dyn) ** 1.15) * (.17 if q.sus else 1)  # gehaltene Klänge sind auf RMS normiert, Anschläge auf Spitze
# Sitzordnung: Panorama, Breite, Hallanteil, Grundlautstärke
SEAT = {'violins': (-.42, .8, .30, .55), 'violas': (.18, .7, .32, .55), 'celli': (.36, .7, .28, .6), 'spic': (.30, .8, .24, .5), 'spicV': (-.4, .8, .28, .42), 'basses': (.5, .6, .24, .8), 'horn': (-.28, .7, .42, .62),
        'trombone': (.32, .7, .36, .6), 'trumpet': (.14, .5, .36, .62), 'tuba': (.42, .5, .32, .46), 'flute': (-.1, .4, .4, .72), 'oboe': (.06, .4, .38, .66), 'clarinet': (.12, .4, .38, .62), 'bassoon': (.2, .4, .34, .4),
        'harp': (-.55, .6, .36, .4), 'violinsPizz': (-.4, .7, .3, .4), 'celliPizz': (.34, .7, .28, .5), 'timpani': (-.08, .7, .34, .75), 'timpaniRoll': (-.08, .7, .34, .5), 'glockenspiel': (-.3, .4, .4, .2), 'choirL': (-.3, .9, .5, .62), 'choirH': (.25, .9, .5, .52),
        'drum': (.0, .9, .26, .8), 'cym': (.2, .9, .34, .4), 'snare': (-.16, .6, .3, .8), 'anvil': (.45, .5, .4, .7), 'fx': (0, 1, .3, .5), 'drone': (0, 1, .35, .5)}
class Score:
    """Notenblatt eines Stücks. Schläge -> Sekunden mit Atem (leichte Temposchwankung innerhalb der Takte, je Stück gleich für alle Schichten)."""
    def __init__(s, bpm, bars, loop=True, tail=4., bpb=4, sd=1, transpose=0, rubato=.0):
        s.bpm, s.bars, s.loop, s.bpb, s.tr = bpm, bars, loop, bpb, transpose; s.T = 60 / bpm; s.L = bars * bpb * s.T; s.N = n_(s.L + tail); s.r = np.random.default_rng(sd); s.bus = {}; s.rub = rubato; s.log = []
    def t(s, beat):  # Taktschwerpunkt minimal gedehnt, driftet nie
        return beat * s.T + s.rub * np.sin(2 * np.pi * beat / (s.bpb * 4)) * s.T
    def put(s, seat, x, at, g=1.):
        b = s.bus.setdefault(seat, np.zeros((s.N, 2))); i = n_(max(0, at)); x = x[:s.N - i]; x = x if x.ndim == 2 else np.stack([x, x], 1); b[i:i + len(x)] += x * g
    def play(s, inst, midi, beat, dur, dyn=.6, seat=None, layers=1, det=6., legato=False, rel=.25, hum=.008, swell=None, bright=0., g=1., log=True):
        """layers>1: mehrere leicht verstimmte, versetzte Spieler"""
        m = midi + s.tr; t0 = s.t(beat); t1 = s.t(beat + dur)
        if log and inst not in ('timpani', 'timpaniRoll'): s.log.append((t0, t1, m, dyn * g))
        for k in range(layers):
            h = s.r.normal(0, hum) + (k and s.r.uniform(-.006, .014)); c = 0 if layers == 1 else (k - (layers - 1) / 2) * det + s.r.normal(0, 1.2); src = m + (0 if k == 0 or not legato else 0)
            x = note(inst, src, t1 - t0, np.clip(dyn + s.r.normal(0, .035), .08, 1), legato, rel, bright, swell, c)
            if layers > 1: x = pan(x, (k - (layers - 1) / 2) * .5)
            s.put(seat or inst, x, t0 + h - (.02 if inst in ('violins', 'celli', 'violas') and not legato else 0), g / layers ** .6)
    def line(s, inst, start, notes, dyn=.6, legato=True, art=1., **k):
        """notes: [(midi|None, Schläge[, dyn-Zuschlag])...]; Phrase mit Bogen: Mitte stärker"""
        tot = sum(n[1] for n in notes); b = 0; first = True
        for n in notes:
            if n[0] is not None:
                arc = .1 * np.sin(np.pi * min(1, b / tot + .12)); d = dyn + arc - .05 + (n[2] if len(n) > 2 else 0); sw = [(0, -1.5), (.35, 0), (.75, -.5), (1, -3)] if n[1] >= 2 else None
                s.play(inst, n[0], start + b, n[1] * art, d, legato=legato and not first, swell=sw, **k); first = False
            else: first = True
            b += n[1]
    def report(s):
        for k, x in sorted(s.bus.items()): y = x * SEAT[k][3]; print(f'   {k:12s} laut {lufs(y):6.1f}  max3s {max(lufs(y[i:i + 3 * SR]) for i in range(0, s.N - 3 * SR, 3 * SR)):6.1f}  Spitze {20 * np.log10(np.abs(y).max() + 1e-9):5.1f}')
    def render(s, mutes=(), gains={}, wetmul=1.):
        dry = np.zeros((s.N, 2)); send = np.zeros((s.N, 2)); 
        if gains.get('?'): s.report()
        for k, x in s.bus.items():
            if k in mutes: continue
            p, w, r, g = SEAT[k]; g *= gains.get(k, 1); m = x.mean(1, keepdims=True); y = pan(m + (x - m) * w, p) * g
            if k in ('spic', 'spicV', 'drum', 'snare', 'timpani'): y = hp(y, 35)
            elif k not in ('basses', 'tuba', 'drone'): y = hp(y, 55)
            dry += y; send += y * r
        h = ir('hall'); send = hp(send, 110); w = np.stack([fftconvolve(send[:, c], h[:, c]) for c in (0, 1)], 1); o = np.zeros((len(w), 2)); o[:len(dry)] = dry * .85; o += w * .9 * wetmul
        if s.loop:  # Ausklang auf den Anfang falten -> nahtlos
            N = n_(s.L); y = o[:N].copy(); rest = o[N:]
            while len(rest): m = min(N, len(rest)); y[:m] += rest[:m]; rest = rest[m:]
            return y
        return o
