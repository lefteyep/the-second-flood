"""Klänge der Karte „The Howling Jaw“ (Dunefang): der Riesenschädel heult, Fangzähne schießen aus dem Sand und versinken wieder, die beste Meute geht auf die Jagd, dazu Wüstenwind und rieselnder Sand.
Geheul: aus Kehlstimmen geformt (creepy-incoherent-chanting), Stein und Geröll echte Aufnahmen (scrapes, battle-at-sea), Hyänen aus den Stimmdateien der Dunefang. Sonst eigene Klangerzeugung.
python kiefer.py [Name ...] -> game/assets/audio/sfx/*.mp3 + quellen/kiefer.json"""
import sys, warnings
import numpy as np, dsp, voelkerklang as vk
from dsp import *
from flut_echt import weich, leg
from flut import u
from amboss import tief, stoss
from hafen import wall, kratz
from hirsch import atem, luft
from koenig import lauf
from zauber3 import leer, erdschlag, rudel, hy, kratzer
from voelkerklang import trommel
warnings.filterwarnings('ignore')
def riesel(s, g=1., a=2600, b=11000, korn=900):
    """Sand rinnt: tausende einzelne Körner, in Schüben (gleichmäßiges Rauschen las sich als Wasserfall)"""
    o = leer(s); n = n_(s)
    for q in (-.5, .5):
        w = lp(np.abs(noise(s)), 1.4)[:n]; w = (w / w.max()) ** 3; k = (dsp.rng.random(n) < korn * 2 * w / SR) * dsp.rng.random(n) ** 3 * np.sign(dsp.rng.standard_normal(n)); leg(o, norm(bp(k, a, b) + .5 * bp(np.roll(k, 60), 1200, 3200)), 0, .5 * g, q)
    return o
def geroell(o, t, d, n, g, r=(.8, 1.5)):
    for j in range(n): leg(o, hp(wall('cannon_hit_wall_no_splash', .35, u(*r), 100), 160), t + d * (j / n) + u(0, .04), g * u(.4, 1) * (1 - .6 * j / n), u(-.9, .9))
def riese(d, hz):
    """das Geheul: eine Kehle so groß wie ein Haus, darüber der hohle Pfiff durch den Knochen"""
    o = leer(d + 1); 
    for f, k, g, p in ((hz, 16, 1., 0), (hz * 1.008, 23, .7, .35), (hz * 1.5, 16, .32, -.45), (hz * .5, 23, .6, 0)): leg(o, norm(vk.heul(f, d, k)), 0, g, p)
    e = curve(d, [(0, 0), (d * .3, 1), (d * .7, .8), (d, 0)]); leg(o, luft(d, 260, 420, 1.2)[:len(e)] * e, 0, .25, .3); leg(o, lp(atem(d, .8), 1500), 0, .4); return o
def heulen():
    s = 8.; o = leer(s); leg(o, lp(atem(1.2, .7, False), 1700), 0, .45); leg(o, riese(4.4, 165), .7, 1.); leg(o, vk.heul(330, 2., 16), 4.3, .16, -.8); leg(o, vk.heul(392, 1.8, 23), 4.8, .13, .8)      # fern antworten andere
    n = n_(s - 2.); b = norm(lp(brown(s - 2.), 85))[:n]; w = np.linspace(0, 1, n) ** 1.8; leg(o, b * w, 2., 1.1); leg(o, riesel(s - 2.5) * np.linspace(0, 1, n_(s - 2.5))[:, None] ** 1.5, 2.5, 1.)       # der Boden zittert, immer stärker
    t = 3.6
    while t < 7.7: k = (t - 3.6) / 4.1; leg(o, hp(stoss(int(u(1, 12)), u(.8, 1.1), .25), 200) * .5, t, .25 + .8 * k, u(-.9, .9)); leg(o, lp(wall('cannon_hit_wall_no_splash', .3, u(.9, 1.4), 90), 2600), t, .3 + 1.1 * k, u(-.9, .9)); t += u(.3, .45) * (1.15 - .8 * k)
    return rev(o, 'canyon', .22)[:n_(s)] * curve(s, [(0, 1), (7.7, 1), (s, .3)])[:, None]
def zu():
    s = 4.2; o = leer(s); leg(o, tief(1.8, 120, 30, 1.2), 0, 1.)
    for j in range(11): t = .035 * j; p = .8 * np.sin(j * 2.4); leg(o, wall('cannon_hit_wall_no_splash', 1., u(.6, .95), 45), t, .5, p); leg(o, kratz(.5, u(.7, .95)), t, .4, -p); leg(o, lp(stoss(1 + j % 12, u(.55, .75), .4), 2400), t + .06, .22, p)      # Süden nach Norden
    leg(o, erdschlag(1., .5), .36, 1.); leg(o, hy('attack_dunefang_10', .5, 1.2), .3, .5); x = lp(noise(1.6), 2600); leg(o, norm(x) * curve(1.6, [(0, 1), (.25, .5), (1.6, 0)])[:len(x)], .05, .3)
    geroell(o, .5, 1.6, 22, .35); leg(o, riesel(3.) * curve(3., [(0, 0), (.4, 1), (3., 0)])[:, None], .5, .5); return rev(o, 'canyon', .16)[:n_(s)] * curve(s, [(0, 1), (3, 1), (s, 0)])[:, None]
def auf():
    s = 3.4; o = leer(s)
    for r, t, p in ((.42, 0, -.5), (.5, .12, .5), (.36, .3, 0), (.55, .5, -.2)): leg(o, kratz(1.5, r), t, .6, p)
    geroell(o, .2, 1.3, 14, .3, (.6, 1.1)); leg(o, tief(1.2, 70, 34, .9), .9, .7); leg(o, wall('cannon_hit_wall_no_splash', 1.2, .5, 35), 1.25, .5); leg(o, riesel(2.8) * curve(2.8, [(0, .3), (1.1, 1), (2.8, 0)])[:, None], .4, .7); return rev(o, 'field', .16)[:n_(s)] * curve(s, [(0, 1), (2.4, 1), (s, 0)])[:, None]
def jagd():
    s = 4.; o = leer(s)
    for i, (t, h, d, k) in enumerate(((0, 392, 2., 16), (.25, 523, 1.8, 23), (.6, 440, 2., 16))): leg(o, vk.heul(h, d, k), t, (.45, .3, .3)[i], (0, .6, -.6)[i])
    leg(o, hy('attack_dunefang_5', .8, 1.2), .05, .9); rudel(o, .7, 1., dt=.2); rudel(o, 1.6, .8, ('attack_dunefang_3', 'ack_dunefang_2', 'attack_dunefang_7'), .24); [trommel(o, t, .7, .78) for t in (0, .3, .6, .9, 1.05, 1.2, 1.5, 1.8)]; leg(o, kratzer(), 1.5, .5); leg(o, tief(1., 74, 44, .8), 0, .5); return rev(o, 'canyon', .2)[:n_(s)] * curve(s, [(0, 1), (2.8, 1), (s, 0)])[:, None]
def schleife(L, X, f):
    """nahtlose Schleife: das Ende geht in den Anfang über"""
    o = f(L + X); y = o[:n_(L)].copy(); w = o[n_(L):n_(L + X)] * np.linspace(1, 0, len(o[n_(L):n_(L + X)]))[:, None] ** .5; y[:len(w)] = y[:len(w)] * np.linspace(0, 1, len(w))[:, None] ** .5 + w; return y
def wind():
    def f(s):
        o = leer(s)
        for q, a, b, g in ((-.7, 320, 900, .5), (.7, 380, 1100, .5), (0, 900, 2600, .25)): leg(o, luft(s, a, b, .25) * (.25 + (lambda w: w / w.max())(lp(np.abs(noise(s)), .5)[:n_(s)]) ** 2), 0, g, q)
        for t, h, p in ((2.5, 300, -.5), (8.5, 360, .5), (13.2, 270, 0)): d = min(4., s - t); x = luft(d, h, h * 1.18, .8); leg(o, x * np.sin(np.pi * np.linspace(0, 1, len(x))) ** 2, t, .12, p)      # Böen pfeifen durch Knochen
        leg(o, riesel(s), 0, .1); return o
    return schleife(16, 3, f)
def sand():
    def f(s): o = riesel(s, 1., korn=1600); leg(o, riesel(s, 1., korn=700), 0, .7); return o
    return schleife(8, 2, f)
def auftakt():
    s = 4.4; o = leer(s); leg(o, lp(atem(1.3, .7, False), 1700), 0, .5); leg(o, riese(2.7, 165), .8, .8); w = luft(s, 180, 520, .5); leg(o, w * curve(s, [(0, .2), (1, 1), (s, 0)])[:len(w)], 0, .35); return rev(o, 'canyon', .4)[:n_(s)] * curve(s, [(0, 1), (2.6, 1), (s, 0)])[:, None]
S = {'kiefer_heulen': (heulen, -16, -2), 'kiefer_zu': (zu, -13, -1), 'kiefer_auf': (auf, -18, -3), 'kiefer_jagd': (jagd, -16, -2.5), 'loop_dune': (wind, -27, -9), 'loop_sand': (sand, -29, -10), 'auftakt_kiefer': (auftakt, -18, -3)}
if __name__ == '__main__': lauf(S, 'kiefer', sys.argv[1:])
