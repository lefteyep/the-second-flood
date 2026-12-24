"""Die große Flut mit echten Aufnahmen (CC0): Donner, Kriegshörner, Wasserwand, Aufprall. Eis, Zeichen und Ablauf bleiben aus flut.py.
python flut_echt.py [Name ...] -> game/assets/audio/sfx/{flut_donner_1..3, flut_horn, flut_schlag, loop_flut}.mp3 + quellen/flut.json"""
import sys, os, json
import numpy as np, dsp, waffen, sampler, orch
from dsp import *
from waffen import raw, hit, thump, used, SEA, WOOD, IMP
from orch import note
from flut import riss, grollen, wand, add, st, horn, u
FLUSS, WASSER, SAMT = 'sea-and-river-wave-sounds', '40-cc0-water-splash-slime-sfx', '100-cc0-sfx-2'
def auf(p, n, a, L, pitch=1., lo=25):
    """Ausschnitt einer Aufnahme ab Sekunde a, danach L Sekunden lang; pitch < 1 macht sie tiefer und größer"""
    x, b = raw(p, n); used.append(f'{p}/{b}'); x = rs(x[n_(a):n_(a + (L + .2) * pitch)], pitch); x = hp(x, lo); return norm(x)[:n_(L)]
def weich(x, a=.02, b=.5): return fade(x, a, b)
def leg(o, x, t, g=1., p=None):
    """legt x bei Sekunde t in die Spur o, p = Ort links/rechts"""
    if x.ndim == 1: x = np.stack([x, x], 1)
    if p is not None: x = x * np.array([min(1., 1 - p), min(1., 1 + p)])
    add(o, x, t, g)
# ---------- Donner: 1 nah, 2 mittel, 3 fern
def donner(k):
    s = (6.5, 7.5, 8.)[k]; o = np.zeros((n_(s), 2)); T = lambda pitch: weich(auf(SAMT, 'sfx100v2_thunder_01', 0, 5.2 / pitch - .3, pitch), .001, 1.2)
    if k == 0:
        for t, g, p in ((0, 1., -.1), (.045, .6, .4), (.11, .75, -.5), (.2, .5, .3), (.34, .4, -.2)):  # der Blitz reißt die Luft in mehreren Schlägen auf
            leg(o, hp(noise(.3), 900) * env(.3, .0003, u(.02, .05)), t, g * .45, p); leg(o, hit(WOOD, f'crack{1 + int(t * 20) % 9:02d}', 0, .7, .3, 200), t, g * .3, p)
        leg(o, lp(weich(auf(SEA, 'cannon_fire_1', 0, 3.2, .5), .001, 1.5), 700), .02, .3); leg(o, T(1.05), 0, 1.2, -.2); leg(o, T(.8), .3, 1., .35); leg(o, T(.6), 1.1, .8, -.4); leg(o, thump(38, .8), .03, .35)
    elif k == 1:
        leg(o, lp(T(.85), 5000), 0, 1., -.3); leg(o, lp(T(.7), 2600), .7, .9, .4); leg(o, lp(T(.55), 1200), 1.9, .8, -.1)
    else:
        leg(o, lp(weich(T(.7), .25, 2.), 1100), 0, .9, .3); leg(o, lp(weich(T(.55), .3, 2.), 600), 1.1, 1., -.4); leg(o, lp(weich(T(.48), .4, 2.), 400), 2.3, .7, .1)
    r = np.abs(lp(noise(s), 1.6)); r = .55 + .45 * r / r.max(); o += st(*[grollen(s, 24, (170, 130, 90)[k])] * 2) * (r * curve(s, [(0, .1), (.5, .8), (s * .45, .5), (s, 0)]))[:, None] * .3
    return rev(sat(o * .5, 1.05), 'canyon', (.35, .55, .8)[k])[:n_(s + 1)] * curve(s + 1, [(0, 1), (s * .7, 1), (s + 1, 0)])[:, None]
# ---------- Kriegshörner: echte Hörner, Posaunen und Tuben, mehrere Türme antworten sich. Zeiten wie in flut.py
def hornruf():
    sampler.I = sampler.I or sampler.load_all()
    s = 13; o = np.zeros((n_(s), 2)); I = {'horn': 1., 'trombone': .8, 'tuba': .9}
    def ruf(m, t, d, g, p, wer, k):
        for i in range(k):
            for w in wer:
                x = note(w, m, d - .5, .95, i > 0, .8) if w != 'tuba' else note(w, m - (12 if m > 45 else 0), d - .5, .9, i > 0, .8); x = x if x.ndim == 2 else np.stack([x, x], 1)
                h = np.minimum(1, np.arange(len(x)) / n_(1.6)) ** .6 * .75 + .25; leg(o, norm(x) * h[:, None], t + .035 * i + u(0, .03), g * I[w] / k ** .5 * .55, np.clip(p + u(-.2, .2), -1, 1))
        leg(o, lp(horn(440 * 2 ** ((m - 69) / 12), d), 1800), t, g * .3, p); used.append('Sampler aus VSCO 2 CE / VCSL')
    for m, t, d, g, p, wer, k in ((38, .1, 5.2, 1., -.25, ('trombone', 'horn', 'tuba'), 3), (45, .9, 4.4, .6, -.5, ('horn', 'trombone'), 2), (38, 5.6, 6.2, 1.1, .25, ('trombone', 'horn', 'tuba'), 3), (43, 6.3, 5.2, .6, .1, ('horn', 'trombone'), 2), (50, 6.8, 4.4, .6, .5, ('horn',), 3)): ruf(m, t, d, g, p, wer, k)
    for t, g in ((2.9, .5), (4.1, .32), (7.7, .75), (8.2, .4), (9.6, .55), (10.5, .8)): leg(o, riss(), t, g * .45, u(-.8, .8))
    o += st(*[grollen(s)] * 2) * curve(s, [(0, .1), (7, .4), (10.5, .6), (s, 0)])[:, None]; o = rev(o, 'canyon', .6)[:n_(s + 2)]; return fade(o, .001, 2.)
# ---------- Wasserwand als Schleife: Brandung, tiefer gespielt, über der gerechneten Tiefe
def rund(x, L):
    """macht aus L + 1 Sekunden eine nahtlose Schleife von L Sekunden"""
    n, m = n_(L), n_(1.); w = np.linspace(0, 1, m)[:, None]; y = x[:n].copy(); y[:m] = x[:m] * np.sqrt(w) + x[n:n + m] * np.sqrt(1 - w); return y
def eben(x, tau=.5):
    """nimmt einzelnen Wellen die Spitzen, damit die Wand gleichmäßig brüllt"""
    e = np.sqrt(lp(np.maximum(x.mean(1) ** 2, 0), 1 / tau) .clip(1e-9)); return x * ((e.mean() / e) ** .7).clip(.3, 3)[:, None]
def wasserwand(L=9):
    o = wand(L) / 3 * .55
    for a, pitch, g, tp in ((158, .5, 1., 1800), (176, .72, .8, 6000), (188, 1., .45, 12000)): o += rund(eben(lp(auf(FLUSS, 'VistulaShort_0', a, L + 1, pitch, 40), tp)), L)[:n_(L)] * g * 2.2
    for i in range(16): x = auf(WASSER, f'splash_{(1, 2, 5, 11, 13)[i % 5]:02d}', 0, .7 / .55, .55, 90); add(o, weich(x, .01, .4) * np.array([u(.3, 1), u(.3, 1)]), u(0, L - 1.4), u(.15, .4))
    return sat(o * .35, 1.15)
# ---------- Aufprall bei Sekunde 1, danach Kopf unter Wasser
def schlag():
    s = 9; o = np.zeros((n_(s), 2)); br = auf(FLUSS, 'VistulaShort_0', 172, s, .6, 40)
    o += eben(br) * curve(s, [(0, .05), (.6, .4), (1.02, 1.3), (1.9, 1.), (3., .35), (s, .08)])[:, None] * 1.6
    for n, t, L, pitch, g in (('cannon_miss_1', .97, 2.4, .55, 1.3), ('cannon_fire_1', .99, 4., .5, 1.1), ('cannon_hit_ship_short', 1., 3.6, .7, .8), ('ship_ram_ship_1', 1.04, 5., .72, .9)): leg(o, weich(auf(SEA, n, 0, L, pitch), .001, 1.5), t, g)
    for i in range(18): leg(o, weich(auf(WASSER, f'splash_{1 + i % 15:02d}', 0, .6 / .5, .5, 70), .002, .3), 1. + 1.2 * dsp.rng.random() ** 1.4, u(.3, .8), u(-.9, .9))
    for i in range(22): leg(o, hit(WOOD, f'crack{1 + i % 9:02d}', 0, u(.5, .9), .5, 80), 1.02 + 1. * dsp.rng.random() ** 1.5, u(.2, .6), u(-1, 1))
    leg(o, thump(30, 2.2), 1., 2.4); leg(o, thump(52, .5), 1., 1.2)
    k = curve(s, [(0, 0), (1.85, 0), (2.15, 1), (5.4, 1), (6.4, .35), (s, .15)])[:, None]; o = o * (1 - k) + lp(o, 330, 3) * 1.8 * k          # Kopf unter Wasser: alles dumpf
    g = np.concatenate([auf(WASSER, 'loop_water_02', 0, 4.4, .55, 60)] * 2)[:n_(4.6)]; leg(o, weich(lp(g, 900), .3, 1.2), 2., .55)                # Gurgeln am Ohr
    for t in (2.7, 3.02, 3.75, 4.07, 4.85, 5.17): leg(o, lp(thump(46, .16), 160), t, .75)                                                       # Herzschlag
    q = t_(3.6); leg(o, np.sin(2 * np.pi * 3150 * q) * np.sin(np.pi * q / 3.6) ** 1.5, 2., .035)                                                # Klingeln in den Ohren
    return rev(sat(o * .42, 1.25), 'hall', .2)[:n_(s + 1)] * curve(s + 1, [(0, 1), (s - 1, 1), (s + 1, 0)])[:, None]
K = {**{f'flut_donner_{k + 1}': ((lambda k=k: donner(k)), (-11, -14, -19)[k]) for k in range(3)}, 'flut_horn': (hornruf, -16), 'flut_schlag': (schlag, -11), 'loop_flut': (wasserwand, -14)}
if __name__ == '__main__':
    aus = os.environ.get('AUS', waffen.OUT); os.makedirs(aus, exist_ok=True); p = os.path.join(waffen.H, 'quellen/flut.json'); Q = json.load(open(p)) if os.path.exists(p) else {}
    for i, (name, (f, laut)) in enumerate(K.items()):
        if sys.argv[1:] and name not in sys.argv[1:]: continue
        used.clear(); dsp.seed(5000 + i); x = f(); q = 90 if name == 'loop_flut' else 0
        if name == 'loop_flut': x = np.concatenate([x[-n_(.2):], x, x[:n_(.2)]]); x = limit(x * db(laut - lufs(x)), -1.2)
        else: x = fade(hp(x, 24), .001, .3); x = limit(x * db(laut - peak_loud(x)), -1.2)
        write_mp3(os.path.join(aus, name + '.mp3'), x, kbps=128); Q[name] = {'quelle': sorted(set(used)), 's': round(len(x) / SR, 2)}; print(name, round(len(x) / SR, 2), 'LUFS', round(lufs(x), 1), 'Spitze', round(20 * np.log10(np.abs(x).max()), 1), flush=True)
    json.dump(Q, open(p, 'w'), indent=0, ensure_ascii=False)
