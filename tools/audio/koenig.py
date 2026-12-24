"""Klänge der Karte „The First King“ (Nightsworn): Mitternachtsglocke, Augen des Königs, Auferstehung der Gefallenen. Dunkel und erhaben, ohne Ekel.
Glocke: echte Röhrenglocken (VCSL, CC0) mehr als eine Oktave tiefer, der Sprung im Guss aus Schwebung und Schnarren. Stein: Paket scrapes (CC0). Sonst eigene Klangerzeugung.
python koenig.py [Name ...] -> game/assets/audio/sfx/*.mp3 + quellen/koenig.json
glocke_schlag ist EIN Schlag; audio.js zählt die zwölf nach sim.glocke mit (Schlag n bei Beginn + n s) und lässt sie lauter werden."""
import sys, os, json, glob, warnings
import numpy as np, dsp, waffen, voelkermusik3 as v3, voelkerklang as vk, stimmkunst as sk
from dsp import *
from waffen import used, SEA, IMP
from flut_echt import auf, weich, leg, rund
from flut import u, grollen, st
from amboss import stoss, tief
from hafen import ruck, wall, kratz
from hirsch import atem, luft, schwell, weichan
warnings.filterwarnings('ignore')
R = os.path.expanduser(os.environ.get('VCSL', '~/sgossner/VCSL')) + '/Idiophones/Struck Idiophones/Tubular Bells 1/chimes_'
_roh = {}
def roehre(n, r, L):
    used.append('VCSL Tubular Bells 1')
    if n not in _roh: x = read(R + n + '.wav'); a = np.abs(x).max(1); _roh[n] = x[max(0, np.argmax(a > .05 * a.max()) - 60):]
    return weich(rs(_roh[n], r)[:n_(L)], .0005, L * .55)
def glocke(L=6.5, r=.39, hell=5000):
    """eine gesprungene Glocke, tief und weit weg: zwei fast gleiche Töne reiben sich, im ersten Moment schnarrt der Riss. Nur Aufnahmen: gerechnete Teiltöne klangen nach Klavier"""
    o = np.zeros((n_(L), 2))
    for n, q, g, p in (('D3_ff_rr1', r, 1., -.15), ('D3_ff_rr1', r * 1.016, .5, .3), ('D3_ff_rr1', r * .5, .7, 0)): leg(o, norm(roehre(n, q, L)), 0, g, p)
    k = norm(roehre('D3_ff_rr1', r, L)); n = np.arange(len(k)); s = np.maximum(0, np.abs(k) - .28 * np.exp(-n / n_(.7))[:, None] - .02) * np.sign(k); s = bp(s, 500, 3400) * np.exp(-n / n_(.42))[:, None]; leg(o, norm(s), .002, .3)       # Riss
    return lp(o, hell)
def fern(x, w): return rev(x, 'canyon', w)
def schlag(): x = glocke(); y = np.zeros((len(x) + n_(1.5), 2)); y[:len(x)] = x; leg(y, lp(x, 900), .42, .16, .5); y = fern(y, .24)[:n_(6.5)]; return y * curve(6.5, [(0, 1), (3, 1), (6.5, 0)])[:len(y), None]
def chor(noten, L, an, saat=0):
    """Männerstimmen aus der Tiefe, je Ton eine andere Kehle, ohne Worte"""
    o = np.zeros((n_(L + .5), 2))
    for i, m in enumerate(noten):
        x = sk.kehlgesang(v3.quelle((3, 9, 12, 4)[(i + saat) % 4]), 440 * 2 ** ((m - 69) / 12), L, ((0, 6), (.4, 8), (1, 5)), .84 + .03 * i, 3 + i + saat, .15); used.append('creepy-incoherent-chanting')
        leg(o, norm(lp(x, 1700)) * np.sin(np.pi * np.linspace(0, 1, len(x)) ** an) ** 1.2, .04 * i, .5, (-.6, .6, -.2, .3)[i % 4])
    return o
def erde(d, g=1.):
    """Boden bricht auf: Brocken, Schotter, ein dumpfer Ruck"""
    o = np.zeros((n_(d + .8), 2)); leg(o, tief(.6, 90, 42, .4), 0, .8 * g); leg(o, lp(wall('cannon_hit_wall_no_splash', .9, u(.5, .7), 40), 2600), 0, .8 * g)
    for j in range(int(d * 16)): t = d * (j / (d * 16)) ** 1.3; leg(o, hp(wall('cannon_hit_wall_no_splash', .3, u(1.1, 2.1), 120), 200), t + u(0, .05), u(.08, .3) * (1 - .7 * t / d) * g, u(-.8, .8))
    leg(o, kratz(d, u(.45, .6)), .05, .5 * g, u(-.4, .4)); return o
def ruestung(g=1.):
    o = np.zeros((n_(1.1), 2))
    for t, k, r, a in ((0, 3, .8, .5), (.12, 8, .95, .35), (.3, 5, .7, .4)): leg(o, hp(stoss(k, r * u(.92, 1.08), .6), 250), t, a * g, u(-.5, .5))
    return lp(o, 1900)
def auferstehn(i):
    o = np.zeros((n_(2.3), 2)); leg(o, erde(.7), 0, .9); leg(o, ruestung(), .55 + .06 * i, .8); leg(o, lp(atem(.9, 1.3 - .1 * i, False), 2300), .45, .42); leg(o, schwell(50 + (0, 3, 7)[i], 1.8), .3, .14); return rev(o, 'hall', .2)
def blick():
    s = 6.2; o = np.zeros((n_(s), 2)); leg(o, tief(2.2, 62, 28, 1.9), 0, .9); leg(o, kratz(2.2, .3), .05, .9, -.3); leg(o, kratz(2., .36), .3, .8, .4)      # die Lider aus Stein
    leg(o, weich(ruck(1.8, 9, 26, ((58, 1.), (120, .6), (240, .3)), .3), .1, .6), .1, .5); leg(o, lp(atem(1.9, .62, False), 1700), .2, .8)                      # der König holt Luft
    leg(o, chor((26, 38, 45), 4.8, .8), .9, .7); leg(o, chor((50, 53), 3.4, .7, 2), 1.7, .4)
    for m, t, p in ((62, 1.2, -.5), (65, 1.7, .5), (69, 2.2, 0)): leg(o, schwell(m, 3.4), t, .16, p)
    for t, g, p in ((1.5, .55, -.6), (1.95, .5, .6), (2.35, .45, -.2), (2.8, .35, .3)): leg(o, erde(.6, g), t, .8, p); leg(o, ruestung(g), t + .5, .6, -p)
    return rev(o, 'canyon', .25)[:n_(s + .8)] * curve(s + .8, [(0, 1), (4.6, 1), (s + .8, 0)])[:, None]
def zu():
    s = 4.6; o = np.zeros((n_(s), 2)); leg(o, lp(atem(3.6, .6), 1200), .1, .8); leg(o, kratz(1.4, .3), .2, .3); leg(o, chor((38, 33), 3.2, .5, 1), .2, .3); leg(o, tief(1.4, 48, 30, 1.2), .3, .4); return rev(o, 'canyon', .3)[:n_(s)] * curve(s, [(0, 1), (3, 1), (s, 0)])[:, None]
def ende():
    s = 4.4; o = np.zeros((n_(s), 2)); leg(o, chor((50, 45, 38), 2.2, .35, 1), 0, .4); leg(o, lp(atem(2.6, .85), 1900), .1, .7)
    for j, (t, g, p) in enumerate(((.35, .8, -.5), (.62, .7, .5), (.8, .8, -.1), (1.1, .6, .7), (1.3, .6, -.7), (1.7, .4, .2))): leg(o, ruestung(g), t, .8, p); leg(o, lp(wall('cannon_hit_wall_no_splash', .7, u(.7, 1.1), 50), 1800), t + .1, .4 * g, -p)
    x = lp(noise(2.6), 1500); leg(o, x / np.abs(x).max() * curve(2.6, [(0, 0), (.5, .6), (2.6, 0)]), .8, .3); return rev(o, 'hall', .3)[:n_(s)] * curve(s, [(0, 1), (3, 1), (s, 0)])[:, None]      # Staub sinkt
def wach(L=14):
    """solange die Augen offen sind: kalte Luft, tiefe Kehlen weit unten"""
    X = 4; o = np.zeros((n_(L + X), 2))
    for q, a, b in ((-.8, 110, 480), (.8, 130, 540)): leg(o, luft(L + X, a, b, .3), 0, .16, q)
    for t, N, k in ((0, (26, 38), 0), (4.6, (27, 39), 1), (9.2, (26, 33), 2)): leg(o, lp(chor(N, 6.2, 1., k), 420), t, .22)
    for a, m, p in ((1.5, 62, -.6), (6.2, 65, .6), (10.6, 57, -.2)): leg(o, schwell(m, 4.4), a, .3, p); leg(o, schwell(m - 12, 4.4), a + .8, .3, -p)
    y = o[:n_(L)].copy(); w = o[n_(L):] * np.linspace(1, 0, n_(X))[:len(o) - n_(L), None]; y[:len(w)] = y[:len(w)] * np.linspace(0, 1, len(w))[:, None] ** .5 + w; return y
def auftakt():
    s = 4.; o = np.zeros((n_(s), 2)); leg(o, glocke(4., .40, 3600), 0, 1.); leg(o, lp(atem(1.9, .62, False), 1300), .7, .5); return fern(o, .5)[:n_(s)] * curve(s, [(0, 1), (2.2, 1), (s, 0)])[:, None]
def auftakt_hirsch():
    s = 4.; o = np.zeros((n_(s), 2)); leg(o, lp(atem(1.3, .95, False), 2200), .05, .5); leg(o, lp(atem(2., .8), 1700), 1.3, .7)
    for k, m in enumerate((62, 69, 74)): leg(o, schwell(m, 2.8), .2 + .45 * k, .35, (-.5, .5, 0)[k])
    return rev(o, 'hall', .35)[:n_(s)] * curve(s, [(0, 1), (2.6, 1), (s, 0)])[:, None]
S = {'glocke_schlag': (schlag, -17, -2.5), 'glocke_blick': (blick, -14, -1.5), 'glocke_zu': (zu, -23, -6), 'glocke_ende': (ende, -19, -4), 'loop_wach': (wach, -27, -9), 'auftakt_glocke': (auftakt, -18, -3), 'auftakt_nacht': (auftakt_hirsch, -21, -5),
     **{f'auferstehung_{i + 1}': ((lambda i=i: auferstehn(i)), -19, -4) for i in range(3)}}
def lauf(S, datei, args):
    """rechnet, pegelt und schreibt; gemeinsam mit zauber3.py"""
    v3.beide(); p = f'{waffen.H}/quellen/{datei}.json'; d = json.load(open(p)) if os.path.exists(p) else {}
    for k in S:
        if args and not any(k.startswith(a) for a in args): continue
        used.clear(); vk.used.clear(); dsp.seed(sum(map(ord, k))); f, lu, pk = S[k]; x = f(); x = x if x.ndim == 2 else np.stack([x, x], 1); x = x if k.startswith('loop') else hp(x, 26); x = limit(x * db(lu - lufs(x)), pk); L = len(x) / SR
        if k.startswith('loop'): i = n_(.2); x = np.concatenate([x[-i:], x, x[:i]])
        else: x = fade(x, .0005, min(.3, L * .3))
        if k.startswith('aufersteh'): x = fade(x[:n_(2.5)], .0005, .8)
        if not k.startswith(('loop', 'glocke', 'auftakt', 'gezeit', 'kiefer', 'schwinge_ruf', 'schwinge_auf', 'schwinge_ras', 'schwinge_sch', 'ochse_')): x = x.mean(1)
        write_mp3(os.path.join(waffen.OUT, k + '.mp3'), x, q=4); d[k] = {'s': round(L, 2), 'quelle': sorted(set(used) | set(vk.used)) + ['eigene Klangerzeugung']}; print(k, round(L, 2), round(lufs(x if x.ndim == 2 else np.stack([x, x], 1)), 1), flush=True)
    json.dump(dict(sorted(d.items())), open(p, 'w'), indent=0, ensure_ascii=False)
if __name__ == '__main__': lauf(S, 'koenig', sys.argv[1:])
