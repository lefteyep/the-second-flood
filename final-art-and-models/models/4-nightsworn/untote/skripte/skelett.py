"""Einheitliche Knochenfolge fuer das Browserspiel (modelle/bewegungen/SKELETT.md): 0 bis 23 immer gleich, Zusatzknochen ab 24."""
import numpy as np
STD = 'root hips spine chest head jaw capeA capeB skirtF skirtB armL foreL handL itemL thighL shinL footL armR foreR handR itemR thighR shinR footR'.split()
ELTERN = dict(hips='root', spine='hips', chest='spine', head='neck', jaw='head', capeA='chest', capeB='capeA', skirtF='hips', skirtB='hips', neck='chest', lamp='chest', book='hips',
              chain1='itemL', chain2='chain1', chain3='chain2', **{a + s: b + s for s in 'LR' for a, b in (('fore', 'arm'), ('hand', 'fore'), ('item', 'hand'), ('shin', 'thigh'), ('foot', 'shin'), ('toes', 'foot'), ('claw', 'hand'))},
              **{a + s: b for s in 'LR' for a, b in (('arm', 'chest'), ('thigh', 'hips'))})
ZUSATZ = {'GraveGhoul': ['toesL', 'toesR', 'lamp'], 'Gaoler': ['toesL', 'toesR', 'chain1', 'chain2', 'chain3'], 'Necromancer': ['clawL', 'book'], 'CoffinThrower': ['coffin']}
ALIAS = {'lampe': 'lamp', 'ketteL': 'foreL', 'ketteR': 'foreR', 'kette1': 'chain1', 'kette2': 'chain2', 'kette3': 'chain3'}
TEILKNOCHEN = {'Necromancer': {k: 'book' for k in ('buch', 'buchseiten', 'buchriemen', 'buchbeschlag', 'buchsiegel', 'buchketten')} | {f'{k}{r}': 'chest' for r in ('', '_R') for k in ('sarg', 'sargbeschlag', 'sargschaedel', 'sargdornen', 'sargwachs', 'sargdocht', 'sargflamme', 'sargtraeger')}}
def normal(name, J, extra=None):
    h = {ALIAS.get(b, b): np.asarray(v[1], float) for b, v in J.items() if ALIAS.get(b, b) == b or ALIAS[b] not in J}; k = h['head'][2] / 1.65
    h.setdefault('neck', h['chest'] + (h['head'] - h['chest']) * .68); h.setdefault('jaw', h['head'] + np.array((.05, 0, .05)) * k)
    h.setdefault('capeA', h['chest'] + np.array((-.15, 0, .28)) * k); h.setdefault('capeB', h['capeA'] + np.array((-.12, 0, -.32)) * k); h.setdefault('skirtF', h['hips'] + np.array((.15, 0, .03)) * k); h.setdefault('skirtB', h['hips'] + np.array((-.15, 0, .03)) * k)
    for s in 'LR':
        h.setdefault('item' + s, h['hand' + s] + (h['hand' + s] - h['fore' + s]) * .28); h.setdefault('toes' + s, np.array((h['foot' + s][0] + .165 * k, h['foot' + s][1] * 1.12, 0.)))
        h.setdefault('claw' + s, h['hand' + s] + (h['hand' + s] - h['fore' + s]) * .27)
    h.setdefault('book', h['hips'] + np.array((.05, .25, 0)))
    names = STD + ['neck'] + ZUSATZ.get(name, extra or [])
    E = dict(ELTERN)
    if name == 'CoffinThrower': E.update(itemR='chest', itemL='chest', skirtF='chest', coffin='itemR'); names = STD + ['neck', 'coffin']      # vier Beine: arm/fore/hand sind die Beine des vorderen Traegers
    return {b: (E.get(b), tuple(float(q) for q in h[b])) for b in names}
def mass(fig, P):
    """Teile auf Spielgroesse bringen: MASS im Figurenskript (1 = wie gebaut). JOINTS und H gehoeren mit skaliert, siehe mass_gelenke."""
    k = getattr(fig, 'MASS', 1.)
    return P if k == 1. else [(n, m, b, ((np.asarray(v) * k).astype(np.asarray(v).dtype), f)) for n, m, b, (v, f) in P]
def mass_gelenke(fig, J):
    k = getattr(fig, 'MASS', 1.); return J if k == 1. else {b: (e, tuple(float(q) * k for q in p)) for b, (e, p) in J.items()}
