"""Klänge der Karte „The Harbour of the Tide King“. Nur Quellen, deren CC0 auf der Originalseite oder in einer Lizenzdatei im Paket steht
(scrapes, battle-at-sea, sea-and-river-wave-sounds, beach-ocean-waves, 40-cc0-water-splash-slime-sfx, 27-metal-audio-samples-sfx, VSCO/VCSL), sonst eigene Klangerzeugung.
python hafen.py [Name ...] -> game/assets/audio/sfx/{strom_warn, strom_bruch, strom_zu, loop_strom}.mp3 + quellen/hafen.json
strom_warn ist 10 s lang wie match.hafen.warnung, strom_bruch beginnt ohne Vorlauf, loop_strom läuft, solange sim.hafen.phase 'strom' ist."""
import sys, os, json, warnings
import numpy as np, dsp, waffen, voelkermusik3 as v3, voelkerklang as vk
from dsp import *
from waffen import used, SEA
from flut_echt import auf, weich, leg, rund, eben, FLUSS, WASSER
from flut import grollen, wand, st, u
from voelkerklang import muschel, welle, trommel
from amboss import stoss, tief
warnings.filterwarnings('ignore')
def ruck(s, a, b, res, rauh=.5):
    """Stein auf Stein: haftet und rutscht. Unregelmäßige Rucke, von a nach b je Sekunde, durch die Eigentöne des Blocks"""
    n = n_(s); x = np.zeros(n); t = 0.
    while t < s - .05: i = n_(t); m = n_(.012); k = min(m, n - i); x[i:i + k] += (dsp.rng.random(k) * 2 - 1) * np.exp(-np.arange(k) / n_(.003)) * u(.4, 1); t += u(.55, 1.6) / (a + (b - a) * t / s)
    used.append('eigene Klangerzeugung (hafen.py, Stein auf Stein)'); y = sum(norm(bp(x, f * .8, f * 1.25)) * g for f, g in res); r = np.abs(lp(noise(s), 5))[:n]; return norm(y + bp(noise(s), 300, 2600)[:n] * r / r.max() * rauh * .5)
def wall(n, L, pitch, lo=24): return weich(auf(SEA, n, 0, L, pitch, lo), .0005, L * .5)
def kratz(s, r):
    """Panzer schleift über Stein: echte Aufnahme (Gegenstand über einen Betonstein gezogen, scrapes), tiefer und größer"""
    x = weich(auf('scrapes', f'scrape-{int(u(1, 8.99))}', 0, min(s, 1.14 / r), r, 60), .01, .25); return norm(x)
def bein(t, o, g, p):
    """ein Krebsbein schlägt in die Mauer und kratzt nach unten"""
    leg(o, hp(wall('cannon_hit_wall_no_splash', .9, u(.8, 1.05), 70), 90), t, g * .45, p); leg(o, hp(stoss(int(u(1, 9)), u(.45, .6), .5), 300), t, g * .18, p); s = u(1.0, 1.5)
    leg(o, kratz(2.4, u(.42, .52)), t + .08, g * 1.5, p); leg(o, kratz(1.6, u(.62, .78)), t + .3, g * .8, -p)
def warn():
    s = 10.; o = np.zeros((n_(s + .05), 2)); w = curve(s + .05, [(0, .1), (5, .45), (9.5, 1), (9.8, .8), (9.9, 0), (10.05, 0)])[:, None]; o += st(*[grollen(s + .05, 26, 100)] * 2)[:len(o)] * w * .2
    muschel(o, 0, 43, 2.6, .55); muschel(o, .05, 50, 2.4, .35)
    for j, t in enumerate((1.5, 2.9, 4.1, 5.1, 6.0, 6.75, 7.4, 7.95, 8.45, 8.9)): bein(t, o, .42 + .055 * j, (-.6, .5, -.2, .7, -.75)[j % 5])
    for t, d, f, g in ((2.2, 2.4, 78, .5), (4.7, 2.4, 66, .7), (7.0, 2.7, 58, 1.)): x = lp(weich(auf('scrapes', f'scrape-{(3, 5, 8)[int(t) % 3]}', 0, d, f / 330, 30), .5, .8), f * 11); leg(o, norm(x), t, g * .9, u(-.3, .3)); leg(o, lp(weich(auf(SEA, 'ship_ram_ship_1', .1, 1.6, f / 150, 30), .2, .7), 700), t + .3, g * .6, u(-.4, .4))  # die Mauer ächzt
    x = eben(auf(FLUSS, 'VistulaShort_0', 158, s, .7, 200)); o[:len(x)] += hp(x, 900) * curve(s, [(0, 0), (4, .06), (8, .3), (9.7, .6), (9.85, 0), (s, 0)])[:len(x), None]  # Wasser zischt durch die Fugen
    y = rev(sat(o * .55, 1.05), 'field', .22)[:n_(10.05)]; return y * curve(10.05, [(0, 1), (9.86, 1), (9.97, 0), (10.05, 0)])[:len(y), None]
def bruch():
    s = 7.; o = np.zeros((n_(s), 2))
    for n, p, g, t, q in (('cannon_hit_wall_1', .5, 1.2, 0, 0), ('cannon_hit_wall_no_splash', .75, 1., .004, -.4), ('ship_destroyed_1', .55, .9, .03, .3), ('cannon_hit_wall_no_splash', .42, 1., .28, .5), ('cannon_hit_wall_1', .62, .7, .7, -.6)): leg(o, wall(n, 4., p), t, g, q)
    leg(o, tief(1.8, 95, 30, 1.4), 0, 1.1); leg(o, hp(noise(.03), 1200) * env(.03, .0002, .012), 0, .6)
    for j in range(16): leg(o, hp(wall('cannon_hit_wall_no_splash', .7, u(.9, 1.6), 60), 90), .35 + j * .17 + u(0, .1), .35 * .9 ** j, u(-.9, .9))  # Brocken fallen
    x = eben(auf(FLUSS, 'VistulaShort_0', 172, s, .6, 40)); o[:len(x)] += x * curve(s, [(0, 0), (.25, .3), (1.1, 1.3), (2.6, 1.1), (s, .25)])[:len(x), None] * 1.5  # der Strom schießt herein
    for i, t in enumerate((.5, 1., 1.6, 2.3)): leg(o, welle(1 + i % 4, .5), t, .6, (-.5, .5)[i % 2])
    return rev(sat(o * .5, 1.15), 'canyon', .22)[:n_(s + .8)] * curve(s + .8, [(0, 1), (4, 1), (s + .8, 0)])[:, None]
def lauf(L=8):
    o = wand(L) / 3 * .3
    for a, p, g, tp in ((158, .75, 1., 3000), (176, .95, .9, 9000), (188, 1.2, .5, 14000)): o += rund(eben(lp(auf(FLUSS, 'VistulaShort_0', a, L + 1, p, 50), tp)), L)[:n_(L)] * g * 2.2
    q = np.zeros((n_(L + 1), 2))
    for i in range(26): x = auf(WASSER, f'splash_{(1, 2, 5, 11, 13)[i % 5]:02d}', 0, .7 / .7, .7, 120); leg(q, weich(x, .01, .3), u(0, L), u(.15, .45), u(-.8, .8))
    q[:n_(1)] += q[n_(L):]; o += q[:n_(L)]; return sat(o * .35, 1.1)
def zu():
    s = 6.5; o = np.zeros((n_(s), 2)); x = eben(auf(FLUSS, 'VistulaShort_0', 188, s, .8, 60)); y = lp(x, 1500); k = np.linspace(0, 1, len(x))[:, None]; o[:len(x)] += (x * (1 - k) + y * k) * curve(s, [(0, .9), (2, .55), (4.5, .16), (s, 0)])[:len(x), None] * 1.4
    leg(o, welle(2, .6), .3, .7, -.4); leg(o, welle(4, .55), 1.8, .5, .5)
    for i in range(16): leg(o, weich(auf(WASSER, f'splash_{(1, 2, 5, 11, 13)[i % 5]:02d}', 0, .5, u(.8, 1.3), 200), .005, .3), 1.2 + i * .28 + u(0, .15), .28 * .93 ** i, u(-.9, .9))
    leg(o, weich(ruck(1.6, 26, 9, ((62, 1.), (140, .6)), .3), .1, .8), .8, .35); return rev(o, 'field', .2)[:n_(s + .5)] * curve(s + .5, [(0, 1), (4.5, 1), (s + .5, 0)])[:, None]
S = {'strom_warn': (warn, -15, -2), 'strom_bruch': (bruch, -11.5, -1.2), 'strom_zu': (zu, -20, -4), 'loop_strom': (lauf, -18, -3)}
if __name__ == '__main__':
    v3.beide(); p = waffen.H + '/quellen/hafen.json'; d = json.load(open(p)) if os.path.exists(p) else {}
    for k in S:
        if len(sys.argv) > 1 and k not in sys.argv[1:]: continue
        used.clear(); vk.used.clear(); dsp.seed(sum(map(ord, k))); f, lu, pk = S[k]; x = hp(f(), 24); x = limit(x * db(lu - lufs(x)), pk); L = len(x) / SR
        if k.startswith('loop'): i = n_(.2); x = np.concatenate([x[-i:], x, x[:i]])
        write_mp3(os.path.join(waffen.OUT, k + '.mp3'), x, q=4); d[k] = {'s': round(L, 2), 'quelle': sorted(set(used) | set(vk.used))}; print(k, round(len(x) / SR, 2), round(lufs(x), 1), d[k]['quelle'], flush=True)
    json.dump(d, open(p, 'w'), indent=0, ensure_ascii=False)
