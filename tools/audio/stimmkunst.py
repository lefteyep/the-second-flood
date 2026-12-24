"""Echte Stimmaufnahmen singen, heulen und kehlsingen lassen: WORLD zerlegt einen gehaltenen Laut, Tonhöhe und Länge kommen neu, die Klangfarbe bleibt die der Aufnahme."""
import numpy as np, pyworld as pw
from dsp import *
FP = 5.
def laut(x, a, b, floor=60, ceil=900):
    """gehaltener Laut x[a:b] (Sekunden) -> Spektrumbilder und Rauschanteil"""
    y = np.ascontiguousarray(x[n_(a):n_(b)], float); F, t = pw.harvest(y, SR, f0_floor=floor, f0_ceil=ceil); S = pw.cheaptrick(y, F, t, SR); A = pw.d4c(y, F, t, SR); v = F > 0
    return S[v], A[v]
def singe(L, f0, form=1., hauch=0., wander=1., saat=0):
    """L aus laut(), f0: Tonhöhe je 5 ms (0 = stimmlos). form<1 größerer Körper"""
    S, A = L; n = len(f0); r = np.random.default_rng(saat); k = len(S)
    if k < 4: raise ValueError('zu kurz')
    p = np.cumsum(np.full(n, wander)) + r.uniform(0, k); p = np.abs((p % (2 * (k - 1))) - (k - 1)).astype(int)  # hin und zurück durch die Bilder
    Q, B = S[p], A[p]
    if form != 1: j = np.arange(Q.shape[1]) / form; Q = np.stack([np.exp(np.interp(j, np.arange(len(s)), np.log(s + 1e-16))) for s in Q])
    e = Q.sum(1, keepdims=True); Q = Q / e * np.median(e); B = np.clip(B + hauch * (1 - B), 0, 1)
    return pw.synthesize(np.ascontiguousarray(f0, float), np.ascontiguousarray(Q), np.ascontiguousarray(B), SR, FP)
def zittern(n, cent, hz, r):
    w = r.standard_normal(n + 400); k = max(1, int(200 / hz)); w = np.convolve(w, np.hanning(k * 2 + 1), 'same')[200:200 + n]; return 2 ** (w / (w.std() + 1e-9) * cent / 1200)
def kurve(P, dauer):
    """P: [(Zeit, Hz)...] -> weiche Tonhöhenkurve"""
    t = np.arange(int(dauer * 200)) / 200; y = np.interp(t, [p[0] for p in P], np.log2([p[1] for p in P])); k = 25; y = np.convolve(np.pad(y, k, 'edge'), np.hanning(2 * k + 1) / np.hanning(2 * k + 1).sum(), 'same')[k:-k]; return 2 ** y
def geheul(L, hoch=430, dauer=3., form=.8, saat=0):
    """Wolfsheulen: schneller Anstieg, langer Ton mit leichtem Kippen, müdes Absinken"""
    r = np.random.default_rng(saat); d = dauer; k = r.uniform(.96, 1.06); f = kurve([(0, hoch * .5), (.12 * d, hoch * .78), (.22 * d, hoch * 1.05 * k), (.3 * d, hoch), (.62 * d, hoch * .97), (.8 * d, hoch * .84), (d, hoch * .52)], d) * zittern(int(d * 200), 14, 4, r)
    y = singe(L, f, form, .06, .6, saat); n = len(y); t = np.linspace(0, 1, n); y *= np.interp(t, [0, .1, .28, .7, 1], [0, .55, 1, .75, 0]) ** 1.2
    g = np.repeat(f, int(np.ceil(n / len(f))))[:n]; ph = 2 * np.pi * np.cumsum(g) / SR; rein = (np.sin(ph) + .32 * np.sin(2 * ph + .4) + .1 * np.sin(3 * ph)) * np.interp(t, [0, .1, .28, .7, 1], [0, .5, 1, .7, 0]); return norm(norm(y) + .55 * rein)
def kehlgesang(L, f0, dauer, obertoene=((0, 8), (1, 8)), form=.86, saat=0, pfeif=.5, grund=1.):
    """Kehlgesang: tiefer Ton mit halb so schneller zweiter Schwingung (Kargyraa), darüber ein wandernder gepfiffener Oberton"""
    r = np.random.default_rng(saat); n = int(dauer * 200); f = np.full(n, f0) * zittern(n, 7, 3, r); y = singe(L, f * 2, form, .04, .5, saat); m = len(y); g = np.interp(np.arange(m) / m, np.arange(n) / n, f); ph = 2 * np.pi * np.cumsum(g) / SR
    puls = (.5 + .5 * np.cos(ph)) ** 2.2; y = norm(y) * (.28 + .72 * puls); y = shelf(y, 220, 4, False); o = np.interp(np.linspace(0, 1, m), [q[0] for q in obertoene], [q[1] for q in obertoene])
    H = np.zeros(m); k0 = np.round(o); s = np.zeros((14, m))
    for h in range(4, 14): w = np.exp(-((o - h) / .33) ** 2); w = np.convolve(w, np.hanning(n_(.05)) / np.hanning(n_(.05)).sum(), 'same'); H += w * np.sin(ph * h + h)
    H *= .75 + .25 * puls; y = norm(norm(y) * grund + H * pfeif * .5); return sat(y * 1.2, 1.1)
