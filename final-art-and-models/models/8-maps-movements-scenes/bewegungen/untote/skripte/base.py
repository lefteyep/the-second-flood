"""pieces that every upright Undead can use: steps of any speed, knocks, coming home"""
from umotion import *
def go(base, n, v, duty, lift, x0, dy, yw, ph=(0, .5), **k):
    T = (n - 1) / FPS; p, w = gait(base, n, v * duty * T / 2, duty, lift, x0, ph, dy, yw, **k); return p, w, np.arange(n) / (n - 1) * 2 * np.pi
def jolt(base, n, d, y, pt, r_, hy, f=2.6, z=.3, jaw=16): r = recoil(n, 1., f, z); return turn(shift(hold(base, n), hip=col(d[0] * r, d[1] * r, d[2] * np.abs(r)), hR=col(-.03 * r, -.03 * r, .02 * r), hL=col(-.05 * r, .04 * r, .02 * r), mis=col(jaw * np.abs(r), 0, 0)), hipR=roll(.4 * r_ * r), body=pitch(pt * r) * yaw(y * r) * roll(r_ * r), head=yaw(hy * r) * pitch(-pt * r) * roll(-1.4 * r_ * r))
def guard(base, b, n, k2, d, y, pt): r = recoil(n, 1., 3., .3); k = ramp(n, 0, 2) * (1 - ramp(n, k2, n - 1)); return turn(shift(blend(hold(base, n), hold(b, n), k), hip=col(d * r, 0, -.02 * np.abs(r)), hR=col(-.05 * r, 0, -.02 * r), hL=col(-.06 * r, 0, -.02 * r)), body=pitch(pt * r) * yaw(y * r), head=pitch(-pt * r))
def over(p, **k): return {**p, **{a: (V(*b) if a in POS else b) for a, b in k.items()}}
