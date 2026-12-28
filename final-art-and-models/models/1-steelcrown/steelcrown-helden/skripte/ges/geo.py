# subdivided skin + position/normal maps in UV space (face tile and back-of-head tile)
import sys; from hl import *; import cv2
def subdivide(name,levels=2):
    d=ict(); reset(); M=d['M']; F=d['F']; T=d['T']; q=np.load(name+'_fit.npz'); sel=np.isin(M,[0,1]); 
    # drop the mouth/eye sockets? keep, they belong to the back tile
    f=F[sel]; t=T[sel]; used=np.unique(f[f>=0]); mp=-np.ones(len(d['v']),int); mp[used]=np.arange(len(used)); f2=np.where(f>=0,mp[f],-1); uv=np.where(t[...,None]>=0,d['vt'][t],0)
    o=mesh('h',b(q['v'])[used],f2,uv,mi=M[sel],mats=[simple('a',(1,1,1)),simple('b',(1,1,1))]); 
    # weld seam duplicates
    import bmesh
    m=o.modifiers.new('s','SUBSURF'); m.levels=levels; m.uv_smooth='PRESERVE_BOUNDARIES'; m.boundary_smooth='ALL'
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); n=len(e.vertices); co=np.zeros(n*3); e.vertices.foreach_get('co',co); no=np.zeros(n*3); e.vertices.foreach_get('normal',no); L=np.zeros(len(e.loops),int); e.loops.foreach_get('vertex_index',L); u=np.zeros(len(e.loops)*2); e.uv_layers[0].data.foreach_get('uv',u); mi=np.zeros(len(e.polygons),int); e.polygons.foreach_get('material_index',mi)
    np.savez(f'{name}_sub{levels}.npz',v=co.reshape(-1,3),n=no.reshape(-1,3),F=L.reshape(-1,4),uv=u.reshape(-1,4,2),mi=mi); print('verts',n,'faces',len(mi))
def raster(name,tile,res,levels=2):
    s=np.load(f'{name}_sub{levels}.npz'); k=s['mi']==tile; F=s['F'][k]; uv=s['uv'][k]-[tile,0]; tri=np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]]); tu=np.concatenate([uv[:,[0,1,2]],uv[:,[0,2,3]]]); px=np.stack([tu[...,0]*res-.5,(1-tu[...,1])*res-.5],-1)
    I=np.full((res,res),-1,np.int32); q=np.ascontiguousarray(np.round(px*16).astype(np.int32))
    for i in range(len(q)): cv2.fillConvexPoly(I,q[i].copy().reshape(-1,1,2),i,cv2.LINE_8,4)
    y,x=np.nonzero(I>=0); i=I[y,x]; a,c,e=px[i,0],px[i,1],px[i,2]; D=(c-a)[:,0]*(e-a)[:,1]-(c-a)[:,1]*(e-a)[:,0]; D=np.where(abs(D)<1e-9,1e-9,D); X=np.stack([x,y],1)-a
    w1=(X[:,0]*(e-a)[:,1]-X[:,1]*(e-a)[:,0])/D; w2=((c-a)[:,0]*X[:,1]-(c-a)[:,1]*X[:,0])/D; w=np.clip(np.stack([1-w1-w2,w1,w2],1),0,1); w/=w.sum(1)[:,None]
    P=np.zeros((res,res,3),np.float32); N=P.copy(); P[y,x]=(s['v'][tri[i]]*w[...,None]).sum(1); N[y,x]=(s['n'][tri[i]]*w[...,None]).sum(1)
    np.savez(f'{name}_map{tile}_{res}.npz',P=P,N=N,ok=I>=0)
if __name__=='__main__':
    n=sys.argv[1]; subdivide(n,2); raster(n,0,2048); raster(n,1,1024)
