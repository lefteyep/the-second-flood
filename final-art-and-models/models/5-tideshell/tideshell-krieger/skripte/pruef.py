"""python pruef.py full.glb out.png [1=clay] yaw,el[,close] ... : check pictures under one fixed light set (soft key front left, cool fill right, strong rim from behind above); textures from OUTD"""
import sys,os,math,bpy; from mathutils import Vector; from PIL import Image
O=os.environ.get('OUTD','/root/w/out'); NM=os.environ.get('NAME','TI_Soldier'); WX=int(os.environ.get('WX','520')); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=sys.argv[1]); s=bpy.context.scene
obs=[o for o in s.objects if o.type=='MESH' and len(o.data.polygons)>5000]; [bpy.data.objects.remove(o) for o in list(s.objects) if o.type=='MESH' and o not in obs]
for o in obs: 
    if o.animation_data: o.animation_data_clear()
for o in s.objects:
    if o.type=='ARMATURE':
        o.data.pose_position='REST'
        if os.environ.get('HIDE'):      # HIDE=itemL,itemR : weapons away, body in the pose of the sheet
            o.data.pose_position='POSE'; o.animation_data_clear()
            for b_ in o.pose.bones: b_.matrix_basis.identity(); b_.scale=(1e-4,)*3 if b_.name in os.environ['HIDE'].split(',') else (1,1,1)
if os.environ.get('HIDE'):      # HIDE=itemL,itemR : weapons away, body in the pose of the sheet
    import bmesh
    for o in obs:
        g={v.index for v in o.vertex_groups if v.name in os.environ['HIDE'].split(',')}; print('groups',[v.name for v in o.vertex_groups][-8:],g); bm=bmesh.new(); bm.from_mesh(o.data); L=bm.verts.layers.deform.active; bmesh.ops.delete(bm,geom=[v for v in bm.verts if L and sum(w for k,w in v[L].items() if k in g)>.5],context='VERTS'); bm.to_mesh(o.data); bm.free()
if os.environ.get('POSE'):      # POSE=bank.json:clip:share : pose from the movement bank (skin matrices in glTF axes), normals turned along
    import json,numpy as np; bk,cl,fr=os.environ['POSE'].split(':'); J=json.load(open(bk)); D=np.fromfile(bk[:-4]+'bin','<f4').reshape(-1,J['joints'],3,4); c=[c for c in J['clips'] if c['name']==cl][0]; M=D[c['start']+int(round(float(fr)*(c['frames']-1)))]; Q=np.array([[1,0,0],[0,0,-1],[0,1,0.]]); R=Q@M[:,:,:3]@Q.T; T=M[:,:,3]@Q.T
    for o in obs:
        me=o.data; n=len(me.vertices); W=np.zeros((n,J['joints'])); ix={v.index:int(v.name[1:]) for v in o.vertex_groups if v.name[:1]=='b' and v.name[1:].isdigit()}
        for v in me.vertices:
            for g in v.groups:
                if g.group in ix: W[v.index,ix[g.group]]=g.weight
        W/=np.maximum(W.sum(1,keepdims=True),1e-6); X=np.empty(n*3,np.float32); me.vertices.foreach_get('co',X); mw=np.array(o.matrix_world); X=X.reshape(-1,3)@mw[:3,:3].T+mw[:3,3]; A_=np.einsum('nb,bij->nij',W,R); Y=np.einsum('nij,nj->ni',A_,X)+W@T
        nl=len(me.loops); N_=np.empty(nl*3,np.float32); me.corner_normals.foreach_get('vector',N_); lv=np.empty(nl,np.int32); me.loops.foreach_get('vertex_index',lv); N_=np.einsum('nij,nj->ni',A_[lv],N_.reshape(-1,3)@mw[:3,:3].T); N_/=np.maximum(np.linalg.norm(N_,axis=1,keepdims=True),1e-9)
        o.parent=None; [o.modifiers.remove(k) for k in list(o.modifiers)]; from mathutils import Matrix; o.matrix_world=Matrix.Identity(4); me.vertices.foreach_set('co',Y.astype(np.float32).ravel()); me.normals_split_custom_set(N_.tolist()); me.update()
m=bpy.data.materials.new('p'); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; clay=sys.argv[3]=='1'
if clay: b.inputs['Base Color'].default_value=(.38,.36,.34,1); b.inputs['Roughness'].default_value=.75
def tex(k,srgb):
    t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f'{O}/T_{NM}_{k}.png'); t.image.alpha_mode='CHANNEL_PACKED'; t.image.colorspace_settings.name='sRGB' if srgb else 'Non-Color'; return t
N=tex('N',0); inv=nt.nodes.new('ShaderNodeSeparateColor'); cb=nt.nodes.new('ShaderNodeCombineColor'); g=nt.nodes.new('ShaderNodeMath'); g.operation='SUBTRACT'; g.inputs[0].default_value=1; nm=nt.nodes.new('ShaderNodeNormalMap'); L=nt.links.new
L(N.outputs[0],inv.inputs[0]); L(inv.outputs[0],cb.inputs[0]); L(inv.outputs[1],g.inputs[1]); L(g.outputs[0],cb.inputs[1]); L(inv.outputs[2],cb.inputs[2]); L(cb.outputs[0],nm.inputs['Color']); L(nm.outputs[0],b.inputs['Normal'])
if not clay:
    C=tex('C',1); mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs['B'].default_value=(.10,.75,.62,1) if 'B' in mx.inputs else None; L(C.outputs[1],mx.inputs[0]); L(C.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(.02,.38,.30,1); L(mx.outputs[2],b.inputs['Base Color'])
    R=tex('O',0); q=nt.nodes.new('ShaderNodeSeparateColor'); L(R.outputs[0],q.inputs[0]); L(q.outputs[1],b.inputs['Roughness']); L(q.outputs[2],b.inputs['Metallic'])
for o in obs: o.data.materials.clear(); o.data.materials.append(m)
def light(p,e,size,c):
    l=bpy.data.lights.new('l','AREA'); l.energy=e; l.size=size; l.color=c; o=bpy.data.objects.new('l',l); s.collection.objects.link(o); o.location=p; o.rotation_euler=(Vector((0,0,1.0))-Vector(p)).to_track_quat('-Z','Y').to_euler(); return o
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.20,.21,.23,1); w.node_tree.nodes['Background'].inputs[1].default_value=.7
s.render.engine='CYCLES'; s.cycles.samples=32; s.cycles.use_denoising=True; s.view_settings.view_transform='Standard'; s.render.resolution_x=WX; s.render.resolution_y=820; I=[]; ca=bpy.data.objects.new('c',bpy.data.cameras.new('c')); s.collection.objects.link(ca); s.camera=ca; ca.data.lens=100; R3=bpy.data.objects.new('r',None); s.collection.objects.link(R3)
if os.environ.get('ORTHO'): ca.data.type='ORTHO'; ca.data.ortho_scale=float(os.environ['ORTHO'])
for l in(light((3,2.4,3.2),260,2.2,(1,.96,.9)),light((2.4,-3.2,1.6),70,2.5,(.75,.86,1)),light((-3,.6,3.6),420,1.2,(1,.97,.92))): l.parent=R3
for a in sys.argv[4:]:
    q=a.split(','); y,e=math.radians(float(q[0])),math.radians(float(q[1])); z,D=(1.72,3.2) if len(q)>2 else (float(os.environ.get('CZ','1.0')),8.4); d=Vector((math.cos(y)*math.cos(e),math.sin(y)*math.cos(e),math.sin(e))); ca.location=Vector((float(os.environ.get('CX','.1')),0,z))+d*D; ca.rotation_euler=d.to_track_quat('Z','Y').to_euler(); R3.rotation_euler=(0,0,y); s.render.filepath='/root/w/_c.png'; bpy.ops.render.render(write_still=True); I.append(Image.open('/root/w/_c.png').convert('RGB').copy())
im=Image.new('RGB',(WX*len(I),820)); [im.paste(x,(WX*i,0)) for i,x in enumerate(I)]; im.save(sys.argv[2])
