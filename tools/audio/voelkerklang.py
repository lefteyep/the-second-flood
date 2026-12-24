"""Klänge der drei neuen Völker aus echten Aufnahmen (CC0): Schlachtrufe, Ochsen, Bernsteinglocken, Möwen, Ecken-Schleifen.
python voelkerklang.py [Name ...] -> game/assets/audio/sfx/*.mp3 + quellen/voelkerklang.json"""
import sys, os, json
import voelkermusik3 as v3, waffen, dsp, stimmen as st, stimmkunst as sk
import numpy as np
from dsp import *
from orch import note, wardrum
import sampler
from flut_echt import leg, weich
V = waffen.H + '/../../game/assets/audio/voice/'; used = []; u = lambda a, b: a + (b - a) * dsp.rng.random()
st.SRC.update({'kuh': ('baby-animals-sounds-pack', None), 'moewe': ('solo-seagull-sound-effects', 'Rango Mango'), 'steam': ('steampunk-fantasy-voices', 'xathien')})
def Q(k, n): f = st.find(k, n); used.append(f'{st.SRC[k][0]}/{os.path.basename(f)}'); return hp(read(f).mean(1), 40)
def stimme(n, r=1., L=2.): used.append('eigene Stimmdatei ' + n); x = read(V + n + '.mp3').mean(1); return weich(rs(x, r)[:n_(L)], .003, .2)
def leer(s): return np.zeros((n_(s), 2))
def ochse(i, tot=False):
    """Moschusochse: Rinderrufe tief gelegt, darunter ein Brummen aus der Brust"""
    x = (Q('kuh', 'Moo'), Q('steam', 'Cow_Hurt_001'), Q('steam', 'Cow_See_001'), Q('steam', 'Cow_Hurt_002'), Q('steam', 'Cow_Die_001'))[i]; r = (.5, .6, .6, .55, .55)[i]; x = st.trim(x); y = rs(x, r)[:n_(3.2)]; e = follower(y, .02, .1); e /= e.max() + 1e-9
    y = norm(y); s = len(y); w = lp(noise(s / SR + .1), 14)[:s]; w /= w.std() + 1e-9; y *= 1 - .3 * (.5 + .5 * np.sin(2 * np.pi * np.cumsum(27 * (1 + .25 * w)) / SR)); brust = lp(rs(np.pad(x, (0, 10)), r * .5)[:s], 260); brust = np.pad(brust, (0, max(0, s - len(brust)))); y = norm(y) + norm(brust) * .5 * e + bp(noise(s / SR + .1), 300, 1800)[:s] * e * .06
    return weich(rev(shelf(peak(y, 240, 4, .9), 3500, -4), 'field', .2), .02, .5)
def horn(o, t, m, d, g, wer=('tuba', 'trombone', 'horn'), auf=1.):
    sampler.I = sampler.I or sampler.load_all()
    for q in wer:
        for k in range(2): x = note(q, m, d, .92, False, .9, cents=u(-7, 7)); x = x if x.ndim == 2 else np.stack([x, x], 1); leg(o, norm(x) * (np.minimum(1, np.arange(len(x)) / n_(auf)) * .7 + .3)[:, None], t + u(0, .04), g * .3, u(-.4, .4))
def glocke(m, L=4., v=0):
    f, y = v3.P3('nep')[v % 3]; used.append('VCSL Hand Bells, Nepalese'); t = 440 * 2 ** ((m - 69) / 12) / f
    while t > 1.4: t /= 2
    while t < .45: t *= 2
    return weich(rs(y.astype(float), t)[:n_(L)], .0005, L * .5)
def heul(hz, d, k=16): used.append(f'creepy-incoherent-chanting/chant{k}'); return sk.geheul(v3.quelle(k), hz, d, .8, k + int(hz))
def muschel(o, t, m, d, g):
    for k in range(3): x = note('conch', m, d, .9, False, .7, cents=(-9, 0, 8)[k]); n = len(x); leg(o, norm(x) * np.interp(np.arange(n) / SR, [0, .25, d * .6, d], [.2, .8, 1, .5])[:, None], t + .03 * k, g * .5, (-.4, 0, .4)[k])
    used.append('VSCO-2-CE OldTrombone (als Muschelhorn geformt)')
def welle(k, r): f = st.find('brandung', f'wave_0{k}_cc0-18363__jasinski__alkaibeach'); used.append('beach-ocean-waves'); x = hp(rs(read(f), r), 45); return norm(fade(x, min(1.2, len(x) / SR * .4), len(x) / SR * .5))
def trommel(o, t, a, r=.75, k='mallet'): L = v3.P3(k + '_f'); x = rs(L[int(t * 7) % len(L)].astype(float), r); leg(o, x, t, a); used.append('VSCO-2-CE Giant Drum')
def ruf_dune():
    o = leer(5.); [trommel(o, t, a, .8) for t, a in ((0, 1), (.34, .7), (.68, .9), (1.36, 1), (1.7, .7), (2.04, .9))]
    for i, (t, h, d, k) in enumerate(((.1, 440, 2.6, 16), (.6, 523, 2.2, 23), (1.1, 392, 2.6, 16), (1.5, 587, 2., 23))): leg(o, heul(h, d, k), t, .5, (-.6, .5, .1, -.2)[i])
    for t, n, g in ((.0, 'attack_dunefang_2', .6), (.3, 'hurt_dunefang_3', .5), (2.5, 'ack_dunefang_2', .5), (2.8, 'attack_dunefang_4', .5), (3.1, 'ack_dunefang_4', .4)): leg(o, stimme(n), t, g, u(-.7, .7))
    return rev(o, 'canyon', .25)
def ruf_bronze():
    o = leer(5.5); horn(o, 0, 36, 3.6, 1.); horn(o, .05, 43, 3.4, .6, ('horn', 'trombone')); horn(o, 1.9, 48, 2.6, .7, ('horn', 'trombone'), .4); leg(o, ochse(0), .6, .7, -.5); leg(o, ochse(3), 1.7, .55, .5); [trommel(o, t, a, .66) for t, a in ((0, 1), (1.9, .9), (2.6, .6), (2.95, .8))]; leg(o, glocke(72), 0, .4); leg(o, glocke(67, v=1), 1.9, .4); return rev(o, 'canyon', .3)
def ruf_tide():
    o = leer(5.5); muschel(o, 0, 43, 1.5, .9); muschel(o, 1.9, 43, 2.6, 1.); muschel(o, 1.95, 50, 2.5, .6); leg(o, welle(1, .5), .2, .9); leg(o, welle(4, .55), 2.2, .9, .4)
    for i in range(8): leg(o, stimme(('attack_tideshell_6', 'attack_tideshell_7', 'attack_tideshell_8', 'attack_tideshell_1')[i % 4], u(.85, .98)), 2.0 + u(0, .12), .22, u(-.8, .8))
    trommel(o, 0, .8, .7); trommel(o, 1.9, 1., .7); return rev(o, 'field', .25)
def schleife(o, s):
    n = n_(2.); y = o[:n_(s)].copy(); w = np.sin(np.linspace(0, np.pi / 2, n))[:, None]; y[:n] = y[:n] * w + o[n_(s):n_(s) + n] * w[::-1]; return y
def ecke_tide():
    s = 18.; o = leer(s + 2.); t = -.5; k = 0
    while t < s + 2: leg(o, welle(1 + k % 4, (.55, .45, .42, .5)[k % 4]), max(0, t), u(.5, .8), u(-.6, .6)); t += u(1.6, 2.6); k += 1
    for t, n in ((2., 'Seagull Ambient 2'), (5.5, 'Seagull Ambient 7'), (8., 'Seagull Big Ambient 2'), (13., 'Seagull Ambient 6')): leg(o, lp(weich(rs(Q('moewe', n), .94)[:n_(2.5)], .01, .5), 5000), t, .14, u(-.8, .8))
    muschel(o, 10.5, 43, 3., .1); return schleife(o, s)
def ecke_bronze():
    s = 18.; o = leer(s + 2.); x = sk.kehlgesang(v3.quelle(3), 65.4, s + 2, ((0, 8), (.2, 9), (.4, 12), (.6, 9), (.8, 6), (1, 8)), .86, 3, .5); leg(o, lp(x, 1800), 0, .22); leg(o, lp(noise(s + 2), 420) * 3 * (.6 + .4 * np.sin(2 * np.pi * t_(s + 2) / 6)), 0, .06)
    for t, i in ((1.5, 0), (7.8, 3), (13.4, 2)): leg(o, lp(ochse(i), 1800), t, .4, u(-.7, .7))
    for t, m, v in ((.4, 72, 0), (4.6, 67, 1), (6.1, 74, 2), (10.2, 72, 0), (11.7, 79, 1), (15.8, 67, 2)): leg(o, glocke(m, 4., v), t, .16, u(-.7, .7))
    return schleife(rev(o, 'field', .2), s)
def ecke_dune():
    s = 18.; o = leer(s + 2.); w = lp(np.abs(noise(s + 2)), .5); leg(o, bp(noise(s + 2), 180, 900) * (.4 + w / w.max()), 0, .1)
    for t, h, d, k in ((1.2, 440, 3., 16), (2.4, 523, 2.6, 23), (9.6, 415, 3., 16), (14.2, 494, 2.6, 23)): leg(o, lp(heul(h, d, k), 1800), t, .28, u(-.8, .8))
    for t, n in ((5.2, 'ack_dunefang_1'), (6.6, 'ack_dunefang_2'), (7.3, 'ack_dunefang_4'), (12., 'ack_dunefang_3'), (13., 'hurt_dunefang_5'), (17., 'ack_dunefang_2')): leg(o, lp(stimme(n), 2600), t, .2, u(-.8, .8))
    for t in (0, .45, .9, 1.8, 2.25, 2.7, 9., 9.45, 9.9, 10.8, 11.25, 11.7): trommel(o, t, .16, .8, 'hand')
    return schleife(rev(o, 'canyon', .25), s)
def moewe(i): return weich(rs(Q('moewe', ('Seagull Ambient 2', 'Seagull Ambient 6', 'Seagull Ambient 5', 'Seagull Big Ambient 2')[i]), .96)[:n_(2.5)], .005, .3)
S = {'ruf_dunefang': (ruf_dune, -14, -2), 'ruf_bronzehorn': (ruf_bronze, -14, -2), 'ruf_tideshell': (ruf_tide, -14, -2), **{f'ochse_{i + 1}': ((lambda i=i: ochse(i)), -17, -4) for i in range(4)}, 'die_ochse_1': (lambda: ochse(4), -16, -3), **{f'bernstein_{i + 1}': ((lambda i=i: glocke((72, 67, 79)[i], 3.5, i)), -20, -5) for i in range(3)}, **{f'moewe_{i + 1}': ((lambda i=i: moewe(i)), -21, -6) for i in range(4)},
     'loop_ecke_tideshell': (ecke_tide, -24, -5), 'loop_ecke_bronzehorn': (ecke_bronze, -24, -5), 'loop_ecke_dunefang': (ecke_dune, -25, -5)}
if __name__ == '__main__':
    v3.beide(); p = waffen.H + '/quellen/voelkerklang.json'; d = json.load(open(p)) if os.path.exists(p) else {}
    for k in S:
        if len(sys.argv) > 1 and not any(k.startswith(a) for a in sys.argv[1:]): continue
        used.clear(); dsp.seed(sum(map(ord, k))); f, lu, pk = S[k]; x = hp(f(), 30); x = x if x.ndim == 2 else np.stack([x, x], 1); x = x * db(lu - lufs(x)); x = limit(x, pk); L = len(x)
        if k.startswith('loop'): i = n_(.2); x = np.concatenate([x[-i:], x, x[:i]])
        else: e = follower(x.mean(1), .01, .2); x = fade(x[:np.nonzero(e > db(-50) * e.max())[0][-1]], .001, .3)
        if not k.startswith(('ruf', 'loop')): x = x.mean(1)
        write_mp3(os.path.join(waffen.OUT, k + '.mp3'), x, q=5); d[k] = {'s': round(L / SR, 2), 'quelle': sorted(set(used))}; print(k, round(len(x) / SR, 2), round(lufs(x if x.ndim == 2 else np.stack([x, x], 1)), 1), flush=True)
    json.dump(d, open(p, 'w'), indent=0, ensure_ascii=False)
