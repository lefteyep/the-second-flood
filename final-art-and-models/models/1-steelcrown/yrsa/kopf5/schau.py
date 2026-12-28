"""schau.py out.jpg head.npz [views 0,1,2,3] : head (parts P,N,UV,F + textures) on the figure's collar, sheet above. fast"""
import sys,math,os,numpy as np,bpy; sys.path.insert(0,'/home/claude/y/k5'); from basis import *; from mathutils import Vector
out,hd=sys.argv[1:3]; VW=[int(x) for x in (sys.argv[3] if len(sys.argv)>3 else '0,1,2').split(',')]; F_=5; SM=int(os.environ.get('SM',24)); ZOOM=os.environ.get('ZOOM')
bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene
def mesh(n,P,Nn,UV,F,tex,vcol=None):
    me=bpy.data.meshes.new(n); V=np.c_[P[:,0],-P[:,2],P[:,1]]; me.vertices.add(len(V)); me.vertices.foreach_set('co',V.astype('f4').ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel().astype('i4')); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,3,dtype='i4')); me.polygons.foreach_set('loop_total',np.full(len(F),3,'i4')); me.update(); u=me.uv_layers.new(name='u'); q=UV[F.ravel()].copy(); q[:,1]=1-q[:,1]; u.data.foreach_set('uv',q.astype('f4').ravel()); me.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); me.normals_split_custom_set_from_vertices(np.c_[Nn[:,0],-Nn[:,2],Nn[:,1]].astype('f4')); o=bpy.data.objects.new(n,me); s.collection.objects.link(o)
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; L=nt.links.new
    def T(f,c): t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f); t.image.alpha_mode='CHANNEL_PACKED'; t.image.colorspace_settings.name='sRGB' if c else 'Non-Color'; return t
    c=T(tex['C'],1); sp=nt.nodes.new('ShaderNodeSeparateColor'); r=T(tex['O'],0); L(r.outputs[0],sp.inputs[0]); L(sp.outputs[1],b.inputs['Roughness']); g=nt.nodes.new('ShaderNodeMath'); g.operation='MULTIPLY'; g.inputs[1].default_value=.5; L(sp.outputs[2],g.inputs[0]); L(g.outputs[0],b.inputs['Metallic']); a=nt.nodes.new('ShaderNodeMixRGB'); a.blend_type='MULTIPLY'; a.inputs[0].default_value=.55; L(c.outputs[0],a.inputs[1]); L(sp.outputs[0],a.inputs[2]); L(a.outputs[0],b.inputs['Base Color']); n_=nt.nodes.new('ShaderNodeNormalMap'); L(T(tex['N'],0).outputs[0],n_.inputs['Color']); L(n_.outputs[0],b.inputs['Normal']); me.materials.append(m); return o
KR='/home/claude/y/k5/kragen.npz'
if not os.path.exists(KR):
    j,d=rd('/home/claude/y/f6/glb/Yrsa_mittel.glb'); p=j['meshes'][0]['primitives'][0]; A=[arr(j,d,p['attributes'][k]) for k in('POSITION','NORMAL','TEXCOORD_0')]; F=arr(j,d,p['indices']).reshape(-1,3).astype(int); F=F[A[0][F][:,:,1].max(1)>1.33]; u,i=np.unique(F,return_inverse=True); np.savez(KR,P=A[0][u]-[0,HY,HZ],N=A[1][u],UV=A[2][u],F=i.reshape(-1,3))
k=np.load(KR); D='/home/claude/y/f6/T_Yrsa_'; mesh('kragen',k['P'],k['N'],k['UV'],k['F'],dict(C=D+'C_spiel2048.png' if os.path.exists(D+'C_spiel2048.png') else D+'C.png',N=D+'N.png',O=D+'O.png'))
h=np.load(hd,allow_pickle=True); tx=h['tex'].item()
for n in h['parts']: mesh(n,h[n+'_P'],h[n+'_N'],h[n+'_UV'],h[n+'_F'],tx[n] if n in tx else tx)
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; q=w.node_tree.nodes['Background'].inputs; q[0].default_value=(.62,.65,.70,1); q[1].default_value=.30; s.render.film_transparent=True
def lamp(a,el,e,size,col):
    o=bpy.data.objects.new('l',bpy.data.lights.new('l','AREA')); o.data.energy=e; o.data.size=size; o.data.color=col; d=Vector((math.sin(a)*math.cos(el),-math.cos(a)*math.cos(el),math.sin(el))); o.location=Vector((0,0,1-HY))+d*4; o.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); s.collection.objects.link(o); return o
c=bpy.data.objects.new('c',bpy.data.cameras.new('c')); s.collection.objects.link(c); s.camera=c; c.data.type='ORTHO'; s.render.engine='CYCLES'; s.cycles.samples=SM; s.cycles.use_denoising=True; s.cycles.max_bounces=3; s.view_settings.view_transform='Standard'
S=Image.open('/mnt/project-files/footmen/bilder/v3/menschen-yrsa-modellblatt.png').convert('RGB'); W,H=130,150; X=Image.new('RGB',((W*F_+10)*len(VW),H*F_*2+10)); y0=15
A={0:(0,262),1:(math.pi/2,616),2:(math.pi,967),3:(math.pi/4,None),4:(-math.pi/2,None)}
for i,v in enumerate(VW):
    a,cx=A[v]; el=0
    if v==3: el=math.radians(20)
    ls=[lamp(a-.5,.95,210,1.6,(1,.95,.88)),lamp(a+.9,.35,50,3,(.85,.92,1)),lamp(a+2.6,.7,60,1.5,(.9,.95,1))]
    c.data.ortho_scale=H*K; s.render.resolution_x,s.render.resolution_y=W*F_,H*F_; z=(910-(y0+H/2))*K-HY; c.location=(5*math.sin(a)*math.cos(el),-5*math.cos(a)*math.cos(el)+HZ,z+5*math.sin(el)); c.rotation_euler=(math.pi/2-el,0,a); s.render.filepath=f'{out}{i}.png'; bpy.ops.render.render(write_still=True); [bpy.data.objects.remove(l) for l in ls]
    r=Image.open(s.render.filepath).convert('RGBA'); g=Image.new('RGB',r.size,(101,101,101)); g.paste(r,(0,0),r)
    if cx: X.paste(S.crop((cx-W//2,y0,cx+W//2,y0+H)).resize((W*F_,H*F_),3),(i*(W*F_+10),0))
    X.paste(g,(i*(W*F_+10),H*F_+10)); g.save(f'{out}{i}.png')
X.save(out,quality=93)
