"""plain test body for the crossbowman -> doll.glb"""
from xmotion import *; import struct
NAMES = NAMES27; HEAD = HEAD27; I = NAMES.index; H = lambda n: HEAD[I(n)] if n in NAMES else V(-.013, 0, 1.56); NB = 27; X, Y, Z = np.eye(3); import re
_s = open(D + '/../tier/doll.py').read(); g = globals(); i = _s.index('def tube'); exec(_s[i:_s.index('def build')], g); exec(_s[_s.index('def glb'):_s.index("if __name__")], g)
bone, cloth, steel, dark, wood = (.55, .38, .28), (.05, .10, .32), (.17, .12, .08), (.14, .10, .07), (.24, .14, .07)
_u = open(D + '/../un/doll.py').read().replace("'neck')", "'head')").replace('from umotion import *', ''); a = _u.index('P_ = []'); exec(_u[a:_u.index('def sword')], g); b_ = _u.index('\ndef build(b=None)'); exec(_u[b_:_u.index('\n', _u.index('return', b_))], g)
man(1.05); hd = H('head'); add([hd + V(-.07, 0, .02), hd + V(-.05, 0, .14), hd + V(-.03, 0, .22), hd + V(-.02, 0, .25)], [(.12, .11), (.13, .13), (.09, .10), (.02, .02)], 'head', cloth, 14); add([V(-.02, 0, 1.36), V(-.02, 0, 1.52), V(-.02, 0, 1.62)], [(.29, .19), (.24, .17), (.10, .11)], 'chest', cloth, 14)
add([QUIV - V(.0, 0, .36), QUIV], [(.045, .045), (.05, .05)], 'hips', wood)
w = lambda x, y=0, z=0: G0 + M0 @ V(x, y, z); d, s, u = M0.T; iron = (.35, .35, .37)
add([w(-.321, 0, -.02), w(-.15, 0, -.02), w(-.05, 0, .01), w(.351, 0, .02)], [(.022, .035), (.022, .03), (.02, .028), (.022, .026)], 'itemR', wood); add([w(0, 0, -.06), w(0, 0, 0)], [.012, .016], 'itemR', iron); [add([w(.36, y, .02), w(.596, y * 1.2, .02)], [.007, .007], 'itemR', iron, 6) for y in (.04, -.04)]; add([w(.596, .05, .02), w(.596, -.05, .02)], [.008, .008], 'itemR', iron, 6)
for j, y in (('limbL', 1), ('limbR', -1)): add([w(.351, y * .03, .03), w(.34, y * .18, .03), w(.27, y * .30, .03)], [(.014, .02), (.012, .017), (.008, .01)], j, iron, 8)
S = W_['string']; [add([w(.27, y * .30, .03), G0 + M0 @ (S * .5 + V(.27, y * .30, .03) * .5), P['string']], [.005] * 3, [j, 'string', 'string'], (.6, .52, .38), 6) for j, y in (('limbL', 1), ('limbR', -1))]
add([P['tail'], P['tip']], [.008, .008], 'itemL', (.5, .38, .2), 6); add([P['tip'] - (P['tip'] - P['tail']) * .1, P['tip'] + (P['tip'] - P['tail']) * .05], [.014, .002], 'itemL', iron, 6); add([P['tail'], P['tail'] + (P['tip'] - P['tail']) * .25], [(.02, .004), (.02, .004)], 'itemL', (.8, .8, .75), 6)
class B_: H = HEAD27
glb(B_, D + '/doll.glb')
