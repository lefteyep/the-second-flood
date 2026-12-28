"""Fertigen Silentwing-Krieger in Wachhaltung als Blender-Datei ablegen (Massstab fuer Vergleichsbilder)"""
import bpy, sys
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath='/mnt/project-files/footmen/modelle/elfen/krieger/voll/EL_BarkGuard-voll.glb')
rig = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
print([a.name for a in bpy.data.actions])
a = [a for a in bpy.data.actions if a.name.startswith('idle')][0]; rig.animation_data_create()
for t in list(rig.animation_data.nla_tracks): rig.animation_data.nla_tracks.remove(t)
rig.animation_data.action = a
if hasattr(rig.animation_data, 'action_slot') and a.slots: rig.animation_data.action_slot = a.slots[0]
bpy.context.scene.frame_set(1); dg = bpy.context.evaluated_depsgraph_get()
k = max((o for o in bpy.data.objects if o.type == 'MESH'), key=lambda o: len(o.data.polygons)); e = k.evaluated_get(dg)
me = bpy.data.meshes.new_from_object(e, depsgraph=dg); me.transform(k.matrix_world); me.name = 'wache'
o = bpy.data.objects.new('wache', me)
import numpy as np
v = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); print(len(me.polygons), v.min(0), v.max(0))
bpy.data.libraries.write('/root/h/out/wache.blend', {o}, fake_user=True)
