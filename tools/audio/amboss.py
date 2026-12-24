"""Klänge der Karte „The Anvil of Noon“ aus echten Aufnahmen (CC0): Gusseisen, Metallstöße, Kettenwinde, Gong, Kanone, Beben.
python amboss.py [Name ...] -> game/assets/audio/sfx/{hammer_warn, hammer_schlag, hammer_glut, hammer_sterneisen, hammer_kalt, loop_sterneisen}.mp3 + quellen/amboss.json
hammer_warn ist 12 s lang wie die Warnung im Spiel (match.hammer.warnung); hammer_schlag beginnt ohne Vorlauf."""
import sys, os, json
import numpy as np, dsp, waffen, sampler, orch
from dsp import *
from waffen import raw, hit, thump, used, whole, SEA, WOOD, IMP, FAN
from orch import note, wardrum
from flut_echt import auf, weich, leg
from flut import riss, grollen, st, u
EISEN, STOSS, WINDE = '33-metal-clang-sounds-cast-iron-pans', '27-metal-audio-samples-sfx', 'chain-winch-sounds'
import warnings; warnings.filterwarnings('ignore')
def eis(k, pitch, L, lo=25): return weich(auf(EISEN, f'cast iron clangs - Marker #{k}', 0, L, pitch, lo), .0004, L * .5)
def stoss(k, pitch, L, lo=25): return weich(auf(STOSS, f'dull_metal_collision_{k:02d}_44k_32bit_stereo', 0, L, pitch, lo), .0004, L * .5)
def kette(k, pitch, L):
    k = (2, 3, 5, 6, 7, 8, 9)[k % 7]; return weich(lp(auf(WINDE, f'winch - Marker #{k}', 0, L, pitch, 60), 3000), .05, .3)
def gong(k, pitch, L):
    sampler.I = sampler.I or sampler.load_all()
    import voelkermusik as vm; vm.extra(); used.append('VCSL Gong 1'); return weich(rs(vm.VP(k), pitch)[:n_(L)], .0005, L * .5)
def hz(x):
    F = np.abs(np.fft.rfft(x.mean(1)[:n_(1)] * np.hanning(min(len(x), n_(1))))); return np.fft.rfftfreq(min(len(x), n_(1)), 1 / SR)[F.argmax()]
def tief(s, a, b, d):
    """Druckwelle im Boden: Sinus, der von a nach b Hz fällt"""
    t = t_(s); f = b + (a - b) * np.exp(-t / .06); y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4.6 / d); return np.stack([y, y], 1)
def warn():
    s = 12.; o = np.zeros((n_(s + .05), 2)); sampler.I = sampler.I or sampler.load_all(); w = curve(s + .05, [(0, .12), (4, .3), (8, .6), (11.2, 1), (11.75, .9), (11.86, 0), (12.05, 0)])[:, None]
    o += st(*[grollen(s + .05, 26, 95)] * 2)[:len(o)] * w * .3  # der Schatten wächst: Grollen
    for t, m, d, g in ((0, 38, 3.4, .8), (.02, 45, 3.4, .5), (4.2, 39, 3., .7), (4.22, 46, 3., .45)):  # Warnhörner der Orcs, kleine Sekunde höher beim zweiten Mal
        for q in ('trombone', 'horn', 'tuba'): x = note(q, m if q != 'tuba' else m - 12 if m > 44 else m, d, .95, False, .9); x = x if x.ndim == 2 else np.stack([x, x], 1); leg(o, norm(x) * (np.minimum(1, np.arange(len(x)) / n_(.7)) * .7 + .3)[:, None], t, g * .28, u(-.4, .4))
    for j, t in enumerate(np.arange(.6, 11.2, .95)): leg(o, kette(2 + j % 8, .42 + .015 * j, 1.3), t, .1 + .028 * j, (-1) ** j * .5)  # Riesenketten laufen an
    for j, t in enumerate((1.8, 5.6, 8.3, 10.1)): leg(o, weich(lp(auf(STOSS, f'wobble_{(3, 7, 1, 9)[j]:02d}_44k_32bit_stereo', 0, 1.8, .3, 30), 1500), .15, .6), t, .25 + .08 * j, (.4, -.4)[j % 2])  # Eisen ächzt
    b = 0.; k = 0
    while b < 11.3: leg(o, wardrum(-6, .6 + .035 * b, k, 0), b, .3 + .045 * b); b += max(.24, 1.5 - .115 * b); k += 1  # Herzschlag wird schneller
    f = lp(hp(noise(2.2), 90), 2400); leg(o, f / np.abs(f).max() * curve(2.2, [(0, 0), (1.4, .25), (1.95, 1), (2.06, 0), (2.2, 0)]), 9.8, .55)  # der Kopf fällt durch die Luft
    leg(o, tief(.3, 60, 30, .3), 11.6, 0.); return sat(o, 1.05)
def schlag():
    s = 9.; o = np.zeros((n_(s), 2))
    leg(o, hp(noise(.03), 1500) * env(.03, .0002, .012), 0, .8); leg(o, stoss(5, .55, 2.5), 0, 1.1); leg(o, stoss(12, .4, 3.), .003, .9, -.2); leg(o, hp(stoss(8, .9, 1.5), 400), 0, 1.1, .2)
    for k, p, L, t, g, a in ((32, .33, 7., 0, 1.15, 0), (33, .25, 7., .004, 1., .3), (27, .42, 4., .002, .8, -.4), (30, .2, 8., .01, .8, 0)): leg(o, eis(k, p, L), t, g, a)  # Eisen auf Eisen, haushoch
    for k, p, L, t, g, a in ((32, .62, 5., 0, 1.3, -.3), (33, .5, 6., .003, 1.3, .3), (11, .7, 2.6, 0, .9, 0), (22, .85, 2., .001, .7, .5), (27, .9, 2.5, .002, .7, -.5)): leg(o, hp(eis(k, p, L), 260), t, g * 1.3, a)
    leg(o, gong('gong_f', .42, 8.5), .005, .8); leg(o, gong('gong_f', .3, 8.5), .02, .7)
    leg(o, tief(2.6, 105, 27, 2.2), .0, 1.5); leg(o, tief(1.2, 160, 48, .5), 0, .9); leg(o, lp(weich(auf(SEA, 'cannon_fire_1', 0, 4., .42), .0005, 2.), 900), .0, .9)
    leg(o, lp(weich(auf('sound-effects-pack', 'earthquake', 1, 7.5, .7, 24), .05, 4.), 420), .12, .75); o += st(*[grollen(s, 24, 80)] * 2)[:len(o)] * curve(s, [(0, 0), (.15, 1), (2.5, .5), (s, 0)])[:, None] * .3
    for j in range(9): leg(o, kette(2 + j % 8, u(.45, .7), 1.1), .35 + .22 * j + u(0, .08), .3 * .86 ** j, u(-.8, .8))  # die Ketten springen
    for j in range(14): leg(o, hit(WOOD, f'impactwood{1 + j * 3 % 25:02d}', 0, u(.4, .7), .5, 60), .5 + j * .19 + u(0, .1), .16 * .9 ** j, u(-.9, .9))  # Steine fallen
    x = shelf(sat(o * .42, 1.3), 1500, 3); return rev(x, 'canyon', .3)[:n_(s + 1.5)] * curve(s + 1.5, [(0, 1), (s * .6, 1), (s + 1.5, 0)])[:, None]
def zisch(s, a=1800, b=9000): r = lp(np.abs(noise(s)), 18); return np.stack([bp(noise(s), a, b) * r / r.max() for _ in (0, 1)], 1)
def klar(m, L, dyn=.8):
    """singendes Sterneisen: angestrichene Gläser und Tempelglocke"""
    import voelkermusik3 as v3; v3.vm.extra(); used.append('VCSL Wine Glasses, Hand Bells Nepalese'); x = note('glass', m, L, dyn, False, 1.); f, y = v3.P3('nep')[0]; t = 440 * 2 ** ((m + 12 - 69) / 12) / f
    while t > 1.4: t /= 2
    while t < .5: t *= 2
    o = np.zeros((n_(L + 1.), 2)); leg(o, norm(x), 0, .5); leg(o, weich(rs(y.astype(float), t)[:n_(L)], .0005, L * .6), 0, .6); return o
def glut():
    s = 4.5; o = np.zeros((n_(s), 2)); leg(o, zisch(s) * curve(s, [(0, 0), (.05, 1), (1.2, .35), (s, 0)])[:, None], 0, .35)
    for m, t, g in ((62, .1, .7), (69, .45, .6), (74, .8, .6)): leg(o, klar(m, 3.2), t, g, (m - 68) * .06)
    leg(o, eis(2, .8, 2.), 0, .4); leg(o, tief(1.5, 70, 40, 1.2), 0, .5); return rev(o, 'canyon', .3)[:n_(s)]
def stern():
    s = 4.5; o = np.zeros((n_(s), 2)); leg(o, eis(11, .62, 2.6), 0, .9); leg(o, eis(33, .75, 3.), .01, .6); leg(o, tief(1.2, 90, 45, .9), 0, .9); sampler.I = sampler.I or sampler.load_all()
    for t, M in ((.0, (50, 57)), (.42, (53, 60)), (.84, (57, 62, 69))):
        for m in M: [leg(o, norm(note(q, m, .4 if t < .8 else 2.2, .95, False, .5)), t, .22, u(-.4, .4)) for q in ('trombone', 'horn')]
        leg(o, wardrum(-3, .95, int(t * 5), 0), t, .6)
    for m, t in ((74, .84), (81, 1.1), (86, 1.4)): leg(o, klar(m, 2.6), t, .4)
    return rev(o, 'canyon', .22)[:n_(s)]
def kalt():
    s = 3.5; o = np.zeros((n_(s), 2)); leg(o, zisch(s, 900, 6500) * curve(s, [(0, 0), (.08, 1), (.9, .5), (s, 0)])[:, None], 0, .8); leg(o, lp(eis(12, .5, 2.5), 1800), .02, .5)
    for j in range(7): leg(o, eis((4, 7, 9)[j % 3], u(1.2, 1.7), .3, 600), .3 + j * .3 + u(0, .1), .12 * .85 ** j, u(-.6, .6))  # Eisen knackt beim Erkalten
    return o
def summen():
    s = 9.; x = np.zeros((n_(s), 2)); t = t_(s)
    for f, g in ((73.42, .5), (146.83, .35), (220., .16), (293.66, .14), (587.33, .05)): q = round(f * 8) / 8; x += np.stack([np.sin(2 * np.pi * q * t + p) for p in (0, .7)], 1) * g * (1 + .3 * np.sin(2 * np.pi * t * round(f) % 5 / 8))[:, None] * .3
    z = zisch(s, 1500, 7000); x += z * .06; k = hp(np.random.default_rng(4).standard_normal(n_(s)) * (np.random.default_rng(5).random(n_(s)) > .9997), 800); x += np.stack([k, k], 1) * .05; n = n_(1.); y = x[:n_(8.)].copy(); w = np.sin(np.linspace(0, np.pi / 2, n))[:, None]; y[:n] = y[:n] * w + x[n_(8.):n_(8.) + n] * w[::-1]; return y
S = {'hammer_warn': (warn, -15, -1.5), 'hammer_schlag': (schlag, -9.5, -.8), 'hammer_glut': (glut, -18, -3), 'hammer_sterneisen': (stern, -14, -1.5), 'hammer_kalt': (kalt, -20, -4), 'loop_sterneisen': (summen, -24, -8)}
def eins(k):
    used.clear(); dsp.seed(sum(map(ord, k))); f, lu, pk = S[k]; x = f(); x = hp(x, 22); x = x / np.sqrt((x ** 2).mean()) * db(-20); x = x * db(lu - peak_loud(x)) if k == 'hammer_schlag' else x * db(lu - lufs(x)); x = limit(x, pk); L = len(x)
    if k.startswith('loop'): i = n_(.2); x = np.concatenate([x[-i:], x, x[:i]])
    write_mp3(os.path.join(waffen.OUT, k + '.mp3'), x, q=4); return k, round(L / SR, 2), round(lufs(x), 1), sorted(set(used))
if __name__ == '__main__':
    p = waffen.H + '/quellen/amboss.json'; d = json.load(open(p)) if os.path.exists(p) else {}
    for k in S:
        if len(sys.argv) < 2 or k in sys.argv: k, L, l, q = eins(k); d[k] = {'s': L, 'quelle': q}; print(k, L, l, flush=True)
    json.dump(d, open(p, 'w'), indent=0, ensure_ascii=False)
