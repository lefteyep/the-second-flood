"""Treffer aus echten Aufnahmen (CC0): Klinge auf Klinge, Schaft auf Schild, Schlag auf Körper, Bögen, Kanonen.
Je Klang mehrere Schichten: Aufnahme der Waffe, Körper des Schlags, kurzer Raum. '_h' = schwerer Schlag (e.wucht.schwer oder kraft > .62)."""
import sys, os, glob, json, functools
import numpy as np, dsp
from dsp import *
from concurrent.futures import ProcessPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); OGA = os.environ.get('OGA', os.path.expanduser('~/zuujis-cc0')); OUT = H + '/../../game/assets/audio/sfx/'; OLD = os.environ.get('ALT', os.path.expanduser('~/v05/game/assets/audio/sfx/'))
IMP, TEX, HIT, WOOD, SWO, SEA, BANG = 'medieval-sound-effects-weapon-impacts', 'medieval-sound-effects-weapon-textures', '37-hitspunches', '35-wooden-crackshitsdestructions', 'swish-bamboo-stick-weapon-swhoshes', 'battle-at-sea', '25-cc0-bang-firework-sfx'
used = []
@functools.lru_cache(None)
def raw(p, n):
    g = [f for f in sorted(glob.glob(f'{OGA}/*/{p}/**/*', recursive=True)) if os.path.basename(f).split('.')[0] == n]; 
    if not g: raise FileNotFoundError(p + ' ' + n)
    return read(g[0]), os.path.basename(g[0])
@functools.lru_cache(None)
def cuts(p, n, gap=.22, thr=.22):
    x, b = raw(p, n); m = hp(x.mean(1), 180); e = follower(m, .0008, .04); on = []; hot = e > thr * e.max(); i = 0
    for i in np.flatnonzero(hot[1:] & ~hot[:-1]):
        if not on or i - on[-1] > gap * SR: on.append(i)
    o = []
    for k, a in enumerate(on):
        a = max(0, a - n_(.003)); z = on[k + 1] - n_(.02) if k + 1 < len(on) else len(x); s = x[a:min(z, a + n_(1.1))]
        if len(s) > n_(.12): o.append(s)
    return sorted(o, key=lambda s: -np.abs(s).max())
def hit(p, n, i=0, pitch=1., L=.5, lo=120):
    c = cuts(p, n); x = c[i % len(c)]; used.append(f'{p}/{raw(p, n)[1]}'); x = hp(rs(x, pitch), lo)[:n_(L)]; return fade(norm(x), .0005, L * .55)
def whole(p, n, pitch=1., L=2., at=0., lo=30): x, b = raw(p, n); used.append(f'{p}/{b}'); x = hp(rs(x[n_(at):], pitch), lo)[:n_(L)]; return fade(norm(x), .002, L * .4)
def old(n, pitch=1., lo=700, L=.6): x = read(OLD + n + '.mp3'); used.append('eigene Klangerzeugung (sfx.py)'); return fade(norm(hp(rs(x, pitch), lo)[:n_(L)]), .0005, L * .5)
def thump(f, d, g=1.): t = t_(d * 2.2); y = np.sin(2 * np.pi * np.cumsum(f * (1 + 1.1 * np.exp(-t / .012))) / SR) * np.exp(-t * 4.6 / d); return np.stack([y, y], 1) * g
def lay(*p): return mix(*[(x, at, g) for x, at, g in p])
def out(x, L, pk, rm, wet=.12, drive=1.3):
    """auf Spitze und lautesten 100-ms-Block der alten Klänge bringen, damit die Lautstärketabelle weiter stimmt"""
    x = norm(x); x = sat(x, (drive - .9) * .9); x = rev(x, 'field', wet)[:n_(L)] if wet else x[:n_(L)]; n = n_(.1); r = max(np.sqrt((x[i:i + n].mean(1) ** 2).mean()) for i in range(0, max(1, len(x) - n), n // 4)); x = x * db(rm) / r; return fade(limit(x, pk), .0004, L * .5).mean(1)
B = [('Sabre Norse Sword Blade on Blade', .86), ('Norse Sword Katana Blade on Blade', .8), ('Axe Norse Sword Blade on Blade', .84), ('Seax Norse Sword Blade on Blade', .78), ('Axe Sabre Blade on Blade', .84), ('Spear Sabre Blade on Blade', .8), ('Sabre Katana Blade on Blade', .82), ('Spear Norse Sword Blade on Blade', .82), ('Mace Norse Sword Blade', .8)]
WD = ['Spear Spear Haft on Haft', 'Axe Spear Haft on Haft', 'Mace Spear Haft', 'Spear Spear Blade on Haft', 'Axe Katana Haft on Blade', 'Axe Norse Sword Haft on Blade']
h = lambda i: f'hit{i:02d}'
G = {
 'steel': (9, lambda i: out(lay((hit(IMP, B[i][0], 1 + i % 3, B[i][1] * 1.05, .6, 300), 0, 1), (hit(IMP, B[(i + 4) % 9][0], i % 2, B[i][1] * .8, .5, 250), .004, .5), (old(f'steel_{i % 7 + 1}', .92 + .02 * i), 0, .6)), .65, -4.5, -17.2, .14, 1.1)),
 'steel_h': (6, lambda i: out(lay((hit(IMP, B[i][0], 0, B[i][1] * .84, .9, 120), 0, 1), (hit(IMP, B[(i + 3) % 9][0], 0, .66, .9, 100), .006, .7), (old(f'steel_{(i + 2) % 7 + 1}', .74, 450, .8), 0, .75), (hit(HIT, h(19 + i), 0, .7, .3, 45), 0, .22), (thump(62, .14), 0, .3)), .95, -3.8, -15.2, .18, 1.3)),
 'shield': (6, lambda i: out(lay((hit(IMP, WD[i], i % 2, .62, .4, 90), 0, 1), (lp(hit(WOOD, f'impactwood{(3, 5, 7, 14, 23, 24)[i]:02d}', 0, .8, .35, 70), 2600), 0, .55), (hit(IMP, B[i][0], 3, .9, .3, 900), .003, .22), (thump(105, .09), 0, .35)), .55, -4.5, -15.9)),
 'shield_h': (5, lambda i: out(lay((hit(IMP, WD[(i + 2) % 6], 0, .5, .5, 70), 0, 1), (hit(WOOD, f'impactwood{(9, 1, 8, 10, 22)[i]:02d}', 0, .72, .7, 60), 0, .7), (hit(IMP, B[i + 2][0], 1, .62, .5, 500), .004, .3), (thump(72, .14), 0, .6)), .8, -3.8, -14.2, .15, 1.6)),
 'flesh': (7, lambda i: out(lay((hit(HIT, h((9, 13, 22, 25, 26, 31, 32)[i]), 0, .88, .35, 60), 0, 1), (lp(hit(HIT, h((33, 34, 35, 20, 21, 7, 8)[i]), 0, .8, .3, 50), 1200), .005, .55), (hit(IMP, B[i][0], 4, 1., .12, 1500), 0, .12)), .45, -4.7, -16.5, .08)),
 'flesh_h': (5, lambda i: out(lay((hit(HIT, h((19, 24, 36, 30, 37)[i]), 0, .7, .5, 45), 0, 1), (hit(HIT, h((21, 34, 20, 35, 33)[i]), 0, .62, .45, 40), .004, .7), (hit(WOOD, f'crack{(1, 5, 6, 8, 9)[i]:02d}', 0, .9, .25, 300), .012, .28), (thump(58, .15), 0, .5)), .65, -4, -14.4, .12, 1.6)),
 'club': (5, lambda i: out(lay((hit(HIT, h((20, 21, 34, 35, 33)[i]), 0, .6, .5, 35), 0, 1), (hit(WOOD, f'impactwood{(4, 19, 5, 20, 24)[i]:02d}', 0, .62, .5, 50), 0, .55), (thump(52, .18), 0, .7)), .7, -4.2, -13.4, .14, 1.6)),
 'axehit': (5, lambda i: out(lay((hit(HIT, h((17, 28, 29, 30, 36)[i]), 0, .8, .35, 55), 0, 1), (hit(IMP, ('Axe Spear Blade on haft', 'Seax Axe Blade on Haft')[i % 2], i, .7, .3, 200), 0, .6), (hit(WOOD, f'crack{(2, 3, 4, 7, 9)[i]:02d}', 0, .95, .2, 400), .004, .25)), .5, -4.8, -16.4, .1)),
 'bolthit': (6, lambda i: out(lay((hit(IMP, ('Spear Spear Blade on Haft', 'Seax Spear Blade on Haft', 'Dagger Spear Blade on Haft')[i % 3], i, .95, .22, 180), 0, 1), (lp(hit(HIT, h(9 + i), 0, 1.05, .2, 90), 2500), 0, .6)), .38, -4.8, -18.4, .08)),
 'bow': (5, lambda i: out(lay((hit(TEX, ('Scythian Recurve Shoot', 'English Longbow Shoot', 'Scythian Recurve Shoot', 'English Longbow Shoot', 'Crossbow Shoot')[i], i // 2, .82, .3, 110), 0, 1), (hit(SWO, f'swosh-{(5, 12, 20, 27, 33)[i]:02d}', 0, 1.15, .25, 500), .03, .35), (thump(150, .05), 0, .3)), .42, -4.6, -18.6, .1)),
 'swing_h': (4, lambda i: out(lay((old(f'swing_{i + 1}', .6, 90, .6), 0, 1), (hit(SWO, f'swosh-{(7, 17, 25, 35)[i]:02d}', 0, .7, .5, 350), .02, .6)), .6, -8.5, -20.5, .1, 1.)),
 'building_hit': (5, lambda i: out(lay((hit(WOOD, f'impactwood{(1, 8, 10, 15, 25)[i]:02d}', 0, .74, .7, 50), 0, 1), (hit(HIT, h(19 + i), 0, .55, .5, 40), 0, .8), (whole(SEA, 'cannon_hit_wall_no_splash', .9 + .06 * i, .8, .02 * i), .01, .4), (thump(66, .14), 0, .4)), .85, -4.9, -14.8, .15, 1.4)),
 'cannon': (4, lambda i: out(lay((whole(SEA, 'cannon_fire_1', .92 + .06 * i, 2.), 0, 1), (whole(BANG, ('cannon_02', 'cannon_05', 'cannon_01', 'cannon_03')[i], .7, .5), 0, .45), (thump(44, .3), 0, .5)), 1.9, -4.6, -13., .16, 1.6)),
 'cannonhit': (4, lambda i: out(lay((whole(SEA, ('cannon_hit_1', 'cannon_hit_ship_short')[i % 2], .92 + .05 * i, 1.8), 0, 1), (hit(WOOD, f'impactwood{(1, 11, 22, 16)[i]:02d}', 0, .7, .8, 60), .02, .5), (whole(SEA, 'cannon_hit_wall_1', .85, 1.2), .05, .35), (thump(46, .25), 0, .5)), 1.8, -4.6, -12.7, .14, 1.6)),
 'building_collapse': (1, lambda i: out(lay((whole(SEA, 'ship_destroyed_short', .84, 5.5), 0, 1), (whole(SEA, 'cannon_hit_wall_1', .7, 3.5), .25, .6), *[(hit(WOOD, f'impactwood{k:02d}', 0, .55 + .03 * j, 1.2, 45), .2 + .27 * j + (j % 3) * .06, .5 - .03 * j) for j, k in enumerate((1, 9, 5, 20, 8, 19, 2, 25, 4))], (thump(36, .6), 0, .6)), 5.2, -4.5, -12.5, .2, 1.5)),
}
def go(a):
    k, i = a; used.clear(); dsp.seed(i * 7 + len(k))
    try: x = G[k][1](i); write_mp3(OUT + (f'{k}.mp3' if G[k][0] == 1 else f'{k}_{i + 1}.mp3'), x, q=4); return k, i, sorted(set(used)), len(x) / SR
    except Exception as e: return k, i, ['FEHLER ' + repr(e)], 0
if __name__ == '__main__':
    J = [(k, i) for k in G if not sys.argv[1:] or k in sys.argv[1:] for i in range(G[k][0])]
    with ProcessPoolExecutor(4) as ex: R = list(ex.map(go, J, chunksize=4))
    p = H + '/quellen/waffen.json'; d = json.load(open(p)) if os.path.exists(p) else {}
    for k, i, u, s in R: d[k if G[k][0] == 1 else f'{k}_{i + 1}'] = {'quelle': u, 's': round(s, 2)}
    json.dump(d, open(p, 'w'), indent=0); print(len(R), [r for r in R if not r[3]][:6])
