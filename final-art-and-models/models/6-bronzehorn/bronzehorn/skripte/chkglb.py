import bpy,sys,math
from mathutils import Vector
names=sys.argv[1].split(','); clip=sys.argv[2]; fr=float(sys.argv[3]); bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.fps=30; x=0
for n in names:
    old=set(bpy.data.objects); oa=set(bpy.data.actions); bpy.ops.import_scene.gltf(filepath=f'out/web/{n}.glb'); new=[o for o in bpy.data.objects if o not in old]; arm=[o for o in new if o.type=='ARMATURE'][0]
    print(n,[a.name for a in bpy.data.actions if a not in oa]); act=[a for a in bpy.data.actions if a not in oa and a.name.split('.')[0].split('_')[0]==clip][0]; arm.animation_data.action=act
    try: arm.animation_data.action_slot=act.slots[0]
    except Exception as e: print(e)
    for t in arm.animation_data.nla_tracks: t.mute=True
    arm.location.x+=x; x+=3.2
    for o in new:
        if o.type=='MESH' and 'Ico' in o.name: o.hide_render=True

for m in bpy.data.materials:   # tint as the game would
    if 'teamMask' not in m: continue
    nt=m.node_tree; b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'); im=next((i for i in bpy.data.images if False),None)
sc.frame_set(int(fr)); w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.56,.66,1); w.node_tree.nodes['Background'].inputs[1].default_value=.8
d=bpy.data.lights.new('s','SUN'); d.energy=3.5; o=bpy.data.objects.new('s',d); o.rotation_euler=(.7,0,.5); sc.collection.objects.link(o)
c=bpy.data.cameras.new('c'); k=bpy.data.objects.new('c',c); sc.collection.objects.link(k); mx=(x-3.2)/2; k.location=(mx,-15,4); k.rotation_euler=(Vector((mx,0,1.5))-k.location).to_track_quat('-Z','Y').to_euler(); c.angle=math.radians(16+6.5*len(names)); sc.camera=k
sc.render.engine='CYCLES'; sc.cycles.samples=12; sc.cycles.use_denoising=True; sc.render.resolution_x=1500; sc.render.resolution_y=600; sc.view_settings.view_transform='Standard'; sc.render.filepath='/home/claude/elf/glb.png'; bpy.ops.render.render(write_still=True)
