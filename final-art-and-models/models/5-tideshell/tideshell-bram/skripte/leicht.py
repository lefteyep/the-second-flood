"""leicht.py Name HE_Name [Stufe] : eine Stufe der Spieldatei als npz fuer haltung.py (STUFE=leicht)"""
import sys, json, struct, numpy as np
n, he = sys.argv[1:3]; s = int(sys.argv[3]) if len(sys.argv) > 3 else 0; b = open(f'/root/w/s/aus/{he}-roh.glb', 'rb').read(); l = struct.unpack('<I', b[12:16])[0]; g = json.loads(b[20:20+l]); o = 28+l
def acc(i): a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; k = dict(VEC3=3, VEC2=2, VEC4=4, SCALAR=1)[a['type']]; t = {5126: '<f4', 5121: 'u1', 5125: '<u4'}[a['componentType']]; return np.frombuffer(b, t, a['count']*k, o+v['byteOffset']).reshape(-1, k)
p = g['meshes'][s]['primitives'][0]; q = p['attributes']; C = np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0.]]); J, w = acc(q['JOINTS_0']), acc(q['WEIGHTS_0'])/255.; W = np.zeros((len(J), len(g['skins'][0]['joints'])), 'f4')
for k in range(3): np.add.at(W, (np.arange(len(J)), J[:, k]), w[:, k])
np.savez(f'/root/w/s/aus/{n}_leicht.npz', P=acc(q['POSITION'])@C, N=acc(q['NORMAL'])@C, U=acc(q['TEXCOORD_0']), F=acc(p['indices']).reshape(-1, 3).astype(int), W=W); print(n, len(W))
