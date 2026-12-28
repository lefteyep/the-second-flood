"""Head from a fitted scan base (ICT-FaceKit, MIT): face shape from the landmarks of the sheet, colour from the sheet laid back on the skin and evened out.
kopf(name, c, sc, ...) -> parts in sheet px; c = (x,y,z) of the point between the eyes, sc = px per cm"""
from bk import *
import cv2
from scipy.spatial.transform import Rotation as Ro
D=None
def ict():
    global D
    D=D or dict(np.load('ict.npz')); return D
def subdiv(v,F,n):
    """Catmull-like smoothing subdivision of quads (F -1 = triangle)"""
    F=np.where(F[:,3:]<0,np.c_[F[:,:3],F[:,2]],F)
    import bpy
    me=bpy.data.meshes.new('s'); me.from_pydata(v.tolist(),[],[[int(i) for i in dict.fromkeys(f)] for f in F]); o=bpy.data.objects.new('s',me); bpy.context.scene.collection.objects.link(o); m=o.modifiers.new('m','SUBSURF'); m.levels=n; m.uv_smooth='NONE'; e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); P=np.empty(len(e.vertices)*3); e.vertices.foreach_get('co',P); Q=np.empty(len(e.loops),'i'); e.loops.foreach_get('vertex_index',Q); bpy.data.objects.remove(o); return P.reshape(-1,3),Q.reshape(-1,4)
def kopf(name,c,sc,level=2,skin=SKIN,photo=.85,frown=0.,paint=None,tilt=0.,bone='head',neck=-14.,rough=.52,age=0.):
    d=ict(); q=np.load(name+'_fit.npz'); v=q['v'].copy(); ex=list(d['ex'])
    p=q['pose']; f=float(q['f']); r=Ro.from_euler('yxz',p[:3])
    toimg=lambda P:(lambda z,w:np.stack([500+f*w[:,0]/z,500-f*w[:,1]/z],1))(p[5]*10-r.apply(P)[:,2],r.apply(P)+[p[3],p[4],0])
    def part(ms):
        F=d['F'][np.isin(d['M'],ms)]; i=np.unique(F[F>=0]); mp=np.zeros(len(v),int); mp[i]=np.arange(len(i)); return i,np.where(F>=0,mp[F],-1)
    i,F=part([0,1]); P,Q=subdiv(v[i],F,level)
    lm=np.load('corr.npz'); L=(v[lm['idx']]*lm['w'][...,None]).sum(1); eyes=(L[[33,133,263,362]]).mean(0)
    M=Ro.from_euler('x',tilt,degrees=True)
    put=lambda X:(lambda Y:np.stack([Y[...,2],Y[...,0],Y[...,1]],-1)*sc+A(*c))(M.apply(X-eyes))
    m=Part(put(P)*K,Q,skin,rough=rough,bone=bone,name='kopf').orient(); N=m.normals(); NI=np.stack([N[:,1],N[:,2],N[:,0]],-1)
    # colour from the sheet: sample both halves, prefer the side that faces the picture, take the broad light out
    im=cv2.imread(name+'_ref.png')[:,:,::-1].astype(np.float32)/255.; im=np.where(im<=.04045,im/12.92,((im+.055)/1.055)**2.4).astype(np.float32); smp=lambda X:np.stack([map_coordinates(im[...,k],[X[:,1],X[:,0]],order=1,mode='nearest') for k in range(3)],-1)
    a=smp(toimg(P)); b=smp(toimg(P*[-1,1,1])); C=(a+b)/2; lum=C.mean(1); 
    face=np.clip(1-np.maximum(0,np.linalg.norm((P-L[4]*[0,1,1]-[0,1.0,-6])/[7.2,9.2,8.5],axis=1)-.86)/.16,0,1)*np.clip((NI[:,2]-.12)/.3,0,1)       # where the drawing is trusted
    from scipy.spatial import cKDTree
    core=(face>.6); ref=np.median(C[core],0); C=C*(skin/ref)**.75; 
    n1=noise(P*8,.06,3); base=skin*(1+.12*n1+.10*noise(P*8,.25,5))[:,None]; g=lambda i_,rad,off=(0,0,0):np.exp(-((P*[1,1,1]-(L[i_]+np.array(off)))**2).sum(1)/rad**2)
    red=np.clip(g(50,1.9)+g(280,1.9)+1.1*g(4,1.2),0,1)[:,None]; base=lerp(base,base*np.array([1.25,.80,.74]),red*.6); lp=np.clip(sum(g(k,.5) for k in(13,14,17,0,61,291,37,267,84,314,39,269,181,405)),0,1)[:,None] if False else 0
    k=(face*photo)[:,None]; m.col=np.clip(lerp(base,C,k),.004,1); bump=(gauss_diff(C.mean(1),P)*face)
    Vn=.030*noise(P,2.6,11)+.02*noise(P,5.,12)+np.clip(bump,-.5,.35)*.10+age*(-.05*np.exp(-(noise(P*[1,.35,1],1.3,21)/.12)**2)); m.v=m.v+N*(Vn*sc*K)[:,None]
    m.rough=np.clip(rough+.10*noise(P,3.,4)-.08*red[:,0],.3,.8); out=[m]; m.P0=P
    if paint is not None: w=paint(P,L)*np.clip(NI[:,2]*3+.3,0,1); w=w*np.clip(.86+.5*noise(P,2.2,31),0,1); m.col=lerp(m.col,hexc('#8c1f1a'),w[:,None])
    # eyes: ball, iris, wet corner, lashes
    for ms,s in(([4,5],0),([6,7],1)):
        j,FE=part(ms); E=v[j]; ce=np.linalg.lstsq(np.c_[2*E,np.ones(len(E))],(E**2).sum(1),rcond=None)[0]; c0=ce[:3]; R0=np.sqrt(ce[3]+c0@c0); n=44; aa,bb=np.meshgrid(np.linspace(0,np.pi,n)**1.0,np.linspace(0,2*np.pi,2*n,endpoint=False),indexing='ij'); X=np.stack([np.sin(aa)*np.cos(bb),np.sin(aa)*np.sin(bb),np.cos(aa)],-1).reshape(-1,3); X=Ro.from_euler('x',tilt*-1+3,degrees=True).apply(X); e=Part(put(c0+X*R0*.985)*K,grid_f(n,2*n,False,True),hexc('#b3a594'),rough=.10,bone=bone,name='auge').orient(); t=aa.ravel(); fib=1+.35*np.sin(bb.ravel()*23)*np.sin(bb.ravel()*7+1); e.col=e.col*(1-.35*np.clip((t-.8)/.6,0,1))[:,None]; e.col=np.where((t<.50)[:,None],hexc('#4a2a12')*fib[:,None],e.col); e.col[t<.21]=.003; e.col[(t>.43)&(t<.53)]*=.35; out.append(e)
    j,FL=part([11]); fl=v[j]; FL=np.where(FL[:,3:]<0,np.c_[FL[:,:3],FL[:,2]],FL); 
    for a_ in([m],): pass
    m.lm=put(L); m.put=put; m.eyes=eyes; m.L0=L; m.toimg=toimg; return out,m
def gauss_diff(x,P,r=.35):
    from scipy.spatial import cKDTree
    t=cKDTree(P); s=np.arange(0,len(P)); d,i=t.query(P[s],k=40); w=np.exp(-(d/r)**2); y=(x[i]*w).sum(1)/w.sum(1); return np.tanh((x-y)/.05)
def ray(m,ph,z,o=0.):
    """nearest skin point in direction ph (0 front, + left) at height z (px): points and normals"""
    from scipy.spatial import cKDTree
    v=m.v/K; N=m.normals(); c=np.array([v[:,0].mean(),0]); a=np.arctan2(v[:,1]-c[1],v[:,0]-c[0]); t=cKDTree(np.c_[np.cos(a)*60,np.sin(a)*60,v[:,2]]); ph=np.asarray(ph,float); z=np.broadcast_to(z,ph.shape); r=np.hypot(v[:,0]-c[0],v[:,1]-c[1]); i=t.query(np.stack([np.cos(ph)*60,np.sin(ph)*60,z],-1),k=6)[1]; j=np.take_along_axis(i,np.argmax(r[i],-1)[...,None],-1)[...,0]; return v[j]+N[j]*o,N[j]
def brauen(m,n=260,th=1.,bone='head',col=HAIR,seed=5,ln=1.0,r=.05,lift=0.):
    """brow hairs as fine solid locks on the skin"""
    from scipy.spatial import cKDTree
    rg=np.random.default_rng(seed); P=m.P0; t=cKDTree(P); N=m.normals(); v=m.v/K; L=m.L0; O=[];DR=[];NN=[]; sc=np.linalg.norm(m.lm[263]-m.lm[33])/np.linalg.norm(L[263]-L[33])
    for up,lo in(([107,66,105,63,70],[55,65,52,53,46]),([336,296,334,293,300],[285,295,282,283,276])):
        u=rg.beta(1.,1.2,n); h=rg.normal(.45,.30*th,n).clip(-.3,1.2); I=lambda ids,u:np.stack([np.interp(u,np.linspace(0,1,5),L[ids][:,k]) for k in range(3)],-1); p=I(up,u)*h[:,None]+I(lo,u)*(1-h[:,None])+[0,lift,0]; al=nrm(I(up,np.minimum(u+.1,1))-I(up,np.maximum(u-.1,0))); d=nrm(al+np.stack([0*u,(.55*(1-u*1.6).clip(0)+.30-.75*h)*.7,0*u],-1)+rg.normal(0,.08,(n,3))); O.append(p);DR.append(d)
    O=np.concatenate(O);DR=np.concatenate(DR); i=t.query(O)[1]; w=nrm(m.put(O+DR)-m.put(O)); n_=N[i]; w=nrm(w-n_*(w*n_).sum(1,keepdims=True)); return locks(v[i]-n_*.02*sc,w+n_*.18,ln*sc*rg.uniform(.6,1.1,len(i)),r*sc*rg.uniform(.7,1.3,len(i)),-n_*.12,bone,'braue',col,seed+1,3,5,.7,.8,N=n_)
def bart(m,seed,n,mask,L0,r=.07,bone='head',col=HAIR,down=(0,-1.,.25),curl=.10,lay=2,name='bart',gather=0.,sides=4,seg=7,tone=(.6,1.35)):
    """beard hairs from the skin; mask(P,L)->0..1 density, L0(P,L)-> length cm"""
    rg=np.random.default_rng(seed); P=m.P0; N=m.normals(); v=m.v/K; L=m.L0; w=mask(P,L)*1.; Ar=np.ones(len(P)); i=rg.choice(len(P),n,p=w/w.sum()); NI=np.stack([N[i][:,1],N[i][:,2],N[i][:,0]],-1); sc=np.linalg.norm(m.lm[263]-m.lm[33])/np.linalg.norm(L[263]-L[33]); ln=L0(P[i],L); d=np.broadcast_to(np.array(down,float),(n,3))+0.; d=d+NI*.35; d[:,0]+=np.sign(P[i][:,0])*.10-gather*P[i][:,0]*.1; cl=np.stack([noise(P[i],.55,seed+k) for k in(1,2,3)],-1); d=nrm(d+cl*.45+rg.normal(0,.10,(n,3))); d=nrm(m.put(P[i]+d)-m.put(P[i])); b=nrm(N[i]); q=locks(v[i]-b*.1*sc,d+b*.10,ln*sc*rg.uniform(.7,1.2,n),r*sc*rg.uniform(.7,1.4,n),A(0,0,-.25)-b*.18+rg.normal(0,.10,(n,3)),bone,name,col,seed,sides,seg,.6,.72,curl,tone,N=nrm(b+A(.2,0,.1))); return q
