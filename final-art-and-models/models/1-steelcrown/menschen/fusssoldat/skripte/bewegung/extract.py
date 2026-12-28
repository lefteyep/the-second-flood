import bpy,sys,numpy as np
from mathutils import Matrix
f,out=sys.argv[1:3]; want=sys.argv[3].split(',')
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f)
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
for o in list(bpy.data.objects):
    if o.type=='MESH': bpy.data.objects.remove(o)
sc=bpy.context.scene; names=[b.name for b in arm.data.bones if not b.name.startswith('ring') and 'leaf' not in b.name and not b.name.startswith('thumb')]
D={'names':names,'rest':np.array([np.array(arm.matrix_world@arm.data.bones[n].matrix_local) for n in names])}
for w in want:
    a=[x for x in bpy.data.actions if x.name.endswith('|'+w)][0]; arm.animation_data.action=a
    if hasattr(arm.animation_data,'action_slot') and a.slots: arm.animation_data.action_slot=a.slots[0]
    s,e=map(int,a.frame_range); fr=[]
    for i in range(s,e+1): sc.frame_set(i); fr.append([np.array(arm.matrix_world@arm.pose.bones[n].matrix) for n in names])
    D[w]=np.array(fr)
np.savez(out,**D); print(out,{k:v.shape for k,v in D.items() if k!='names'})
