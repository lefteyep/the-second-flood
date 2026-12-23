"""kit.preview: pictures of a baked Character: fast numpy views, Cycles beauty sheet, animation sheet, game camera."""
import numpy as np, os
from PIL import Image
from scipy import ndimage
from .core import *
from . import splat, view

def _tex(img, uv): W = img.shape[0]; return np.stack([ndimage.map_coordinates(img[..., k], [uv[:, 1] * W - .5, uv[:, 0] * W - .5], order=1, mode='nearest') for k in range(img.shape[2])], 1)
def tint(base, team): t = np.array([int(team[i:i + 2], 16) / 255 for i in (1, 3, 5)]) if isinstance(team, str) else np.asarray(team); a = base[:, 3:4]; return base[:, :3] * (1 - a) + base[:, :3] * a * (t * 1.0) * 1.12
def points(c, step=.004, team=None, V=None, lod=0, box=None):
    "texture mapped, normal mapped point cloud of the low poly (V = posed vertices)"
    m, CN = (c.lo, c.CN) if lod == 0 else c.lod1[:2]; V0 = m.V; V = V0 if V is None else V; a = V[m.F]; ar = .5 * np.linalg.norm(np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]), axis=1); n = np.maximum(np.ceil(ar / step ** 2 * 2.4).astype(int), 1); near = np.ones(len(n), bool) if box is None else np.linalg.norm(a.mean(1) - box[0], axis=1) < box[1]; n = np.where(near, n, np.maximum((ar / .008 ** 2).astype(int), 1)); i = np.repeat(np.arange(len(n)), n); g = np.random.default_rng(1); r = g.random((len(i), 2)); f = r.sum(1) > 1; r[f] = 1 - r[f]; w = np.stack([1 - r.sum(1), r[:, 0], r[:, 1]], 1)
    uv = np.einsum('ij,ijk->ik', w, m.UV[i]); P = np.einsum('ij,ijk->ik', w, a[i])
    if V is V0: C = CN
    else:       # rotate bind normals with the face frames
        def fr(a): x = unit(a[:, 1] - a[:, 0]); z = unit(np.cross(x, a[:, 2] - a[:, 0])); return np.stack([x, np.cross(z, x), z], 2)
        R = np.einsum('ijk,ilk->ijl', fr(a), fr(V0[m.F])); C = np.einsum('ijk,ilk->ilj', R, CN)
    N = unit(np.einsum('ij,ijk->ik', w, C[i])); e1, e2 = (a[:, 1] - a[:, 0])[i], (a[:, 2] - a[:, 0])[i]; s1, s2 = (m.UV[:, 1] - m.UV[:, 0])[i], (m.UV[:, 2] - m.UV[:, 0])[i]; q0, q1 = np.cross(e2, N), np.cross(N, e1); T = q0 * s1[:, :1] + q1 * s2[:, :1]; B = q0 * s1[:, 1:] + q1 * s2[:, 1:]; k = 1 / np.sqrt(np.maximum(np.maximum((T * T).sum(1), (B * B).sum(1)), 1e-30))[:, None]; t = _tex(c.img['normal'], uv); N = unit(T * k * t[:, :1] + B * k * t[:, 1:2] + N * t[:, 2:]); b = _tex(c.img['base'], uv); o = _tex(c.img['orm'], uv)
    col = tint(b, team or c.team) * (.35 + .65 * o[:, :1]); return dict(P=P, N=N, C=np.clip(col, 0, 1), R=o[:, 1], M=o[:, 2])
def quick(c, path, yaws=(0, 35, 90, 180), team=None, height=None, zoom=None, res=(430, 760), raw=False):
    "about 3 s: views of the baked low poly.  zoom=(target xyz, height) for a close-up"
    H = height or c.H * 1.2; t, H = zoom if zoom else ((0, 0, H * .46), H); p = points(c, H / res[1] / 1.5, team, box=(np.asarray(t), H * .75) if zoom else None); im = np.concatenate([splat.shot(p, t, y, -6, H, res) for y in yaws], 1); splat.save(im, path)
def game(c, path=None, Vs=None, team=None, px=90, n=1):
    "the figure as the game camera sees it (pitch -56): px tall"
    H = c.H * 1.35; p = points(c, .006, team, Vs); res = (int(px * 2.0), int(px * 1.75)); k = H / px * res[1]
    im = [splat.shot(p, (0, 0, c.H * .45), y, -56, k / 1.0, res, ss=3, bg=.17) for y in (0, 45, 90, 135, 180, 225, 270, 315)]; im = np.concatenate(im, 1)
    if path: splat.save(np.repeat(np.repeat(im, 1, 0), 1, 1), path)
    return im

def frames(c, path, names=None, n=7, yaw=35, team=None, res=(230, 270), pitch=-8, scale=1.75):
    "contact sheet: one row per clip, n frames; quick (numpy)"
    from .anim import skin
    rows = []
    for cn in names or c.clips:
        cl = c.clips[cn]; T = len(cl.Q) - 1; r = []
        for i in range(n):
            f = int(round(T * i / (n - (1 if cn in ('attack', 'death', 'cast', 'ult') else 0)))) if cn != 'attack' else [0, int(.2 * T), int(.3 * T), int(.4 * T), int(.5 * T), int(.66 * T), int(.85 * T)][i % 7]
            H = c.H * scale; p = points(c, H / res[1] / 1.5, team, skin(c, cl, f)); r.append(splat.shot(p, (0, 0, H * .36), yaw, pitch, H, res, ss=2))
        rows.append(np.concatenate(r, 1))
    splat.save(np.concatenate(rows, 0), path)
