# Gemeinsame Kartenmasse (aus game/js/shared/map.js gelesen), Kantenlinie, Platzierung
import numpy as np, subprocess, json
MAPJS = json.loads(subprocess.check_output(['node', '--input-type=module', '-e', "import * as m from '/root/fw/game/js/shared/map.js'; console.log(JSON.stringify({M:m.MAP,O:m.OBSTACLES}))"]))
OBST = MAPJS['O']; M = MAPJS['M']
assert (M['half'], M['canyonOuter'], M['discRadius'], M['armHalfWidth'], M['armOuter'], M['sideRoad']) == (80, 45, 16, 6, 46, 72), 'Karte geaendert: Masse pruefen'
def heightAt(x, z):
    P = M['plateau']; dx = np.abs(x) - P['c']; dz = np.abs(z) - P['c']; d = np.where((dx > 0) & (dz > 0), 0, np.hypot(dx, dz)); t = np.clip(1 - (d - P['r']) / P['ramp'], 0, 1); return P['h'] * t * t * (3 - 2 * t)
class V1:   # periodisches 1D-Rauschen
    def __init__(s, seed, n): s.v = np.random.default_rng(seed).uniform(-1, 1, n); s.n = n
    def __call__(s, t): t = np.asarray(t) * s.n; i = np.floor(t).astype(int); f = t - i; f = f * f * (3 - 2 * f); return s.v[i % s.n] * (1 - f) + s.v[(i + 1) % s.n] * f
_w1, _w2, _w3 = V1(1, 40), V1(2, 130), V1(4, 330)
def edge(p):
    """p in 0..1 rund um die Insel -> Punkt der Aussenkante"""
    p = np.asarray(p, float) % 1; q = p * 4; s = np.floor(q).astype(int) % 4; f = (q - np.floor(q)) * 2 - 1   # -1..1 entlang einer Seite
    h = 82.3 + _w1(p) * 1.0 + _w2(p) * .55 + _w3(p) * .2 + 1.6 * np.clip((np.abs(f) - .62) / .2, 0, 1); a = f * h; r = 9.0; b = h.copy(); ex = np.abs(a) - (h - r); k = ex > 0; ang = np.clip(ex / r, 0, 1) * np.pi / 4
    a = np.where(k, np.sign(a) * (h - r + r * np.sin(ang) ), a); b = np.where(k, h - r + r * np.cos(ang), b)
    x = np.select([s == 0, s == 1, s == 2, s == 3], [a, b, -a, -b]); z = np.select([s == 0, s == 1, s == 2, s == 3], [-b, a, b, -a]); return x, z
def seg_dist(x, z, ax, az, bx, bz):
    ux, uz = bx - ax, bz - az; t = np.clip(((x - ax) * ux + (z - az) * uz) / (ux * ux + uz * uz), 0, 1); return np.hypot(x - ax - t * ux, z - az - t * uz)
