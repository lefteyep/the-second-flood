"""Gelenke der beiden Heldinnen/Helden: Meter, Z oben, Blick +X, links +Y. Zahlen in Bildpunkten des jeweiligen Blatts (quer, vor, Höhe im Bild)."""
import json, sys, os, numpy as np
ORDER = ['root', 'hips', 'spine', 'chest', 'head', 'jaw', 'capeA', 'capeB', 'skirtF', 'skirtB', 'armL', 'foreL', 'handL', 'itemL', 'thighL', 'shinL', 'footL', 'armR', 'foreR', 'handR', 'itemR', 'thighR', 'shinR', 'footR', 'neck']
MS, YS = .0027, 720.; MT_, YT = .00287, 717.
def bau(m, y0, Z, seit, extra):
    P = lambda l, f, y: np.array([f*m, l*m, (y0-y)*m]); H = {'root': (-1, np.zeros(3))}
    for b, p, q in Z: H[b] = (p, P(*q))
    for n, s in (('L', 1), ('R', -1)):
        for b, p, q in seit: H[b+n] = (p+(n if p[:4] in ('arm', 'fore', 'hand', 'thig', 'shin', 'cape', 'rF', 'rS', 'rB') else ''), P(q[0]*s, q[1], q[2]))
    for b, p, q in extra: H[b] = (p, P(*q))
    return H
def sunnive():
    return bau(MS, YS, [('hips', 'root', (0, 2, 335)), ('spine', 'hips', (0, 6, 292)), ('chest', 'spine', (0, 4, 240)), ('neck', 'chest', (0, -2, 140)), ('head', 'neck', (0, 2, 108)), ('jaw', 'head', (0, 14, 92)), ('capeA', 'chest', (0, -34, 150)), ('capeB', 'capeA', (0, -62, 330)), ('skirtF', 'hips', (0, 26, 300)), ('skirtB', 'hips', (0, -26, 300))],
        [('arm', 'chest', (62, -14, 154)), ('fore', 'arm', (107, -4, 268)), ('hand', 'fore', (142, 20, 356)), ('item', 'hand', (146, 28, 381)), ('thigh', 'hips', (30, 0, 352)), ('shin', 'thigh', (46, 6, 505)), ('foot', 'shin', (54, -4, 680))],
        [('capeSL', 'chest', (44, -28, 150)), ('capeTL', 'capeSL', (66, -58, 390)), ('capeSR', 'chest', (-44, -28, 150)), ('capeTR', 'capeSR', (-66, -58, 390)), ('hood', 'neck', (0, -8, 122)), ('braid1', 'head', (-26, 8, 104)), ('braid2', 'braid1', (-42, 48, 176)), ('braid3', 'braid2', (-43, 60, 226)), ('string', 'itemL', (146, -57, 381)), ('limbT', 'itemL', (146, 28, 330)), ('limbB', 'itemL', (146, 28, 432))])
def thessar():
    k = np.radians([35, 92])
    return bau(MT_, YT, [('hips', 'root', (0, 2, 330)), ('spine', 'hips', (0, 6, 285)), ('chest', 'spine', (0, 4, 235)), ('neck', 'chest', (0, -4, 120)), ('head', 'neck', (0, 6, 84)), ('jaw', 'head', (0, 20, 70)), ('capeA', 'chest', (0, -48, 135)), ('capeB', 'capeA', (0, -72, 350)), ('skirtF', 'hips', (0, 48, 300)), ('skirtB', 'hips', (0, -40, 300))],
        [('arm', 'chest', (80, -14, 150)), ('fore', 'arm', (134, -14, 258)), ('hand', 'fore', (170, 6, 338)), ('item', 'hand', (174, 12, 364)), ('thigh', 'hips', (36, 2, 345)), ('shin', 'thigh', (60, 14, 480)), ('foot', 'shin', (76, -4, 678))],
        [(b+s, p+(s if p != 'hips' else ''), (q[0]*g, q[1], q[2])) for s, g in (('L', 1), ('R', -1)) for b, p, q in (('rF', 'hips', (36, 46, 292)), ('uF', 'rF', (62, 62, 450)), ('rS', 'hips', (62, 6, 292)), ('uS', 'rS', (112, 10, 450)))]+
        [(b+s, p, (q[0]*g, q[1], q[2])) for s, g in (('L', 1), ('R', -1)) for b, p, q in (('capeS'+'', 'chest', (62, -36, 140)), ('capeT', 'capeS'+s, (112, -52, 370)))]+[('hair1', 'head', (0, -36, 90)), ('hair2', 'hair1', (0, -66, 170)), ('beard', 'jaw', (0, 34, 88))])
def namen(H): return ORDER+[k for k in H if k not in ORDER]
if __name__ == '__main__':
    for n, H, z in (('sunnive', sunnive(), dict(bow=dict(joint='itemL', grip='head of itemL, limbs along +Z/-Z in build pose, string behind (-X)', length=1.57, tip_up=.785, string_back=.23, string_joint='middle of the undrawn string, move it back to the draw hand'), arrow=dict(joint='itemR', nock='head of itemR, point along +X in build pose', length=.86), quiver='rigid on hips, left side, arrow ends at about y=+.16..+.22, x=-.05..-.2, z=1.33', hero='HE_Huntress')), ('thessar', thessar(), dict(hammer=dict(joint='itemR', grip='head of itemR', length=1.62, head_above_grip=1.05, butt_below_grip=.57, head_size='.52 long, .26 high'), hero='HE_Warden'))):
        N = namen(H); assert len(N) == len(H); json.dump(dict(**z, names=N, parent=[-1 if H[k][0] == -1 else N.index(H[k][0]) for k in N], heads=[[round(float(v), 4) for v in H[k][1]] for k in N]), open(os.path.dirname(os.path.abspath(__file__))+f'/fig_{n}.json', 'w'), indent=0); print(n, len(N), N[24:])
