"""python yglb.py out.glb triangles [q=.3] [head] : rough skinned GLB with point colours (for movements and for fitting the braid).
glTF: metres, Y up, faces +Z, 32 flat joints b0..b31 with their pivot at the joint, no clips."""
import sys, struct, json, numpy as np, bpy, yrsa, yrig, egame, kit
out, tris = sys.argv[1], int(sys.argv[2]); q = float(sys.argv[3]); P = yrsa.make(q, hands='game', head='head' in sys.argv); bpy.ops.wm.read_factory_settings(use_empty=True)
C = np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0.]]); KEEP = {'rivets': 3., 'lining': .3, 'under': .3, 'hand': 3., 'sole': .5, 'cloak': 1., 'boot': 1.6}
ar = []; 
for p in P: f = p.f; v = p.v; ar.append(np.linalg.norm(np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]]), axis=1).sum()*(.5 if f.shape[1] == 3 else 1)*KEEP.get(p.name, 1.))
tot = sum(ar); V = []; F = []; COL = []; W = []; N = []; n = 0
for p, a in zip(P, ar):
    o = egame.obj('x', egame.mesh('x', p.v, p.f, {'C': np.c_[p.col*(1-p.team[:, None])+p.team[:, None]*p.col, p.team]})); have = kit._tris(o); want = max(60, tris*a/tot)
    if have > want: m = o.modifiers.new('d', 'DECIMATE'); m.ratio = want/have; m.use_collapse_triangulate = True; kit._active(o); bpy.ops.object.modifier_apply(modifier='d')
    me = o.data; me.validate(); me.calc_loop_triangles(); v = np.empty(len(me.vertices)*3, 'f'); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); t = np.empty(len(me.loop_triangles)*3, 'i'); me.loop_triangles.foreach_get('vertices', t); t = t.reshape(-1, 3); c = np.empty(len(v)*4, 'f'); me.attributes['C'].data.foreach_get('color', c); r = p.copy(v.astype(float)); r.f = t; r.team = 0*v[:, 0]
    V.append(v); F.append(t+n); COL.append(c.reshape(-1, 4)); W.append(yrig.weights(r)); N.append(r.normals()); n += len(v); bpy.data.objects.remove(o)
V, F, COL, W, N = map(np.concatenate, (V, F, COL, W, N)); assert np.isfinite(V).all() and (W > 0).sum(1).max() <= 3
J = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, J, 1); J = np.where(w > 0, J, 0); H = np.array([yrig.R0.head[b] for b in yrig.R0.names])@C.T; bin_ = bytearray(); views = []; acc = []
def ac(a, ty, ct, tg=None, mm=False):
    while len(bin_) % 4: bin_.append(0)
    views.append({'buffer': 0, 'byteOffset': len(bin_), 'byteLength': a.nbytes, **({'target': tg} if tg else {})}); bin_.extend(a.tobytes()); acc.append({'bufferView': len(views)-1, 'componentType': ct, 'count': len(a), 'type': ty, **({'min': a.min(0).tolist(), 'max': a.max(0).tolist()} if mm else {})}); return len(acc)-1
at = {'POSITION': ac((V@C.T).astype('<f4'), 'VEC3', 5126, 34962, True), 'NORMAL': ac((N@C.T).astype('<f4'), 'VEC3', 5126, 34962), 'COLOR_0': ac(np.c_[COL[:, :3], 0*COL[:, :1]+1].clip(0, 1).astype('<f4'), 'VEC4', 5126, 34962), 'JOINTS_0': ac(J.astype('u1'), 'VEC4', 5121, 34962), 'WEIGHTS_0': ac(w.astype('<f4'), 'VEC4', 5126, 34962)}
ix = ac(F.astype('<u4').ravel(), 'SCALAR', 5125, 34963); I = np.tile(np.eye(4), (32, 1, 1)); I[:, :3, 3] = -H; ib = ac(I.transpose(0, 2, 1).reshape(32, 16).astype('<f4'), 'MAT4', 5126)
nodes = [{'name': f'b{i}', 'translation': H[i].tolist(), 'extras': {'joint': yrig.R0.names[i], 'parent': yrig.R0.parent[yrig.R0.names[i]]}} for i in range(32)]+[{'name': 'Yrsa', 'mesh': 0, 'skin': 0}, {'name': 'Yrsa_Skeleton', 'children': list(range(32))}]
while len(bin_) % 4: bin_.append(0)
js = {'asset': {'version': '2.0', 'generator': 'yglb'}, 'scene': 0, 'scenes': [{'nodes': [33, 32]}], 'nodes': nodes, 'meshes': [{'name': 'Yrsa', 'primitives': [{'attributes': at, 'indices': ix, 'material': 0}]}], 'skins': [{'joints': list(range(32)), 'inverseBindMatrices': ib, 'skeleton': 33}], 'materials': [{'name': 'Yrsa', 'doubleSided': True, 'pbrMetallicRoughness': {'metallicFactor': .2, 'roughnessFactor': .7}}], 'accessors': acc, 'bufferViews': views, 'buffers': [{'byteLength': len(bin_)}]}
j = json.dumps(js, separators=(',', ':')).encode(); j += b' '*(-len(j) % 4); open(out, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28+len(j)+len(bin_))+struct.pack('<II', len(j), 0x4E4F534A)+j+struct.pack('<II', len(bin_), 0x004E4942)+bin_)
json.dump({b: dict(index=i, parent=yrig.R0.parent[b], pivot_figure_m=np.round(yrig.R0.head[b], 4).tolist()) for i, b in enumerate(yrig.R0.names)}, open(out[:-4]+'-gelenke.json', 'w'), indent=1); print('points', len(V), 'triangles', len(F), 'MB', round(len(bin_)/1e6, 1), 'height', np.ptp(V[:, 2]))
