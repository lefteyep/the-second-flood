"""Browser-Paket: web.py licht (Schatten/Feuerschein einbacken) | web.py netz (Geometrie, Aufstellung, Texturen)"""
import sys,os,json,pickle,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,cv2,bpy,geo,scene; from geo import mesh; from nz import *
W='/root/w/site/a/'; os.makedirs(W,exist_ok=True); KT='/root/w/out/kit/'
if sys.argv[1]=='licht':
    sc=scene.build(skip=('Gras','Wasser')); sc.render.engine='CYCLES'; cy=sc.cycles; cy.device='CPU'; cy.use_denoising=False; cy.diffuse_bounces=1; cy.max_bounces=2; cy.transparent_max_bounces=8
    tg={}
    for o in bpy.data.objects:
        if o.name.startswith('Boden_'): tg.setdefault(o.data.name,o)
    sc.world.light_settings.distance=3.2; print('gebaut',flush=True)
    def go(n,typ,sz,sp,**k):
        o=tg['Boden_'+n]; mt=o.data.materials[0]; im=bpy.data.images.new(n+typ,sz[0],sz[1],alpha=False,float_buffer=True); im.colorspace_settings.name='Non-Color'; t=mt.node_tree.nodes.new('ShaderNodeTexImage'); t.image=im; mt.node_tree.nodes.active=t; o.select_set(True); bpy.context.view_layer.objects.active=o; cy.samples=sp; t0=time.time()
        bpy.ops.object.bake(type=typ,margin=8,**k); a=np.array(im.pixels[:],np.float32).reshape(sz[1],sz[0],4)[::-1,:,:3]; o.select_set(False); print(n,typ,round(time.time()-t0,1),a.mean(),flush=True); return cv2.GaussianBlur(cv2.medianBlur(a,3),(0,0),1.1)
    S={'disc':(1024,1024),'arm':(1024,410),'land':(1024,1024)}
    if 'feuer' not in sys.argv:
     for n,s in S.items(): a=go(n,'AO',s,24); cv2.imwrite(W+f'ao_{n}.webp',(np.clip(a*.8+.2,0,1)*255).astype(np.uint8)[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,90])
    for l in bpy.data.lights:
        if l.type=='SUN': l.energy=0
    sc.world.node_tree.nodes['Background'].inputs[1].default_value=0
    for n,s in S.items(): a=go(n,'DIFFUSE',(s[0]//2,s[1]//2),24,pass_filter={'DIRECT','INDIRECT'}); a=np.sqrt(np.clip(a/2.,0,1)); cv2.imwrite(W+f'gl_{n}.webp',(a*255).astype(np.uint8)[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,90])
    sys.exit()
bpy.ops.wm.read_factory_settings(use_empty=True); scene.banner_tex(); K=scene.kit(); low,high=pickle.load(open(KT+'kit.pkl','rb')); B=bytearray(); J={'teile':{},'orte':{}}
def put(a): 
    while len(B)%4: B.append(0)
    o=len(B); B.extend(a.tobytes()); return [o,a.size]
def geom(name,p,n,uv,idx,grp,col=None):
    q={'g':grp,'p':put(p.astype(np.float32)),'n':put(np.clip(np.round(n*127),-127,127).astype(np.int8)),'uv':put(uv.astype(np.float32)),'i':put(idx.astype(np.uint32))}
    if col is not None: q['c']=put((np.clip(col/1.4,0,1)*255).astype(np.uint8))
    J['teile'][name]=q
Z=lambda v:np.stack([v[:,0],v[:,2],-v[:,1]],1)  # Blender -> three
def weld(p,n,f,uv,col=None):
    k=np.concatenate([f.reshape(-1,1).astype(np.float64),np.round(uv.reshape(-1,2)*8192)],1); _,i,inv=np.unique(k,axis=0,return_index=True,return_inverse=True); v=f.ravel()[i]; q=inv.ravel().reshape(f.shape); idx=np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]) if f.shape[1]==4 else q; return Z(p[v]),Z(n[v]),uv.reshape(-1,2)[i],idx.ravel(),(None if col is None else col[v])
def norms(p,f): me=mesh('t',p,f); a=np.empty(len(p)*3,np.float32); me.vertex_normals.foreach_get('vector',a); return a.reshape(-1,3)
for nme,(p,f,uv,g) in low.items(): a=weld(p,norms(p,f),f,uv); geom(nme,*a[:4],g)
def frommesh(nme,grp,flat=False,cols=False):
    me=K[nme]; p=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',p); p=p.reshape(-1,3); L=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',L); k=me.polygons[0].loop_total; f=L.reshape(-1,k); n=np.empty(len(L)*3,np.float32); me.corner_normals.foreach_get('vector',n); n=n.reshape(-1,3)
    uv=np.zeros((len(L),2),np.float32)
    if me.uv_layers: me.uv_layers[0].data.foreach_get('uv',uv.ravel()) if 0 else None; u=np.empty(len(L)*2,np.float32); (me.uv_layers[0].data.foreach_get('uv',u) if me.uv_layers else u.fill(0)); uv=u.reshape(-1,2)
    P=p[L]; C=None
    if cols: c=np.empty(len(p)*4,np.float32); me.color_attributes['Col'].data.foreach_get('color',c); C=c.reshape(-1,4)[L][:,:3]
    ii=np.arange(len(L)).reshape(-1,k); idx=np.concatenate([ii[:,[0,1,2]],ii[:,[0,2,3]]]) if k==4 else ii; geom(nme,Z(P),Z(n),uv,idx.ravel(),grp,C)
for nme in K:
    if nme in low: continue
    g='laub' if nme.startswith(('Laub','Tanne','Busch','Gras')) and not nme.endswith('_Holz') else {'Holz':'holz'}.get(nme.split('_')[-1],{'Banner':'banner','Wasser':'wasser','Nadel':'bronze','Muldenlicht':'mulde','FeuerWarm':'feuerwarm','FeuerBlau':'feuerblau','LaternenLicht':'licht','LaternenBlau':'licht'}.get(nme)); frommesh(nme,g,cols=g=='laub')
# Boeden
def flat(nme,x,y,uv,quad,ho=None):
    P=np.stack([x.ravel(),0*x.ravel() if ho is None else ho.ravel(),-y.ravel()],1); h,w=x.shape; i=np.arange(h-1)[:,None]*w+np.arange(w-1); idx=np.stack([i,i+1,i+w+1,i,i+w+1,i+w],-1).ravel(); a,b,c=P[idx[0]],P[idx[1]],P[idx[2]]; m=idx.reshape(-1,3)
    nn=np.cross(P[m[:,1]]-P[m[:,0]],P[m[:,2]]-P[m[:,0]])[:,1]; m[nn<0]=m[nn<0][:,::-1]; N=np.tile([0,1.,0],(len(P),1))
    if ho is not None: e=.1; xx,yy=x.ravel(),y.ravel(); N=np.stack([-(hoehe(xx+e,yy)-hoehe(xx-e,yy))/.2,np.ones(len(xx)),(hoehe(xx,yy+e)-hoehe(xx,yy-e))/.2],1); N/=np.linalg.norm(N,axis=1,keepdims=True)
    geom(nme,P,N,uv.reshape(-1,2),m.ravel(),'boden_'+nme)
r,a=np.meshgrid([0.02,5,10,15.95],np.linspace(0,2*np.pi,97),indexing='ij'); x,y=r*np.cos(a),r*np.sin(a); flat('disc',x,y,np.stack([x/33+.5,y/33+.5],-1),0)
x,y=np.meshgrid([15.0,25,35,46.],[-6.15,0,6.15]); flat('arm',x,y,np.stack([(x-15)/31,y/(31*np.load(scene.OUT+'T_arm_H.npy',mmap_mode='r').shape[0]/4096)+.5],-1),0)
from ground import hoehe
a=np.linspace(0,np.pi/2,121); t=(np.linspace(0,1,41)**1.0)[:,None]; r0=45.05+noise3(np.stack([np.cos(a)*23,np.sin(a)*23,0*a],1)+3,2)*.5; R=r0+(84/np.maximum(np.cos(a),np.sin(a))-r0)*t; x,y=R*np.cos(a),R*np.sin(a); flat('land',x,y,np.stack([x/84,y/84],-1),0,hoehe(x,y))
# Aufstellung
from mathutils import Matrix,Euler
T=np.array([[1,0,0,0],[0,0,1,0],[0,-1,0,0],[0,0,0,1.]]); Ti=np.linalg.inv(T); O={}
for n,x,y,z,rx,ry,rz,sx,sy,sz,g in scene.layout():
    m=np.array(Matrix.LocRotScale((x,y,z),Euler((rx,ry,rz)),(sx,sy,sz))); O.setdefault(g+'|'+n,[]).append((T@m@Ti)[:3].astype(np.float32).ravel())
for k,v in O.items(): J['orte'][k]=put(np.array(v,np.float32))
open(W+'daten.bin','wb').write(B); json.dump(J,open(W+'daten.json','w')); print('bin MB',len(B)/1e6,'Teile',len(J['teile']),'Orte',sum(len(v) for v in O.values()), 'Dreiecke dreh',sum(len(v)*J['teile'][k.split('|')[1]]['i'][1]//3 for k,v in O.items() if k[0]=='d'),'land',sum(len(v)*J['teile'][k.split('|')[1]]['i'][1]//3 for k,v in O.items() if k[0]=='l'),'fest',sum(len(v)*J['teile'][k.split('|')[1]]['i'][1]//3 for k,v in O.items() if k[0]=='f'))
def tex(src,dst,px,q): 
    i=cv2.imread(src,-1); 
    if i.shape[1]>px: i=cv2.resize(i,(px,round(i.shape[0]*px/i.shape[1])),interpolation=cv2.INTER_AREA)
    cv2.imwrite(W+dst,i,[cv2.IMWRITE_WEBP_QUALITY,q])
for n in('disc','arm','land_menschen'): tex(scene.OUT+f'T_{n}_C.png',f'{n}_c.webp',4096,80); tex(scene.OUT+f'T_{n}_N.png',f'{n}_n.webp',2048 if n[:4]!='land' else 3072,80)
tex(scene.OUT+'T_disc_E.png','disc_e.webp',2048,75); tex(scene.OUT+'T_leaves.png','laub.webp',2048,85); tex(scene.OUT+'T_flame.png','flamme.webp',256,85); tex(scene.OUT+'T_banner.png','banner.webp',512,85)
def kante(g):
    """Kantenlicht, Fugen und Korn aus der Normalenkarte in die Farbe malen"""
    c=cv2.imread(KT+f'T_{g}_C.png').astype(np.float32)/255; n=cv2.imread(KT+f'T_{g}_N.png').astype(np.float32)/255*2-1; k=0
    for s,w in((1.5,.5),(5,.8),(14,1.)): b=cv2.GaussianBlur(n,(0,0),s); k=k+w*s*(cv2.Sobel(b[...,2],cv2.CV_32F,1,0,scale=.125)-cv2.Sobel(b[...,1],cv2.CV_32F,0,1,scale=.125))
    k=np.clip(k*1.2,-1,1); h,w=k.shape; gr=fbm((h,w),(h/26,w/26),4,5)*.10+fbm((h,w),(h/110,w/110),3,6)*.10; bg=(c.max(-1)<.01)[...,None]
    d=c*(1+gr+np.minimum(k,0)*.55)[...,None]; d=d+(np.array([.62,.72,.80],np.float32)-d)*np.clip(k*.38,0,.42)[...,None]; cv2.imwrite(KT+f'T_{g}_CK.png',(np.where(bg,c,np.clip(d,0,1))*255).astype(np.uint8))
for g in('stein','fels'): kante(g); tex(KT+f'T_{g}_CK.png',f'{g}_c.webp',{'stein':2048,'fels':3072}[g],82)
for g,px in(('stein',2048),('fels',3072),('metall',1024)):
    for s in 'CN': 
        if s=='N' or g=='metall': tex(KT+f'T_{g}_{s}.png',f'{g}_{s.lower()}.webp',px,80)
