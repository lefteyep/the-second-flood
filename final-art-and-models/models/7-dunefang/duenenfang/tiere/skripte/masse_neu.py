"""measurements of the real bodies for the movement engine (metres) -> ../anim/masse.py"""
import importlib, numpy as np, kopf
from bau import *
out = {}
for n, k in (('hyaene', 'hyena'), ('wolf', 'wolf')):
    A = importlib.import_module(n); d = {}
    for j, (u, v) in A.MASS.items(): p = A.S([[u, v, 0]])[0]; d[j] = (round(float(p[0]), 3), round(float(p[2]), 3))
    d.update({a: (round(float(b), 3)) for a, b in A.LATERAL.items()}); H = kopf.HeadFrame(A.S, **A.HEAD); g = lambda p: tuple(round(float(x), 3) for x in H([p])[0]); e = g((-10, 26, 24) if n == 'wolf' else (-14, 38, 28))
    d['over'] = dict(jaw=g(H.h), mouth=g((100, 0, -22)), earL=e, earR=(e[0], -e[1], e[2]), flapL=(d['spine'][0]+.1, d['girth']*.75, d['spine'][1]+.05), flapR=(d['spine'][0]+.1, -d['girth']*.75, d['spine'][1]+.05)); nz = g((108, 0, -5)); d['nose'] = (nz[0], nz[2]); out[k] = d; print(k, d['over'], d['nose'])
s = open('../anim/masse_alt.py').read()+'\n# measured on the built bodies (modelle/duenenfang/tiere), they replace the plan above\nSPECIES.update('+',\n '.join(f'{k}={v!r}' for k, v in out.items())+')\n'; open('../anim/masse.py', 'w').write(s)
