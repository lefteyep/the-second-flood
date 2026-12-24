"""Klänge der Karte „The Walking Mountain“ (Bronzehorn): der riesige Moschusochse strauchelt, der Bohlenboden kippt, Fässer rollen, er steht wieder; dazu sein Schritt, sein Atem, knarrende Planken und Taue, und der Blitz im Anflug.
Ochse: echte Rinder (baby-animals-sounds-pack, steampunk-fantasy-voices), noch tiefer als die Einheiten. Holz: echte Bruch- und Schlagaufnahmen (35-wooden-crackshitsdestructions, tree-creaking). Donner aus flut_echt.py.
python ochse_karte.py [Name ...] -> game/assets/audio/sfx/*.mp3 + quellen/ochse_karte.json"""
import sys, warnings
import numpy as np, dsp, waffen, voelkerklang as vk, flut_echt
from dsp import *
from waffen import hit, WOOD
from flut_echt import weich, leg
from flut import u
from amboss import tief, stoss
from hafen import wall, kratz
from hirsch import atem, luft
from koenig import lauf
from zauber3 import leer, wusch
from kiefer import schleife
warnings.filterwarnings('ignore')
def brocken(r, L=.6, k=None): return hit(WOOD, f'impactwood{k or int(u(1, 25.99)):02d}', 0, r, L, 40)
def riss(r, L=.5): return hit(WOOD, f'crack{int(u(1, 9.99)):02d}', 0, r, L, 90)
def knarr(s, r=.5, g=1.):
    """Holz knarrt: echte Aufnahme eines knarrenden Baums, tiefer gespielt (aus einzelnen Brüchen gerechnet las es sich als Rasseln)"""
    return norm(weich(flut_echt.auf('tree-creaking', 'tree_creak', u(0, max(.1, 6.3 - (s + .3) * r)), s, r, 90), min(.15, s * .2), s * .35)) * g
def tier(i, r): x = vk.ochse(i); return norm(rs(x, r))
def fass(s, g=1.):
    """ein Fass rollt: hohler Schlag je Umdrehung, die Dauben klappern, immer schneller"""
    o = leer(s + .5); t = 0; p = u(-.8, .8)
    while t < s: k = t / s; leg(o, lp(brocken(u(.5, .62), .35), 1500), t, g * u(.5, .9) * min(1, 4 * k + .3), p * (1 - 2 * k)); leg(o, lp(brocken(u(.8, 1.), .15), 2600), t + u(.05, .1), g * .3, p * (1 - 2 * k)); t += u(.9, 1.1) * (.52 - .22 * k)
    return o
def aechzen(o, a, b, n, g):
    for j in range(n): t = a + (b - a) * (j + u(0, .7)) / n; leg(o, knarr(u(.9, 1.9), u(.4, .62)), t, g * u(.5, 1), u(-.8, .8))
def warn():
    """10 s: ein Huf bricht ein, der Ochse brüllt, das Deck schwankt, das Holz ächzt immer lauter"""
    s = 10.; o = leer(s); leg(o, tief(1.4, 95, 32, 1.), 0, 1.); leg(o, wall('cannon_hit_wall_no_splash', 1.4, .42, 32), .02, .8); leg(o, tier(0, .62), .5, .95); leg(o, tier(3, .55), 3.7, .4, -.2)
    for t in (4.6, 7.1, 9.): leg(o, tief(1., 72, 32, .8), t, .6); leg(o, lp(wall('cannon_hit_wall_no_splash', 1., .4, 32), 900), t, .4)      # er sucht Halt
    aechzen(o, 1., 5., 5, .55); aechzen(o, 5., 9.2, 9, 1.)
    for j in range(12): leg(o, lp(brocken(u(.7, 1.1), .3), 3000), 3 + 7 * (j / 12) ** .8, .1 + .02 * j, u(-.9, .9))
    n = n_(s); leg(o, norm(lp(brown(s), 75))[:n] * np.linspace(0, 1, n) ** 1.6, 0, .4); return rev(o, 'field', .2)[:n_(s)] * curve(s, [(0, 1), (9.6, 1), (s, .3)])[:, None]
def kippt():
    """10 s: nach 1,2 s ganz gekippt, die letzten 1,8 s richtet er sich auf"""
    s = 10.; o = leer(s); leg(o, tier(4, .6), .1, .7); leg(o, tief(1.8, 85, 28, 1.4), .15, 1.); aechzen(o, 0, 1.8, 6, 1.1); leg(o, brocken(.4, 1.4, 5), .9, .8)
    for j in range(5): leg(o, riss(u(.45, .7), .9), .3 + j * .28, .4, u(-.8, .8))
    b = np.stack([lp(noise(s), 700)[:n_(s)] for _ in range(2)], 1); w = np.abs(lp(noise(s), 7))[:n_(s)]; leg(o, norm(b * (.4 + w / w.max())[:, None]) * curve(s, [(0, 0), (1.2, 1), (7.5, .8), (9.6, 0), (s, 0)])[:, None], 0, .28)      # alles rutscht über die Bohlen
    for t, d, g in ((.9, 3.4, .75), (1.8, 4.2, .6), (3.6, 3.8, .7), (5.4, 3., .5)): leg(o, fass(d, g), t, 1.); leg(o, brocken(.5, .8), t + d, .7 * g, u(-.7, .7))
    aechzen(o, 2.2, 8., 8, .6); aechzen(o, 7.8, 9., 4, .9); n = n_(s); leg(o, norm(lp(brown(s), 70))[:n] * curve(s, [(0, .2), (1.2, 1), (8, .8), (s, 0)])[:n], 0, .4)
    return rev(o, 'field', .18)[:n_(s)] * curve(s, [(0, 1), (9., 1), (s, 0)])[:, None]
def steht():
    s = 4.; o = leer(s); leg(o, tief(1.4, 90, 34, 1.), 0, 1.); leg(o, wall('cannon_hit_wall_no_splash', 1.4, .42, 32), 0, .7); leg(o, brocken(.42, 1.2, 9), .05, .6); aechzen(o, .2, 1.6, 4, .4); leg(o, lp(atem(2.6, .7), 1900), .7, .9)      # er schnaubt
    for j in range(5): leg(o, lp(brocken(u(.7, 1.), .3), 2600), .3 + .25 * j, .3 * .8 ** j, u(-.8, .8))
    return rev(o, 'field', .2)[:n_(s)] * curve(s, [(0, 1), (3., 1), (s, 0)])[:, None]
def ruhe(L=20):
    """er wandert: alle fünf Sekunden ein Schritt tief unter dem Deck, Atem, Planken und Taue"""
    def f(s):
        o = leer(s)
        for j in range(int(s // 5) + 1): t = 5 * j + .4; leg(o, lp(tief(1.6, 58, 30, 1.2), 160), t, .26, (-.25, .25)[j % 2]); leg(o, lp(wall('cannon_hit_wall_no_splash', 1.2, .4, 32), 420), t, .2, (-.25, .25)[j % 2]); leg(o, knarr(u(1.4, 2.2), u(.4, .55)), t + .4 + u(0, .3), .3, (.6, -.6)[j % 2])
        for t, g in ((2.2, .24), (12.2, .21)): leg(o, lp(atem(2.8, .8), 1500), t, g)
        for t, h, p in ((3.4, 900, .7), (8.3, 740, -.7), (13.9, 1050, .4), (17.6, 820, -.4)): leg(o, knarr(.9, h / 1400), t, .16, p)      # Taue
        for q in (-.7, .7): leg(o, luft(s, 260, 900, .3), 0, .09, q)
        return o
    return schleife(L, 3, f)
def auftakt():
    """Blitz bei 1,1 s in die Hornspitze, dann antwortet der Ochse"""
    s = 6.; o = leer(s); leg(o, luft(s, 260, 1000, .5)[:n_(s)] * curve(s, [(0, .4), (1., 1), (3, .5), (s, 0)])[:n_(s)], 0, .2); d = flut_echt.donner(0); leg(o, d[:n_(4.4)] / np.abs(d).max(), 1.1, 1.6); leg(o, tier(0, .66), 2.7, .4); leg(o, tief(1.4, 60, 30, 1.2), 4.1, .4)
    return rev(o, 'canyon', .15)[:n_(s)] * curve(s, [(0, 1), (4.4, 1), (s, 0)])[:, None]
S = {'ochse_warn': (warn, -17, -2), 'ochse_kippt': (kippt, -16, -1.5), 'ochse_steht': (steht, -17, -2), 'loop_ochse': (ruhe, -28, -8), 'auftakt_ochse': (auftakt, -16, -1.5)}
if __name__ == '__main__': lauf(S, 'ochse_karte', sys.argv[1:])
