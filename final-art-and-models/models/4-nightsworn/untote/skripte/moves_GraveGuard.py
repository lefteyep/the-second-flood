"""Bewegungen des Grabwaechters: langsam, schwer, Schild vorn. Schlag trifft bei t = .45, Fuesse rollen ab und rutschen nicht."""
import math, numpy as np
from kit import Biped, V, pitch, roll, yaw, keys, ease, between
BALL, FERSE = V(.195, .07, -.095), V(-.10, -.035, -.095)         # Drehpunkte der Sohle, vom Knoechel aus
import fig_GraveGuard as FG
from sdfkit import basis as _b
_n = lambda v: np.asarray(v, float) / np.linalg.norm(v)
def _achsen(y): x = _n(np.cross(y, (0, 1, 0))); return np.stack([x, y, np.cross(x, y)], -1)
# Die Bewegungen rechnen mit einer Klinge, die in Ruhe 37 Grad nach vorn unten zeigt. Jetzt haengt sie fast senkrecht: QR und QL gleichen das aus
QR = _achsen(_n((.80, -.05, -.60))) @ np.asarray(FG.SWR, float).T; QL = np.asarray(_b((.80, .60, .05), (.03, -.02, 1)), float) @ np.asarray(FG.SRt, float).T
def rollen(grad):
    """Versatz des Knoechels, wenn der Fuss um Ballen (+, Ferse hoch) oder Ferse (-, Zehen hoch) kippt"""
    c = BALL if grad > 0 else FERSE; return c - pitch(grad) @ c
class Moves(Biped):
    stride, lift, bounce, crouch, width = .27, .075, .022, .055, .02
    # Hand an einen Ort am Rumpf (Ruhelage-Masse). keep dreht Hand samt Waffe: Klinge zeigt in Ruhe 37 Grad nach vorn unten, pitch(-37) = waagrecht
    def hold(s, p, n, at, keep, bend, roh=False): keep = keep if roh else keep @ (QR if n == 'R' else QL); C = p.world('chest')[0]; p.reach('arm' + n, 'fore' + n, 'hand' + n, p.point('chest', at), C @ V(*bend), C @ keep)
    def fuss(s, p, l=(0, 0, 0, 0), r=(0, 0, 0, 0)):          # je Fuss: x, y, Hoehe, Kippwinkel
        s.legs(p, V(*l[:3]) + rollen(l[3]), V(*r[:3]) + rollen(r[3]), l[3], r[3])
    SCH, SWT = (.27, .27, 1.10), (.10, -.37, 1.03)           # Schild und Schwert in Kampfhaltung
    def schild(s, p, at=None, w=0, dreh=-24, neig=0): s.hold(p, 'L', V(*(s.SCH if at is None else at)) + V(0, 0, .006 * w), yaw(dreh) @ pitch(neig), (-.4, 1, -.5))
    def rest(s, p, w): s.hold(p, 'L', V(.07, .335, 1.01 + .005 * w), yaw(-8), (-.4, 1, -.5), True); s.hold(p, 'R', V(.03, -.395, .955 + .005 * w), pitch(-8), (-1, -.5, 0), True)
    def stance(s, p, w): s.schild(p, None, w); s.hold(p, 'R', V(*s.SWT) + V(0, 0, .006 * w), yaw(12) @ pitch(-62), (-1, -.7, -.2))
    def idle(s, p, t):
        a = 2 * math.pi * t; w = math.sin(a); p.shift('hips', y=.012 * w, z=-.030 - .005 * w); p.turn('hips', roll(-1.2 * w)); p.turn('spine', pitch(4)); p.turn('chest', pitch(3 + 1.1 * math.sin(a - .6)), roll(.8 * w)); p.turn('head', pitch(-5), yaw(7 * math.sin(a - .4)), roll(-1.5 * w))
        p.turn('capeA', pitch(-9 + 1.5 * math.sin(a - 1))); p.turn('capeB', pitch(-5 + 2.5 * math.sin(a - 1.8))); s.rest(p, w); s.fuss(p, (.05, 0, 0, 0), (-.06, 0, 0, 0))
    def ready(s, p, t):
        a = 2 * math.pi * t; w = math.sin(a); p.shift('hips', y=.010 * w, z=-.085 - .010 * math.sin(2 * a)); p.turn('hips', yaw(-10)); p.turn('spine', pitch(8)); p.turn('chest', yaw(-8), pitch(3 + 1.2 * w)); p.turn('head', yaw(17), pitch(-9), roll(1.5 * w))
        p.turn('capeA', pitch(-7 + 2 * math.sin(a - 1))); p.turn('capeB', pitch(-4 + 3 * math.sin(a - 1.8))); s.stance(p, w); s.fuss(p, (.17, .02, 0, 0), (-.17, -.03, 0, 9))
    def walk(s, p, t):
        a = 2 * math.pi * t; S = s.stride
        def f(ph):
            x = ph % 1
            if x < .55: q = x / .55; return (S * (1 - 2 * q), 0, 0, -13 * max(0, 1 - q / .22) if q < .22 else 21 * ease((q - .62) / .38))      # Boden: gleichmaessig zurueck
            q = (x - .55) / .45; g = -2 * S * .45 / .55; x_ = -S * (2 * q ** 3 - 3 * q * q + 1) + S * (3 * q * q - 2 * q ** 3) + g * (q ** 3 - 2 * q * q + q) + g * (q ** 3 - q * q)   # Luft: beginnt und endet im Tempo des Bodens
            return (x_, 0, s.lift * math.sin(math.pi * q ** .8), 21 + 8 * math.sin(math.pi * min(1, q * 2)) + (-13 - 21) * ease(q * 1.05))
        # schwerer Tritt: der Rumpf sackt nach jedem Auftreten nach, Schultern rollen ueber das Standbein
        p.shift('hips', x=.012 * math.sin(2 * a), y=.030 * math.sin(a + .3), z=-s.crouch - s.bounce * math.cos(2 * a - .55)); p.turn('hips', yaw(-6 * math.cos(a)), roll(-3.2 * math.sin(a + .3)))
        p.turn('spine', pitch(8 + 1.5 * math.cos(2 * a - .9))); p.turn('chest', yaw(9 * math.cos(a)), roll(3.5 * math.sin(a + .1)), pitch(3)); p.turn('head', yaw(-3 * math.cos(a)), roll(-1.5 * math.sin(a)), pitch(-9 - 1.5 * math.cos(2 * a - 1.4)))
        s.schild(p, V(.26, .27, 1.09) + V(.012 * math.cos(a), 0, .010 * math.cos(2 * a - 1.2)), 0, -22 - 9 * math.cos(a) * .8); c = math.cos(a); s.hold(p, 'R', V(.05 + .085 * c, -.375, 1.0 + .012 * math.cos(2 * a - 1)), yaw(4) @ pitch(-16 - 8 * c), (-1, -.5, 0))
        p.turn('capeA', pitch(-2 + 3 * math.cos(2 * a - 1))); p.turn('capeB', pitch(2 + 6 * math.sin(2 * a - .6)), roll(3 * math.sin(a))); p.turn('skirtF', pitch(-9 * abs(math.cos(a)) - 3)); p.turn('skirtB', pitch(9 * abs(math.cos(a)) + 4)); A, B_ = f(t), f(t + .5); s.fuss(p, (A[0], -.115, *A[2:]), (B_[0], .115, *B_[2:]))
    def schritt(s, t):                                       # vorderer Fuss tritt in den Schlag hinein und wird danach zurueckgehoben
        vor = lambda a, b: float(ease((t - a) / (b - a))); x = .13 + .15 * vor(.27, .43) - .15 * vor(.76, .97); z = .055 * math.sin(math.pi * min(1, max(0, (t - .27) / .16))) + .045 * math.sin(math.pi * min(1, max(0, (t - .76) / .21)))
        return (x, .02, z, 0), (-.17, -.03, 0, float(keys(t, (0, 9), (.28, 3), (.45, 19), (.72, 19), (1, 9))))
    def attack(s, p, t, zwei=False):
        k = lambda *kv: keys(t, *kv); aus, hit, nach = .30, .45, .60
        p.shift('hips', x=k((0, 0), (aus, -.055), (hit, .125), (nach + .1, .12), (1, 0)), z=-.085 - k((0, 0), (aus, -.02), (hit, .055), (nach, .065), (1, 0))); l, r = s.schritt(t)
        if zwei:   # breiter Hieb von rechts nach links, Schild oeffnet sich
            p.turn('hips', yaw(k((0, -10), (aus, -30), (hit, 12), (nach, 22), (1, -10)))); p.turn('spine', pitch(k((0, 8), (aus, 5), (hit, 15), (nach, 15), (1, 8)))); p.turn('chest', yaw(k((0, -8), (aus, -36), (hit, 16), (nach, 32), (1, -8))), pitch(3)); p.turn('head', yaw(k((0, 17), (aus, 58), (hit, -22), (nach, -40), (1, 17))), pitch(-8))
            at = k((0, s.SWT), (aus, (-.08, -.56, 1.30)), (hit, (.40, -.27, 1.20)), (nach, (.40, .02, 1.12)), (1, s.SWT)); R = yaw(k((0, 12), (aus, -62), (hit, 2), (nach, 50), (1, 12))) @ pitch(k((0, -62), (aus, -58), (hit, -38), (nach, -32), (1, -62)))
            sch = k((0, s.SCH), (aus, (.30, .22, 1.14)), (hit, (.21, .35, 1.12)), (nach, (.20, .36, 1.11)), (1, s.SCH)); s.schild(p, sch, 0, k((0, -24), (aus, -30), (hit, -26), (nach, -38), (1, -24)))
        else:      # schwerer Hieb von oben ueber den Schildrand
            p.turn('hips', yaw(k((0, -10), (aus, -22), (hit, 8), (nach, 10), (1, -10)))); p.turn('spine', pitch(k((0, 8), (aus, -7), (hit, 21), (nach, 25), (1, 8)))); p.turn('chest', yaw(k((0, -8), (aus, -24), (hit, 18), (nach, 20), (1, -8))), pitch(k((0, 3), (aus, -5), (hit, 9), (1, 3)))); p.turn('head', yaw(k((0, 17), (aus, 40), (hit, -20), (1, 17))), pitch(k((0, -9), (aus, 4), (hit, -20), (1, -9))))
            at = k((0, s.SWT), (aus, (-.06, -.40, 1.80)), (hit, (.46, -.22, 1.33)), (nach, (.38, -.16, 1.08)), (1, s.SWT)); R = yaw(k((0, 12), (aus, 4), (hit, 6), (1, 12))) @ pitch(k((0, -62), (aus, -172), (hit, -30), (nach, 8), (1, -62)))
            s.schild(p, k((0, s.SCH), (aus, (.33, .24, 1.17)), (hit, (.24, .32, 1.13)), (nach, (.23, .33, 1.12)), (1, s.SCH)), 0, k((0, -24), (aus, -30), (hit, -36), (nach, -38), (1, -24)))
        s.hold(p, 'R', at, R, (-.6, -1, .1)); p.turn('capeA', pitch(k((0, -7), (aus, -2), (.55, 0 if zwei else -14), (1, -7)))); p.turn('capeB', pitch(k((0, -4), (aus, -8), (.62, 6), (1, -4)))); p.turn('skirtF', pitch(k((0, 0), (hit, -12), (1, 0)))); s.fuss(p, l, r)
    def cast(s, p, t):   # Grabgruss: Schwert senkrecht vor das Gesicht, dann in die Hoehe
        k = lambda *kv: keys(t, *kv); p.shift('hips', z=-.085 + k((0, 0), (.3, -.03), (.5, .045), (.72, .045), (1, 0))); p.turn('hips', yaw(-10)); p.turn('spine', pitch(k((0, 8), (.3, 12), (.5, -4), (.72, -4), (1, 8)))); p.turn('chest', yaw(k((0, -8), (.5, 8), (.72, 8), (1, -8))), pitch(k((0, 3), (.5, -6), (.72, -6), (1, 3)))); p.turn('head', yaw(k((0, 17), (.5, 2), (.72, 2), (1, 17))), pitch(k((0, -9), (.3, 8), (.5, -12), (.72, -12), (1, -9))))
        s.hold(p, 'R', k((0, s.SWT), (.28, (.27, -.16, 1.36)), (.5, (.17, -.30, 1.86)), (.72, (.17, -.30, 1.87)), (1, s.SWT)), yaw(k((0, 12), (.3, 0), (1, 12))) @ pitch(k((0, -62), (.28, -127), (.72, -127), (1, -62))), (-.5, -1, -.2))
        s.schild(p, k((0, s.SCH), (.5, (.14, .42, 1.12)), (.72, (.14, .42, 1.12)), (1, s.SCH)), 0, k((0, -24), (.5, 6), (.72, 6), (1, -24))); p.turn('capeA', pitch(k((0, -7), (.55, 8), (1, -7)))); p.turn('capeB', pitch(k((0, -4), (.62, 10), (1, -4)))); s.fuss(p, (.15, .02, 0, 0), (-.16, -.03, 0, 8))
    def death(s, p, t):   # erst brechen die Knie, dann kippt er nach hinten, Schild und Schwert fallen flach neben ihn. Koerper im Liegen: Brust-x zeigt nach oben
        k = lambda *kv: float(keys(t, *kv)); kn = k((0, 0), (.30, 1), (1, 1)); f = float(ease((t - .24) / .46)) ** 1.7; g = 1 - f; nach = 5 * math.sin(math.pi * min(1, max(0, (t - .70) / .2))); hz = s.rig.head['hips'][2]
        p.shift('hips', x=-.05 * kn - .42 * f, z=-.30 * kn * g - (hz - .225) * f - .03 * g); p.turn('hips', pitch(-84 * f + nach * .5), yaw(9 * f)); p.turn('spine', pitch(12 * kn * g)); p.turn('chest', pitch(14 * kn * g)); p.turn('head', pitch(18 * kn * g + 3 * f - nach), yaw(26 * f))
        C = p.world('chest')[0]
        p.reach('armL', 'foreL', 'handL', p.point('chest', V(*s.SCH) * g + V(-.03, .58, 1.22) * f + V(0, 0, .10 * kn * g)), C @ V(-.4, 1, -.5), C @ misch(yaw(-24), yaw(-37), f)); p.reach('armR', 'foreR', 'handR', p.point('chest', V(*s.SWT) * g + V(-.10, -.62, 1.30) * f), C @ V(-.6 * g, -1, .1), C @ misch(yaw(12) @ pitch(-62), between((.80, -.05, -.60), (.05, -.62, .78)), min(1, f * 1.6)))
        for n, y, x0, x1, w in (('L', 1, .05, .20, -58), ('R', -1, -.06, .36, -76)):       # Fersen bleiben am Boden, Beine strecken sich
            p.reach('thigh' + n, 'shin' + n, 'foot' + n, s.rig.head['foot' + n] + V(x0 * g + x1 * f, y * (.02 + .07 * f), 0) + rollen(w * f), V(1 - .8 * f, y * .3, f), yaw(9 * f + 10 * y * f) @ pitch(w * f))
        p.turn('capeA', pitch(-7 * g - 13 * f)); p.turn('capeB', pitch(-4 * g - 7 * f + 25 * kn * g)); p.turn('skirtF', pitch(4 * f)); p.turn('skirtB', pitch(-10 * f + 25 * kn * g)); st = 4 * f * g; p.shift('capeB', x=.05 * st + .05 * f, z=.54 * st); p.shift('skirtB', z=.16 * st)     # Tuch staucht sich am Boden
def misch(A, B, f):
    """weich von Drehung A nach B"""
    from mathutils import Matrix
    a, b = Matrix(A.tolist()).to_quaternion(), Matrix(B.tolist()).to_quaternion(); return np.array(a.slerp(b, float(f)).to_matrix())
# Wuensche an spiel.py
SPIEL = dict(tris=96000, stufen=(.50, .3125, .0833), teile={'schuppen': dict(stueck=44), 'huefte': dict(stueck=36), 'aermelL': dict(stueck=40), 'aermelR': dict(stueck=40), 'unterkleid': dict(keep=.3), 'schildholz': dict(keep=.8)})
