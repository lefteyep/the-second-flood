"""python3 zglb.py file.glb out.jpg clip:time,clip:time.. [lod] [yaw,el] : look at the finished game file, posed"""
import sys,bpy,math,numpy as np; from mathutils import Vector
import kit
f,out,cl=sys.argv[1:4]; lod=sys.argv[4] if len(sys.argv)>4 else '0'; yaw,el=[float(x) for x in (sys.argv[5] if len(sys.argv)>5 else '25,8').split(',')]
from PIL import Image
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.fps=30; bpy.ops.import_scene.gltf(filepath=f); arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; ms=[o for o in bpy.data.objects if o.type=='MESH']
for o in ms: o.hide_render=o.name!='LOD'+lod
for m in bpy.data.materials:      # gold where the team mask is
    if not m.use_nodes: continue
    nt=m.node_tree; b=next((n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'),None)
    if not b: continue
    m.blend_method='OPAQUE'; l=b.inputs['Base Color'].links
    for q in list(b.inputs['Alpha'].links): nt.links.remove(q)
    b.inputs['Alpha'].default_value=1
    if l:
        t=l[0].from_node; so=l[0].from_socket; mx=nt.nodes.new('ShaderNodeMixRGB'); mx.blend_type='MULTIPLY'; tx=next(n for n in nt.nodes if n.type=='TEX_IMAGE' and n.image and 'base' in n.image.name); nt.links.new(tx.outputs['Alpha'],mx.inputs[0]); nt.links.new(so,mx.inputs[1]); mx.inputs[2].default_value=(2.0,.85,.07,1); nt.links.new(mx.outputs[0],b.inputs['Base Color'])
for t in arm.animation_data.nla_tracks: t.mute=True
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.52,.56,1); w.node_tree.nodes['Background'].inputs[1].default_value=.6
d=bpy.data.lights.new('s','SUN'); d.energy=3.4; d.angle=.05; o=bpy.data.objects.new('s',d); o.rotation_euler=(.75,0,math.radians(yaw)+.6+math.pi/2-0); sc.collection.objects.link(o)
c=bpy.data.cameras.new('c'); k=bpy.data.objects.new('c',c); sc.collection.objects.link(k); sc.camera=k; H=float(__import__('os').environ.get('H','2.5')); ce=Vector((.05,0,float(__import__('os').environ.get('Z',H*.44)))); y,e=math.radians(yaw),math.radians(el); D=Vector((math.cos(y)*math.cos(e),math.sin(y)*math.cos(e),math.sin(e))); k.location=ce+D*12; k.rotation_euler=(-D).to_track_quat('-Z','Y').to_euler(); c.type='ORTHO'; c.ortho_scale=H
sc.render.engine='CYCLES'; sc.cycles.samples=16; sc.cycles.use_denoising=False; sc.render.resolution_x=sc.render.resolution_y=int(__import__('os').environ.get('RES','700')); sc.view_settings.view_transform='Standard'; I=[]
for q in cl.split(','):
    n,t=q.split(':'); act=next((a for a in bpy.data.actions if a.name.split('_')[0].split('.')[0]==n),None)
    if act:
        arm.animation_data.action=act
        try: arm.animation_data.action_slot=act.slots[0]
        except Exception as e: pass
        a,b=act.frame_range; sc.frame_set(int(a+(b-a)*float(t)))
    else: arm.data.pose_position='REST'
    sc.render.filepath=f'/tmp/z{__import__("os").getpid()}.png'; bpy.ops.render.render(write_still=True); I.append(Image.open(f'/tmp/z{__import__("os").getpid()}.png').convert('RGB'))
o=Image.new('RGB',(sum(i.width for i in I),I[0].height)); x=0
for i in I: o.paste(i,(x,0)); x+=i.width
o.save(out,quality=90)
