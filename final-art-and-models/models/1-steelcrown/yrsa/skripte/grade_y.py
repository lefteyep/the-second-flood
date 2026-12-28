"""Tuning of the finished colours to the game's light (steel dark and cool enough to read as steel, cloth matt). Targets: medians of the model sheet, a little lighter."""
import numpy as np, ygemalt
from scipy.ndimage import gaussian_filter, map_coordinates
STEEL = ('cuirass', 'gorget', 'plate', 'rivets', 'fauld', 'feather', 'skirt', 'blade', 'guard', 'pommel', 'buckle', 'clasp')
ZIEL = {'cuirass': (108, 101, 95), 'gorget': (108, 101, 95), 'plate': (112, 105, 98), 'fauld': (108, 101, 95), 'feather': (101, 96, 91), 'skirt': (92, 87, 82), 'blade': (122, 118, 113), 'guard': (120, 112, 104), 'pommel': (120, 112, 104), 'clasp': (120, 111, 100), 'boot': (56, 47, 40), 'sole': (50, 42, 36), 'glove': (62, 52, 45), 'hand': (62, 52, 45), 'sleeve': (44, 39, 36), 'trousers': (52, 45, 40), 'belt': (80, 60, 47), 'cloak': (43, 50, 64), 'cloakroll': (43, 50, 64), 'panel': (45, 53, 68)}
lin = lambda c: ygemalt.lin(np.asarray(c, float)/255)
def even(p, amt=.75, cell=.012):
    """takes painted light spots out: broad brightness of the part becomes level, fine paint stays"""
    L = p.col@np.array([.2126, .7152, .0722]); lo = p.v.min(0)-.05; q = (p.v-lo)/cell; n = np.ceil(q.max(0)).astype(int)+5; i = np.rint(q).astype(int); a = np.zeros(n); b = np.zeros(n); np.add.at(a, tuple(i.T), L); np.add.at(b, tuple(i.T), 1.); a, b = gaussian_filter(a, 2.2), gaussian_filter(b, 2.2); s = map_coordinates(a, q.T, order=1)/np.maximum(map_coordinates(b, q.T, order=1), 1e-6); p.col = p.col*((np.median(s)/np.maximum(s, 1e-4))**amt)[:, None]
def grade(P, painted):
    by = {}
    for p in P: by.setdefault(p.name, []).append(p)
    for n, L in by.items():
        if painted and n in ('cuirass', 'gorget', 'fauld'):
            for p in L: even(p)
        if n in ZIEL and painted:
            C = np.concatenate([p.col for p in L]); t = np.concatenate([p.team for p in L]) > .5; b = (C[:, 2] > C[:, 0]*1.25) if t.mean() > .5 else np.ones(len(C), bool); med = np.median(C[b], 0); k = lin(ZIEL[n])/np.maximum(med, 1e-4); print('tone', n, np.round(k, 2))
            for p in L: p.col = p.col*k
    for p in by.get('grip', []):      # bright background caught at the outline of the thin grip
        L = p.col@np.array([.2126, .7152, .0722]); t = lin((58, 46, 38)); m = np.median(L); p.col = np.clip(L/m, .55, 1.5)[:, None]*t
    for p in P:
        if p.name in ('under', 'lining'): p.metal[:] = 0; p.rough[:] = .95; continue
        c = ygemalt.ridge(p); up, dn = np.clip(c, 0, 1), np.clip(-c, 0, 1); a = .95 if painted else 1.
        if p.name in STEEL: p.col = p.col*(1+.22*a*up-.38*a*dn)[:, None]; p.rough = np.clip(.48-.14*up+.26*dn, .32, .95); p.metal[:] = .72 if p.name in ('feather','skirt','blade') else .62; p.metal -= .35*dn
        else: p.col = p.col*(1+.14*a*up-.30*a*dn)[:, None]; p.rough = np.clip(p.rough, .74 if p.team.max() < .5 else .92, 1); p.metal[:] = 0
