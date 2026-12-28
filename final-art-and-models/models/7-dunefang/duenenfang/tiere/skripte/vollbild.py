import sys, bpy, numpy as np; import szene as z
from mathutils import Vector
n=sys.argv[1]; z.reset((900,650),12); bpy.ops.import_scene.gltf(filepath=f'aus/{n}_voll.glb')
for o in bpy.data.objects:
    if o.type=='ARMATURE': o.hide_render=True
    if o.type=='MESH' and not o.name.startswith('LOD'): o.hide_render=True
me=[o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('LOD')][0]; print(n,len(me.data.polygons))
P=np.array([me.matrix_world@v.co for v in list(me.data.vertices)[::50]]); c=(P.min(0)+P.max(0))/2; r=np.ptp(P,axis=0).max(); z.light(); 
d=np.array([.55,.95,.45]) if np.ptp(P[:,0])>np.ptp(P[:,1]) else np.array([.95,-.55,.45]); z.cam(c,c+d*20,r*1.12); z.render(f'/tmp/voll_{n}.png')
