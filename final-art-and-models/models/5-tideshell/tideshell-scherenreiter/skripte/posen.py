"""python posen.py in.glb out.png LODname scale (T) (d) clip share : one moment of a movement"""
import bpy,sys,math; from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=sys.argv[1]); s=bpy.context.scene
for o in list(bpy.data.objects):
    if o.type=='MESH' and o.name!=sys.argv[3]: o.hide_render=True
for o in bpy.data.objects:
    if o.type=='ARMATURE':
        ac=next(a for a in bpy.data.actions if a.name.split('_')[0]==sys.argv[7]); o.animation_data_create(); [o.animation_data.nla_tracks.remove(t) for t in list(o.animation_data.nla_tracks)]; o.animation_data.action=ac
        if hasattr(ac,'slots') and ac.slots: o.animation_data.action_slot=ac.slots[0]
        f0,f1=ac.frame_range; f=f0+(f1-f0)*float(sys.argv[8]); s.frame_set(int(f))
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.7,.75,.8,1)
l=bpy.data.lights.new('l','SUN'); l.energy=3; o=bpy.data.objects.new('l',l); s.collection.objects.link(o); o.rotation_euler=(.6,.5,0)
c=bpy.data.objects.new('c',bpy.data.cameras.new('c')); s.collection.objects.link(c); s.camera=c; c.data.type='ORTHO'; c.data.ortho_scale=float(sys.argv[4]) if len(sys.argv)>4 else 2.2; T=Vector((1.55,-1.6,1.25)) if len(sys.argv)<6 else Vector(eval(sys.argv[5])); d=Vector((-.2,-.85,.75)).normalized() if len(sys.argv)<7 else Vector(eval(sys.argv[6])).normalized(); c.location=T+d*9; c.rotation_euler=d.to_track_quat('Z','Y').to_euler()
s.render.engine='CYCLES'; s.cycles.samples=16; s.cycles.use_denoising=True; s.render.resolution_x=s.render.resolution_y=800; s.render.filepath=sys.argv[2]; bpy.ops.render.render(write_still=True)
