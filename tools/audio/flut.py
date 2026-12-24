"""Geräusche der zweiten Flut, alles gerechnet, keine Aufnahmen. python flut.py -> game/assets/audio/sfx/flut_*.mp3 + manifest.json"""
import json, os, sys
import numpy as np
import dsp
from dsp import *
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../game/assets/audio/'); u = dsp.rnd
def st(a, b): return np.stack([a, b], 1)
def breit(f): return st(f(), f())                                   # zwei unabhängige Seiten
def add(o, x, t, g=1., p=None):
    x = pan(x, p) if p is not None and x.ndim == 1 else x; i = n_(t); x = x[:max(0, len(o) - i)]; o[i:i + len(x)] += x * g
def horn(f, s):                                                     # Kriegshorn: Lippenschwingung durch Rohrresonanzen, schwillt an und reißt auf
    t = t_(s); a = curve(s, [(0, 0), (.25, .55), (s * .55, 1), (s * .8, .8), (s, 0)]); v = f * (1 + .012 * np.sin(2 * np.pi * 4.3 * t) * np.clip(t - .8, 0, 1) - .06 * np.exp(-t / .09) - .02 * np.clip(t - s * .8, 0, 9)); ph = 2 * np.pi * np.cumsum(v * (1 + .0025 * lp(noise(s), 14) * 20)) / SR
    y = sum(np.sin(ph * k + k) * a ** (1 + k * .22) * k ** -.75 for k in range(1, 22)); y = reson(y, 260, 160) * 1.4 + reson(y, 620, 260) + reson(y, 1250, 420) * .5 + y * .16; return norm(sat(y / np.abs(y).max() * 1.7, 1.2) + bp(noise(s), 300, 2400) * a * .025)
def riss():                                                         # ein Eisriss: heller Peitschenschlag, der über die Fläche läuft, dann Nachgrollen
    s = u(1.2, 2.2); f = np.geomspace(u(3500, 6500), u(180, 320), n_(.34)); c = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-np.arange(len(f)) / SR / .09); o = np.zeros(n_(s)); o[:len(c)] += c * .8
    o += hp(noise(s), 1500) * env(s, .0004, .05) * .7 + bp(pink(s), 90, 900) * env(s, .004, s * .6) * .5
    for _ in range(12): q = u(.01, .7); f0 = u(900, 5200); m = modal(.3, f0 * np.array([1, 1.52, 2.18, 2.9]), [.16, .1, .07, .04], [1, .6, .5, .3]); i = n_(q); o[i:i + len(m)] += m[:len(o) - i] * u(.05, .3) * (1 - q)
    return norm(o)
def grollen(s, a=22, b=95): return norm(lp(hp(brown(s), a), b, 3) * (1 + .5 * lp(noise(s), .7, 1) * 60))
def zeichen():
    s = 9; o = np.zeros((n_(s), 2)); o += st(*[grollen(s)] * 2) * curve(s, [(0, 0), (3, .75), (6, .6), (s, 0)])[:, None]
    for _ in range(150): t = u(.4, 7.4); f = bp(noise(.07), 500, 3200) * env(.07, .012, .05); add(o, f, t, u(.03, .13) * np.sin(np.pi * min(t / 7.6, 1)), u(-.9, .9))
    for _ in range(20):  # Rufe der Vögel, weit oben
        d = u(.16, .36); f0 = u(1500, 2500); t = t_(d); y = sum(np.sin(2 * np.pi * np.cumsum(f0 * k * (1 - .28 * t / d + .02 * np.sin(2 * np.pi * u(24, 38) * t))) / SR) / k for k in (1, 2, 3)) * np.sin(np.pi * t / d) ** .6; add(o, y, u(.3, 7), u(.015, .05), u(-.9, .9))
    return rev(o, 'canyon', .5)[:n_(s + 1)]
def hornruf():
    s = 13; o = np.zeros((n_(s), 2))
    for k, (f, t, d, g, p) in enumerate([(73.4, .1, 5.2, 1., -.25), (110., .9, 4.4, .5, -.4), (73.4, 5.6, 6.2, 1., .25), (98., 6.3, 5.2, .5, .1), (146.8, 6.8, 4.4, .22, .4)]): add(o, lp(horn(f, d), 2600), t, g * .75, p)
    for t, g in ((2.9, .5), (4.1, .32), (7.7, .75), (8.2, .4), (9.6, .55), (10.5, .8)): add(o, riss(), t, g * .8, u(-.8, .8))
    o += st(*[grollen(s)] * 2) * curve(s, [(0, .1), (7, .5), (10.5, .8), (s, 0)])[:, None]; return rev(o, 'hall2', .75)[:n_(s + 2)]
def eis():
    s = 11; o = np.zeros((n_(s), 2)); t = .1
    while t < 7: add(o, riss(), t, u(.35, 1.) * (.4 + .6 * t / 7), u(-.95, .95)); t += u(.12, .75) * (1.3 - t / 8)
    o += st(*[grollen(s, 24, 140)] * 2) * curve(s, [(0, .2), (6.8, 1), (7.6, .5), (8.2, 0), (s, 0)])[:, None]; o *= curve(s, [(0, 1), (7.4, 1), (8.1, .12), (s, 0)])[:, None]; return rev(o, 'canyon', .6)[:n_(s + 1)]  # reißt ab: danach ist es still
def wand(s):                                                        # Wasserwand: Dauerrauschen in vier Lagen, jede atmet anders
    n = n_(s); f = np.fft.rfftfreq(n, 1 / SR); ph = lambda: np.exp(2j * np.pi * dsp.rng.random(len(f)))
    def lage(a, b, neig, zyk, tief):  # periodisch, damit die Schleife nahtlos ist
        H = 1 / (1 + (a / np.maximum(f, 1)) ** 4) / (1 + (f / b) ** 4) * np.maximum(f, 20) ** neig; x = np.fft.irfft(H * ph(), n); t = np.arange(n) / n; m = 1 + tief * sum(np.sin(2 * np.pi * (z * t + dsp.rng.random())) for z in zyk) / len(zyk); return x / x.std() * m
    return st(*[lage(24, 70, -.5, (3, 7, 11), .8) * 1.5 * 0 + lage(60, 320, -.6, (2, 5, 9), .55) + lage(300, 1600, -.5, (4, 9, 17, 23), .6) * .5 + lage(1500, 9000, -.4, (7, 13, 29), .5) * .20 for _ in range(2)]) + (lage(24, 75, -.5, (3, 7), .7) * 1.4)[:, None]
def schlag():
    s = 9; t = t_(s); o = breit(lambda: pink(s)) * curve(s, [(0, .02), (.5, .22), (1.05, 1), (1.6, .9), (2.0, .16), (6, .05), (s, 0)])[:, None]
    o += st(*[np.sin(2 * np.pi * np.cumsum(26 + 60 * np.exp(-np.maximum(t - 1, 0) / .25)) / SR) * curve(s, [(0, 0), (.98, 0), (1.0, 1.), (1.8, .7), (6, 0), (s, 0)])] * 2) * 2.2
    for _ in range(46): f = u(160, 900); m = modal(.3, f * np.array([1, 1.58, 2.24, 2.92, 3.7]), [.12, .08, .06, .04, .03], [1, .8, .6, .4, .3]) + bp(noise(.3), 900, 4500) * env(.3, .0005, .02) * 2; add(o, norm(m), 1 + 1.1 * dsp.rng.random() ** 1.5, u(.15, .7), u(-1, 1))
    nass = lp(o, 420, 3) * 1.6; k = curve(s, [(0, 0), (1.75, 0), (2.1, 1), (5.2, 1), (6.2, .4), (s, .2)])[:, None]; o = o * (1 - k) + nass * k  # Kopf unter Wasser
    for _ in range(90): d = u(.03, .12); q = t_(d); f = u(180, 620); add(o, np.sin(2 * np.pi * np.cumsum(f * (1 + 1.4 * q / d)) / SR) * np.sin(np.pi * q / d), u(2., 6.4), u(.03, .16), u(-.8, .8))
    return rev(sat(o * .5, 1.2), 'hall', .25)[:n_(s + 1)]
def ablauf():
    s = 15; o = breit(lambda: bp(pink(s), 180, 5200)) * curve(s, [(0, 0), (2, .55), (6, 1), (10, .55), (s, 0)])[:, None] * .55 + st(*[grollen(s, 30, 160)] * 2) * curve(s, [(0, .1), (6, .6), (11, .2), (s, 0)])[:, None]
    for _ in range(420): q = dsp.rng.random(); d = u(.02, .09); w = t_(d); f = u(350, 1700); add(o, np.sin(2 * np.pi * np.cumsum(f * (1 + .9 * w / d)) / SR) * np.sin(np.pi * w / d) ** 2, 1 + 13.4 * q, u(.02, .11), u(-1, 1))
    for _ in range(34): f = u(1100, 2900); add(o, modal(.4, np.array([f, f * 1.7]), [.1, .05], [1, .3]), 11 + 3.5 * dsp.rng.random(), u(.02, .07), u(-.9, .9))  # letzte Tropfen auf Stein
    return rev(o, 'canyon', .35)[:n_(s + 1)]
K = {'flut_zeichen': (zeichen, -21), 'flut_horn': (hornruf, -16), 'flut_eis': (eis, -15), 'flut_schlag': (schlag, -11), 'flut_ablauf': (ablauf, -19)}
if __name__ == '__main__':
    mp = OUT + 'manifest.json'; man = json.load(open(mp)); nur = sys.argv[1:]
    for i, (name, (f, laut)) in enumerate(K.items()):
        if nur and name not in nur: continue
        dsp.seed(4000 + i); x = fade(hp(f(), 24), .002, .3); x = limit(x * db(laut - peak_loud(x)), -1.2); write_mp3(OUT + f'sfx/{name}.mp3', x, kbps=112); man['sfx'][name] = {'f': [f'sfx/{name}.mp3']}; print(name, round(len(x) / SR, 1), round(lufs(x), 1), flush=True)
    if not nur or 'loop_flut' in nur:
        dsp.seed(4100); L = 9; x = wand(L); x = np.concatenate([x[-n_(.2):], x, x[:n_(.2)]]); x = limit(x * db(-14 - lufs(x)), -1.2); write_mp3(OUT + 'sfx/loop_flut.mp3', x, kbps=112); man['sfx']['loop_flut'] = {'f': ['sfx/loop_flut.mp3'], 'loop': [.2, .2 + L]}; print('loop_flut')
    json.dump(man, open(mp, 'w'), separators=(',', ':'), ensure_ascii=False)
