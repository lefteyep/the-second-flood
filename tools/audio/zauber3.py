"""Zauber und Volksbefehle von Tideshell, Bronzehorn und Dunefang, dazu das Magma der Karte „The Anvil of Noon“.
Aufnahmen: Brandung, Fluss, Wasser, Seeschlacht, Metallstöße, scrapes (CC0 bestätigt), Kenney Impact Sounds (CC0, Lizenzdatei), Tierlaute aus den eigenen Stimmdateien, Trommeln aus VSCO 2 CE. Rest eigene Klangerzeugung.
python zauber3.py [Name ...] -> game/assets/audio/sfx/*.mp3 + quellen/zauber3.json
HE_<Held>_<Taste>_cast = Ausholen, _hit = Wirkung; pickAbility in sounds.js findet beide von selbst. _ende = letzter Schlag einer Folge (Hekka R, Rauk R)."""
import sys, warnings
import numpy as np, dsp, waffen, voelkermusik3 as v3, voelkerklang as vk
from dsp import *
from waffen import used, SEA, IMP, WOOD, HIT, hit, whole
from flut_echt import auf, weich, leg, rund, eben, FLUSS, WASSER
from flut import u, grollen, st
from amboss import stoss, tief, zisch
from hafen import ruck, wall, kratz, bein
from voelkerklang import ochse, stimme, welle, trommel, muschel, horn, glocke as bernstein
from koenig import lauf
warnings.filterwarnings('ignore')
def leer(s): return np.zeros((n_(s), 2))
def wusch(s, a, m, b, pk=.5, g=1.):
    x = sweep_filt(pink(s), curve(s, [(0, a), (s * pk, m), (s, b)], True), .8); return norm(x) * np.interp(np.linspace(0, 1, len(x)), [0, pk, 1], [0, 1, 0]) ** 1.6 * g
def platsch(i, r=.7, L=1.2): return weich(auf(WASSER, f'splash_{(1, 2, 5, 11, 13, 7, 9)[i % 7]:02d}', 0, L, r, 60), .002, L * .5)
def guss(a, r, L, form, lo=60, hi=9000):
    """Schwall aus der Flussaufnahme mit eigener Hüllkurve"""
    x = lp(eben(auf(FLUSS, 'VistulaShort_0', a, L, r, lo)), hi); return x * curve(L, form)[:len(x), None]
def feld(o, w=.14): return rev(o, 'field', w)
def erdschlag(g=1., r=.6):
    """schwerer Schlag in den Boden"""
    o = leer(1.9); leg(o, tief(1.2, 105, 36, .8), 0, .95 * g); leg(o, wall('cannon_hit_wall_no_splash', 1.6, r, 40), 0, .9 * g)
    for j in range(8): leg(o, hp(wall('cannon_hit_wall_no_splash', .35, u(1., 1.9), 110), 180), .14 + j * .09 + u(0, .06), .26 * .85 ** j * g, u(-.8, .8))
    return o
KEN = 'kenney_impactsounds'
def huf(g=1.):
    """ein Ochsenhuf: weicher schwerer Schlag, Gras und Erde, hartes Horn (Aufnahmen von Schritten und Schlägen, Kenney, CC0, tiefer gespielt)"""
    o = leer(.45); r = u(.9, 1.12)
    for n, k, q, L, lo, a in (('impactSoft_heavy', 5, .8, .28, 50, .8), ('footstep_grass', 5, .7, .28, 120, .6), ('footstep_concrete', 5, .6, .2, 150, .65)): leg(o, weich(auf(KEN, f'{n}_00{int(u(0, k))}', 0, L, q * r, lo), .0005, L * .5), 0, a * g)
    return o
def herde(s, n, dichte=((0, .4), (.3, 1), (.7, 1), (1, .2)), v=1.9):
    """n Ochsen im Galopp: jeder in seinem Takt, drei Schläge und eine Pause; mehr als sechs verschwimmen zu Rauschen"""
    o = leer(s + .6); H = [huf() for _ in range(12)]; X, Y = zip(*dichte)
    for i in range(n):
        p = u(-.8, .8); T = 1 / (v * u(.92, 1.08)); t = u(0, T); g0 = u(.5, 1.)
        while t < s:
            for a in (0, .2, .33): leg(o, H[int(u(0, 12))], min(s, t + a * T + u(0, .01)), .5 * g0 * np.interp(t / s, X, Y), p)
            t += T
    b = st(*[grollen(s + .6, 28, 100)] * 2)[:len(o)]; o += b * curve(s + .6, [(0, 0), (s * .3, 1), (s * .7, .9), (s + .6, 0)])[:len(b), None] * .06; return o
def hy(n, r=1., L=1.4): return stimme(n, r, L)
def rudel(o, t, g, was=('ack_dunefang_2', 'attack_dunefang_4', 'ack_dunefang_4', 'attack_dunefang_7'), dt=.22, r=(.95, 1.15)):
    for i, n in enumerate(was): leg(o, hy(n, u(*r)), t + i * dt + u(0, .05), g * u(.7, 1), (-.8, .7, -.3, .5, .1)[i % 5])
def kratzer(g=1.):
    o = leer(.6)
    for i in range(3): leg(o, wusch(.2, 900, 3000, 1200, .35), i * .045, .35 * g, (-.4, 0, .4)[i]); leg(o, lp(kratz(.35, u(.8, 1.)), 3800), .03 + i * .045, .5 * g, (.4, 0, -.4)[i])
    return o
def rost(i, r=.55, L=.9):
    """rostige Kette: einzelne Glieder schlagen an, kein Dauerrasseln (das las sich als Rauschen)"""
    o = leer(L)
    for j in range(5): leg(o, lp(stoss(1 + (i * 5 + j * 3) % 12, r * u(1.7, 2.3), .3), 4200), j * L * .13 + u(0, .03), .55 * .85 ** j, u(-.3, .3))
    leg(o, waffen.kette(i, r * 1.6)[:n_(L)], 0, .35); return o
# ---------- Tideshell
def flut_rein():
    s = 3.4; o = leer(s); leg(o, guss(158, .7, s, [(0, 0), (1.1, 1), (1.7, .8), (s, 0)]), 0, 1.); leg(o, welle(1, .62), .1, .9, -.4); leg(o, welle(3, .55), .5, .9, .4); muschel(o, 0, 43, 1.7, .35); leg(o, tief(1.4, 60, 34, 1.2), .9, .5)
    for i in range(6): leg(o, platsch(i, u(.7, 1.)), .9 + .16 * i, .28, u(-.9, .9))
    return feld(o)[:n_(s)]
def ebbe():
    s = 3.2; o = leer(s); x = guss(172, .8, s, [(0, 0), (.4, .5), (1.9, .9), (2.3, .25), (s, 0)], 60, 5200); leg(o, x, 0, .9); y = norm(welle(2, .6)[::-1]); leg(o, y[-n_(2.2):] * np.linspace(0, 1, min(len(y), n_(2.2)))[:, None], 0, .8)      # das Wasser zieht sich zurück
    r = noise(2.4); k = lp(np.abs(noise(2.4)), 40); leg(o, norm(bp(r, 1500, 5200) * k ** 2) * curve(2.4, [(0, 0), (1.2, 1), (2.4, 0)]), .3, .3); muschel(o, .1, 38, 1.8, .3); leg(o, tief(1.2, 40, 66, 1.), 1.7, .4); return feld(o)[:n_(s)]      # Kiesel rollen mit
def schildwall():
    o = leer(2.6)
    for i in range(9): t = .05 * i + u(0, .03); leg(o, hit(IMP, ('Spear Spear Haft on Haft', 'Mace Spear Haft', 'Axe Spear Haft on Haft')[i % 3], i, u(.72, .92), .5, 120), t, .9, u(-.9, .9)); leg(o, lp(stoss(1 + i % 12, u(.8, 1.), .5), 4200), t, .4, u(-.9, .9))
    leg(o, tief(.9, 90, 42, .6), .42, .9); leg(o, wall('cannon_hit_wall_no_splash', 1., .6, 40), .42, .5)
    for i, n in enumerate(('attack_tideshell_6', 'attack_tideshell_7', 'attack_tideshell_8')): leg(o, stimme(n, u(.86, .98), 1.2), .5 + u(0, .05), .32, (-.6, .6, 0)[i])
    leg(o, welle(4, .75), .7, .13); return feld(o, .14)[:n_(2.1)]
def iva_q(c):
    o = leer(1.5)
    if c: leg(o, wusch(.42, 260, 900, 500, .8), 0, .5); leg(o, lp(kratz(.4, 1.1), 2400), .02, .3); return feld(o)[:n_(.7)]
    leg(o, wusch(.16, 700, 3400, 1500, .4), 0, .7); leg(o, hit(IMP, 'Spear Norse Sword Blade on Blade', 0, .8, .5, 200), .1, .55); leg(o, tief(.4, 130, 55, .22), .1, .8); leg(o, platsch(2, .95, .8), .1, .5)
    leg(o, weich(ruck(.7, 60, 22, ((190, 1.), (420, .8), (900, .3)), .2), .02, .2), .2, .4); leg(o, wusch(.45, 900, 420, 200, .3), .22, .4); return feld(o)[:n_(1.3)]      # das Tau spannt und reißt zurück
def iva_w(c):
    o = leer(1.8)
    if c: leg(o, wusch(.45, 200, 700, 1100, .85), 0, .6); leg(o, platsch(1, 1.2, .5), .1, .2); return feld(o)[:n_(.6)]
    leg(o, wusch(.45, 300, 1500, 350, .35), 0, .8, -.3); leg(o, wusch(.4, 260, 1100, 300, .5), .08, .6, .5); leg(o, platsch(3, .7), .04, .8, -.4); leg(o, platsch(4, .8), .14, .7, .5); leg(o, guss(172, .9, 1.2, [(0, 0), (.08, 1), (.4, .5), (1.2, 0)]), .02, .6); leg(o, tief(.5, 110, 50, .3), .04, .6); return feld(o)[:n_(1.5)]
def iva_r(c):
    if c: o = leer(1.3); leg(o, guss(158, 1., 1.1, [(0, 0), (.9, 1), (1.1, .3)], 150), 0, .4); muschel(o, 0, 50, .9, .7); leg(o, welle(3, .9)[:n_(1.1)], 0, .8); return feld(o)[:n_(1.1)]
    s = 3.6; o = leer(s); leg(o, guss(172, .6, s, [(0, .3), (.12, 1.2), (1.5, 1.1), (2.2, .5), (s, 0)], 40), 0, 1.2); leg(o, welle(2, .55), 0, 1., -.3); leg(o, welle(4, .6), .9, 1.1, .3); leg(o, tief(2., 80, 34, 1.6), .02, .9); o[:n_(1.8)] += st(*[grollen(1.8, 30, 120)] * 2)[:n_(1.8)] * curve(1.8, [(0, .5), (1.2, 1), (1.8, 0)])[:, None] * .4
    for i in range(9): leg(o, platsch(i, u(.55, .9)), 1.35 + .1 * i + u(0, .06), .42 * .92 ** i, u(-.9, .9))      # die Welle bricht nach 1,5 s, so lange läuft sie über 18 m
    return feld(sat(o * .7, 1.2), .2)[:n_(s)]
def anker_q(c):
    if c: o = leer(1.2); leg(o, wusch(.55, 120, 520, 260, .6), 0, .9); [leg(o, rost(i, .5, .6), .06 + .13 * i, .5, (-.3, .3)[i % 2]) for i in range(3)]; return feld(o)[:n_(.85)]
    o = leer(2.6); leg(o, erdschlag(1., .55), 0, .9); leg(o, lp(stoss(5, .42, 2.), 3000), 0, .7); leg(o, lp(stoss(12, .55, 1.4), 3500), .01, .5, .3); [leg(o, rost(i, .55, .8), .12 + .15 * i, .38, (-.5, .5)[i % 2]) for i in range(3)]
    leg(o, platsch(0, .55, 1.6), .04, .8); leg(o, guss(176, .8, 1.5, [(0, 0), (.1, 1), (.5, .5), (1.5, 0)]), .04, .5); return feld(o, .18)[:n_(2.2)]
def anker_w(c):
    if c: o = leer(.9); leg(o, weich(ruck(.6, 14, 34, ((120, 1.), (260, .7)), .3), .05, .1), 0, .6); leg(o, stimme('ack_tideshell_1', .8, .6), .05, .25); return feld(o)[:n_(.6)]
    o = leer(2.6); leg(o, weich(ruck(.9, 40, 16, ((95, 1.), (210, .8), (460, .4)), .3), .01, .3), 0, .6); leg(o, tief(.9, 78, 50, .8), 0, .7); leg(o, guss(158, .9, 2.2, [(0, 0), (.35, 1), (1., .5), (2.2, 0)], 80, 5000), 0, .7); muschel(o, .05, 43, 1.6, .5); muschel(o, .08, 50, 1.4, .3); leg(o, welle(3, .8), .1, .5); return feld(o, .18)[:n_(2.3)]
def anker_r(c):
    if c: o = leer(1.3); leg(o, wusch(.95, 900, 300, 110, .85), 0, .7); [leg(o, rost(i, .45, .7), .1 + .2 * i, .45) for i in range(4)]; leg(o, guss(172, .6, 1., [(0, 0), (.9, 1), (1., .2)]), 0, .6); return feld(o)[:n_(1.)]
    o = leer(3.); x = guss(172, .7, 1.1, [(0, .1), (.52, 1.2), (.62, .3), (1.1, 0)]); leg(o, x, 0, .9); y = norm(welle(1, .7)); leg(o, wusch(.6, 1600, 500, 90, .9), 0, .8)      # der Sog: alles stürzt nach innen, bei 0,56 s schlägt es zusammen
    leg(o, erdschlag(.8, .5), .54, 1.); leg(o, lp(stoss(5, .4, 1.8), 2400), .54, .6); [leg(o, platsch(i, u(.5, .7), 1.6), .56 + .07 * i, .7, (-.5, .5, 0)[i % 3]) for i in range(4)]; leg(o, y, .6, .6); return feld(o, .2)[:n_(2.7)]
def harpune(c):
    o = leer(.9)
    if c: leg(o, wusch(.2, 500, 1900, 900, .3), 0, .7); leg(o, wusch(.28, 260, 900, 400, .35), .03, .4); return feld(o, .1)[:n_(.45)]
    leg(o, hit(IMP, ('Spear Spear Blade on Haft', 'Spear Sabre Blade on Blade', 'Axe Spear Blade on haft')[int(u(0, 2.99))], 0, u(.8, .92), .45, 150), 0, .8); leg(o, tief(.25, 150, 70, .13), 0, .7); leg(o, platsch(int(u(0, 6)), 1.25, .4), .01, .16); return feld(o, .1)[:n_(.5)]
def harpune_gross(c):
    o = leer(1.4)
    if c: leg(o, tief(.4, 120, 55, .25), 0, .9); leg(o, hit(WOOD, 'impactwood07', 0, .45, .5, 60), 0, .7); leg(o, wusch(.35, 300, 1200, 500, .3), .02, .7); leg(o, rost(1, .7, .5), .04, .35); return feld(o, .12)[:n_(.8)]
    leg(o, wall('cannon_hit_wall_no_splash', .9, .8, 50), 0, .8); leg(o, lp(stoss(3, .7, .7), 3500), 0, .5); leg(o, tief(.5, 120, 48, .3), 0, .8); leg(o, platsch(4, .9, .7), .02, .3); return feld(o, .12)[:n_(1.)]
# ---------- Bronzehorn
def sturm():
    s = 3.6; o = leer(s); leg(o, herde(3.2, 6, ((0, .6), (.25, 1), (.6, .9), (1, .1))), 0, 1.); horn(o, 0, 43, 1.3, .3, ('horn', 'trombone'), .15); leg(o, ochse(0), .15, .55, -.6); leg(o, ochse(3), .7, .5, .6)
    for t, m in ((.1, 72), (.5, 74), (.9, 67), (1.4, 72)): leg(o, bernstein(m, 1.2), t, .07, u(-.7, .7))
    return feld(o, .16)[:n_(s)]
def lager_auf():
    o = leer(3.2); leg(o, ochse(3), 0, .9, -.2)
    for t, g in ((.45, .8), (.72, .85), (.98, 1.)): leg(o, hit(WOOD, f'impactwood{5 + int(t * 10):02d}', 0, .95, .3, 150), t, .5 * g, u(-.5, .5)); leg(o, hit(IMP, 'Mace Spear Haft', int(t * 3), .8, .35, 120), t, .5 * g)      # drei Pflöcke
    x = lp(noise(1.), 1100); leg(o, norm(x) * curve(1., [(0, 0), (.12, 1), (.3, .3), (.5, .7), (1., 0)]), 1.15, .35); leg(o, wusch(.6, 120, 500, 160, .3), 1.1, .5); leg(o, tief(1., 70, 44, .8), 1.2, .6)      # die Zeltbahn schlägt auf
    for t, m, v in ((1.45, 67, 0), (1.62, 72, 1), (1.8, 74, 2)): leg(o, bernstein(m, 1.6, v), t, .16, u(-.5, .5))
    return feld(o, .16)[:n_(3.)]
def lager_ab():
    o = leer(1.8); leg(o, wusch(.7, 400, 250, 120, .3), 0, .5); x = lp(noise(.8), 900); leg(o, norm(x) * curve(.8, [(0, 0), (.1, 1), (.4, .3), (.8, 0)]), .05, .35); leg(o, ochse(3), .25, .8); [leg(o, bernstein(m, 1.), t, .1) for t, m in ((.15, 72), (.3, 67))]; return feld(o)[:n_(1.7)]
def tarek_q(c):
    if c: o = leer(.8); leg(o, wusch(.42, 140, 480, 700, .85), 0, .8); leg(o, stimme('attack_bronzehorn_4', .85, .5), .04, .28); return feld(o)[:n_(.6)]
    o = leer(1.7); leg(o, wusch(.4, 200, 1100, 220, .3), 0, .9, -.3); leg(o, wusch(.36, 160, 800, 200, .4), .06, .6, .5); leg(o, lp(stoss(8, .6, .8), 3200), .1, .45); leg(o, tief(.6, 110, 46, .35), .09, .9); leg(o, wall('cannon_hit_wall_no_splash', .9, .8, 60), .1, .45); leg(o, herde(.7, 3, ((0, 1), (1, .2)), 2.4), .05, .8); return feld(o)[:n_(1.4)]
def tarek_w(c):
    if c: o = leer(.8); leg(o, ochse(1)[n_(.15):n_(.65)], 0, .5); leg(o, bernstein(67, .7), .1, .15); return feld(o)[:n_(.5)]
    o = leer(3.); horn(o, 0, 38, 1.6, .5, ('tuba', 'trombone'), .12); leg(o, ochse(0), 0, 1., -.2); leg(o, ochse(3), .18, .7, .5); leg(o, tief(1., 72, 44, .8), .02, .7)
    for t, m, v in ((.25, 67, 0), (.38, 72, 1), (.52, 74, 2), (.68, 79, 0)): leg(o, bernstein(m, 2., v), t, .17, u(-.6, .6))      # der Bernsteinschild schließt sich
    return feld(o, .18)[:n_(2.6)]
def tarek_r(c):
    if c: o = leer(1.1); leg(o, wusch(.7, 90, 340, 800, .9), 0, .8); leg(o, stimme('attack_bronzehorn_1', .82, .9), .1, .4); return feld(o)[:n_(.9)]
    o = leer(3.2); leg(o, erdschlag(1.1, .5), 0, 1.1); leg(o, lp(stoss(5, .5, 1.5), 3200), 0, .6)
    for i in range(6): leg(o, wall('cannon_hit_wall_no_splash', 1., .85 - .06 * i, 45), .05 + .05 * i, .5, (-.5, .4, -.2, .6, -.6, 0)[i]); leg(o, kratz(.9, u(.4, .6)), .08 + .05 * i, .4, u(-.7, .7))      # der Riss läuft
    o[:n_(2.6)] += st(*[grollen(2.6, 24, 90)] * 2)[:n_(2.6)] * curve(2.6, [(0, 1), (2.6, 0)])[:, None] * .3; return rev(o, 'canyon', .14)[:n_(2.8)]
def nara_q(c):
    if c: o = leer(.9); leg(o, ochse(3)[:n_(.8)], 0, .6); [leg(o, huf(.8), t, .7) for t in (.1, .32)]; return feld(o)[:n_(.7)]
    o = leer(2.); leg(o, herde(1.2, 4, ((0, 1), (.6, 1), (1, .15)), 2.3), 0, 1.3); leg(o, wusch(.6, 200, 900, 260, .5), 0, .5); leg(o, hit(IMP, 'Spear Sabre Blade on Blade', 0, .7, .6, 180), .3, .4); leg(o, tief(.5, 120, 50, .3), .3, .7); leg(o, ochse(1), .1, .35); return feld(o)[:n_(1.8)]
def nara_w(c):
    if c: o = leer(.6); leg(o, wusch(.3, 300, 800, 1300, .85), 0, .5); return feld(o)[:n_(.4)]
    o = leer(1.1); leg(o, wusch(.2, 700, 3000, 900, .3), 0, .8); leg(o, hit(IMP, 'Spear Katana Blade on Blade', 0, .75, .5, 200), .06, .6); leg(o, tief(.35, 140, 60, .2), .06, .8); leg(o, hit(IMP, 'Mace Spear Haft', 0, .6, .4, 90), .06, .6); return feld(o)[:n_(.8)]
def nara_r(c):
    if c: o = leer(1.1); leg(o, ochse(3), 0, 1.); leg(o, wusch(.6, 100, 400, 260, .7), .1, .4); return feld(o)[:n_(1.)]
    o = leer(2.); [leg(o, huf(1.3), t, 1., p) for t, p in ((0, -.3), (.035, .3))]; leg(o, erdschlag(.9, .62), .01, .9); return feld(o)[:n_(1.5)]
# ---------- Dunefang
def beute():
    s = 3.2; o = leer(s); leg(o, kratzer(), 0, .8); leg(o, hy('attack_dunefang_3', .95, 1.6), .1, .8, 0); rudel(o, .5, .7, dt=.3); rudel(o, 1.5, .45, ('ack_dunefang_4', 'ack_dunefang_2', 'attack_dunefang_4'), .26)
    for t in (.0, .26, .5, .72, .92, 1.1, 1.27, 1.43): trommel(o, t, .3, .8, 'hand')      # der Kreis wird enger
    leg(o, tief(.8, 80, 44, .5), 0, .5); return rev(o, 'canyon', .14)[:n_(s)]
def rauk_q(c):
    if c: o = leer(.8); leg(o, hy('attack_dunefang_5', .85, .6), 0, .8); return feld(o)[:n_(.6)]
    s = 3.4; o = leer(s)
    for i, (t, h, d, k) in enumerate(((0, 330, 2.2, 16), (.35, 440, 2., 23), (.75, 392, 2., 16), (1.05, 523, 1.6, 23))): leg(o, vk.heul(h, d, k), t, (.9, .5, .5, .4)[i], (0, .6, -.6, .3)[i])
    rudel(o, .9, .35); [trommel(o, t, .5, .75) for t in (0, .3, .6)]; leg(o, tief(1., 70, 45, .8), 0, .5); return rev(o, 'canyon', .2)[:n_(s)]
def rauk_w(c):
    if c: o = leer(.6); leg(o, hy('attack_dunefang_6', .8, .45), 0, .7); leg(o, wusch(.3, 150, 500, 800, .9), 0, .4); return feld(o)[:n_(.42)]
    o = leer(1.7); leg(o, wusch(.4, 200, 900, 240, .4), 0, .7); [leg(o, huf(.7), t, .6, u(-.5, .5)) for t in (0, .07, .15, .22, .3, .37)]
    leg(o, tief(.5, 130, 48, .32), .16, 1.); leg(o, lp(stoss(8, .7, .6), 2600), .16, .4); leg(o, wall('cannon_hit_wall_no_splash', .8, .9, 60), .16, .5); leg(o, kratzer(.8), .22, .6); rudel(o, .25, .45, ('attack_dunefang_7', 'attack_dunefang_4'), .15); return feld(o)[:n_(1.5)]
def rauk_r(c):
    if c == 1: o = leer(1.); leg(o, hy('attack_dunefang_10', .74, .8), 0, .9); return feld(o)[:n_(.7)]
    if c == 0: o = leer(1.); leg(o, huf(1.2), 0, .9); leg(o, wusch(.6, 140, 620, 300, .5), .02, .8); leg(o, norm(lp(noise(.4), 900)) * env(.4, .01, .2), 0, .25); return feld(o)[:n_(.8)]      # Absprung
    o = leer(3.); leg(o, erdschlag(1.2, .48), 0, 1.1); leg(o, lp(stoss(5, .5, 1.4), 2800), 0, .6); [leg(o, kratz(1.1, u(.35, .55)), .05 + .09 * i, .55, (-.6, .5, 0, .7)[i]) for i in range(4)]; leg(o, hy('attack_dunefang_3', .78, 1.6), .25, .45); return rev(o, 'canyon', .15)[:n_(2.6)]
def hekka(k):
    """Eisenkugel an der Kette"""
    o = leer(2.2)
    if k == 'zug': [leg(o, rost(i, .6 + .06 * i, .5), .1 * i, .6) for i in range(3)]; leg(o, wusch(.45, 130, 420, 620, .85), 0, .6); return feld(o)[:n_(.6)]
    if k == 'wurf': leg(o, wusch(.2, 260, 1300, 600, .5), 0, .8); [leg(o, rost(i, .75, .4), .03 + .06 * i, .5) for i in range(2)]; leg(o, erdschlag(.7, .8), .13, .8); leg(o, lp(stoss(12, .55, 1.), 3600), .13, .8); leg(o, rost(0, .55, .8), .4, .45); return feld(o)[:n_(1.5)]
    if k == 'dreh': leg(o, wusch(.42, 150, 720, 180, .5), 0, 1., -.4); leg(o, wusch(.38, 180, 820, 200, .5), .08, .7, .5); [leg(o, rost(i, .62, .45), .04 + .1 * i, .5, (-.6, .6)[i % 2]) for i in range(3)]; leg(o, lp(stoss(8, .6, .8), 3000), .2, .6); leg(o, tief(.45, 115, 50, .26), .2, .8); return feld(o)[:n_(1.1)]
    leg(o, erdschlag(1.1, .5), 0, 1.); leg(o, lp(stoss(5, .45, 1.8), 3000), 0, .9); [leg(o, rost(i, .5, .9), .1 + .14 * i, .45, (-.5, .5)[i % 2]) for i in range(3)]; leg(o, hy('ack_dunefang_2', .9, 1.3), .35, .4); return rev(o, 'canyon', .14)[:n_(2.1)]
def zahn(c):
    o = leer(.8)
    if c: t = t_(.42); w = wusch(.42, 380, 1100, 480, .35); leg(o, w * (.4 + .6 * np.abs(np.sin(2 * np.pi * 7 * t[:len(w)]))), 0, .9); return feld(o, .1)[:n_(.5)]
    leg(o, hit(WOOD, f'impactwood{3 + int(u(0, 20)):02d}', 0, u(.75, .95), .3, 120), 0, .8); leg(o, hit(IMP, 'Mace Spear Haft', int(u(0, 3)), u(.85, 1.), .35, 150), 0, .5); leg(o, tief(.25, 150, 68, .14), 0, .7); return feld(o, .1)[:n_(.45)]
# ---------- Magma
def blase(r=1.):
    """eine zähe Blase wölbt sich und platzt"""
    d = u(.22, .5) / r; t = t_(d); f = u(48, 85) * r * (1 + 1.6 * (t / d) ** 3); y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) ** .7; p = norm(lp(auf(WASSER, f'splash_{(1, 2, 5, 11, 13)[int(u(0, 4.99))]:02d}', 0, .7, u(.24, .36), 30), 520)); o = leer(d + .8); leg(o, y, 0, .9); leg(o, weich(p, .02, .4), d * .8, .6); return o
def glutknistern(s, n):
    o = leer(s)
    for _ in range(n): leg(o, hp(noise(.02), 1800) * env(.02, .0003, u(.002, .007)), u(0, s - .05), u(.03, .16), u(-.9, .9))
    return o
def magma_bruch():
    s = 5.5; o = leer(s); leg(o, tief(2., 70, 30, 1.6), 0, .7); b = st(*[grollen(s, 24, 120)] * 2)[:n_(s)]; o += b * curve(s, [(0, 0), (.35, 1), (2., .7), (s, 0)])[:, None] * .5
    leg(o, lp(guss(176, .25, s, [(0, 0), (.3, 1), (2., .7), (s, 0)], 30, 4000), 480), 0, 1.)      # der zähe Schwall
    for i in range(18): leg(o, blase(u(.8, 1.3)), min(s - 1.4, .15 + .24 * i + u(0, .12)), 1. * .95 ** i, u(-.7, .7))
    z = zisch(s, 1400, 6500); leg(o, z * curve(s, [(0, 0), (.4, .8), (1.8, .3), (s, .05)])[:, None], 0, .08); o += glutknistern(s, 36); return rev(o, 'canyon', .14)[:n_(s)] * curve(s, [(0, 1), (4., 1), (s, 0)])[:, None]
def magma(L=12):
    o = rund(st(*[grollen(L + 1, 26, 130)] * 2), L)[:n_(L)] * .28; o += rund(lp(eben(auf(FLUSS, 'VistulaShort_0', 158, L + 1, .25, 30)), 420), L)[:n_(L)] * .8; q = leer(L + 2)
    for i in range(26): leg(q, blase(u(.75, 1.4)), L * (i + u(0, .8)) / 26, u(.25, .6), u(-.8, .8))
    q += glutknistern(L + 2, 90); q[:n_(2)] += q[n_(L):]; o += q[:n_(L)]; return o
def d(f, *a): return lambda: f(*a)
S = {'gezeit_flut': (flut_rein, -19, -4), 'gezeit_ebbe': (ebbe, -20, -5), 'schildwall': (schildwall, -16, -3), 'ochsensturm': (sturm, -14.5, -2), 'lager_auf': (lager_auf, -17, -3), 'lager_ab': (lager_ab, -20, -5), 'beute': (beute, -16, -3),
     'magma_bruch': (magma_bruch, -17, -3), 'loop_magma': (magma, -24, -8), 'HE_Rauk_R_ende': (d(rauk_r, 2), -14, -1.5), 'HE_Hekka_R_ende': (d(hekka, 'ende'), -14, -1.5)}
for h, k, f, lc, lh in (('Iva', 'Q', iva_q, -21, -17), ('Iva', 'W', iva_w, -21, -17), ('Iva', 'R', iva_r, -18, -13.5), ('Anchor', 'Q', anker_q, -20, -15.5), ('Anchor', 'W', anker_w, -21, -18), ('Anchor', 'R', anker_r, -18, -14), ('Tarek', 'Q', tarek_q, -21, -16.5), ('Tarek', 'W', tarek_w, -22, -16), ('Tarek', 'R', tarek_r, -19, -14),
                        ('Nara', 'Q', nara_q, -20, -16), ('Nara', 'W', nara_w, -22, -17), ('Nara', 'R', nara_r, -18, -15), ('Rauk', 'Q', rauk_q, -20, -15.5), ('Rauk', 'W', rauk_w, -20, -16), ('Rauk', 'R', rauk_r, -18, -17)): S[f'HE_{h}_{k}_cast'] = (d(f, 1), lc, -4); S[f'HE_{h}_{k}_hit'] = (d(f, 0), lh, -2)
for k, w, lh in (('Q', 'wurf', -16), ('W', 'dreh', -17), ('R', 'dreh', -16)): S[f'HE_Hekka_{k}_cast'] = (d(hekka, 'zug'), -20, -5); S[f'HE_Hekka_{k}_hit'] = (d(hekka, w), lh, -2)
for i in range(3): S[f'harpune_{i + 1}'] = (d(harpune, 1), -25, -8); S[f'harpune_treffer_{i + 1}'] = (d(harpune, 0), -24, -7); S[f'zahn_{i + 1}'] = (d(zahn, 1), -25, -9); S[f'zahn_treffer_{i + 1}'] = (d(zahn, 0), -25, -8)
for i in range(2): S[f'harpune_gross_{i + 1}'] = (d(harpune_gross, 1), -20, -5); S[f'harpune_wucht_{i + 1}'] = (d(harpune_gross, 0), -18, -4)
if __name__ == '__main__': lauf(S, 'zauber3', sys.argv[1:])
