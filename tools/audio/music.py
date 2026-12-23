"""Die Musikstücke. Hauptthema "Falke und Hauer" in d-Moll: steigende Quinte D-A, als Sequenz F-C, A-D."""
import sys
from orch import *
A_ = [[(62, 1), (69, 2), (67, .5), (65, .5)], [(67, 1.5), (65, .5), (62, 2)], [(65, 1), (72, 2), (70, .5), (69, .5)], [(67, 3), (69, .5), (70, .5)],
      [(69, 1), (74, 2), (72, .5), (70, .5)], [(70, 1.5), (69, .5), (67, 1), (70, 1)], [(69, 1.5), (67, .5), (64, 1), (61, 1)], [(62, 4)]]
HA = ['Dm', 'Bb', 'F', 'C', 'Dm', 'Gm', ('Asus', 'A'), 'Dm']
B_ = [[(74, 3), (72, .5), (70, .5)], [(72, 2), (67, 1), (72, 1)], [(69, 2), (72, 1), (77, 1)], [(76, 1.5), (74, .5), (69, 2)],
      [(70, 1), (74, 2), (72, .5), (70, .5)], [(67, 2), (70, 1), (75, 1)], [(74, 2), (73, 1), (76, 1)], [(76, 2), (73, 1), (69, 1)]]
HB = ['Bb', 'C', 'F/A', 'Dm', 'Gm', 'Eb', ('Asus', 'A'), 'A']
HD = ['Dm', 'Dm', 'Eb/D', 'Eb/D', 'Gm/D', 'Dm', 'Bb', 'A']
HE = ['Dm', 'C/D', 'Bb', 'C', 'Dm', 'C', 'Bb', ('Asus', 'A')]
def fl(th, d=0, sel=None): return [(n[0] + d if n[0] else None,) + tuple(n[1:]) for b in (th if sel is None else [th[i] for i in sel]) for n in b]
def prog(H, start):
    """-> [(Akkord, Schlag, Dauer)]"""
    o = []
    for i, c in enumerate(H):
        if isinstance(c, tuple): o += [(c[0], start + 4 * i, 2), (c[1], start + 4 * i + 2, 2)]
        else: o.append((c, start + 4 * i, 4))
    return o
def pad(s, P, insts, center=62, dyn=.5, n=3, vowel=None, **k):
    """gehaltene Akkorde mit Stimmführung; gemeinsame Töne werden übergebunden"""
    V = voicelead([p[0] for p in P], center, n)
    for v in range(n):
        i = 0
        while i < len(P):
            j = i; d = P[i][2]
            while j + 1 < len(P) and V[j + 1][v] == V[i][v] and d < 8: j += 1; d += P[j][2]
            inst = insts[v % len(insts)]
            if inst == 'choir': choir_put(s, [V[i][v]], P[i][1], d, dyn, vowel or 'a', **k)
            else: s.play(inst, V[i][v], P[i][1], d, dyn, legato=i > 0, swell=[(0, -2.5), (.4, 0), (1, -2)], rel=.35, **k)
            i = j + 1
def low(s, P, dyn=.5, insts=(('basses', 36, 2), ('celli', 36, 1)), dur=1., **k):
    for c, b, d in P:
        for ins, lo, L in insts: s.play(ins, bass(c, lo), b, d * dur, dyn, layers=L, legato=True, rel=.3, **k)
def osti(s, P, pat, inst='spic', lo=36, dyn=.5, seat=None, step=.25, g=1., acc=(1, .6, .7, .6)):
    """pat: Stufen r=Grundton f=Quinte o=Oktave t=Terz oben (x=Pause)"""
    for c, b, d in P:
        root = lo + (CH[c][1][0] - lo) % 12 if '/D' not in c else lo + (2 - lo) % 12; pcs = CH[c][1]; 
        if '/' in c and '/D' not in c: root = bass(c, lo)
        up = lambda pc, base: base + (pc - base) % 12
        f = up(pcs[2], root); o = root + 12; t = up(pcs[1], o); q = up(pcs[2], o); T = {'r': root, 'f': f, 'o': o, 't': t, 'q': q, 'O': root + 24}
        for i in range(int(round(d / step))):
            ch = pat[int(round((b % 4) / step) + i) % len(pat)]
            if ch == 'x': continue
            a = acc[(int(round(b / step)) + i) % len(acc)]; hi = ch.isupper() and ch != 'O'; m = T[ch.lower() if hi else ch]; s.play(inst, m, b + i * step, step * .8, np.clip(dyn * a + (.18 if hi else 0), .1, 1), seat=seat, rel=.12, hum=.006, g=g)
def timp(s, notes, dyn=.7, g=1.):
    for m, b, *d in notes: s.play('timpani', m, b, 1.6, d[0] if d else dyn, rel=.8, hum=.004, g=g)
def troll(s, m, b, dur, a=-16, z=0): s.play('timpaniRoll', m, b, dur, .85, swell=[(0, a), (1, z)], rel=.5)
def drone(s, beat, dur, midi=38, g=1.):
    """tiefer Liegeton: Bordun aus gestrichenen Saiten mit wandernden Obertönen"""
    d = dur * s.T; T = t_(d); o = np.zeros((len(T), 2)); f = 440 * 2 ** ((midi + s.tr - 69) / 12); r = s.r
    for i in range(6):
        ff = f * (1 if i < 4 else 1.4983) * 2 ** (r.normal(0, .05) / 12) * (1 + .0012 * np.sin(2 * np.pi * r.uniform(.07, .2) * T + r.uniform(0, 6))); ph = 2 * np.pi * np.cumsum(ff) / SR; y = np.zeros(len(T))
        for h in range(1, 14): y += np.sin(h * ph + r.uniform(0, 6)) / h ** 1.25 * (1 + .6 * np.sin(2 * np.pi * r.uniform(.05, .16) * T + r.uniform(0, 6)))
        o += pan(y, r.uniform(-.7, .7))
    s.put('drone', fade(lp(o, 900), .9 if beat else 1.2, 1.5) * .05 * g, s.t(beat))
def finish(x, target, ceil=-1.2, drive=1.1, glue=True, low=0., pres=0.):
    n0 = len(x); x = np.concatenate([x, x]); x = hp(x, 32); x = shelf(x, 105, low, False); x = peak(x, 2600, pres, .7); x = peak(x, 260, -1.8, .8); x = shelf(x, 6000, 3.)[n0:]; x = x / (np.sqrt((x ** 2).mean()) + 1e-9) * db(-19)
    if glue: x = np.concatenate([x, x, x]); x = comp(x, -20, 2., .03, .25); x = x[len(x) // 3:2 * len(x) // 3]
    for _ in range(2): x *= db(target - lufs(x))
    x = np.concatenate([x, x, x]); x = limit(sat(x * .8, .55 * drive) / .8 / 1., ceil); x = x[len(x) // 3:2 * len(x) // 3]; return x
# ------------------------------------------------------------------ Hauptmenü
def menu():
    s = Score(84, 32, sd=11, rubato=.05)
    # Einleitung 0-4: Bordun, Harfe, fernes Horn
    drone(s, 0, 20, 38, 1.); P0 = prog(['Dm', 'Dm', 'Bb', 'C'], 0)
    for b, d in ((0, .5), (4, .35), (8, .5), (12, .4)): s.put('drum', wardrum(-3, d, b), s.t(b), .8); s.put('drum', wardrum(-3, d * .7, b + 1), s.t(b + .5), .6)
    for c, b, d in P0:
        V = [bass(c, 38)] + [bass(c, 38) + 7, bass(c, 38) + 12] + [m for m in voicelead([c], 64, 3)[0]]
        for i, m in enumerate(V): s.play('harp', m, b + i * .5, 3, .55 - .03 * i, rel=.8)
    s.line('horn', 2, [(50, 1), (57, 3), (None, 2), (55, .5), (53, .5), (50, 2), (None, .5), (50, .5), (52, 2)], .42); s.line('flute', 9, [(77, 1.5), (76, .5), (74, 1), (76, 1), (79, 2)], .35, g=.7)
    pad(s, prog(['Dm', 'Bb', 'C'], 4), ['choir'] * 3, 57, .3, 3, 'u', g=.8)
    # Thema leise 4-12: zwei Hörner tief, Streicher liegend, Ostinato gezupft
    P = prog(HA, 16); s.line('horn', 16, fl(A_, -12), .55, layers=2, g=1.15); low(s, P, .45, (('basses', 36, 2),)); pad(s, P, ['celli', 'violas', 'violas'], 57, .4, g=.8)
    osti(s, P, 'rxfxoxfx', 'celliPizz', 38, .5, step=.5, acc=(1, 0, .8, 0)); s.line('clarinet', 32, [(77, 2), (76, 1), (74, 1), (74, 2), (70, 2), (69, 2), (67, 2), (65, 4)], .4, g=.7)
    timp(s, [(38, 16, .45), (38, 24, .4), (38, 32, .5), (45, 40, .5), (38, 44, .5), (38, 45.5, .35), (38, 46, .45)]); drums(s, 44, [(8, .5), (12, .6), (14, .7)], 0, .6)
    # B-Teil 12-20: Geigen singen, Chor
    P = prog(HB, 48); s.line('violins', 48, fl(B_), .62, layers=2, det=4, g=1.1); s.line('flute', 48, fl(B_, 0), .4, g=.45); low(s, P, .55); pad(s, P, ['violas', 'violas', 'celli'], 60, .45, g=.75)
    pad(s, P, ['choir'] * 4, 60, .45, 4, 'o', g=.8); osti(s, P, 'rfotqtof', 'harp', 43, .42, step=.5, acc=(1, .8, .9, .8), g=.8)
    s.line('horn', 64, [(55, 2), (58, 2), (58, 2), (55, 2), (57, 2), (57, 2), (57, 4)], .5); timp(s, [(41, 48, .5), (45, 56, .45), (38, 60, .5), (43, 64, .5), (39, 68, .6)])
    troll(s, 45, 72, 8, -20, 1); cym(s, 'cymbal_swell1', 80, .7, True); drums(s, 76, [(0, .5), (4, .6), (8, .7), (10, .7), (12, .85), (14, 1)], 0, .85); s.line('violins', 78, [(76, .5), (77, .5), (79, .5), (81, .5)], .7, layers=2)
    # Thema groß 20-28
    P = prog(HA, 80); s.line('horn', 80, fl(A_, -12), .9, layers=3, g=1.2); s.line('trombone', 80, fl(A_, -12), .8, layers=1, g=.7); s.line('trumpet', 80, fl(A_), .72, layers=2, det=4, g=.95); s.line('violins', 80, fl(A_, 12), .85, layers=2, g=.95); s.line('violas', 80, fl(A_), .8, g=.8)
    low(s, P, .85, (('basses', 36, 2), ('celli', 36, 1), ('tuba', 34, 1))); pad(s, P, ['trombone'], 55, .62, g=.6); pad(s, P, ['choir'] * 4, 62, .75, 4, 'a', g=1.15)
    osti(s, P, 'RrorFrorRrorFrof', 'spic', 38, .62, acc=(1, .5, .75, .55)); 
    for i in range(8):
        b = 80 + 4 * i; drums(s, b, [(0, 1), (6, .6), (8, .85), (12, .7), (14, .75)], 0, .9); drums(s, b, [(3, .5), (4, .7), (10, .55), (11, .6)], 7, .7, .7); timp(s, [(bass(P[min(i, 7)][0], 38), b, .8), (45 if i % 2 else 38, b + 2, .6), (45, b + 3.5, .55)])
        if i % 4 == 0: cym(s, 'cymbal_crash1' if i == 0 else 'cymbal_crash2', b, .8)
    # Schluss 28-32: Motiv zerfällt, zurück zum Bordun
    P = prog(['Bb', 'C', 'Dm', 'Dm'], 112); s.line('horn', 112, [(58, 1), (65, 2), (63, .5), (62, .5), (60, 1), (67, 2), (65, .5), (64, .5), (62, 6)], .75, layers=2, g=1.1); s.line('violins', 112, [(70, 1), (77, 2), (75, .5), (74, .5), (72, 1), (79, 2), (77, .5), (76, .5), (74, 5)], .65, layers=2, g=.85)
    low(s, P, .6); pad(s, P[:3], ['choir'] * 3, 60, .5, 3, 'o'); pad(s, P[:3], ['trombone', 'violas', 'violas'], 57, .45, g=.6); drums(s, 112, [(0, .9), (8, .5), (16, .8), (24, .5), (32, .7)], 0, .75); drone(s, 119, 9, 38, .9); timp(s, [(41, 112, .6), (43, 116, .6), (38, 120, .6), (38, 121.5, .3), (38, 124, .3)])
    for i, m in enumerate((38, 45, 50, 57, 62, 65)): s.play('harp', m, 122 + i * .5, 4, .5 - .04 * i, rel=1.)
    return s
# ------------------------------------------------------------------ Schlacht: drei Schichten über demselben Plan
FORM = [(0, ['Dm', 'Dm', 'Bb', 'C', 'Dm', 'Dm', 'Bb', 'A']), (32, HA), (64, HB), (96, HD), (128, HA), (160, HE)]
def allprog(): return [x for b, H in FORM for x in prog(H, b)]
def battle1():
    """Marsch: gestrichenes Ostinato, gedämpfte Trommeln, tiefe Holzbläser"""
    s = Score(116, 48, sd=21); P = allprog()
    for b0, pat, d in ((0, 'rxfroxfr', .42), (32, 'rxfroxfr', .45), (64, 'rxoxfxox', .42), (96, 'rrxrrxrr', .4), (128, 'rxfroxfr', .5), (160, 'rrfrorfr', .46)): osti(s, [p for p in P if b0 <= p[1] < b0 + 32], pat, 'spic', 38, d, step=.5, acc=(1, .7, .8, .7), g=1.1)
    osti(s, P, 'rxxfoxxx', 'celliPizz', 36, .55, step=.5, acc=(1, 0, 0, .7), g=.8); low(s, [p for p in P if p[1] >= 32], .34, (('basses', 36, 2),), g=.8)
    for bar in range(48):
        b = bar * 4; e = 1.1 if bar % 8 == 0 else 1; drums(s, b, [(0, e), (8, .75)] + ([(14, .5)] if bar % 2 else []), -2, .6, 1.)
        snares(s, b, [(4, .8), (7, .35), (10, .4), (12, .9)] + ([(14, .5), (15, .6)] if bar % 4 == 3 else []), .42, .7)
        if bar % 8 == 7: snareroll(s, b + 2, 2, .02, .25)
    s.line('bassoon', 32, fl(A_, -12), .5); s.line('clarinet', 32, fl(A_, -12), .5); s.line('oboe', 64, fl(B_), .45, g=.75); s.line('clarinet', 64, fl(B_, -12), .5, g=.9); s.line('horn', 128, fl(A_, -12), .5, g=.9); s.line('bassoon', 128, fl(A_, -12), .5)
    pad(s, [p for p in P if 64 <= p[1] < 96], ['violas'], 57, .3, g=.55); pad(s, [p for p in P if 128 <= p[1]], ['violas'], 57, .3, g=.55)
    for k, (b, m) in enumerate([(100, 50), (108, 51), (116, 55)]): s.line('horn' if k % 2 == 0 else 'clarinet', b, [(m, 1), (m + 7, 2), (m + 5 if m != 51 else 56 - 1, 1)], .4, g=.9)
    s.line('clarinet', 164, [(60, 1), (67, 2), (65, .5), (64, .5), (62, 1), (65, 1), (70, 2)], .42); timp(s, [(38, b, .4) for b in range(0, 192, 16)]); drone(s, 0, 34, 38, .6); drone(s, 94, 36, 38, .6); return s
def battle2():
    """Schlacht: Kriegstrommeln 3+3+2, Hörner mit Thema, Posaunenakkorde, 16tel-Ostinato"""
    s = Score(116, 48, sd=22); P = allprog()
    for lo_, hi_, dy in ((0, 32, .5), (32, 96, .57), (96, 112, .4), (112, 192, .58)): osti(s, [p for p in P if lo_ <= p[1] < hi_], 'RroRfrorRrofRror', 'spic', 38, dy, acc=(1, .55, .7, .9, .55, .7, .9, .6)); osti(s, [p for p in P if p[1] >= 32], 'oxxoxxoxoxxoxxox', 'spic', 50, .6, seat='spicV', acc=(1,))
    for bar in range(48):
        b = bar * 4; f = bar % 8 == 7; drums(s, b, [(0, 1), (3, .7), (6, .75), (8, .9), (11, .7), (14, .75)] if not f and not 96 <= b < 112 else [(0, .9), (6, .5), (12, .4)] if not f else [(0, 1), (3, .7), (6, .8), (8, .7), (9, .7), (10, .8), (11, .8), (12, .9), (13, .9), (14, 1), (15, 1)], 0, .82)
        if not 96 <= b < 112: drums(s, b, [(4, .8), (7, .4), (12, .85), (13, .4)], 8, .62, .7, v0=1); snares(s, b, [(4, 1), (12, 1), (15, .4)], .55, .6)
    I = {b: H for b, H in FORM}
    s.line('horn', 32, fl(A_, -12), .85, layers=3, g=1.15); s.line('horn', 128, fl(A_, -12), .9, layers=3, g=1.15); s.line('celli', 128, fl(A_, -12), .8, g=.7); s.line('horn', 64, fl(B_, -12), .8, layers=2, g=1.1); s.line('violins', 64, fl(B_), .75, layers=2)
    # Rufmotiv in den A-Teilen
    s.line('horn', 8, [(58, 1), (65, 2), (62, 1), (60, 1), (64, 1), (67, 2)], .75, layers=2); s.line('horn', 24, [(58, 1), (65, 2), (62, 1), (61, 2), (57, 2)], .8, layers=2)
    for b, m in ((96, 50), (104, 51)): s.line('trombone', b, [(m, 1), (m + 7, 2), (m + 5 if m == 50 else m + 4, .5), (m + 3 if m == 50 else m, .5), (m, 3.5)], .8, layers=1, g=.9)
    s.line('horn', 112, [(62, 1.5), (58, .5), (55, 1), (58, 1), (57, 1), (62, 2), (57, 1), (58, 1), (65, 2), (62, 1), (61, 1), (64, 1), (57, 2)], .8, layers=2)
    s.line('horn', 160, [(50, 1), (57, 2), (55, .5), (53, .5), (52, 1), (60, 2), (55, 1), (53, 1), (62, 2), (60, .5), (58, .5), (60, 2), (64, 2)], .82, layers=2); s.line('violins', 176, [(74, 1), (81, 2), (79, .5), (77, .5), (79, 1), (84, 2), (79, 1), (77, 1.5), (74, .5), (70, 2), (74, 2), (73, 2)], .75, layers=2)
    # Posaunen: kurze Akkorde auf 3+3+2 bzw. liegend
    V = voicelead([p[0] for p in P], 53, 3)
    for (c, b, d), v in zip(P, V):
        st = 0 <= b < 32 or 160 <= b < 192 or 96 <= b < 128
        for h, L in (((0, .6), (.75, .6), (1.5, .45)) if st else ((0, d),)):
            for m in v: s.play('trombone', m, b + h, L, .72 if st else .5, rel=.18, g=.62 if st else .5)
    low(s, P, .68, (('basses', 36, 2), ('tuba', 34, 1)), g=.85); timp(s, [(bass(c, 38) if bass(c, 38) < 48 else bass(c, 38) - 12, b, .7) for c, b, d in P] + [(45, b * 4 + 3, .5) for b in range(0, 48, 2)] + [(38, 4 * b + 1.5, .5) for b in range(1, 48, 4)])
    for b in range(0, 192, 32): cym(s, 'cymbal_crash1', b, .55)
    return s
def battle3():
    """Krise: Chorstöße, Trompeten, rasende Geigen, Amboss, Trommelwirbel"""
    s = Score(116, 48, sd=23); P = allprog(); V = voicelead([p[0] for p in P], 64, 4)
    osti(s, P, 'orftorftoqtfotfr'.replace('r', 'f'), 'spic', 50, .62, seat='spicV', acc=(1, .6, .7, .6), g=1.1)
    osti(s, [p for p in P if p[1] >= 32], 'OqtoqtoqOqtoqtoq', 'spic', 50, .55, seat='spicV', acc=(1, .6, .6, .9, .6, .6, .9, .6), g=.8)
    for (c, b, d), v in zip(P, V):
        if 32 <= b < 96 or 128 <= b < 160: choir_put(s, v, b, d, .82, 'a', g=1.)
        else:
            for h in ((0, .75, 1.5, 2, 2.75) if d == 4 else (0, .75, 1.5)): choir_put(s, v, b + h, .4, .85, 'a', g=1.05, stab=True, att=.02)
            choir_put(s, [bass(c, 38) + 12, bass(c, 38) + 0 if bass(c, 38) > 40 else bass(c, 38) + 12], b, d, .6, 'o', g=.7)
    s.line('trumpet', 32, fl(A_), .8, layers=2, det=4); s.line('trumpet', 128, fl(A_), .85, layers=2, det=4); s.line('violins', 128, fl(A_, 12), .85, layers=2); s.line('trumpet', 64, fl(B_), .7, g=.8, layers=2, det=4); s.line('violins', 32, fl(A_, 12), .75, layers=2, g=.8)
    for b, m in ((4, 62), (20, 62), (100, 62), (108, 63)): s.line('trumpet', b, [(m, .75), (m, .75), (m, .5), (m + 7, 1.5), (m + (4 if m == 63 else 5), .5)], .78, legato=False, art=.85, layers=2, det=4)
    s.line('trumpet', 160, [(62, 1), (69, 2), (67, .5), (65, .5), (64, 1), (72, 2), (67, 1), (65, 1), (74, 2), (72, .5), (70, .5), (72, 2), (76, 2), (74, 1), (81, 2), (79, .5), (77, .5), (79, 3), (76, 1), (77, 2), (74, 2), (74, 2), (73, 2)], .8, layers=2, det=4)
    for bar in range(48):
        b = bar * 4; drums(s, b, [(q, 1 if q in (0, 3, 6, 8, 11, 14) else .5) for q in range(0, 16, 2 if 96 <= b < 112 else 1)], 12, .62, .6); drums(s, b, [(0, 1), (8, .9)], -5, .95, .9)
        s.put('anvil', anvil(.8 if bar % 2 else .7, bar % 3), s.t(b + 1), .8); s.put('anvil', anvil(.75, (bar + 1) % 3), s.t(b + 3), .8)
        if bar % 4 == 0: cym(s, 'cymbal_crash1' if bar % 8 else 'cymbal_crash2', b, .6)
        if bar % 8 == 7: cym(s, 'cymbal_swell1', b + 4, .5, True); snareroll(s, b, 4, .05, .6); troll(s, 45, b, 4, -14, 0)
    low(s, P, .85, (('tuba', 34, 1),), g=.6); return s
# ------------------------------------------------------------------ Schlussphase: e-Moll, 132 bpm, vergrößertes Thema
def final():
    s = Score(132, 32, sd=31, transpose=2); H0 = ['Dm', 'Eb/D', 'Dm', 'A']; HAUG = ['Dm', 'Dm', 'Bb', 'Bb', 'F', 'F', 'C', 'C', 'Dm', 'Dm', 'Gm', 'Gm', ('Asus', 'A'), 'A', 'Dm', 'Dm']
    P = prog(H0, 0) + prog(HAUG, 16) + prog(['Bb', 'C', 'Dm', 'Dm/F', 'Gm', 'Eb', 'Eb/D', 'A', 'Dm', 'Eb/D', 'Gm', 'A'], 80)
    osti(s, P, 'RrfRrfRrRrfRrfRo', 'spic', 38, .62, acc=(1, .6, .6)); osti(s, P, 'otqotqototqotqot', 'spic', 50, .55, seat='spicV', acc=(1, .6, .7), g=.9); V = voicelead([p[0] for p in P], 62, 4)
    for (c, b, d), v in zip(P, V): 
        if b < 16 or b >= 112: [choir_put(s, v, b + h, .4, .9, 'a', stab=True, att=.02, g=1.1) for h in (0, .75, 1.5, 2.5, 3.25) if h < d]
        else: choir_put(s, v, b, d, .78, 'a' if b < 80 else 'o', g=1.)
    aug = [(m, d * 2) for m, d in fl(A_)]; s.line('horn', 16, [(m - 12, d) for m, d in aug], .92, layers=3, g=1.2); s.line('trombone', 16, [(m - 12, d) for m, d in aug], .85, g=.8); s.line('trumpet', 16, aug, .78, layers=2, det=4)
    s.line('violins', 80, [(74, 2), (77, 1), (82, 1), (79, 1.5), (76, .5), (72, 2), (81, 2), (77, 1), (74, 1), (77, 2), (81, 2), (82, 2), (79, 1), (74, 1), (79, 2), (75, 2), (75, 2), (79, 2), (81, 2), (85, 2)], .85, layers=2, g=1.1); s.line('horn', 80, [(58, 2), (62, 2), (60, 2), (64, 2), (62, 2), (57, 2), (65, 2), (62, 2), (62, 2), (58, 2), (63, 2), (58, 2), (55, 2), (63, 2), (61, 2), (64, 2)], .85, layers=2)
    for b in (0, 8, 112, 120): s.line('trumpet', b, [(62, .75), (62, .75), (62, .5), (69, 2), (70 if b in (0, 112) else 67, 2), (69 if b in (0, 112) else 64, 2)], .85, legato=False, art=.9, layers=2, det=4)
    for (c, b, d), v in zip(P, voicelead([p[0] for p in P], 53, 3)):
        for m in v: s.play('trombone', m, b, .7, .85, rel=.15, g=.6); s.play('trombone', m, b + .75, .7, .75, rel=.15, g=.55)
    low(s, P, .85, (('basses', 36, 2), ('tuba', 34, 1), ('celli', 36, 1)), g=.8)
    for bar in range(32):
        b = bar * 4; drums(s, b, [(0, 1), (3, .75), (6, .8), (8, .9), (10, .7), (12, .85), (14, .75)] + ([(13, .8), (15, .9)] if bar % 4 == 3 else []), 0, .92); drums(s, b, [(q, 1 if q % 3 == 0 else .5) for q in range(16)], 10, .6, .6); snares(s, b, [(4, 1), (12, 1)], .7, .7); s.put('anvil', anvil(.75, bar % 3), s.t(b + 2), .8)
        timp(s, [(38, b, .85), (45 if bar % 2 else 38, b + 2.5, .6)])
        if bar % 4 == 0: cym(s, 'cymbal_crash1', b, .65)
    troll(s, 45, 120, 8, -14, 0); cym(s, 'cymbal_swell1', 128, .6, True); return s
def victory():
    s = Score(92, 6, loop=False, tail=5, sd=41); snareroll(s, 0, 2, .05, .5); troll(s, 45, 0, 2, -14, 0); s.line('trumpet', 1, [(69, .5), (69, .5)], .8, legato=False, art=.8, layers=2, det=4)
    P = [('D', 2, 4), ('G', 6, 2), ('Bb', 8, 2), ('C', 10, 2), ('D', 12, 7)]; mel = [(62, 1), (69, 2), (67, .5), (66, .5), (67, 1), (71, 1), (70, 1), (74, 1), (72, .75), (74, .25), (76, 1), (74, 6)]
    for i, d, g, L in (('trumpet', 0, 1, 2), ('horn', -12, 1.2, 3), ('trombone', -12, .7, 1), ('violins', 12, 1, 2)): s.line(i, 2, [(m + d, l) for m, l in mel], .9, layers=L, det=4, g=g)
    pad(s, P, ['choir'] * 4, 64, .85, 4, 'a', g=1.2); pad(s, P, ['trombone', 'violas', 'violas'], 57, .7, g=.7); low(s, P, .85, (('basses', 36, 2), ('tuba', 34, 1), ('celli', 36, 1))); osti(s, P[:4], 'RrofRrofRrofRrof', 'spic', 38, .65)
    for b in (2, 6, 8, 10, 12): drums(s, b, [(0, 1), (3, .5), (4, .6), (6, .7)] if b < 12 else [(0, 1), (4, .5), (6, .6), (8, 1), (16, .8)], 0, .95); timp(s, [(38 if b in (2, 12) else 43 if b == 6 else 46 - 12 + 7, b, .9)])
    cym(s, 'cymbal_crash1', 2, .9); cym(s, 'cymbal_crash2', 12, 1.); troll(s, 38, 13, 5, -12, -2)
    for i, m in enumerate((50, 57, 62, 66, 69, 74, 78, 81, 86)): s.play('harp', m, 12 + i * .12, 4, .6, rel=1.)
    return s
def defeat():
    s = Score(66, 5, loop=False, tail=6, sd=42); drone(s, 0, 19, 38, .9); P = prog(['Dm', 'Gm/D', 'Bb', ('Asus', 'A')], 0) + [('Dm', 16, 5)]; s.line('celli', 0, [(50, 1), (57, 2), (55, .5), (53, .5), (55, 1.5), (53, .5), (50, 2), (53, 1.5), (52, .5), (50, 2), (50, 2), (49, 2), (50, 5)], .6, g=1.2)
    s.line('horn', 8, [(65, 1.5), (62, .5), (58, 2), (57, 2), (55, 1), (52, 1), (50, 5)], .45, g=1.1); pad(s, P, ['choir'] * 4, 57, .42, 4, 'u', g=1.1); pad(s, P, ['violas'], 57, .32, g=.7); low(s, P, .45, (('basses', 36, 2),))
    for b, d in ((0, .75), (.75, .4), (4, .6), (8, .55), (12, .5), (16, .7), (16.75, .35)): s.put('drum', wardrum(-5, d, int(b)), s.t(b), 1)
    timp(s, [(38, 0, .5), (38, 16, .5)]); return s
OUT = os.path.join(H, '../../game/assets/audio/music/'); PRE = .25
def save(name, x, loop, q):
    if loop: p = n_(PRE); x = np.concatenate([x[-p:], x, x[:p]])
    np.save(C + 'mix_' + name + '.npy', x.astype(np.float32)); write_mp3(OUT + name + '.mp3', x, q=q)
def log(s, name): import json as j; j.dump({'T': s.T, 'L': s.L, 'notes': [tuple(map(float, n)) for n in s.log]}, open(C + 'log_' + name + '.json', 'w'))
def main(which):
    if 'menu' in which: s = menu(); log(s, 'menu'); save('menu', finish(s.render(), -16, low=-1.5, pres=1), True, 6)
    if 'battle' in which:
        # Schichten einzeln abmischen, aber gemeinsam aussteuern, damit die Summe stimmt
        X = []
        for f, t in ((battle1, -22), (battle2, -18.5), (battle3, -20)): s = f(); log(s, f.__name__); x = finish(s.render(), t, -4, low=-5, pres=2.5); X.append(x)
        tot = sum(X); g = min(1, db(-1.5) / np.abs(limit(tot, -1.5)).max()); print('Summe LUFS', lufs(tot), 'Spitze', 20 * np.log10(np.abs(tot).max()))
        for i, x in enumerate(X): save(f'battle_{i + 1}', x, True, 7)
    if 'final' in which: s = final(); log(s, 'final'); save('final', finish(s.render(), -15.5, low=-4, pres=2), True, 6)
    for n, f, t in (('victory', victory, -15), ('defeat', defeat, -18)):
        if n in which: s = f(); log(s, n); x = s.render(); e = follower(x, .01, .3); x = x[:np.nonzero(e > db(-58) * e.max())[0][-1]]; save(n, fade(limit(hp(x, 28) * db(t - lufs(x)), -1.2), .001, 1.), False, 5)
if __name__ == '__main__': main(sys.argv[1:] or ['menu', 'battle', 'final', 'victory', 'defeat'])
