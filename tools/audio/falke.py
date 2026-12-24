"""Klänge der Karte „The Wings of Falkenmark“ (Steelcrown): der riesige Stahlfalke ruft, breitet die Schwingen aus, die Federn rasseln und schlagen hoch, dazu Höhenwind mit leisem Metall.
Ruf: echte Möwen (solo-seagull-sound-effects, CC0), viel tiefer gespielt, darunter Eisen. Stahlfedern: echte Metallstöße (27-metal-audio-samples-sfx, CC0). Flügel: large-wings-flap (CC0).
python falke.py [Name ...] -> game/assets/audio/sfx/*.mp3 + quellen/falke.json"""
import sys, warnings
import numpy as np, dsp, waffen, voelkerklang as vk
from dsp import *
from flut_echt import weich, leg
from flut import u
from amboss import tief, stoss
from hafen import wall, kratz
from hirsch import atem, luft
from koenig import lauf
from zauber3 import leer, wusch
from kiefer import schleife
warnings.filterwarnings('ignore')
M = 'solo-seagull-sound-effects'
def schrei(n, r, L): return waffen.whole(M, n, r, L, 0, 90)
def feder(r=1., L=.7, hell=6000):
    """eine Stahlfeder: kurzer heller Stoß mit wenig Nachklang"""
    return lp(hp(stoss(int(u(1, 13)), r * u(.92, 1.1), L), 180), hell)
def fluegel(r, L=2.4): return waffen.fluegel(r, L)
def falke(r=.55, L=2.4):
    """der Schrei: eine Möwe weit unter ihrer Stimme, wieder und wieder von der Schlucht zurückgeworfen, dazu Eisen, das mitklingt. Ganz tiefe Lagen lasen sich als Grunzen und Schwein"""
    o = leer(L + .4); x = schrei('Seagull Death 1', r, L); m = x if x.ndim == 1 else x.mean(1)
    leg(o, x, 0, 1.); leg(o, schrei('Seagull Death 1', r * 1.03, L), .03, .5, -.5); leg(o, schrei('Seagull Death 1', r * .75, L), .01, .35, .4); leg(o, schrei('Seagull Big Ambient 2', r * 1.1, L), .05, .3, .2)
    leg(o, norm(sum(reson(m, f, 18) for f in (655, 1040, 1630))), .02, .22, -.2); return o
def zittern(s, a, b, dichte=9, r=(1.1, 1.9)):
    """Federn klirren aneinander, von Stärke a bis b, immer dichter"""
    o = leer(s + .6); t = 0
    while t < s - .05: k = t / s; g = a + (b - a) * k ** 1.5; leg(o, weich(feder(u(*r), .7), .004, .5), t, g * u(.4, 1) * .7, (-1 if u(0, 1) < .5 else 1) * u(.4, .95)); t += u(.6, 1.4) / (dichte * (.45 + 1.1 * k))
    for j in range(int(s * 2.2)): k = j / (s * 2.2); leg(o, hp(kratz(.8, u(1.3, 1.9)), 700), k * (s - .5), (a + (b - a) * k ** 1.5) * .8, u(-.9, .9))      # Kante schleift auf Kante
    return o[:n_(s)]
def ruf():
    s = 5.4; o = leer(s); leg(o, lp(atem(.6, 1.2, False), 3000), 0, .12); leg(o, falke(.55), .4, 1.); leg(o, falke(.6), 2.1, .75); leg(o, tief(1.6, 72, 40, 1.2), .4, .3)
    leg(o, zittern(4., .12, .4, 7), 1.2, .8); return rev(o, 'canyon', .3)[:n_(s)] * curve(s, [(0, 1), (4., 1), (s, 0)])[:, None]
def auf():
    """1,35 s Ausbreiten von innen nach außen, dann liegt der Boden"""
    s = 4.; o = leer(s); leg(o, fluegel(.42, 2.), 0, .8); leg(o, wusch(1.3, 120, 700, 260, .7), 0, .7)
    for i in range(34): k = i / 33; t = .05 + 1.25 * k ** .9; leg(o, feder(1.5 - .6 * k, .6), t, .22 + .25 * k, (-1) ** i * (.15 + .8 * k)); 
    for i in range(6): leg(o, lp(kratz(.6, u(.9, 1.2)), 5000), .1 + .2 * i, .3, (-1) ** i * (.2 + .12 * i))
    leg(o, tief(1.4, 95, 38, 1.), 1.33, 1.); leg(o, wall('cannon_hit_wall_no_splash', 1.2, .55, 40), 1.33, .5)
    for p in (-.6, 0, .6): leg(o, stoss(int(u(1, 13)), u(.42, .55), 1.6), 1.33 + abs(p) * .04, .5, p)
    return rev(o, 'canyon', .2)[:n_(s)] * curve(s, [(0, 1), (2.8, 1), (s, 0)])[:, None]
def rasseln():
    s = 7.; o = leer(s); leg(o, zittern(s, .12, 1., 11), 0, .9); leg(o, zittern(s, .05, .8, 4, (.7, 1.)), .05, .6)
    n = n_(s); b = norm(lp(brown(s), 90))[:n]; leg(o, b * np.linspace(0, 1, n) ** 2, 0, .7); x = luft(s, 500, 1400, 1.5); leg(o, x * np.linspace(.1, 1, len(x)) ** 2, 0, .3); return rev(o, 'canyon', .16)[:n_(s)]
def schlag():
    s = 3.8; o = leer(s); leg(o, fluegel(.5, 2.4), 0, 1.); leg(o, fluegel(.32, 2.6), .03, .7); leg(o, tief(1.6, 130, 32, 1.1), .1, 1.); leg(o, wusch(.7, 150, 1400, 300, .3), 0, .9)
    for i in range(22): k = i / 21; leg(o, feder(1.2 - .5 * k, .8), .2 * k, .4, (-1) ** i * (.2 + .75 * k))
    for i in range(16): k = i / 15; leg(o, feder(1.1 - .4 * k, .5, 4000), .75 + 1.1 * k, .28 * (1 - .6 * k), (-1) ** i * (.9 - .6 * k))      # sie falten sich weg
    leg(o, stoss(4, .4, 1.8), .16, .6); return rev(o, 'canyon', .22)[:n_(s)] * curve(s, [(0, 1), (2.6, 1), (s, 0)])[:, None]
def wurf(i):
    o = leer(1.2); leg(o, wusch(.8, 260, 1500, 380, .3), 0, .9); leg(o, fluegel((.9, 1., 1.1)[i], .6), 0, .4); return rev(o, 'field', .12)[:n_(1.1)]
def hoehe(L=16):
    def f(s):
        o = leer(s)
        for q, a, b in ((-.8, 420, 1300), (.8, 480, 1500)): w = np.abs(lp(noise(s), .45))[:n_(s)]; leg(o, luft(s, a, b, .3) * (.3 + w / w.max()), 0, .5, q)
        leg(o, luft(s, 1600, 4200, .5), 0, .1)
        for t, r, p in ((1.7, 1.9, -.6), (4.4, 1.5, .7), (7.9, 2.1, .2), (10.3, 1.6, -.8), (13.8, 1.8, .5)): leg(o, weich(feder(r, 1.1, 5000), .02, .7), t, .05, p); leg(o, weich(feder(r * .8, 1., 4000), .02, .7), t + .22, .03, p)      # leises Metall
        return o
    return schleife(L, 3, f)
def tragen(L=10):
    """auf den offenen Schwingen: Rückenwind und Federn, die sich leise bewegen"""
    def f(s):
        o = leer(s)
        for q in (-.6, .6): leg(o, luft(s, 300, 1100, .9), 0, .5, q)
        t = .3
        while t < s - .6: leg(o, feder(u(1., 1.6), .5, 4500), t, u(.03, .08), u(-.8, .8)); t += u(.25, .7)
        return o
    return schleife(L, 2, f)
def auftakt():
    s = 4.4; o = leer(s); leg(o, falke(.62), .35, 1.); leg(o, falke(.67), 1.6, .8); w = luft(s, 420, 1300, .5); leg(o, w * curve(s, [(0, .3), (1.5, 1), (s, 0)])[:len(w)], 0, .16); leg(o, fluegel(.5, 2.), 2.1, .22); leg(o, zittern(1.6, .1, .25, 8), 1.6, .7); return rev(o, 'canyon', .3)[:n_(s)] * curve(s, [(0, 1), (2.8, 1), (s, 0)])[:, None]
S = {'schwinge_ruf': (ruf, -16, -2), 'schwinge_auf': (auf, -15, -1.5), 'schwinge_rasseln': (rasseln, -18, -2.5), 'schwinge_schlag': (schlag, -13, -1), 'loop_hoehe': (hoehe, -28, -9), 'loop_schwinge': (tragen, -27, -8), 'auftakt_falke': (auftakt, -18, -3),
     **{f'schwinge_wurf_{i + 1}': ((lambda i=i: wurf(i)), -19, -4) for i in range(3)}}
if __name__ == '__main__': lauf(S, 'falke', sys.argv[1:])
