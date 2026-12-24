"""Klänge der Karte „The Sleepless Stag“ (Silentwing): Dämmerung, Nacht, Rückkehr des Lichts. Still und ernst, ohne Eule.
Instrumente VCSL/VSCO 2 CE (CC0), sonst eigene Klangerzeugung. python hirsch.py [Name ...] -> sfx/{nacht_warn, nacht_beginn, nacht_ende, loop_nacht, loop_mond}.mp3 + quellen/hirsch.json
nacht_warn ist 10 s lang wie match.nacht.warnung und verklingt genau in den Beginn der Nacht."""
import sys, os, json, warnings
import numpy as np, dsp, waffen, voelkermusik3 as v3
from dsp import *
from flut_echt import leg, weich, rund
from flut import u
from maelis import schale, glas, rein, hz
from waffen import daemmer
warnings.filterwarnings('ignore')
def weichan(x, a): return x * np.minimum(1, np.arange(len(x)) / n_(a)) ** 1.5
def atem(L, tief=1., aus=True):
    """Atem eines sehr großen Tiers: Luft durch lange Nüstern, darunter der Brustkorb; aus=False atmet ein"""
    n = n_(L); w = noise(L)[:n]; y = sum(norm(bp(w, f * .75, f * 1.3)) * g for f, g in ((190 * tief, 1.), (430 * tief, .7), (950 * tief, .28), (2100 * tief, .08)))
    k = np.linspace(0, 1, n); e = (np.minimum(1, k / .22) ** 2 * (1 - k) ** 1.3 if aus else k ** 1.6 * np.minimum(1, (1 - k) / .12)); r = 1 + .25 * norm(np.abs(lp(noise(L), 9))[:n]); t = t_(L)[:n]
    b = np.sin(2 * np.pi * 52 * tief * t + 1.5 * np.sin(2 * np.pi * .7 * t)) + .4 * np.sin(2 * np.pi * 104 * tief * t); return norm(y * r * e) + .35 * b * e
def luft(L, a, b, tempo=.35): n = n_(L); w = np.abs(lp(noise(L), tempo))[:n]; return norm(bp(noise(L), a, b)[:n] * (.35 + w / w.max()))
def schwell(m, L):
    """ein Glas schwillt an und vergeht, kein Anschlag"""
    x = norm(glas(m, L)); x = np.pad(x, (0, max(0, n_(L) - len(x))))[:n_(L)]; e = np.sqrt(lp(x ** 2, 6).clip(1e-6)); return norm(x / np.maximum(e, .08 * e.max())) * np.sin(np.pi * np.linspace(0, 1, n_(L))) ** 2
def warn():
    s = 10.; o = np.zeros((n_(s), 2)); t = t_(s)
    for q in (-.7, .7): leg(o, luft(s, 260, 1500) * curve(s, [(0, 0), (1.2, .5), (6, .32), (9.6, 0), (s, 0)])[:n_(s)], 0, .5, q)      # der Wind legt sich
    leg(o, np.sin(2 * np.pi * 49 * t) * curve(s, [(0, 0), (4, .3), (8.5, .8), (9.8, 0), (s, 0)])[:len(t)], 0, .3)
    for k, (a, m) in enumerate(((.15, 74), (1.55, 70), (2.95, 67), (4.35, 65), (5.75, 62), (7.15, 58))):    # die Lichter gehen aus, eines nach dem anderen
        g = .5 * .93 ** k; p = (-.5, .4, -.2, .6, -.4, 0)[k]; leg(o, weichan(schale(m, 3., k), .02), a, g, p); leg(o, weichan(norm(glas(m, 2.4)), .35), a + .04, g * .35, -p); leg(o, rein(m - 12, 2.2, .8), a, g * .3, p)
    leg(o, lp(atem(1.5, 1.1, False), 2600), 2.2, .32); leg(o, lp(atem(2.7, .95), 2200), 3.6, .55); leg(o, lp(atem(1.4, 1., False), 2200), 6.3, .3); leg(o, lp(atem(2.3, .82), 1700), 7.6, .6)
    y = rev(o, 'hall', .3)[:n_(10.05)]; return y * curve(10.05, [(0, 1), (9.3, 1), (9.98, .05), (10.05, 0)])[:len(y), None]
def beginn():
    s = 5.; o = np.zeros((n_(s), 2)); d = daemmer(4.6, 41, .55); o[:len(d)] += d[:n_(s)] / np.abs(d).max() * .7; t = t_(2.2)
    leg(o, np.sin(2 * np.pi * np.cumsum(38 + 24 * np.exp(-t / .25)) / SR) * np.exp(-t / .7) * np.minimum(1, t / .04), .45, .55); leg(o, lp(atem(3.2, .75), 1300), 1.2, .3); return rev(o, 'canyon', .22)
def ende():
    s = 4.6; o = np.zeros((n_(s), 2)); leg(o, lp(atem(1.7, 1.1, False), 3600), 0, .5)
    for k, m in enumerate((58, 62, 65, 70, 74)): a = .5 + .3 * k; p = (0, -.4, .4, -.2, .3)[k]; leg(o, weichan(schale(m, 2.8, k), .01), a, .34 + .04 * k, p); leg(o, weichan(norm(glas(m, 2.2)), .3), a, .16, -p); leg(o, rein(m, 1.8, .6), a, .12, p)
    for q in (-.7, .7): leg(o, luft(s, 500, 4200, .8) * curve(s, [(0, 0), (1.8, .8), (3, .4), (s, 0)])[:n_(s)], 0, .22, q)
    return rev(o, 'hall', .28)
def nacht(L=16):
    X = 4; o = np.zeros((n_(L + X), 2))
    for q, a, b in ((-.8, 170, 620), (.8, 200, 700)): z = luft(L + 1, a, b, .25)[:n_(L + 1)]; r = rund(np.stack([z, z], 1), L)[:n_(L)]; leg(o, r[:, 0], 0, .16, q)
    for a, d, f in ((1., 3.2, .8), (9., 3.4, .76)): leg(o, lp(atem(d * .55, f * 1.1, False), 1100), a, .16); leg(o, lp(atem(d, f), 1000), a + d * .7, .28)      # der Hirsch schläft
    for a, m, p in ((.6, 62, -.6), (4.2, 69, .5), (7.8, 58, -.3), (11.4, 65, .7), (14.3, 74, -.7)): leg(o, schwell(m, 4.6), a, .2, p); leg(o, schwell(m - 12, 4.6), a + .3, .14, -p)
    o = rev(o, 'hall', .35); o = np.pad(o, ((0, max(0, n_(L + X) - len(o))), (0, 0))); w = o[n_(L):n_(L + X)] * np.linspace(1, 0, n_(X))[:, None]; y = o[:n_(L)].copy(); y[:len(w)] += w; return y
def mond(L=12):
    """Mondlicht: angestrichene Weingläser, die ineinander übergehen, ohne Anschlag"""
    X = 5; o = np.zeros((n_(L + X), 2))
    for k, m in enumerate((74, 81, 77, 86, 74, 79)): leg(o, schwell(m, 4.8), k * 2., .5, (-.6, .6, -.2, .3, .7, -.7)[k]); leg(o, schwell(m - 12, 4.8), k * 2. + .7, .25, (.5, -.5)[k % 2])
    o = rev(o, 'hall', .35)[:n_(L + X)]; y = o[:n_(L)].copy(); w = o[n_(L):] * np.linspace(1, 0, len(o) - n_(L))[:, None]; y[:len(w)] += w; return y
S = {'nacht_warn': (warn, -19, -4), 'nacht_beginn': (beginn, -16, -2), 'nacht_ende': (ende, -20, -5), 'loop_nacht': (nacht, -27, -9), 'loop_mond': (mond, -28, -10)}
if __name__ == '__main__':
    v3.beide(); p = waffen.H + '/quellen/hirsch.json'; d = json.load(open(p)) if os.path.exists(p) else {}
    for k in S:
        if len(sys.argv) > 1 and k not in sys.argv[1:]: continue
        dsp.seed(sum(map(ord, k))); f, lu, pk = S[k]; x = f(); x = hp(x, 24) if not k.startswith('loop') else x; x = limit(x * db(lu - lufs(x)), pk); L = len(x) / SR
        if k.startswith('loop'): i = n_(.2); x = np.concatenate([x[-i:], x, x[:i]])
        elif k != 'nacht_warn': x = fade(x, .001, .3)
        write_mp3(os.path.join(waffen.OUT, k + '.mp3'), x, q=4); d[k] = {'s': round(L, 2), 'quelle': ['eigene Klangerzeugung (hirsch.py)'] + ([] if k == 'loop_mond' else ['VCSL Wine Glasses, Hand Bells Nepalese'])}; print(k, round(len(x) / SR, 2), round(lufs(x), 1), flush=True)
    json.dump(d, open(p, 'w'), indent=0, ensure_ascii=False)
