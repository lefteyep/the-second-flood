"""Aufruf: python build.py Human_1 [Orc_2 ...] [--preview datei.png] [--fast] [--repaint]
Baut Hochmodell + Spielmodell, backt, malt, schreibt game/assets/buildings/<Name>.glb. Karten liegen in /tmp/fwbake für --repaint."""
import sys, os, pickle, importlib, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../game/assets/buildings')); TMP = '/tmp/fwbake'
def get(name): race, st = name.rsplit('_', 1); return importlib.import_module(race.lower()).BUILD[st]()
if __name__ == '__main__':
    a = sys.argv[1:]; names = [x for x in a if '_' in x and not x.startswith('--') and not x.endswith('.png')]; os.makedirs(TMP, exist_ok=True)
    import bake
    if '--preview' in a:
        As = [get(n) for n in names]; bake.say([(A.name, sum(len(p.hp.F) for p in A.pieces), sum(len(getattr(c, 'auto', 0) and range(c.auto) or c.F) for p in A.pieces for c in p.lp)) for A in As])
        bake.preview(As, a[a.index('--preview') + 1], low='--low' in a, views=[(25, 40), (205, 40)] if '--back' in a else [(25, 40)]); sys.exit()
    for n in names:
        fast = '--fast' in a; ruin = n.endswith('ruin'); tex = 1024 if ruin or fast else 2048; ss = 1 if fast else 2; P = f'{TMP}/{n}{"_f" if fast else ""}.pkl'
        if '--repaint' in a: ch, R_, ppm, ymax, nodes, tex, ss = pickle.load(open(P, 'rb'))
        else:
            A = get(n); ch, R_, ppm = bake.bake(A, tex, ss, 12 if fast else 24); ymax = max(p.hp.V[:, 1].max() for p in A.pieces); nodes = A.nodes
            ch = [(i, type('C', (), dict(V=c.V, N=c.N, UV=c.UV, F=c.F))) for i, c in ch]; ch = [(i, dict(V=c.V, N=c.N, UV=c.UV, F=c.F)) for i, c in ch]
            pickle.dump((ch, {k: v.astype(np.float16) if k in ('ao1', 'ao2') else v for k, v in R_.items()}, ppm, ymax, nodes, tex, ss), open(P, 'wb'), 4)
        maps = bake.compose(R_, ppm, ymax, tex, ss); from types import SimpleNamespace as NS
        bake.write_glb(f'{OUT}/{n}.glb', n, [(i, NS(**c)) for i, c in ch], nodes, maps, tex)
    import flags; flags.index()
