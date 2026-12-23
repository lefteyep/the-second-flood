"""Bausteine für Klangsynthese: Filter, Hüllkurven, Modalsynthese, Karplus-Strong, Formantstimmen, Hall, Mastering, Export."""
import numpy as np, subprocess, os
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve, lfilter, resample_poly
SR = 44100
rng = np.random.default_rng(7)
def seed(n):
    global rng; rng = np.random.default_rng(n)
def n_(s): return int(round(s * SR))
def t_(s): return np.arange(n_(s)) / SR
def db(x): return 10 ** (x / 20)
def noise(s): return rng.standard_normal(n_(s))
def rnd(a, b): return a + (b - a) * rng.random()
def pink(s):
    n = n_(s); X = np.fft.rfft(rng.standard_normal(n)); f = np.arange(len(X)); f[0] = 1
    x = np.fft.irfft(X / np.sqrt(f), n); return x / (x.std() + 1e-12)
def brown(s):
    n = n_(s); X = np.fft.rfft(rng.standard_normal(n)); f = np.maximum(np.arange(len(X)), 20 * n / SR)
    x = np.fft.irfft(X / f, n); return x / (x.std() + 1e-12)
# --- Filter
def filt(x, kind, f, order=2):
    f = np.clip(np.asarray(f, float) / (SR / 2), 1e-4, .98); return sosfilt(butter(order, f, kind, output='sos'), x, axis=0)
def lp(x, f, o=2): return filt(x, 'lowpass', f, o)
def hp(x, f, o=2): return filt(x, 'highpass', f, o)
def bp(x, a, b, o=2): return filt(x, 'bandpass', [a, b], o)
def _rbj(x, b, a): return lfilter(np.array(b) / a[0], np.array(a) / a[0], x, axis=0)
def peak(x, f, g, q=1.):
    A = 10 ** (g / 40); w = 2 * np.pi * f / SR; al = np.sin(w) / (2 * q); c = np.cos(w)
    return _rbj(x, [1 + al * A, -2 * c, 1 - al * A], [1 + al / A, -2 * c, 1 - al / A])
def shelf(x, f, g, high=True):
    A = 10 ** (g / 40); w = 2 * np.pi * f / SR; c = np.cos(w) * (1 if high else -1); al = np.sin(w) / 2 * np.sqrt(2); s = 2 * np.sqrt(A) * al
    k = 1 if high else -1
    b = [A * ((A + 1) + (A - 1) * c + s), -2 * k * A * ((A - 1) + (A + 1) * c), A * ((A + 1) + (A - 1) * c - s)]
    a = [(A + 1) - (A - 1) * c + s, 2 * k * ((A - 1) - (A + 1) * c), (A + 1) - (A - 1) * c - s]
    return _rbj(x, b, a)
def reson(x, f, bw):
    """Zweipol-Resonator, Verstärkung 1 bei f"""
    r = np.exp(-np.pi * bw / SR); w = 2 * np.pi * f / SR
    g = (1 - r) * np.sqrt(1 - 2 * r * np.cos(2 * w) + r * r); return lfilter([g], [1, -2 * r * np.cos(w), r * r], x, axis=0)
def sweep_filt(x, f, bw_rel=.5, kind='bp'):
    """Zeitvariables Filter (Zustandsvariable) in Blöcken; f = Kurve in Hz"""
    B = 64; out = np.zeros_like(x); f = np.interp(np.arange(0, len(x), B), np.linspace(0, len(x), len(f)), f) if len(f) != len(x) else f[::B]
    z = np.zeros((1, 2))
    for i, fc in enumerate(f):
        w = 2 * np.pi * min(fc, SR * .45) / SR; al = np.sin(w) / 2 * bw_rel; c = np.cos(w); a0 = 1 + al
        b = [[al, 0, -al], [(1 - c) / 2, 1 - c, (1 - c) / 2], [(1 + c) / 2, -(1 + c), (1 + c) / 2]][['bp', 'lp', 'hp'].index(kind)]
        s = np.array([[b[0] / a0, b[1] / a0, b[2] / a0, 1, -2 * c / a0, (1 - al) / a0]])
        out[i * B:(i + 1) * B], z = sosfilt(s, x[i * B:(i + 1) * B], zi=z)
    return out
# --- Hüllkurven
def env(s, a=.002, d=None, p=1., hold=0.):
    """Anstieg a, Halten, dann exponentieller Abfall mit T60 = d"""
    t = t_(s); d = d or s; e = np.where(t < a, (t / max(a, 1e-5)) ** p, np.exp(-6.91 * np.maximum(t - a - hold, 0) / d)); return e
def curve(s, pts, exp=False):
    t = t_(s); x = [p[0] for p in pts]; y = [p[1] for p in pts]
    return np.exp(np.interp(t, x, np.log(np.maximum(y, 1e-5)))) if exp else np.interp(t, x, y)
def fade(x, a=.002, b=.02):
    x = np.array(x, float); na, nb = min(n_(a), len(x)), min(n_(b), len(x)); sh = (-1,) + (1,) * (x.ndim - 1)
    if na: x[:na] *= (np.sin(np.linspace(0, np.pi / 2, na)) ** 2).reshape(sh)
    if nb: x[-nb:] *= (np.cos(np.linspace(0, np.pi / 2, nb)) ** 2).reshape(sh)
    return x
def mix(*parts, length=None):
    """parts: (signal, start_s, gain) oder signal"""
    P = [(p, 0, 1) if isinstance(p, np.ndarray) else (tuple(p) + (0, 1)[len(p) - 1:]) for p in parts]
    ch = max(p[0].ndim for p in P); L = n_(length) if length else max(len(p[0]) + n_(p[1]) for p in P)
    o = np.zeros((L, 2)) if ch == 2 else np.zeros(L)
    for x, s, g in P:
        i = n_(s); x = x[:max(0, L - i)]
        if ch == 2 and x.ndim == 1: x = x[:, None]
        o[i:i + len(x)] += x * g
    return o
def norm(x, p=1.): return x * (p / (np.abs(x).max() + 1e-12))
def sat(x, drive=1.): return np.tanh(x * drive) / np.tanh(drive)
def asym(x, d=1., b=.2): y = np.tanh(x * d + b) - np.tanh(b); return y - y.mean()
def rs(x, ratio):
    """Bandbegrenzt umtasten: ratio>1 = höher und kürzer (Lagrange auf 2x)"""
    if abs(ratio - 1) < 1e-6: return x
    if ratio > 1: x = lp(x, .46 * SR / ratio, 6)
    up = resample_poly(x, 2, 1, axis=0); p = np.arange(0, len(x) - 3, ratio) * 2; i = p.astype(int); f = p - i
    if x.ndim > 1: f = f[:, None]
    i = np.clip(i, 1, len(up) - 3); a, b, c, d = up[i - 1], up[i], up[i + 1], up[i + 2]
    return b + .5 * f * (c - a + f * (2 * a - 5 * b + 4 * c - d + f * (3 * (b - c) + d - a)))
# --- Physik
def modal(s, freqs, t60, amps, exc=None, jitter=0.):
    """Summe gedämpfter Eigenschwingungen, optional mit Anregungssignal gefaltet"""
    t = t_(s); y = np.zeros(len(t))
    for f, d, a in zip(freqs, t60, amps):
        if f * (1 + jitter) > SR * .45: continue
        y += a * np.exp(-6.91 * t / d) * np.sin(2 * np.pi * f * rnd(1 - jitter, 1 + jitter) * t + rnd(0, .6))
    return fftconvolve(y, exc)[:len(t)] if exc is not None else y
def plate_modes(f0, n, stiff=1., spread=.05):
    """dichte, unharmonische Moden einer Stahlklinge (freier Balken + Torsion)"""
    k = np.array([4.73, 7.853, 10.996, 14.137, 17.279, 20.42, 23.562, 26.704, 29.845, 32.99]); b = (k / 4.73) ** 2 * f0
    tor = f0 * 3.3 * np.arange(1, 9) * stiff; m = np.concatenate([b, tor, b * 1.013 + 9]); m = m * (1 + spread * rng.uniform(-1, 1, len(m)))
    return np.sort(m)[:n]
def pluck(f, s, bright=.5, decay=.996, pos=.2):
    """Karplus-Strong mit gebrochener Verzögerung"""
    N = SR / f; n = int(N - .5); fr = N - .5 - n; ap = (1 - fr) / (1 + fr); L = n_(s)
    ex = np.zeros(L); b = rng.uniform(-1, 1, n); b = lfilter([bright], [1, bright - 1], b); ex[:n] = b - np.roll(b, int(n * pos))
    # H = 1/(1 - decay * .5(1+z^-1) * AP * z^-n)
    num = np.array([ap, 1.]); den = np.array([1., ap]); lpz = decay * np.array([.5, .5]); fb = np.convolve(num, lpz)
    a = np.zeros(n + 4); a[:2] += den; a[n:n + 3] -= fb; return lfilter(den, a, ex)
# --- Stimme: Glottispuls -> Formanten
VOWELS = {  # F1..F5 Männerstimme, Bandbreiten
 'a': ([700, 1150, 2600, 3300, 4200], [80, 90, 120, 160, 220], [0, -5, -14, -18, -28]),
 'o': ([430, 800, 2500, 3200, 4000], [60, 80, 110, 150, 200], [0, -9, -22, -24, -34]),
 'u': ([320, 680, 2300, 3100, 3900], [50, 70, 110, 150, 200], [0, -14, -30, -30, -38]),
 'e': ([480, 1750, 2500, 3400, 4300], [70, 100, 120, 160, 220], [0, -9, -14, -20, -28]),
 'i': ([290, 2150, 2900, 3500, 4300], [50, 100, 130, 160, 220], [0, -16, -18, -22, -30]),
 'r': ([560, 1000, 1700, 2900, 3800], [90, 110, 160, 220, 260], [0, -6, -14, -22, -30]),
 'ae': ([680, 1500, 2450, 3300, 4200], [90, 110, 140, 180, 240], [0, -6, -12, -18, -26])}
def glottis(f0, jitter=.01, shimmer=.06, oq=.6, rough=0., tilt=1.):
    """Pulsfolge nach Rosenberg, Ableitung; f0 = Kurve in Hz. rough: Subharmonische (Schreien, Orc)"""
    n = len(f0); k = lp(rng.standard_normal(n), 30); k /= k.std() + 1e-9
    ph = np.cumsum(f0 * (1 + jitter * k) / SR); cyc = ph.astype(int); fr = ph - cyc
    cj = 1 + shimmer * rng.standard_normal(cyc.max() + 2); cj *= 1 - rough * (np.arange(len(cj)) % 2) * rng.uniform(.5, 1, len(cj))
    cj *= 1 + rough * .5 * rng.standard_normal(len(cj)); u = fr / oq
    g = np.where(u < .67, .5 * (1 - np.cos(np.pi * u / .67)), np.where(u < 1, np.cos(np.pi / 2 * (u - .67) / .33), 0)) * cj[cyc]
    d = np.diff(g, prepend=g[0]) * SR / np.mean(f0); return lp(d, 5200 * tilt, 1)
def formants(src, seq, scale=1., bwscale=1.):
    """seq: [(t, Vokal)...] Vokale überblenden; parallele Resonatoren"""
    s = len(src) / SR; out = np.zeros(len(src)); vs = [VOWELS[v] for _, v in seq]; ts = [p[0] for p in seq]
    for i in range(5):
        fi = [v[0][i] * scale for v in vs]; bw = np.mean([v[1][i] for v in vs]) * bwscale; g = [db(v[2][i]) for v in vs]
        if len(set(fi)) == 1: y = reson(src, fi[0], bw)
        else: y = sweep_filt(src, curve(s, list(zip(ts, fi)), True), 2 * bw / np.mean(fi))
        out += y * curve(s, list(zip(ts, g))) * (-1) ** i
    return out
def voice(s, f0pts, seq, scale=1., rough=0., breath=.12, amp=None, jitter=.012, oq=.6, tilt=1., bw=1.):
    f0 = curve(s, f0pts, True); src = glottis(f0, jitter, .05, oq, rough, tilt)
    br = hp(noise(s), 900) * breath * (.35 + .65 * np.clip(glottis(f0, 0, 0), 0, 1)); a = amp if amp is not None else np.ones(len(src))
    y = formants((src + br) * a, seq, scale, bw); return y / (np.abs(y).max() + 1e-9)
# --- Raum
def make_ir(rt=2.2, pre=.02, bright=.5, size=1., early=9, sd=3, width=1.):
    """Hallantwort: frühe Reflexionen + Rauschen, dessen Nachhall je Frequenzband anders lang ist"""
    r = np.random.default_rng(sd); L = int((rt * 1.15 + pre) * SR); t = np.arange(L) / SR; ir = np.zeros((L, 2))
    bands = [(30, 160, 1.15), (160, 500, 1.05), (500, 1500, 1.), (1500, 4000, .72), (4000, 9000, .42), (9000, 16000, .24)]
    for a, b, k in bands:
        com = r.standard_normal(L); lev = (1 if b < 1500 else bright * (1 if b < 4001 else .7)) * np.sqrt((b - a) / 1000) ** .5
        for c in (0, 1):
            nz = com * (1 - width) + r.standard_normal(L) * width
            if b <= 160: nz = com
            ir[:, c] += filt(nz, 'bandpass', [a, b], 2) * np.exp(-6.91 * t / (rt * k)) * lev
    ir *= (1 - np.exp(-t / .02 / size))[:, None]; ir[:] = np.roll(ir, int(pre * SR), 0); ir[:int(pre * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(0).mean())
    for i in range(early):
        d = int((.006 + .055 * size * ((i + 1) / early) ** 1.3 * r.uniform(.85, 1.1)) * SR); p = r.uniform(-1, 1); g = .32 * .82 ** i
        ir[d, 0] += g * (1 - p * .7) * r.choice([-1, 1]); ir[d, 1] += g * (1 + p * .7) * r.choice([-1, 1])
    return ir
_ir = {}
def ir(name):
    if name not in _ir:
        _ir[name] = {'hall': lambda: make_ir(2.3, .022, .5, 1.3, 11, 3), 'hall2': lambda: make_ir(3.4, .03, .42, 1.6, 9, 5), 'canyon': lambda: make_ir(1.5, .035, .35, 2.4, 6, 9),
                     'field': lambda: make_ir(.55, .008, .45, 1.2, 7, 11), 'room': lambda: make_ir(.3, .003, .6, .6, 8, 13)}[name]()
    return _ir[name]
def rev(x, name='field', wet=.2, tail=None):
    """Hall; mono rein -> mono raus (linker Kanal), stereo -> stereo"""
    h = ir(name); L = len(x) + (n_(tail) if tail is not None else len(h))
    if x.ndim == 1: w = fftconvolve(x, h[:, 0])[:L]; o = np.zeros(L); o[:len(x)] += x
    else: w = np.stack([fftconvolve(x[:, 0], h[:, 0]), fftconvolve(x[:, 1], h[:, 1])], 1)[:L]; o = np.zeros((L, 2)); o[:len(x)] += x
    o[:len(w)] += w * wet; return o
def pan(x, p):
    if x.ndim == 2:
        g = np.array([np.cos((p + 1) * np.pi / 4), np.sin((p + 1) * np.pi / 4)]) * np.sqrt(2); return x * np.minimum(g, 1.15)
    a = (p + 1) * np.pi / 4; return np.stack([x * np.cos(a), x * np.sin(a)], 1)
# --- Dynamik
def follower(x, a=.005, r=.12):
    e = np.abs(x) if x.ndim == 1 else np.abs(x).max(1); B = 32; n = len(e) // B + 1; e = np.pad(e, (0, n * B - len(e))).reshape(n, B).max(1); o = np.zeros(n); y = 0
    ca, cr = np.exp(-B / SR / a), np.exp(-B / SR / r)
    for i, v in enumerate(e): c = ca if v > y else cr; y = c * y + (1 - c) * v; o[i] = y
    return np.interp(np.arange(len(x)), np.arange(n) * B, o)
def comp(x, thr=-18, ratio=2.5, a=.01, r=.15, makeup=0.):
    e = 20 * np.log10(follower(x, a, r) + 1e-9); g = db(-np.maximum(e - thr, 0) * (1 - 1 / ratio) + makeup); return x * (g if x.ndim == 1 else g[:, None])
def limit(x, ceil=-1.):
    """Vorausschauender Begrenzer (5 ms) auf 4-fach abgetasteten Spitzen"""
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    c = db(ceil); up = np.abs(resample_poly(x, 4, 1, axis=0)); up = up if up.ndim == 1 else up.max(1); pk = up[:len(x) * 4].reshape(-1, 4).max(1); L = n_(.005)
    g = np.minimum(1, c / (maximum_filter1d(pk, 2 * L + 1) + 1e-12)); gr = -np.log(g); y = np.zeros_like(gr); B = 16  # Loslassen
    m = maximum_filter1d(gr, B)[::B]; o = np.zeros(len(m)); v = 0; k = np.exp(-B / SR / .09)
    for i, q in enumerate(m): v = max(q, v * k); o[i] = v
    y = np.maximum(np.interp(np.arange(len(gr)), np.arange(len(m)) * B, o), gr); g = np.exp(-uniform_filter1d(y, L)); g = np.minimum(g, 1); return x * (g if x.ndim == 1 else g[:, None])
def lufs(x, sr=SR):
    """integrierte Lautheit nach BS.1770 (mit Gating; kurze Klänge: ein Block)"""
    x = x[:, None] if x.ndim == 1 else x
    y = lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, .73248077421585], x, axis=0); y = lfilter([1, -2, 1], [1, -1.99004745483398, .99007225036621], y, axis=0)
    b = int(.4 * sr); h = b // 4
    if len(y) < b: y = np.pad(y, ((0, b - len(y)), (0, 0)))
    e = np.array([(y[i:i + b] ** 2).mean(0).sum() for i in range(0, len(y) - b + 1, h)]) + 1e-12; l = -.691 + 10 * np.log10(e); m = l > -70
    if not m.any(): return -99.
    th = -.691 + 10 * np.log10(e[m].mean()) - 10; return -.691 + 10 * np.log10(e[m & (l > th)].mean())
def peak_loud(x): # lautester 0,4-s-Block
    x = x if x.ndim == 1 else x.mean(1); b = n_(.4); h = b // 8
    if len(x) < b: x = np.pad(x, (0, b - len(x)))
    return max(lufs(x[i:i + b]) for i in range(0, len(x) - b + 1, h))
# --- Export
def write_mp3(path, x, kbps=None, q=None):
    os.makedirs(os.path.dirname(path), exist_ok=True); ch = 1 if x.ndim == 1 else 2
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', str(ch), '-i', '-', '-c:a', 'libmp3lame'] + (['-b:a', f'{kbps}k'] if kbps else ['-q:a', str(q)]) + ['-map_metadata', '-1', '-fflags', '+bitexact', path]
    subprocess.run(cmd, input=np.asarray(x, np.float32).tobytes(), check=True)
def read(path, ch=None):
    c = ['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-ar', str(SR)] + (['-ac', str(ch)] if ch else ['-ac', '2']) + ['-']
    b = subprocess.run(c, capture_output=True, check=True).stdout; x = np.frombuffer(b, np.float32).astype(np.float64); return x if ch == 1 else x.reshape(-1, 2)
