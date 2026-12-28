"""blatt_glb.py out.png [kopf] : the finished full model (voll/roh.glb, 4096 textures) at sheet scale, red team, soft sheet light, transparent ground"""
import sys,bpy,numpy as np; from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; bpy.ops.import_scene.gltf(filepath='/root/w/voll/roh.glb')
M=[o for o in s.objects if o.type=='MESH' and len(o.data.polygons)>1000]; print([(o.name,len(o.data.polygons)) for o in M])
for o in s.objects:
    if o.type=='ARMATURE': o.data.pose_position='REST'; o.animation_data_clear()
    if o.type=='MESH' and o not in M[:1]: o.hide_render=True
o=M[0]; m=o.data.materials[0]; nt=m.node_tree; b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'); l=b.inputs['Base Color'].links[0]; src=l.from_socket
im=[n for n in nt.nodes if n.type=='TEX_IMAGE']; base=next(n for n in im if any(k in n.image.name.lower() for k in('base',)))if any('base' in n.image.name.lower() for n in im) else src.node; base.image.alpha_mode='CHANNEL_PACKED'
x=nt.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[7].default_value=(.26,.032,.035,1); nt.links.new(base.outputs['Alpha'],x.inputs[0]); nt.links.new(base.outputs['Color'],x.inputs[6]); nt.links.new(x.outputs[2],b.inputs['Base Color'])
for k in list(b.inputs['Alpha'].links): nt.links.remove(k)
b.inputs['Alpha'].default_value=1; b.inputs['Emission Strength'].default_value=2.4
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); e=o.evaluated_get(dg); V=np.empty(len(e.data.vertices)*3); e.data.vertices.foreach_get('co',V); V=V.reshape(-1,3)@np.array(o.matrix_world)[:3,:3].T+np.array(o.matrix_world)[:3,3]; print(V.min(0),V.max(0))
s.render.engine='CYCLES'; s.cycles.samples=14; s.cycles.use_denoising=True; s.cycles.max_bounces=3; s.render.film_transparent=True; s.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=(1,1,1,1); bg.inputs[1].default_value=.75
L=bpy.data.lights.new('l','SUN'); L.energy=3.2; L.angle=.35; lo=bpy.data.objects.new('l',L); s.collection.objects.link(lo); c=bpy.data.objects.new('c',bpy.data.cameras.new('c')); s.collection.objects.link(c); s.camera=c; c.data.type='ORTHO'
zt=V[:,2].max(); zb=V[:,2].min(); H=zt-zb
def shot(d,cen,wm,hm,ppm,path):
    d=Vector(d).normalized(); s.render.resolution_x=int(wm*ppm); s.render.resolution_y=int(hm*ppm); c.data.ortho_scale=max(wm,hm); c.location=Vector(cen)+d*8; c.rotation_euler=d.to_track_quat('Z','Y').to_euler(); r=d.cross(Vector((0,0,1)))
    lo.rotation_euler=(d*1.+Vector((0,0,1.2))+r*.6).to_track_quat('Z','Y').to_euler(); s.render.filepath=path; bpy.ops.render.render(write_still=True)
F=eval(sys.argv[2]) if len(sys.argv)>2 else (0,-1,0); F=Vector(F); S=Vector((0,0,1)).cross(F); mid=(V.min(0)+V.max(0))/2; out=sys.argv[1]
if 'kopf' in sys.argv:
    hz=float(sys.argv[4]); hw=.80; cen=Vector((mid[0],mid[1],hz)); fr=V[(abs(V[:,2]-hz)<.25)]; cen=cen+F*float(max((fr-np.array(cen))@np.array(F))-.35)
    for n,d in(('f',F),('s',S)): shot(d,cen,hw,hw,900/hw,f'{out}_{n}.png')
else:
    for n,d in(('f',F),('s',S),('b',-F)): shot(d,(mid[0],mid[1],zb+H/2),H*1.1,H*1.1,900/(H*1.1),f'{out}_{n}.png')
