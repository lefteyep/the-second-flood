"""python chk.py file.glb out.jpg view,view lods clip:frame : renders the finished GLB (glTF import), team colour mixed in as in the game"""
import sys,bpy,sicht,numpy as np
from PIL import Image
f,out,vs,lods,cf=sys.argv[1:6]; bpy.ops.wm.read_factory_settings(use_empty=True); s,c=sicht.scene([__import__('ek').Part([[0,0,-9],[.01,0,-9],[0,.01,-9]],[[0,1,2]],(.5,)*3)]); s.render.fps=30
bpy.ops.import_scene.gltf(filepath=f); arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; clip,fr=cf.split(':'); arm.rotation_mode='XYZ'; arm.rotation_euler=(0,0,np.pi/2)
act=[a for a in bpy.data.actions if a.name.split('_')[0].split('.')[0]==clip]
if act: arm.animation_data.action=act[0]; arm.animation_data.action_slot=act[0].slots[0]; [setattr(t,'mute',True) for t in arm.animation_data.nla_tracks]; s.frame_set(int(fr))
else: arm.animation_data_clear(); arm.data.pose_position='REST'
for m in bpy.data.materials:
    if not m.name.startswith('DU'): continue
    nt=m.node_tree; b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'); l=b.inputs['Base Color'].links[0]; src=l.from_socket; tx=[n for n in nt.nodes if n.type=='TEX_IMAGE' and n.image and 'base' in n.image.name][0]; tx.image.alpha_mode='CHANNEL_PACKED'
    mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; ci=[i for i in mx.inputs if i.type=='RGBA']; nt.links.new(tx.outputs['Alpha'],mx.inputs[0]); nt.links.new(tx.outputs['Color'],ci[0]); ci[1].default_value=(*np.clip(sicht.TEAM/.27,0,4),1); nt.links.new([o for o in mx.outputs if o.type=='RGBA'][0],b.inputs['Base Color'])
    for l in list(b.inputs['Alpha'].links): nt.links.remove(l)
    b.inputs['Alpha'].default_value=1.
ims=[]
for v in vs.split(','):
    d,cen,w,h,_=sicht.VW[v]; cen=(50,0,300) if w>300 else cen; w,h=(620,720) if w>300 else (w,h)
    for n in lods.split(','):
        for o in bpy.data.objects:
            if o.type=='MESH' and 'LOD' in o.name: o.hide_render=o.name.split('.')[0]!=f'LOD{n}'
            elif o.type=='MESH' and 'Ico' in o.name: o.hide_render=True
        a=sicht.shot(s,c,d,cen,w,h,1.1 if w>300 else 3,f'/tmp/c{out[-6:-4]}.png'); im=Image.new('RGB',a.size,(112,110,109)); im.paste(a,(0,0),a); ims.append(im)
o=Image.new('RGB',(sum(i.width for i in ims),max(i.height for i in ims)),(112,110,109)); x=0
for i in ims: o.paste(i,(x,0)); x+=i.width
o.save(out,quality=90)
