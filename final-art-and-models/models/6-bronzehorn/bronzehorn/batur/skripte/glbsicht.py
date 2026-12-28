"""python glbsicht.py file.glb out.png "clip:t:yaw:el[:lod[:cz:h[:cx:cy]]]/..." [px] : the real game file, posed, with its own textures; team colour TEAM"""
import sys,os,io,json,struct,math,numpy as np,bpy
from PIL import Image
from mathutils import Vector,Matrix
def read(fn):
    d=open(fn,'rb').read(); n=struct.unpack('<I',d[12:16])[0]; return json.loads(d[20:20+n]),d[28+n:]
def acc(j,b,i):
    a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; t={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1',5122:'<i2',5120:'i1'}[a['componentType']]; k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); d=np.dtype(t); m=v.get('byteStride') or d.itemsize*k; r=np.lib.stride_tricks.as_strided(np.frombuffer(b,np.uint8)[o:],(a['count'],m))[:,:d.itemsize*k].copy().view(d).reshape(-1,k); return r/np.float32(np.iinfo(d).max) if a.get('normalized') else r
def rot(q): x,y,z,w=q.T; return np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],-1).reshape(-1,3,3)
Z=np.array([[0,0,1.],[1,0,0],[0,1,0]])       # glTF (Y up, facing +Z) -> Z up, facing +X
class G:
    def __init__(s,fn): s.j,s.b=read(fn); s.ib=acc(s.j,s.b,s.j['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
    def skin(s,clip,t):
        n=len(s.ib); T=np.array([x.get('translation',[0,0,0]) for x in s.j['nodes'][:n]],float); R=np.tile(np.eye(3),(n,1,1))
        a=next((a for a in s.j.get('animations',[]) if a['name']==clip),None)
        if a:
            for c in a['channels']:
                q=a['samplers'][c['sampler']]; v=acc(s.j,s.b,q['output']); f=v[int(round(t*(len(v)-1)))]; i=c['target']['node']
                if c['target']['path']=='translation': T[i]=f
                else: R[i]=rot(f[None].astype(float))[0]
        M=np.tile(np.eye(4),(n,1,1)); M[:,:3,:3]=R; M[:,:3,3]=T; return M@s.ib
    def mesh(s,l,clip=None,t=0):
        p=s.j['meshes'][l]['primitives'][0]; a=p['attributes']; P,N,U,J,W=[acc(s.j,s.b,a[k]) for k in('POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0')]; F=acc(s.j,s.b,p['indices']).reshape(-1,3)
        if clip and clip!='bind': S=np.einsum('nk,nkij->nij',W,s.skin(clip,t)[J]); P=np.einsum('nij,nj->ni',S[:,:3,:3],P)+S[:,:3,3]; N=np.einsum('nij,nj->ni',S[:,:3,:3],N); N=N/np.linalg.norm(N,axis=1,keepdims=True)
        return P@Z.T,N@Z.T,U,F
    def img(s,k): v=s.j['bufferViews'][s.j['images'][k]['bufferView']]; return np.asarray(Image.open(io.BytesIO(s.b[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']])))
def mat(g,team):
    c=g.img(0); a=c[...,3:]/255. if c.shape[2]>3 else 0*c[...,:1]; lin=lambda x:np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4); L=lin(c[...,:3]/255.); y=(L@[.3,.59,.11])[...,None]; col=L*(1-a)+a*np.clip(y/.27,0,2.2)*np.array(team); o=g.img(2)[...,:3]/255.; n=g.img(1)[...,:3]/255.
    m=bpy.data.materials.new('g'); m.use_nodes=True; nt=m.node_tree; bs=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED')
    def im(x,nm,nc):
        i=bpy.data.images.new(nm,x.shape[1],x.shape[0],float_buffer=True); i.colorspace_settings.name='Non-Color'; i.pixels.foreach_set(np.dstack([x,np.ones(x.shape[:2])])[::-1].astype('f').ravel()); q=nt.nodes.new('ShaderNodeTexImage'); q.image=i; return q.outputs[0]
    ao=o[...,:1]; nt.links.new(im(col*(.45+.55*ao),'C',0),bs.inputs['Base Color']); s=nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(im(o,'O',1),s.inputs[0]); nt.links.new(s.outputs[1],bs.inputs['Roughness']); nt.links.new(s.outputs[2],bs.inputs['Metallic']); nm=nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(im(n,'N',1),nm.inputs['Color']); nt.links.new(nm.outputs[0],bs.inputs['Normal']); return m
def scene(spp=12):
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.film_transparent=True; s.view_settings.view_transform='Standard'; s.render.engine='CYCLES'; s.cycles.samples=spp; s.cycles.use_denoising=True; s.cycles.max_bounces=3; s.render.image_settings.color_mode='RGBA'
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']
    import rend; rend.sky(w); b=w.node_tree.nodes['Background']; b.inputs[1].default_value=.95; l=bpy.data.lights.new('l','SUN'); l.energy=2.8; l.angle=.1; l.color=(1,.93,.84); o=bpy.data.objects.new('l',l); s.collection.objects.link(o); c=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); s.collection.objects.link(c); s.camera=c; c.data.type='ORTHO'; return s,c,o
def put(g,m,lod,clip,t,off=(0,0,0),name='g'):
    P,N,U,F=g.mesh(lod,clip,t); P=P+np.array(off); me=bpy.data.meshes.new(name); me.vertices.add(len(P)); me.vertices.foreach_set('co',P.astype('f').ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.astype('i').ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,3,'i')); me.update(calc_edges=True); u=me.uv_layers.new(name='u'); q=U[F.ravel()].copy(); q[:,1]=1-q[:,1]; u.data.foreach_set('uv',q.astype('f').ravel()); me.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); me.normals_split_custom_set_from_vertices(N.astype('f')); me.materials.append(m); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); return o,P
def look(s,c,l,yaw,el,cen,h,w,px):
    y,e=math.radians(yaw),math.radians(el); d=np.array([math.cos(y)*math.cos(e),math.sin(y)*math.cos(e),math.sin(e)]); r=np.array([-math.sin(y),math.cos(y),0]); u=np.cross(d,r); s.render.resolution_x=int(px*w/h); s.render.resolution_y=px; c.data.sensor_fit='VERTICAL'; c.data.ortho_scale=h; c.location=Vector(np.array(cen)+d*20); c.data.clip_end=60; c.rotation_euler=Matrix((r,u,d)).transposed().to_euler(); l.rotation_euler=Vector(d*.9+u*1.2-r*.8).to_track_quat('Z','Y').to_euler(); s.render.filepath='/tmp/g%d.png'%os.getpid(); bpy.ops.render.render(write_still=True); return Image.open(s.render.filepath).convert('RGBA').copy()
if __name__=='__main__':
    px=int(sys.argv[4]) if len(sys.argv)>4 else 700; g=G(sys.argv[1]); team=[float(x) for x in os.environ.get('TEAM','.27,.014,.012').split(',')]; s,c,l=scene(int(os.environ.get('SPP','12'))); m=mat(g,team); L=[]; SC=float(os.environ.get('H','2.5')); WI=float(os.environ.get('WI','1.')); cache={}
    for q in sys.argv[3].split('/'):
        a=q.split(':'); clip,t,yaw,el=a[0],float(a[1]),float(a[2]),float(a[3]); lod=int(a[4]) if len(a)>4 else 0; cz=float(a[5]) if len(a)>5 else SC*.42; h=float(a[6]) if len(a)>6 else SC; cx,cy=(float(a[7]),float(a[8])) if len(a)>8 else (0,0)
        o,P=put(g,m,lod,clip,t); L.append(look(s,c,l,yaw,el,(cx,cy,cz),h,h*WI,px)); bpy.data.objects.remove(o)
    im=Image.new('RGB',(sum(x.width for x in L),px),(118,)*3); x=0
    for q in L: im.paste(q,(x,0),q); x+=q.width
    im.save(sys.argv[2])
