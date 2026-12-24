"""Alle Geräusche. Jede Funktion baut einen Klang aus Schichten (Anschlag, Körper, Material, Raum).
python sfx.py [Namensanfang ...]  -> game/assets/audio/sfx/*.mp3 + manifest.json"""
import sys, json, glob, os
from orch import *
import orch, sampler
from scipy.signal import hilbert
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, '../../game/assets/audio/')
R = {}  # name -> (fn, Varianten, Ziel-Lautheit, kbps, loop)
def snd(name, n=1, loud=-18, kbps=64, loop=False):
    def d(f): R[name] = (f, n, loud, kbps, loop); return f
    return d
u = rnd
# ---------- Grundbausteine
def thump(f0=120, f1=48, s=.35, d=.3, drop=.035, drive=1.6): t = t_(s); f = f1 + (f0 - f1) * np.exp(-t / drop); return sat(np.sin(2 * np.pi * np.cumsum(f) / SR) * env(s, .0015, d), drive)
def click(f=3000, d=.012, s=.03): return bp(noise(s), f * .5, min(f * 2, 18000)) * env(s, .0002, d)
def whoosh(s=.35, fa=300, fm=1400, fb=250, pk=.45, q=1.1, g=1.):
    c = curve(s, [(0, fa), (s * pk, fm), (s, fb)], True); x = sweep_filt(pink(s), c, q); T = np.linspace(0, 1, len(x)); a = np.where(T < pk, (T / pk) ** 2.2, np.exp(-4.2 * (T - pk) / (1 - pk)))
    air = hp(noise(s), 5000) * a ** 2 * .06; return norm(fade(x * a, .003, .03) + air) * g
def steel(f, s=.7, d=.5, n=14, bright=.85, bend=0.):
    m = plate_modes(f, n, u(.85, 1.1), .03); y = modal(s, m, d / (1 + np.arange(n) * .13), bright ** np.arange(n) * rng.uniform(.5, 1, n)); return norm(y)
def chatter(x, k=3, gap=.009): return mix(*[(x, sum(rng.uniform(.4, 1.3, i)) * gap, .75 ** i * u(.7, 1)) for i in range(k)])
def wood(f=220, s=.3, d=.11, n=9): r = np.array([1, 1.58, 2.24, 2.92, 3.7, 4.6, 5.4, 6.8, 8.1])[:n]; return norm(modal(s, f * r * rng.uniform(.96, 1.04, n), d / (1 + .35 * np.arange(n)), .72 ** np.arange(n), None))
def leather(s=.16, f=700): return norm(bp(noise(s), 180, f) * env(s, .002, .07) + .3 * bp(noise(s), 1200, 3200) * env(s, .001, .03))
def grains(s, n, mk, dens=lambda q: q ** 1.7, amp=lambda q: (1 - q) ** 1.5):
    o = np.zeros(n_(s + .5))
    for _ in range(n): q = dens(rng.random()); g = mk(); i = n_(q * s); g = g[:len(o) - i]; o[i:i + len(g)] += g * amp(q) * u(.3, 1)
    return o
def rock(): f = u(300, 1500); return modal(.12, f * np.array([1, 1.43, 1.97, 2.71]), [.07, .05, .035, .02], [1, .7, .5, .4]) * u(.4, 1) + mix(click(u(900, 2600), .01, .12) * .5)
def debris(s=1.2, n=45): return norm(grains(s, n, rock))
def splinter(): return wood(u(380, 1400), .12, .05, 6) * .8 + click(u(1500, 4500), .008, .12) * .7
def boom(s=2., f0=95, f1=30, drive=3., crack=1., low=900):
    b = hp(lp(brown(s) * env(s, .002, s * .4), low), 45); c = noise(s) * env(s, .0005, .07) * crack; mid = bp(pink(s), 180, 1800) * env(s, .001, s * .3)
    return norm(sat(thump(f0, f1, s, s * .55, .09, 2) * .6 + b * .2 + mid * .42 + hp(c, 400) * .3, drive))
def fire(s, a=None, crack=26):
    n = pink(s); w = lp(np.abs(noise(s)), 9, 1); w = w / w.mean(); y = bp(n, 70, 700) * w ** 1.6 * .8 + bp(noise(s), 700, 5000) * w ** 2 * .09; a = np.ones(len(y)) if a is None else a
    return y * a / 3 + grains(max(.05, s - .5), int(crack * s), lambda: click(u(1200, 6000), u(.002, .01), .03) * u(.2, 1), lambda q: q, lambda q: 1)[:len(y)] * a * .55
def ice(): f = u(1800, 6500); return modal(.3, f * np.array([1, 1.52, 2.18, 2.9]), np.array([.22, .14, .1, .06]) * u(.4, 1.2), [1, .6, .5, .3]) + click(5000, .004, .3) * .4
def bell(f, s=3., d=2.6, warm=.7): r = np.array([.5, 1, 1.183, 1.506, 2, 2.514, 2.662, 3.011, 4.166, 5.433]); return norm(modal(s, f * r, d * np.array([1.3, 1, .8, .7, .6, .4, .4, .3, .22, .15]), np.array([.55, 1, .55, .35, .6, .25, .22, .25, .16, .1]) * warm ** (np.arange(10) * .25), jitter=.0008))
def zap(s=.14, f=2200): t = t_(s); g = sat(brown(s) * 2 + np.sign(np.sin(2 * np.pi * np.cumsum(u(70, 160) * (1 + lp(noise(s), 80) * 4)) / SR)) * .8, 2); return norm(bp(g, 600, 9000) * (np.abs(lp(noise(s), 260)) > .05) * env(s, .0005, s * .8) + hp(noise(s), 3000) * env(s, .0002, .015) * 1.2)
def screech(s=.7, f0=3300, f1=2100):  # Falke: rauer, fallender Schrei
    t = t_(s); f = curve(s, [(0, f0 * .8), (.05, f0), (s * .6, f0 * .86), (s, f1)], True) * (1 + .012 * np.sin(2 * np.pi * 31 * t) + .01 * lp(noise(s), 60) * 8); ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.sin(ph) + .45 * np.sin(2 * ph + .3) + .2 * np.sin(3 * ph) + .25 * np.sin(ph * .5); return norm(y * (1 + .5 * bp(noise(s), 200, 900) * 3) * curve(s, [(0, 0), (.03, 1), (s * .7, .7), (s, 0)]))
def grunt(kind='human', s=.28, v='a', f=None, up=.0, rough=None, end=None, breath=.2):
    P = {'human': (128, 1., .18, 1.), 'humanf': (232, 1.17, .1, 1.1), 'orc': (84, .84, .62, .9), 'orcf': (178, 1.08, .4, 1.), 'beast': (46, .55, .8, .7)}[kind]; f = (f or P[0]) * u(.93, 1.07); r = P[2] if rough is None else rough
    a = curve(s, [(0, 0), (.025, 1), (s * .45, .85), (s, 0)]) ** 1.3; seq = [(0, 'u' if v in 'ao' else v), (.05, v), (s, end or v)]
    y = voice(s, [(0, f * .86), (.05, f * (1.12 + up)), (s, f * (.72 + up))], seq, P[1] * u(.97, 1.03), r, breath, a, .02 + r * .03, .6, P[3], 1.2); return norm(sat(y * 1.3, 1.2 + r))
def crowdshout(n=9, kind='human', s=.6, v='a', spread=.09): return norm(mix(*[(lp(grunt(kind, s * u(.8, 1.2), v, breath=.3), u(2500, 6000)), abs(rng.normal(0, spread)), u(.4, 1)) for _ in range(n)]))
def horncall(notes, dyn=.85, L=3): return norm(mix(*[(note('horn', m, d, dyn, i > 0, .4).mean(1), t + k * .012, 1) for i, (m, t, d) in enumerate(notes) for k in range(L)]))
def chordc(ms, s, v='a', dyn=.7, att=.15): return norm(sum(choir(m, s, dyn, v, att, .7) for m in ms))
def riser(s, a, b, q=.7): return norm(sweep_filt(pink(s), curve(s, [(0, a), (s, b)], True), q) * np.linspace(0, 1, n_(s)) ** 2.2)
def M(x): return x.mean(1) if x.ndim == 2 else x
F = lambda x, w=.16: rev(x, 'field', w, .35)
C_ = lambda x, w=.3: rev(x, 'canyon', w)
# ---------- Kampf
@snd('steel', 7, -17)
def _(i):
    f = [760, 940, 1180, 1420, 830, 1650, 1040][i]; a = steel(f, .9, [.75, .55, .42, .65, .95, .4, .5][i], 14, .93); b = steel(f * u(1.25, 1.5), .7, .42, 12, .9); scr = bp(noise(.09), 2500, 9500) * env(.09, .003, .06); low_ = steel(f * .42, .5, .25, 7, .7)
    x = mix((chatter(a, 1 + i % 3, .009), 0, .6), (b, .001, .38), (low_, 0, .22), (click(4200, .008), 0, .7), (scr, .004 + .01 * (i % 2), .3), (thump(230, 120, .09, .06), 0, .3), (leather(.1), 0, .2)); return F(shelf(lp(x, 12000), 5500, -3))
@snd('shield', 5, -17)
def _(i): return F(mix((wood([225, 260, 200, 285, 240][i], .35, .15), 0, 1.), (thump(170, 80, .2, .13), 0, .55), (steel([620, 760, 880, 690, 1010][i], .6, .34, 11, .85), .001, .42), (click(2600, .01), 0, .6), (leather(), .002, .35)))
@snd('flesh', 5, -19, 64)
def _(i): return F(lp(mix((thump(u(130, 170), u(58, 72), .2, .13), 0, .9), (leather(.17, u(600, 1000)), 0, .75), (leather(.12, 900), u(.012, .03), .4), (bp(noise(.1), 250, 700) * env(.1, .006, .07), .01, .4)), 4200), .1)
@snd('club', 4, -16)
def _(i): return F(mix((thump(140, 42, .5, .36, .03, 2.4), 0, 1), (wood(u(150, 200), .4, .18), 0, 1.), (leather(.2, 900), .001, .9), (grains(.18, 9, splinter), .004, .6), (debris(.4, 8), .03, .18)), .2)
@snd('swing', 4, -25, 64)
def _(i): return whoosh(u(.26, .36), 260, [900, 1300, 1100, 1700][i], 240, .5, .9)
@snd('bow', 4, -20)
def _(i): st = lp(pluck(u(88, 104), .35, .4, .94, .3), 1900) * env(.35, .0005, .15); return F(mix((click(2200, .01), 0, .7), (wood(u(300, 380), .18, .06), .001, .8), (norm(st), .002, .5), (thump(170, 90, .1, .06), .002, .6), (whoosh(.22, 1500, 3400, 1200, .15), .012, .3)))
@snd('bolthit', 4, -20)
def _(i): return F(mix((click(3000, .006), 0, .8), (wood(u(330, 520), .2, .07), 0, .8 if i % 2 else .3), (leather(.1), 0, .7), (thump(160, 80, .1, .07), 0, .6), (norm(lp(pluck(u(150, 210), .16, .5, .9), 2500)), .002, .22)))
@snd('axethrow', 3, -22)
def _(i): s = .5; t = t_(s); w = whoosh(s, 380, 1100, 420, .25, .8) * (.35 + .65 * np.abs(np.sin(2 * np.pi * u(6, 7.5) * t)) ** 2); return F(mix((w, 0, 1), (steel(900, .3, .15, 8), .01, .06)), .1)
@snd('axehit', 4, -18)
def _(i): return F(mix((steel(u(620, 980), .6, .34, 12, .86), 0, .5), (wood(u(260, 360), .25, .1), 0, .9), (thump(180, 75, .18, .12), 0, .6), (grains(.12, 5, splinter), .003, .4), (click(2400, .01), 0, .6)))
@snd('cannon', 3, -12, 80)
def _(i): return C_(mix((boom(1.7, 110, 31 + i, 3.2, 1.3, 1100), 0, 1), (click(1800, .02), 0, .8), (steel(180, 1., .5, 8, .6), .004, .1)), .4)
@snd('cannonhit', 3, -13, 80)
def _(i): return C_(mix((boom(1.3, 85, 34, 2.8, .8, 800), 0, 1), (debris(1.1, 55), .02, .9), (grains(.5, 14, splinter), .03, .3)), .25)
@snd('stomp', 3, -14, 80)
def _(i): return F(mix((thump(85, 27, .9, .7, .05, 2.6), 0, 1), (bp(brown(.7) * env(.7, .002, .3), 90, 700), 0, .5), (debris(.7, 34), .015, .6), (leather(.2, 500), 0, .5)), .25)
@snd('magicshot', 3, -21)
def _(i): s = .5; t = t_(s); f = curve(s, [(0, 420), (.08, 980 + 90 * i), (s, 500)], True); y = sum(np.sin(2 * np.pi * np.cumsum(f * r) / SR + 2.2 * np.sin(2 * np.pi * np.cumsum(f * r * .503) / SR)) / (k + 1) for k, r in enumerate((1, 1.5, 2.01))); return F(mix((lp(norm(y), 3800) * env(s, .012, .36), 0, .4), (whoosh(.45, 500, 2600, 700, .2), 0, .8)), .3)
@snd('magichit', 3, -19)
def _(i): return F(mix((thump(190, 70, .25, .18), 0, .7), (steel([700, 880, 780][i], .7, .5, 9, .7), 0, .22), (norm(grains(.25, 9, ice)), 0, .22), (bp(noise(.35), 500, 4000) * env(.35, .003, .25), 0, .35)), .35)
@snd('firehit', 3, -18)
def _(i): return F(mix((thump(140, 50, .35, .26), 0, .8), (fire(.8, env(.8, .008, .6)), 0, 1.4), (whoosh(.4, 300, 900, 180, .1), 0, .5)), .15)
@snd('building_hit', 4, -17)
def _(i): return F(mix((thump(120, 46, .35, .24, .03, 2), 0, .9), (wood(u(170, 230), .4, .16), 0, .9 if i % 2 else .5), (debris(.5, 24), .004, .9), (click(1700, .014), 0, .5)), .2)
@snd('building_collapse', 1, -11, 96)
def _(i): return C_(mix((grains(.9, 26, lambda: wood(u(90, 320), .4, .14) * .9 + click(1400, .01, .4) * .4), 0, .5), (boom(3.2, 80, 26, 3, .7, 700), .55, .9), (thump(70, 25, 1.4, 1.1), 1.35, .8), (debris(3.2, 210), .45, 1.2), (norm(grains(2.4, 40, splinter)), .4, .5), (lp(brown(4) * curve(4, [(0, 0), (.6, 1), (1.6, .8), (4, 0)]), 500), .2, .16), (steel(140, 2.5, 1.8, 10, .7), 1.4, .08)), .35)
@snd('tower_shot', 2, -18)
def _(i): return F(mix((click(1900, .014), 0, .7), (norm(lp(pluck(62 + 5 * i, .5, .35, .93, .3), 1600) * env(.5, .0005, .22)), 0, .7), (wood(170, .3, .12), .002, .8), (whoosh(.35, 900, 2600, 700, .12), .015, .45), (thump(130, 60, .2, .14), 0, .7)), .3)
# ---------- Stimmen
@snd('die_human', 5, -20, 64)
def _(i): return F(grunt('human', [.42, .5, .36, .6, .45][i], 'aoaea'[i] if i != 3 else 'a', [150, 135, 170, 142, 160][i], .1, end='u', breath=.35), .15)
@snd('die_orc', 5, -19, 64)
def _(i): return F(grunt('orc', [.5, .62, .45, .7, .55][i], 'oaroa'[i], [92, 82, 100, 78, 88][i], .06, end='r', breath=.35), .15)
def roar(s, f=62, sc=.62, r=.75): a = curve(s, [(0, 0), (.09, .8), (s * .4, 1), (s, 0)]); return norm(sat(mix((voice(s, [(0, f * .8), (.15, f * 1.35), (s, f * .7)], [(0, 'u'), (.18, 'a'), (s, 'o')], sc, r, .5, a, .05, .65, .9, 1.4), 0, 1), (voice(s, [(0, f * 1.1), (.15, f * 1.9), (s, f)], [(0, 'o'), (.18, 'ae'), (s, 'r')], sc * .9, r, .6, a, .06, .65, .9, 1.5), .01, .6)), 2.2))
@snd('die_beast', 2, -16)
def _(i): return F(mix((roar(1.1, 74 - 10 * i, .6), 0, 1), (thump(80, 30, .7, .5), .85, .8), (debris(.4, 10), .9, .2)), .25)
@snd('roar_beast', 2, -16)
def _(i): return F(roar(1.3, 58 + 8 * i, .55), .3)
ACK = {'human': [('human', .16, 'a', 0), ('human', .3, 'e', .1), ('human', .22, 'o', -.05), ('human', .2, 'ae', .15), ('human', .34, 'o', .0)], 'orc': [('orc', .22, 'r', 0), ('orc', .36, 'o', -.05), ('orc', .26, 'a', .1), ('orc', .42, 'r', -.1), ('orc', .3, 'u', 0)]}
@snd('ack_human', 5, -20, 64)
def _(i):
    k, s, v, up = ACK['human'][i]; g = grunt(k, s, v, 118, up, .1, breath=.16); return rev(g if i != 4 else mix((g * .8, 0), (grunt(k, .2, 'a', 135, .1, .1), .2)), 'room', .15)
@snd('ack_orc', 5, -19, 64)
def _(i):
    k, s, v, up = ACK['orc'][i]; g = grunt(k, s, v, 78, up); return rev(g if i != 3 else mix((g * .8, 0), (grunt(k, .24, 'o', 88, .1), .26)), 'room', .15)
@snd('ack_humanf', 3, -20, 64)
def _(i): return rev(grunt('humanf', [.18, .26, .22][i], 'aeo'[i], 225, [0, .12, -.05][i], .05), 'room', .15)
@snd('ack_orcf', 3, -20, 64)
def _(i): return rev(grunt('orcf', [.2, .28, .24][i], 'aeo'[i], 185, [.05, .1, -.05][i], .35), 'room', .15)
@snd('attack_human', 3, -19, 64)
def _(i): return rev(grunt('human', [.3, .36, .26][i], 'aea'[i], [165, 150, 180][i], .15, .25, breath=.3), 'room', .15)
@snd('attack_orc', 3, -18, 64)
def _(i): return rev(grunt('orc', [.38, .45, .34][i], 'aoa'[i], [112, 100, 122][i], .12, .75, breath=.35), 'room', .15)
# ---------- Helden
@snd('HE_Captain_Q_cast', 1, -19)
def _(i): return F(mix((whoosh(.28, 250, 900, 500, .8), 0, .6), (steel(700, .3, .12, 9), .03, .15), (leather(.12), .02, .4), (grunt('humanf', .24, 'a', 240, .2, .15), .08, .7)))
@snd('HE_Captain_Q_hit', 1, -13, 80)
def _(i): return F(mix((thump(150, 44, .6, .42, .035, 2.6), 0, 1), (wood(195, .5, .2), 0, 1.), (steel(520, 1.4, 1.1, 14, .88), 0, .6), (steel(815, 1., .7, 12, .9), .012, .36), (click(2800, .015), 0, .9), (whoosh(.3, 1800, 500, 200, .05), .01, .4)), .3)
@snd('HE_Captain_W_cast', 1, -17, 80)
def _(i): return rev(horncall([(50, 0, .22), (57, .2, 1.0)], .95), 'canyon', .3)
@snd('HE_Captain_W_hit', 1, -15, 80)
def _(i): return C_(mix((crowdshout(12, 'human', .7, 'a', .05), 0, .9), (M(wardrum(0, .95)), 0, .9), (whoosh(.7, 200, 1000, 300, .3), 0, .4), (np.mean([steel(u(400, 800), .5, .3) for _ in range(3)], 0), .06, .3)), .25)
@snd('HE_Captain_R_cast', 1, -15, 80)
def _(i): return C_(mix((screech(.62), 0, .55), (riser(.5, 200, 1600), 0, .7), (horncall([(50, 0, .5)], .9), 0, .5)), .3)
@snd('HE_Captain_R_hit', 1, -12, 96)
def _(i): return C_(mix((thump(110, 36, .8, .6, .05, 2.4), 0, .9), (whoosh(1.1, 300, 2400, 220, .3), 0, 1), (screech(.8, 3500, 1900), .05, .35), (norm(grains(.6, 11, lambda: steel(u(400, 900), .5, .3) * .8 + 0)), .06, .45), (norm(grains(.7, 14, lambda: thump(120, 55, .12, .09), lambda q: q, lambda q: 1)), .02, .5)), .3)
@snd('HE_StormMage_Q_cast', 1, -20)
def _(i): return F(mix((norm(grains(.4, 22, ice, lambda q: q ** .6, lambda q: .2 + q)), 0, .5), (riser(.42, 800, 4500, 1.1), 0, .5)), .3)
@snd('HE_StormMage_Q_hit', 1, -14, 80)
def _(i): return F(mix((thump(130, 42, .5, .35), 0, .9), (norm(grains(1.1, 75, ice)), 0, .8), (hp(noise(.5), 3500) * env(.5, .001, .22), 0, .22), (steel(1150, 1.6, 1.4, 9, .7), 0, .16), (whoosh(1.2, 2500, 900, 300, .06), .02, .4)), .35)
@snd('HE_StormMage_W_cast', 1, -20)
def _(i): return F(mix((zap(.2), 0, .5), (riser(.18, 500, 5000), 0, .5)))
@snd('HE_StormMage_W_hit', 1, -14, 80)
def _(i): return F(mix(*[(zap(.2 - .02 * k), .075 * k, .9 * .84 ** k) for k in range(5)], (thump(160, 48, .4, .28, .02, 3), 0, .9), (hp(noise(.1), 1500) * env(.1, .0003, .05), 0, .8), (lp(brown(1.) * env(1., .02, .8), 380), .02, .2)), .3)
@snd('HE_StormMage_R_cast', 1, -16, 80)
def _(i): s = 1.1; return C_(mix((lp(brown(s) * curve(s, [(0, 0), (.6, 1), (s, .1)]) * (1 + .5 * lp(noise(s), 14) * 9), 300), 0, .35), (M(chordc((38, 45, 50, 51), .75, 'o', .8, .4)), 0, .5), (zap(.3), .3, .25), (riser(.6, 300, 3000), 0, .35)), .35)
@snd('HE_StormMage_R_hit', 3, -12, 80)
def _(i): return C_(mix((hp(noise(.35), 900) * env(.35, .0003, .09), 0, 1), (zap(.25), .004, .8), (zap(.18), .05 + .02 * i, .5), (boom(2.1, 120, 29 + 2 * i, 3.4, 1.2, 1000), .01, 1), (debris(.7, 18), .08, .25)), .45)
@snd('HE_WarPriest_Q_cast', 1, -21)
def _(i): return rev(M(chordc((62, 69), .35, 'u', .55, .2)), 'hall', .4, 1.)
@snd('HE_WarPriest_Q_hit', 1, -17, 80)
def _(i): return rev(mix((M(chordc((57, 62, 64, 69), 1.1, 'a', .6, .12)), 0, .6), *[(M(note('harp', m, 2., .7, rel=.8)), .05 * k, .5) for k, m in enumerate((62, 64, 69, 74, 76, 81))], (bell(587, 2.2, 1.8), .02, .18), (whoosh(1., 300, 1500, 500, .3), 0, .25)), 'hall', .3, 1.2)
@snd('HE_WarPriest_W_cast', 1, -21)
def _(i): return rev(mix((riser(.28, 700, 5000, 1.), 0, .5), (bell(880, .5, .5)[::-1] * np.linspace(0, 1, n_(.5)) ** 2, 0, .4)), 'field', .3)
@snd('HE_WarPriest_W_hit', 1, -15, 80)
def _(i): return rev(mix((thump(150, 55, .4, .3), 0, .7), (bell(740, 2.2, 1.5), 0, .45), (bell(1109, 1.4, .9), .01, .25), (hp(noise(.8), 2500) * env(.8, .002, .5), 0, .22), (whoosh(.7, 2600, 1200, 300, .05), 0, .5), (M(chordc((74, 76), .5, 'a', .6, .03)), 0, .3)), 'hall', .25, 1.)
@snd('HE_WarPriest_R_cast', 1, -17, 80)
def _(i): return rev(mix((M(chordc((50, 57, 62, 69), .75, 'o', .75, .5)), 0, .7), (riser(.6, 400, 2500), 0, .25)), 'hall', .3, 1.)
@snd('HE_WarPriest_R_hit', 1, -13, 96)
def _(i): return rev(mix((bell(146.8, 4., 4., .85), 0, .75), (bell(293.7, 3., 2.5), .01, .3), (M(chordc((50, 57, 62, 64, 69, 74), 2.4, 'a', .85, .08)), 0, .7), (thump(90, 36, .8, .6), 0, .8), (whoosh(1.6, 300, 2000, 500, .15), 0, .3)), 'hall', .3, 1.4)
@snd('HE_Warlord_Q_cast', 1, -18)
def _(i): return F(mix((whoosh(.3, 180, 700, 420, .85), 0, .7), (grunt('orc', .28, 'r', 88, .15), .03, .8)))
@snd('HE_Warlord_Q_hit', 1, -13, 80)
def _(i): return F(mix((whoosh(.32, 220, 1500, 260, .4), 0, 1), (whoosh(.34, 220, 1200, 240, .45), .2, .8), (chatter(steel(360, .9, .5), 2, .02), .08, .4), (wood(150, .3, .12), .1, .5), (thump(130, 45, .5, .35, .03, 2.4), .09, .9), (steel(470, .6, .3), .27, .3), (thump(120, 50, .3, .2), .28, .5), (grunt('orc', .4, 'a', 105, .1, .8), .02, .5)), .2)
@snd('HE_Warlord_W_cast', 1, -21)
def _(i): s = .25; return F(bp(noise(s), 500, 3000) * np.linspace(0, 1, n_(s)) ** 1.5 * .5)
@snd('HE_Warlord_W_hit', 1, -12, 80)
def _(i): return C_(mix((roar(1.35, 92, .8, .7), 0, 1), (roar(1.2, 118, .86, .6), .03, .5), (crowdshout(9, 'orc', .8, 'a', .12), .28, .55), (M(wardrum(-2, 1.)), 0, .8), (M(wardrum(-2, .9, 1)), .32, .6)), .3)
@snd('HE_Warlord_R_cast', 1, -16, 80)
def _(i): return F(mix((roar(.65, 70, .74), 0, .8), (lp(brown(.7) * np.linspace(0, 1, n_(.7)) ** 2, 260), 0, .3), (whoosh(.5, 160, 800, 500, .85), 0, .5), (debris(.5, 10), .1, .12)))
@snd('HE_Warlord_R_hit', 1, -11, 96)
def _(i): return C_(mix((boom(2.4, 100, 25, 3.4, 1., 700), 0, 1), (steel(420, 1.2, .8, 12, .85), 0, .35), *[(boom(.5, 150, 60, 2.5, 1.6, 2200), .09 * k + .05, .55 * .9 ** k) for k in range(6)], (debris(2., 150), .04, 1.2), (norm(grains(.7, 20, lambda: hp(noise(.05), 700) * env(.05, .0005, .03), lambda q: q)), .03, .35)), .3)
@snd('HE_BladeDancer_Q_cast', 1, -21)
def _(i): return F(mix((whoosh(.24, 500, 2400, 900, .7), 0, .7), (grunt('orcf', .18, 'e', 230, .2), .02, .5), (leather(.08), 0, .3)))
@snd('HE_BladeDancer_Q_hit', 1, -14, 80)
def _(i): return F(mix((whoosh(.2, 1500, 4800, 900, .3), 0, .7), (whoosh(.2, 1800, 5500, 900, .3), .07, .6), (steel(780, .9, .6, 13, .9), .03, .42), (steel(1010, .8, .5, 11, .9), .1, .36), (thump(160, 60, .3, .2), .03, .8), (leather(.15), .035, .5), (click(5000, .006), .03, .7)), .22)
@snd('HE_BladeDancer_W_cast', 1, -22)
def _(i): return F(whoosh(.3, 400, 1500, 2600, .8, 1.3))
@snd('HE_BladeDancer_W_hit', 1, -18, 64)
def _(i): b = voice(.9, [(0, 170), (.9, 120)], [(0, 'u'), (.4, 'a'), (.9, 'i')], 1.1, .1, 3., curve(.9, [(0, 0), (.3, 1), (.9, 0)])); return rev(mix((b[::-1], 0, .5), (b, .12, .45), (whoosh(.9, 300, 1300, 260, .35), 0, .7), (steel(620, 1., .9, 9, .6)[::-1] * np.linspace(0, 1, n_(1.)) ** 2, -0, .12), (thump(100, 50, .3, .25), .1, .5)), 'hall2', .3, .8)
@snd('HE_BladeDancer_R_cast', 1, -17, 80)
def _(i): s = .55; sh = norm(sum(np.sin(2 * np.pi * np.cumsum(curve(s, [(0, f), (s, f * 1.25)], True)) / SR) / (k + 1) ** .5 for k, f in enumerate((2100, 3170, 4230, 5410, 6900)))) * curve(s, [(0, 0), (.06, .8), (.3, .5), (s, 0)]) * (.6 + .4 * lp(noise(s), 90) * 10); return F(mix((lp(sh, 8000), 0, .22), (bp(noise(.4), 3000, 9000) * env(.4, .05, .3), 0, .3), (lp(sh, 8000), .16, .2), (grunt('orcf', .5, 'a', 235, .25, .5), .05, .8), (riser(.4, 300, 2500), 0, .4)), .25)
@snd('HE_BladeDancer_R_hit', 4, -16, 64)
def _(i): return F(mix((whoosh(.18, 1500, [4200, 5200, 3600, 4700][i], 900, .3), 0, .8), (steel([720, 860, 960, 660][i], .55, .32, 12, .88), .025, .4), (leather(.1), .025, .6), (thump(170, 75, .15, .1), .025, .6)))
def chant(s, f=70): a = curve(s, [(0, 0), (.08, 1), (s * .8, .8), (s, 0)]); return norm(mix(*[(voice(s, [(0, f * k), (s, f * k * .94)], [(0, 'o'), (s * .45, 'a'), (s, 'u')], u(.8, .92), .5, .15, a, .02, .55), u(0, .03), 1 / (j + 1) ** .5) for j, k in enumerate((1, 1.01, 1.498, 2.01))]))
@snd('HE_Shaman_Q_cast', 1, -18)
def _(i): return F(mix((chant(.5, 74), 0, .8), (norm(grains(.35, 26, lambda: click(u(3500, 7000), .006, .02), lambda q: q)), 0, .25), (fire(.6, np.linspace(0, 1, n_(.6)) ** 2), 0, .7)), .25)
@snd('HE_Shaman_Q_hit', 1, -14, 80)
def _(i): return F(mix((thump(110, 38, .6, .45, .04, 2.2), 0, 1), (wood(98, .6, .25), 0, .8), (debris(.5, 14), .03, .3), (fire(1.6, env(1.6, .05, 1.4)), .06, 1.6), (whoosh(.8, 200, 1000, 200, .2), .05, .7)), .2)
@snd('HE_Shaman_W_cast', 1, -20)
def _(i): return F(mix((norm(grains(.3, 60, lambda: click(u(4000, 8000), .008, .025), lambda q: q ** .7, lambda q: .3 + q)), 0, .5), (chant(.35, 82), 0, .6)))
@snd('HE_Shaman_W_hit', 1, -14, 80)
def _(i): hb = mix((thump(75, 34, .35, .25), 0, 1), (thump(70, 32, .3, .2), .17, .7)); return C_(mix((hb, 0, 1), (hb, .5, .8), (chant(1.3, 66), 0, .6), (roar(1., 84, .8, .8), .05, .35), (whoosh(1.1, 200, 900, 250, .4), 0, .35), (norm(grains(.8, 60, lambda: click(u(4000, 8000), .008, .025), lambda q: q)), 0, .12)), .25)
@snd('HE_Shaman_R_cast', 1, -16, 80)
def _(i): s = .75; return C_(mix((chant(s, 62), 0, .8), (fire(s, np.linspace(0, 1, n_(s)) ** 2.5), 0, 1.4), (riser(s, 150, 1100), 0, .6)), .25)
@snd('HE_Shaman_R_hit', 1, -12, 96)
def _(i): s = 2.8; return C_(mix((boom(2., 90, 28, 3., .6, 800), 0, .9), (fire(s, curve(s, [(0, 0), (.12, 1), (1., .75), (s, 0)]), 40), 0, 2.4), (whoosh(1.8, 150, 1200, 180, .22), 0, 1), (bp(pink(s), 300, 2500) * curve(s, [(0, 0), (.3, 1), (s, 0)]) * (1 + .5 * np.sin(2 * np.pi * 1.1 * t_(s))), 0, .12)), .25)
@snd('gen_shadow_cast', 1, -18)
def _(i): s = .6; return rev(mix((voice(s, [(0, 90), (s, 64)], [(0, 'u'), (s, 'o')], .75, .4, 1.6, np.linspace(0, 1, n_(s)) ** 1.5), 0, .7), (riser(s, 1600, 260), 0, .5)), 'hall2', .3, .8)
@snd('gen_shadow_hit', 2, -14, 80)
def _(i): b = voice(1., [(0, 210), (1., 95)], [(0, 'i'), (.3, 'ae'), (1., 'u')], .8, .5, 2., env(1., .01, .9)); return rev(mix((thump(105, 30, .9, .7, .06, 2.4), 0, 1), (b, 0, .45), (M(chordc((38, 44, 45), .8, 'o', .7, .03)), 0, .4), (whoosh(1., 1400, 500, 120, .06), 0, .6)), 'hall2', .3, 1.)
@snd('gen_nature_cast', 1, -19)
def _(i): return rev(mix((norm(grains(.5, 34, lambda: wood(u(500, 1500), .08, .03, 5) * .5 + bp(noise(.08), 2500, 7000) * env(.08, .01, .05) * .6, lambda q: q ** .6, lambda q: .2 + q)), 0, .6), (M(note('flute', 74, .5, .6)), 0, 1.), (riser(.45, 300, 1800), 0, .4)), 'hall', .25, .8)
@snd('gen_nature_hit', 2, -15, 80)
def _(i): return rev(mix((thump(120, 45, .5, .35), 0, .9), (norm(grains(.7, 30, splinter)), 0, .55), (norm(grains(.9, 60, lambda: bp(noise(.09), 2000, 7000) * env(.09, .01, .06))), 0, .4), (whoosh(.9, 400, 1500, 300, .15), 0, .5), *[(M(note('harp', m, 1.2, .6)), .03 * k, .3) for k, m in enumerate((50, 57, 60, 65))]), 'field', .3)
# ---------- Meldungen
@snd('heal', 2, -23, 64)
def _(i): return rev(mix(*[(M(note('harp', m + 2 * i, 1., .55)), .045 * k, .6) for k, m in enumerate((74, 76, 81))], (M(choir(69, .4, .4, 'u', .1)), 0, 1.)), 'hall', .25, .6)
@snd('levelup', 1, -15, 80)
def _(i): return rev(mix(*[(M(note('horn', m, d, .85, rel=.3)), t, 1.2) for m, t, d in ((50, 0, .16), (57, .15, .16), (62, .3, .9), (57, .3, .9), (52, .3, .9))], *[(M(note('trumpet', m, d, .8, rel=.3)), t, 1.) for m, t, d in ((62, 0, .15), (69, .15, .15), (74, .3, .9))], *[(M(note('harp', m, 2, .75)), .3 + .035 * k, .4) for k, m in enumerate((62, 64, 69, 74, 76, 81, 86))], (M(wardrum(2, .8)), .3, .8)), 'hall', .3, 1.)
def coin(f): return modal(.3, f * np.array([1, 1.34, 2.61, 3.4, 4.2]), [.2, .16, .08, .06, .04], [1, .8, .5, .35, .25]) + click(6000, .003, .3) * .6
@snd('gold', 4, -26, 64)
def _(i): return norm(mix((coin([2700, 3050, 2850, 3300][i]), 0, .7), (coin([3500, 3900, 3300, 4200][i]), .035 + .012 * i, .5), (leather(.05), 0, .1)))
@snd('purchase', 2, -20, 64)
def _(i): return F(mix(*[(coin(u(2400, 4000)), abs(rng.normal(.06, .05)), u(.3, .7)) for _ in range(9)], (leather(.12, 600), 0, .6), (wood(260, .15, .05), .01, .4)))
@snd('denied', 1, -21, 64)
def _(i): return rev(mix((wood(120, .3, .1), 0, .9), (wood(101, .3, .1), .11, .9), (thump(110, 62, .16, .11), 0, .7), (thump(98, 55, .18, .12), .11, .7)), 'room', .2)
@snd('tier_up', 1, -14, 96)
def _(i): return rev(mix(*[(M(anvil(.9, k)), .27 * k, .7) for k in range(3)], *[(M(wardrum(0, .8 + .06 * k, k)), .27 * k, .8) for k in range(3)], (M(wardrum(-3, 1., 0)), .81, 1.), *[(M(note(i_, m, 1.5, .9, rel=.5)), .81, g) for i_, m, g in (('horn', 50, 1.6), ('horn', 57, 1.4), ('trombone', 45, 1.2), ('trombone', 53, 1.), ('trumpet', 62, .9), ('trumpet', 65, .8), ('tuba', 38, 1.4))], (M(sampler.I['perc']['cymbal_crash1'][:n_(2.5)]), .81, .25)), 'hall', .3, 1.2)
@snd('hero_death', 1, -14, 80)
def _(i): return rev(mix((M(wardrum(-5, 1.)), 0, 1.), (bell(98, 3.5, 3.5, .8), 0, .5), *[(M(note('trombone', m, d, .75, rel=.6)), t, 1.3) for m, t, d in ((53, 0, .5), (52, .5, .5), (50, 1., 1.3), (45, 1., 1.3))], (M(chordc((50, 53, 57), 1.6, 'o', .6, .3)), .5, .35)), 'hall', .3, 1.2)
@snd('respawn', 1, -16, 80)
def _(i): return rev(mix((riser(.8, 200, 2600), 0, .4), (M(chordc((50, 57, 62), 1.1, 'a', .7, .5)), .1, .6), *[(M(note('horn', m, d, .8, rel=.4)), t, 1.3) for m, t, d in ((50, .8, .25), (57, 1.02, 1.))], (M(wardrum(0, .9)), .8, .9), (bell(587, 2., 1.6), .8, .15)), 'hall', .3, 1.)
@snd('first_blood', 1, -13, 80)
def _(i): return C_(mix((M(wardrum(-3, 1., 0)), 0, 1.), (M(wardrum(-3, 1., 1)), .22, .9), (M(wardrum(-3, 1., 2)), .44, 1.), (steel(420, 1.2, .8), .44, .3), *[(M(note('trombone', m, 1.2, .95, rel=.4)), .44, 1.5) for m in (38, 45, 50, 53)], (M(note('horn', 57, 1.2, .95, rel=.4)), .44, 1.5), (crowdshout(8, 'orc', .7, 'a', .05), .46, .4)), .3)
@snd('streak', 3, -14, 80)
def _(i): r = [0, 5, 7][i]; return C_(mix((M(wardrum(0, 1., i)), 0, 1.), (M(wardrum(0, .8, i + 1)), .16, .7), (M(wardrum(0, 1., i + 2)), .32, 1.), *[(M(note('trumpet', m + r, d, .9, rel=.25)), t, 1.1) for m, t, d in ((62, 0, .13), (62, .16, .13), (69, .32, .9))], *[(M(note(q, m + r, .95, .9, rel=.35)), .32, 1.4) for q, m in (('horn', 50), ('horn', 57), ('trombone', 53), ('trombone', 45))], (M(sampler.I['perc']['cymbal_crash2'][:n_(2)]), .32, .12 + .06 * i)), .25)
@snd('alarm', 1, -15, 80)
def _(i): return C_(mix(*[(bell(392 * u(.995, 1.005), 1.4, 1.1, .9), .26 * k, .6 * (1 if k % 2 == 0 else .8)) for k in range(6)], (horncall([(53, 0, .7), (50, .8, .9)], .9), 0, .6)), .25)
@snd('siege', 1, -16, 80)
def _(i): return C_(mix((M(wardrum(-6, 1.)), 0, 1.), (M(wardrum(-6, .9, 1)), .5, .9), *[(M(note('tuba', m, d, .9, rel=.4)), t, 1.6) for m, t, d in ((38, 0, .45), (39, .5, 1.1))], *[(M(note('trombone', m, d, .9, rel=.4)), t, 1.) for m, t, d in ((50, 0, .45), (51, .5, 1.1))]), .3)
@snd('center', 1, -17, 80)
def _(i): return rev(mix(*[(M(note(q, m, d, .8, rel=.4)), t, 1.3) for q, m, t, d in (('horn', 57, 0, .2), ('horn', 62, .2, .9), ('horn', 53, .2, .9), ('trumpet', 69, .2, .8))], (bell(294, 2., 1.6), .2, .3), (M(wardrum(2, .7)), .2, .7)), 'hall', .3, 1.)
@snd('center_lost', 1, -18, 64)
def _(i): return rev(mix(*[(M(note(q, m, d, .7, rel=.4)), t, 1.3) for q, m, t, d in (('horn', 57, 0, .25), ('horn', 53, .25, .8), ('trombone', 46, .25, .8))], (M(wardrum(-3, .6)), .25, .7)), 'hall', .3, .8)
@snd('team_out', 1, -13, 80)
def _(i): return rev(mix((bell(73.4, 4., 4., .9), 0, .8), (M(wardrum(-6, 1.)), 0, .9), *[(M(note('trombone', m, 2., .85, rel=.8)), .02, 1.2) for m in (38, 45, 51)], (M(chordc((50, 51, 57), 2., 'o', .8, .2)), 0, .5)), 'hall2', .3, 1.2)
@snd('final_phase', 1, -12, 96)
def _(i): return rev(mix((M(wardrum(-5, 1.)), 0, 1.), (M(wardrum(-5, 1., 1)), 1.1, 1.), (M(wardrum(-5, 1., 2)), 1.38, .9), *[(M(note(q, m, d, .97, rel=.6)), t, 1.3) for t, d, ms in ((0, 1., (40, 47, 52, 55)), (1.1, 1.8, (41, 48, 53, 57))) for m in ms for q in ('trombone', 'horn')], (M(chordc((52, 53, 59, 64), 2.6, 'a', .9, .3)), .2, .5), (M(sampler.I['perc']['cymbal_crash1'][:n_(3)]), 1.1, .3)), 'hall', .3, 1.2)
def creak(s, f=90):  # Holz unter Last: Haft-Gleit-Impulse durch Holzmoden
    r = curve(s, [(0, u(14, 25)), (s * .5, u(30, 60)), (s, u(12, 25))]); ph = np.cumsum(r * (1 + lp(noise(s), 20) * 5) / SR); im = np.diff(np.floor(ph), prepend=0).clip(0, 1) * rng.uniform(.3, 1, len(ph)); return norm(fftconvolve(im, wood(f * u(2.4, 3.6), .12, .05))[:len(ph)] * curve(s, [(0, 0), (s * .3, 1), (s, 0)]))
def gear(): return mix((wood(u(120, 170), .3, .12), 0, .8), (steel(u(170, 240), .6, .3, 10, .7), .004, .35), (thump(90, 48, .25, .18), 0, .8), (click(1300, .012), 0, .4))
@snd('bridge_warn', 1, -13, 96)
def _(i): h = mix(*[(M(note(q, m, d, .97, k > 1, .6, cents=c)), t, g) for k, (q, m, t, d, g, c) in enumerate([('tuba', 38, 0, 1.5, 1.6, 0), ('trombone', 38, 0, 1.5, 1., 5), ('horn', 38, 0, 1.5, 1.2, -5), ('tuba', 33, 1.7, 1.9, 1.6, 0), ('trombone', 45, 1.7, 1.9, 1., 4), ('horn', 45, 1.7, 1.9, 1.2, -4)])]); return C_(mix((sat(norm(h) * 1.2, 1.4), 0, .8), *[(gear(), .5 + .42 * k, .4) for k in range(8)], (creak(1.4), 1.2, .35), (creak(1.2, 70), 2.6, .3)), .4)
@snd('bridge_stop', 1, -14, 80)
def _(i): return C_(mix((thump(75, 28, 1., .8, .05, 2.4), 0, 1), (gear(), 0, .9), (gear(), .13, .5), (steel(210, 2., 1.5, 12, .85), 0, .5), (debris(.8, 30), .03, .6)), .35)
# ---------- Oberfläche
@snd('ui_hover', 1, -32, 64)
def _(i): return fade(lp(mix((wood(620, .08, .03, 5), 0, .6), (leather(.04, 1500), 0, .4)), 5000), .0005, .02)
@snd('ui_click', 2, -24, 64)
def _(i): return rev(mix((wood(330 + 40 * i, .12, .045), 0, .8), (steel(1500, .15, .07, 6, .6), .002, .14), (click(2500, .006), 0, .5), (thump(170, 95, .07, .05), 0, .6)), 'room', .12)
@snd('ui_back', 1, -25, 64)
def _(i): return rev(mix((wood(260, .13, .05), 0, .8), (leather(.08), .01, .4), (thump(140, 80, .08, .06), 0, .5)), 'room', .12)
@snd('ui_open', 1, -24, 64)
def _(i): return rev(mix((bp(noise(.3), 600, 4500) * curve(.3, [(0, 0), (.08, 1), (.3, 0)]) * (.6 + 5 * np.abs(lp(noise(.3), 60))) * .3, 0, 1), (leather(.1), .02, .4), (wood(240, .14, .06), .2, .4)), 'room', .15)
@snd('ui_ready', 1, -18, 80)
def _(i): return rev(mix((M(wardrum(0, .9)), 0, 1.), (steel(520, 1., .7), .01, .3), *[(M(note('horn', m, .7, .8, rel=.4)), .02, 1.2) for m in (50, 57)]), 'hall', .25, .8)
@snd('ui_ping', 1, -20, 64)
def _(i): return rev(mix((bell(587, .9, .7), 0, .7), (bell(880, .9, .7), .12, .6), (wood(400, .1, .04), 0, .4)), 'field', .2)
@snd('count', 1, -20, 64)
def _(i): return rev(M(wardrum(0, .7))[:n_(.7)], 'room', .1)
# ---------- Schleifen (ringförmig gebaut)
def ring(L, ev, wet=('field', .15)):
    N = n_(L); o = np.zeros((N, 2))
    for x, t, g, p in ev:
        i = n_(t % L); x = pan(x, p) * g
        while len(x): m = min(N - i, len(x)); o[i:i + m] += x[:m]; x = x[m:]; i = 0
    h = ir(wet[0]); w = np.stack([fftconvolve(np.concatenate([o[:, c]] * 2), h[:, c])[N:2 * N] for c in (0, 1)], 1); return o + w * wet[1]
def ringnoise(L, a, b, mod=((.07, .5),), flavour=1.):
    N = n_(L); f = np.fft.rfftfreq(N, 1 / SR); o = []
    for c in (0, 1): X = np.fft.rfft(rng.standard_normal(N)) * (f + 1) ** (-.5 * flavour) / (1 + (a / (f + 1)) ** 4) / (1 + (f / b) ** 4); y = np.fft.irfft(X, N); o.append(y / y.std())
    t = np.arange(N) / N; m = np.ones(N)
    for k, d in mod: m *= 1 + d * np.sin(2 * np.pi * max(1, round(k * L)) * t + u(0, 6))
    return np.stack(o, 1) * m[:, None]
@snd('loop_march', 1, -22, 64, 6.)
def _(L):
    ev = []
    for st in range(12):
        for k in range(15): t = st * .5 + rng.normal(0, .035); p = u(-.8, .8); ev.append((mix((thump(u(90, 130), u(55, 65), .1, .07), 0, .8), (bp(noise(.12), 400, 3500) * env(.12, .008, .07), .004, .35)), t, u(.25, .7), p))
        for k in range(4): ev.append((steel(u(900, 2600), .15, .07, 7, .75), st * .5 + u(0, .3), u(.03, .1), u(-1, 1)))
        for k in range(3): ev.append((leather(.09, 1200), st * .5 + u(0, .45), u(.05, .16), u(-1, 1)))
    return ring(L, ev)
def hoof(f=1.): return mix((thump(190 * f, 85 * f, .09, .06), 0, .9), (wood(430 * f, .09, .035, 6), 0, .4), (bp(noise(.1), 500, 3000) * env(.1, .004, .06), .003, .25))
@snd('loop_hooves', 1, -21, 64, 4.8)
def _(L):
    ev = []
    for h in range(7):
        o = u(0, .6); p = u(-.7, .7); T = L / round(L / u(.56, .66)); g = u(.4, 1)
        for k in range(int(round(L / T))):
            for q in (0, .16, .27): ev.append((hoof(u(.9, 1.1)), o + k * T + q * T * 1.6 + rng.normal(0, .008), g * u(.6, 1), p))
        for k in range(6): ev.append((steel(u(1500, 3200), .12, .06, 6, .7), u(0, L), .06, p))
    return ring(L, ev)
@snd('loop_boars', 1, -21, 64, 5.2)
def _(L):
    ev = []
    for h in range(5):
        o = u(0, .6); p = u(-.7, .7); T = L / round(L / u(.44, .52)); g = u(.4, 1)
        for k in range(int(round(L / T))):
            for q in (0, .22): ev.append((mix((thump(140, 55, .12, .08), 0, 1), (bp(noise(.1), 200, 1500) * env(.1, .004, .06), .003, .35)), o + k * T + q * T + rng.normal(0, .01), g * u(.6, 1), p))
        for k in range(3): s = u(.14, .3); ev.append((norm(voice(s, [(0, u(70, 95)), (s, u(55, 75))], [(0, 'r'), (s, 'ae')], .75, .85, 1.2, curve(s, [(0, 0), (.03, 1), (s, 0)]), .06)), u(0, L), .3, p))
    return ring(L, ev)
def crowdloop(L, hits, shouts, far, bedg):
    ev = []
    def farf(x, a): return lp(x, a)
    for _ in range(int(hits * L)): k = rng.random(); x = steel(u(380, 1100), .5, u(.12, .4), 9, .8) * .8 if k < .5 else (wood(u(140, 260), .25, .1) if k < .75 else leather(.15)); d = u(.15, 1); ev.append((farf(mix((x, 0, 1), (click(3000, .006), 0, .4)), 1500 + 6000 * d), u(0, L), .08 + .32 * d ** 2, u(-1, 1)))
    for _ in range(int(shouts * L)): d = u(.1, 1); k = ['human', 'orc', 'human', 'orc', 'humanf'][rng.integers(5)]; ev.append((farf(grunt(k, u(.2, .6), 'aoea'[rng.integers(4)], None, u(-.05, .3), breath=.4), 900 + 3500 * d), u(0, L), .06 + .3 * d ** 2, u(-1, 1)))
    o = ring(L, ev, ('field', far)); bed = ringnoise(L, 180, 1100, ((.3, .3), (.8, .25)), 1.2) * bedg; return o + bed
@snd('loop_crowd1', 1, -27, 64, 8.)
def _(L): return crowdloop(L, 3, 1.5, .5, .012)
@snd('loop_crowd2', 1, -22, 64, 8.)
def _(L): return crowdloop(L, 13, 7, .4, .03)
@snd('loop_crowd3', 1, -18, 80, 8.)
def _(L): x = crowdloop(L, 32, 20, .35, .06); return comp(np.concatenate([x] * 3), -16, 2, .01, .2)[n_(L):2 * n_(L)]
@snd('loop_wind', 1, -30, 64, 12.)
def _(L): return ringnoise(L, 90, 420, ((.1, .5), (.25, .3)), 1.4) + ringnoise(L, 700, 1300, ((.17, .7), (.33, .5)), 1.) * .13
@snd('loop_canyon', 1, -26, 64, 11.)
def _(L): t = np.arange(n_(L)) / L; a = ringnoise(L, 45, 150, ((.1, .4), (.3, .3)), 1.6); b = ringnoise(L, 210, 260, ((.18, .8),), 1.) * .3 + ringnoise(L, 330, 370, ((.27, .9),), 1.) * .18; return a + b
@snd('loop_fire', 1, -24, 64, 7.)
def _(L): ev = [(click(u(1000, 6000), u(.002, .012), .04), u(0, L), u(.05, .5) ** 1.5, u(-.6, .6)) for _ in range(150)]; b = ringnoise(L, 70, 600, ((1.3, .3), (2.7, .3), (5.1, .25)), 1.3) * .05 + ringnoise(L, 900, 3500, ((2.1, .5), (6.3, .4)), 1.) * .008; return ring(L, ev, ('room', .1)) + b
@snd('loop_water', 1, -27, 64, 6.)
def _(L):
    ev = []
    for _ in range(220): s = u(.02, .07); f = u(500, 1900); t = t_(s); ev.append((np.sin(2 * np.pi * np.cumsum(f * (1 + 5 * t)) / SR) * env(s, .003, s), u(0, L), u(.02, .14), u(-.7, .7)))
    return ring(L, ev) + ringnoise(L, 600, 5000, ((.7, .15),), .8) * .03
@snd('loop_bridge', 1, -17, 80, 6.)
def _(L):
    ev = [(gear(), .5 * k + rng.normal(0, .008), .55 if k % 2 == 0 else .4, .3 * (-1) ** k) for k in range(12)] + [(creak(u(.8, 1.6), u(60, 100)), u(0, L), u(.12, .3), u(-.7, .7)) for _ in range(7)]
    for k in range(48): ev.append((mix((steel(u(420, 560), .12, .05, 7, .7), 0, .5), (click(2200, .005), 0, .4)), .125 * k + rng.normal(0, .003), .09, -.4))  # Sperrklinke
    return ring(L, ev, ('canyon', .25)) + ringnoise(L, 40, 220, ((.33, .3), (1., .2)), 1.6) * .13
def build(names):
    sampler.I = sampler.load_all(); os.makedirs(OUT + 'sfx', exist_ok=True); mp = OUT + 'manifest.json'; man = json.load(open(mp)) if os.path.exists(mp) else {}; sf = man.setdefault('sfx', {})
    for name, (fn, n, loud, kb, loop) in R.items():
        if names and not any(name.startswith(q) for q in names): continue
        v = []
        for i in range(n):
            dsp.seed(sum(ord(c) * (k + 3) for k, c in enumerate(name)) * 17 + i)
            if loop:
                x = fn(loop); x = np.concatenate([x] * 3); x = shelf(hp(x, 40), 190, {'loop_march': -10, 'loop_hooves': -9, 'loop_boars': -10, 'loop_bridge': -9}.get(name, 0), False)[len(x) // 3:2 * len(x) // 3]; x = x * db(loud - lufs(x)); pk = np.abs(x).max(); x = x if pk < .85 else limit(np.concatenate([x] * 3), -1.5)[len(x):2 * len(x)]; p = n_(.2); x = np.concatenate([x[-p:], x, x[:p]])
            else:
                x = shelf(hp(fn(i), 36), 125, -5.5, False); e = follower(x, .001, .05); x = x[:np.nonzero(e > db(-52) * e.max())[0][-1] + 1]; x = fade(x, .0005, min(.12, len(x) / SR * .25)); g = db(loud - peak_loud(x)); x = x * g; pk = np.abs(x).max()
                if pk > .84: x = limit(sat(x / pk * min(pk, 1.8), 1.) * .84, -1.3)
            f = f'sfx/{name}' + (f'_{i + 1}' if n > 1 else '') + '.mp3'; write_mp3(OUT + f, x, kbps=kb); v.append(f)
        sf[name] = {'f': v, **({'loop': [.2, .2 + loop]} if loop else {})}; print(name, n, flush=True)
    for k in list(sf):
        if k not in R and 'flut' not in k: del sf[k]  # die Klänge der Flut baut flut.py
    man['music'] = {k: {'f': f'music/{k}.mp3', **({'loop': [.25, .25 + b * 4 * 60 / t]} if t else {})} for k, b, t in (('menu', 32, 84), ('battle_1', 48, 116), ('battle_2', 48, 116), ('battle_3', 48, 116), ('final', 32, 132), ('victory', 0, 0), ('defeat', 0, 0))}
    json.dump(man, open(mp, 'w'), separators=(',', ':'), ensure_ascii=False)
if __name__ == '__main__': build(sys.argv[1:])
