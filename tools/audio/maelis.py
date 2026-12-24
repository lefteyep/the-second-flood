"""Maelis Abendlicht als Magierin und Heilerin: Mondgeschoss (Abschuss, Treffer) und Silberband (W), dessen Ton mit jedem Sprung steigt.
Instrumente VCSL/VSCO 2 CE (CC0), sonst eigene Klangerzeugung. python maelis.py -> sfx/maelis_*.mp3, HE_MothSeer_W_cast.mp3 + quellen/maelis.json"""
import sys, os, json, warnings
import numpy as np, dsp, waffen, sampler, voelkermusik3 as v3
from dsp import *
from orch import note
from flut_echt import leg, weich
from flut import u
warnings.filterwarnings('ignore')
used = ['VCSL Wine Glasses, Hand Bells Nepalese', 'eigene Klangerzeugung (maelis.py)']
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def schale(m, L, v=0):
    f, y = v3.P3('nep')[v % 3]; y = y.mean(1) if y.ndim > 1 else y; r = hz(m) / f
    while r > 1.4: r /= 2
    while r < .17: r *= 2
    return weich(rs(y.astype(float), r)[:n_(L)], .002, L * .6)
def glas(m, L): x = note('glass', m, L, .7, False, .8); return x if x.ndim == 1 else x.mean(1)
def hauch(L, a, b, spitze): x = bp(noise(L), a, b)[:n_(L)]; return norm(x) * np.interp(np.arange(n_(L)) / SR, [0, spitze, L], [0, 1, 0])[:len(x)] ** 1.6
def rein(m, L, d): t = t_(L); return (np.sin(2 * np.pi * hz(m) * t) + .25 * np.sin(4 * np.pi * hz(m) * t)) * np.exp(-t / d) * np.minimum(1, t / .006)
def schuss(i):
    o = np.zeros((n_(.9), 2)); m = (74, 76, 79)[i]; leg(o, hauch(.38, 900, 4200, .05), 0, .55, -.1); leg(o, rs(hauch(.5, 400, 1500, .12), 1.), 0, .4, .1)
    t = t_(.3); leg(o, np.sin(2 * np.pi * np.cumsum(hz(m) * (.75 + .25 * np.minimum(1, t / .09))) / SR) * np.exp(-t / .09) * np.minimum(1, t / .01), 0, .3); leg(o, schale(m, .8, i), .03, .3, .2); return rev(o, 'field', .18)
def treffer(i):
    o = np.zeros((n_(1.), 2)); m = (67, 69, 64)[i]; t = t_(.25); leg(o, np.sin(2 * np.pi * np.cumsum(70 + 90 * np.exp(-t / .03)) / SR) * np.exp(-t / .07), 0, .6); leg(o, hauch(.3, 500, 3200, .012), 0, .7)
    leg(o, schale(m, .9, i), 0, .45, -.2); leg(o, schale(m + 7, .7, i + 1), .035, .25, .3)
    for k in range(6): leg(o, rein(u(88, 100), .12, .03), u(.02, .3), .05, u(-.8, .8))
    return rev(o, 'field', .2)
def band(k):
    m = (67, 69, 72, 74, 79)[k]; L = 1.5 + .12 * k; o = np.zeros((n_(L), 2)); leg(o, rein(m, .9, .28), 0, .4); leg(o, schale(m, L, k), 0, .5, (-.3, .3)[k % 2]); leg(o, schale(m + 12, L * .8, k + 1), .02, .16, (.4, -.4)[k % 2]); g = glas(m, L * .7); leg(o, norm(g) * np.minimum(1, np.arange(len(g)) / n_(.08)), 0, .25); leg(o, hauch(.4, 2500, 8000, .07), 0, .07 + .015 * k)
    return rev(o, 'field', .3)
def wurf():
    o = np.zeros((n_(1.3), 2)); leg(o, hauch(.55, 700, 5000, .3), 0, .35)
    for k, m in enumerate((55, 62, 67)): g = glas(m, .9); leg(o, norm(g) * np.minimum(1, np.arange(len(g)) / n_(.18)), .03 * k, .3, (-.4, 0, .4)[k])
    return rev(o, 'field', .3)
S = {**{f'maelis_schuss_{i + 1}': ((lambda i=i: schuss(i)), -20, -6) for i in range(3)}, **{f'maelis_treffer_{i + 1}': ((lambda i=i: treffer(i)), -18, -4) for i in range(3)}, **{f'maelis_band_{c}': ((lambda i=i: band(i)), -20, -5) for i, c in enumerate('abcde')}, 'HE_MothSeer_W_cast': (wurf, -22, -6)}
if __name__ == '__main__':
    v3.beide(); d = {}
    for k in S:
        dsp.seed(sum(map(ord, k))); f, lu, pk = S[k]; x = hp(f(), 45); x = limit(x * db(lu - lufs(x)), pk); e = follower(x.mean(1), .01, .2); x = fade(x[:np.nonzero(e > db(-48) * e.max())[0][-1]], .001, .12); L = len(x) / SR
        write_mp3(os.path.join(waffen.OUT, k + '.mp3'), x, q=5); d[k] = {'s': round(L, 2), 'quelle': used}; print(k, round(L, 2), round(lufs(x), 1), flush=True)
    json.dump(d, open(waffen.H + '/quellen/maelis.json', 'w'), indent=0, ensure_ascii=False)
