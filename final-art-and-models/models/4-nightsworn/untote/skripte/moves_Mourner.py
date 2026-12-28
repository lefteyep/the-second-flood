"""Selka schwebt: keine Schritte, der Koerper wiegt, Schleier und Rock ziehen nach. Der Bewegungs-Thread darf das ersetzen."""
import math
from kit import Biped, V, pitch, yaw, roll, keys, ease
import fig_Mourner as F_
SPIEL = F_.SPIEL
class Moves(Biped):
    stride = .27
    def tuch(s, p, a, zug=0., w=1.):
        p.turn('capeA', pitch(zug + 1.6 * w * math.sin(a - 1))); p.turn('capeB', pitch(zug * .7 + 2.6 * w * math.sin(a - 1.8)), roll(1.4 * w * math.sin(a - 1.2)))
        p.turn('skirtF', pitch(-.4 * zug + 1.4 * w * math.sin(a - .8))); p.turn('skirtB', pitch(.6 * zug + 2.0 * w * math.sin(a - 1.4)))
    def ruhe(s, p, t, hoch=.07, vor=0., w=1.):
        a = 2 * math.pi * t; q = math.sin(a); p.shift('hips', y=.012 * w * math.cos(a), z=hoch + .022 * w * q); p.turn('hips', pitch(vor), roll(.8 * w * math.cos(a))); p.turn('spine', pitch(vor * .4)); p.turn('chest', pitch(1.2 * w * math.sin(a - .6)))
        p.turn('head', pitch(-vor * .9 + 1.5 * w * math.sin(a - 1.)), roll(2 * w * math.cos(a))); p.turn('jaw', pitch(2 * w * math.sin(a - .4))); p.turn('foreL', pitch(3 * w * math.sin(a - .9))); p.turn('itemR', pitch(4 * w * math.sin(a - 1.3) - vor * .5), roll(2 * w * math.cos(a)))
        return a
    def idle(s, p, t): s.tuch(p, s.ruhe(p, t))
    def ready(s, p, t): s.tuch(p, s.ruhe(p, t, .06, 4, 1.2), 4, 1.3); p.turn('armR', pitch(-10)); p.turn('armL', pitch(-8))
    def walk(s, p, t): s.tuch(p, s.ruhe(p, t, .11, 9, 1.4), 8, 1.8); p.turn('armR', pitch(6)); p.turn('armL', pitch(4))
    def attack(s, p, t, zwei=False):
        """schwingt die Glocke von unten nach vorn (zweiter Schlag: quer)"""
        k = lambda *kv: keys(t, *kv); s.ruhe(p, 0, .06, 0, 0); p.shift('hips', x=k((0, 0), (.28, -.08), (.45, .16), (.62, .14), (1, 0)))
        p.turn('hips', pitch(k((0, 4), (.28, -5), (.45, 11), (.62, 10), (1, 4)))); p.turn('chest', yaw(k((0, 0), (.28, -26), (.45, 24), (.62, 28), (1, 0)))); p.turn('head', yaw(k((0, 0), (.28, 16), (.45, -14), (1, 0))))
        p.turn('armR', *((pitch(k((0, -10), (.28, 38), (.45, -84), (.60, -96), (1, -10))),) if not zwei else (yaw(k((0, 0), (.28, -40), (.45, 42), (.62, 58), (1, 0))), pitch(k((0, -10), (.28, -34), (.45, -70), (.62, -62), (1, -10))))))
        p.turn('itemR', pitch(k((0, 0), (.28, -22), (.45, 26), (.60, 66), (.78, 14), (1, 0)))); p.turn('armL', pitch(k((0, -8), (.28, -20), (.45, 16), (1, -8)))); s.tuch(p, 0, k((0, 4), (.28, -5), (.5, 9), (.7, 6), (1, 4)), 0)
    def cast(s, p, t):
        """hebt die Hand, wirft den Kopf zurueck und schreit"""
        k = lambda *kv: keys(t, *kv); s.ruhe(p, 0, 0, 0, 0); p.shift('hips', z=k((0, .06), (.4, .20), (.7, .20), (1, .06))); p.turn('chest', pitch(k((0, 0), (.4, -11), (.7, -9), (1, 0)))); p.turn('head', pitch(k((0, 0), (.4, -9), (.7, -9), (1, 0)))); p.turn('jaw', pitch(k((0, 0), (.36, 9), (.7, 9), (1, 0))))
        p.turn('armL', pitch(k((0, -8), (.4, -46), (.7, -42), (1, -8)))); p.turn('armR', pitch(k((0, -10), (.4, -38), (.7, -34), (1, -10)))); p.turn('itemR', pitch(k((0, 0), (.4, 38), (.52, 14), (.62, 44), (.74, 22), (1, 0)))); s.tuch(p, 0, k((0, 4), (.45, 15), (.75, 11), (1, 4)), 0)
    def death(s, p, t):
        """verliert den Halt, sinkt in den eigenen Rock und kippt nach hinten"""
        s.ruhe(p, 0, .06, 0, 0); f = float(ease(min(1, t / .66))) ** 1.3; sink = float(ease(min(1, t / .78))) ** 2.6; auf = keys(t, (0, 0), (.2, 1), (.5, 0), (1, 0)); hz = s.rig.head['hips'][2]
        p.shift('hips', x=-.18 * f, z=.10 * auf - (hz - .49) * sink); p.turn('hips', pitch(-84 * f), yaw(12 * f)); p.turn('chest', pitch(-10 * auf - 4 * f)); p.turn('head', pitch(-8 * auf + 10 * f), roll(12 * f)); p.turn('armL', pitch(-30 * auf), roll(34 * f)); p.turn('armR', roll(-30 * f)); p.turn('capeA', pitch(-13 * f)); p.turn('capeB', pitch(-9 * f)); p.turn('skirtB', pitch(-17 * f)); p.turn('skirtF', pitch(-5 * f))
