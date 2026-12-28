"""dev.py ref.glb|- file.glb : distance from the points of the finest level to every coarser level (mm)"""
import sys,bpy,numpy as np
from mathutils.bvhtree import BVHTree
bpy.ops.wm.read_factory_settings(use_empty=True)
def load(f):
    o0=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f); r=[]
    for o in set(bpy.data.objects)-o0:
        if o.type=='MESH' and len(o.vertex_groups):
            m=o.data; v=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',v); m.calc_loop_triangles(); t=np.empty(len(m.loop_triangles)*3,'i'); m.loop_triangles.foreach_get('vertices',t); r.append((v.reshape(-1,3),t.reshape(-1,3)))
    return sorted(r,key=lambda x:-len(x[1]))
L=load(sys.argv[2]); R=load(sys.argv[1])[0] if sys.argv[1]!='-' else L[0]; rg=np.random.default_rng(1); q=R[0][rg.choice(len(R[0]),min(40000,len(R[0])),False)]
for v,t in L:
    b=BVHTree.FromPolygons(v.tolist(),t.tolist()); d=np.array([b.find_nearest(p)[3] for p in q.tolist()])*1000; print('DEV',len(t),*[round(float(np.quantile(d,k)),2) for k in (.5,.9,.99,.999,1)],flush=True)
