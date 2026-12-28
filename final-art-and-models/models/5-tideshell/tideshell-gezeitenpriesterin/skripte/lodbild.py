import bpy,sys,math,mathutils; from PIL import Image
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=sys.argv[1]); sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=8; sc.cycles.max_bounces=2; sc.cycles.use_denoising=False; sc.render.resolution_x,sc.render.resolution_y=420,620
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.5,.55,1); w.node_tree.nodes['Background'].inputs[1].default_value=.9
l=bpy.data.objects.new('l',bpy.data.lights.new('l','SUN')); l.data.energy=3; l.rotation_euler=(.8,.3,.6); sc.collection.objects.link(l)
c=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera=c; c.data.type='ORTHO'; c.data.ortho_scale=2.4
M=sorted([o for o in bpy.data.objects if o.name.startswith('LOD')],key=lambda o:o.name); print([(o.name,len(o.data.polygons)) for o in M]); I=[]
for o in M:
    for q in M: q.hide_render=q is not o
    for yaw in((float(sys.argv[3]) if len(sys.argv)>3 else 30),)+((200,) if len(M)<4 else ()):
        a=math.radians(yaw); d=mathutils.Vector((math.sin(a),-math.cos(a),.35)); c.location=d*6+mathutils.Vector((0,0,1.05)); c.rotation_euler=d.to_track_quat('Z','Y').to_euler(); sc.render.filepath='/tmp/l.png'; bpy.ops.render.render(write_still=True); I.append(Image.open('/tmp/l.png').convert('RGB'))
S=Image.new('RGB',(420*len(I),620)); [S.paste(i,(420*k,0)) for k,i in enumerate(I)]; S.save(sys.argv[2])
