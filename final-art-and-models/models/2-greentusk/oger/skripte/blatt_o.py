"""blatt_o.py out : finished full model (voll/roh.glb, 4096 textures) in the pose and scale of the sheet, red team; the hammer on its own as in the painting"""
import sys,bpy,numpy as np; from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; bpy.ops.import_scene.gltf(filepath='/root/w/ov/roh.glb')
M=[o for o in s.objects if o.type=='MESH' and len(o.data.polygons)>1000]; o=M[0]
for q in s.objects:
    if q.type=='ARMATURE': q.data.pose_position='REST'; q.animation_data_clear()
    if q.type=='MESH' and q is not o: q.hide_render=True
m=o.data.materials[0]; nt=m.node_tree; b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'); im=[n for n in nt.nodes if n.type=='TEX_IMAGE']; base=next((n for n in im if 'base' in n.image.name.lower()),b.inputs['Base Color'].links[0].from_node); base.image.alpha_mode='CHANNEL_PACKED'
x=nt.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[7].default_value=(.30,.036,.036,1); nt.links.new(base.outputs['Alpha'],x.inputs[0]); nt.links.new(base.outputs['Color'],x.inputs[6]); nt.links.new(x.outputs[2],b.inputs['Base Color'])
for k in list(b.inputs['Alpha'].links): nt.links.remove(k)
b.inputs['Alpha'].default_value=1; b.inputs['Emission Strength'].default_value=1.6
g=o.vertex_groups['b20'].index if 'b20' in o.vertex_groups else None; it=np.array([any(a.group==g and a.weight>.5 for a in v.groups) for v in o.data.vertices]); bpy.context.view_layer.update()
def teil(keep,name):
    import bmesh; q=o.copy(); q.data=o.data.copy(); s.collection.objects.link(q); bm=bmesh.new(); bm.from_mesh(q.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[v for v in bm.verts if keep[v.index]==0],context='VERTS'); bm.to_mesh(q.data); bm.free(); return q
kp=teil(~it,'k'); hm=teil(it,'h'); o.hide_render=True; dg=bpy.context.evaluated_depsgraph_get()
def pts(q): e=q.evaluated_get(dg); V=np.empty(len(e.data.vertices)*3); e.data.vertices.foreach_get('co',V); W=np.array(q.matrix_world); return V.reshape(-1,3)@W[:3,:3].T+W[:3,3]
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); V=pts(kp); VH=pts(hm); print(V.min(0),V.max(0),VH.min(0),VH.max(0))
s.render.engine='CYCLES'; s.cycles.samples=16; s.cycles.use_denoising=True; s.cycles.max_bounces=3; s.render.film_transparent=True; s.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=(1,1,1,1); bg.inputs[1].default_value=.62
L=bpy.data.lights.new('l','SUN'); L.energy=2.9; L.angle=.3; lo=bpy.data.objects.new('l',L); s.collection.objects.link(lo); c=bpy.data.objects.new('c',bpy.data.cameras.new('c')); s.collection.objects.link(c); s.camera=c; c.data.type='ORTHO'
def shot(d,cen,wm,ppm,path,up='Y'):
    d=Vector(d).normalized(); s.render.resolution_x=s.render.resolution_y=int(wm*ppm); c.data.ortho_scale=wm; c.location=Vector(cen)+d*8; c.rotation_euler=d.to_track_quat('Z','Y').to_euler(); r=d.cross(Vector((0,0,1))); lo.rotation_euler=(d*1.+Vector((0,0,1.2))+r*.6).to_track_quat('Z','Y').to_euler(); s.render.filepath=path; bpy.ops.render.render(write_still=True)
F=Vector((0,-1,0)); S=Vector((0,0,1)).cross(F); P=1.25/(.0045*.9); out=sys.argv[1]; hm.hide_render=True; top=V[:,2].max(); mid=top/2
for n,d in(('f',F),('s',S),('b',-F)): shot(d,(0,0,mid),3.4,P,f'{out}_{n}.png')
if len(sys.argv)>2: hz=(838-385)*.0045*.9; cen=Vector((0,0,hz))+F*.55; [shot(d,cen,.95,1100/.95,f'{out}_k{n}.png') for n,d in(('f',F),('s',S))]
hm.hide_render=False; kp.hide_render=True; h=(VH.min(0)+VH.max(0))/2; shot(-S,tuple(h),2.6,P/.76,f'{out}_h.png')
