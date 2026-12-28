"""far levels: one closed skin round the near level (voxels), thinned; every corner takes texture place, joints and weights from the nearest place of the near level"""
import numpy as np,bpy,rauk
from scipy.spatial import cKDTree
SKIP={'fur','mane','fringe','rivet','wrap','guard2','plate','tongue','eye','lid'}
GR=[('L',),('R',),()]      # left arm with hammer, right arm, the rest: apart, so that no hand sticks to the skirt
def side(b): return 0 if b in('armL','foreL','handL','itemL','clawL') else 1 if b in('armR','foreR','handR','itemR','clawR') else 2
def far(S,goal,vox=1.3):
    import game_rauk as g; jn=np.array([side(b) for b in g.NAMES]); w3=np.stack([(S['W']*(jn[S['J'].astype(int)]==k)).sum(1) for k in range(3)],1); fw=w3[S['F'].reshape(-1,3)].mean(1); out=[]; V0=0
    for k,sh in((0,.36),(1,.12),(2,.52)):
        m=np.repeat(fw[:,k]>.3,3); Q=dict(S,F=S['F'].reshape(-1)[m],U=S['U'][m],N=S['N'][m]); r=far_(Q,goal*sh,vox,k); r['F']=r['F'].reshape(-1,3)+V0; V0+=len(r['P']); out.append(r)
    return {a:np.concatenate([o[a] for o in out]) for a in('P','F','U','N','J','W')}
def parts():
    import pickle
    for k in rauk.GROUPS:
        if k!='fur': yield from pickle.load(open(f'{rauk.CACHE}/{k}_1.8.pkl','rb'))
def far_(S,goal,vox,grp):
    P=S['P'].astype(float); F=S['F'].reshape(-1,3); bpy.ops.wm.read_factory_settings(use_empty=True); N=S['N'].reshape(-1,3,3); VN=np.zeros_like(P); np.add.at(VN,F.ravel(),N.reshape(-1,3)); VN/=np.maximum(np.linalg.norm(VN,axis=1,keepdims=True),1e-9); q=P[F]; g=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]); s=np.sign((g*N.sum(1)).sum()); f=F if s>0 else F[:,::-1]
    
    v=[];t=[];n0=0
    for x in parts():
        if x.name in SKIP or side(x.bone)!=grp: continue
        ff=np.asarray(x.f); ff=ff if ff.shape[1]==3 else np.r_[ff[:,[0,1,2]],ff[:,[0,2,3]]]; th=.45 if x.name in('cape','scarf','rag','flap') else .25; nn=x.normals(); v.append(x.v*100+nn*th); t.append(ff+n0); n0+=len(x.v)
    v=np.concatenate(v)*[1,-1,1]; t=np.concatenate(t)[:,::-1]; t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])]
    me=bpy.data.meshes.new('m'); me.vertices.add(len(v)); me.vertices.foreach_set('co',v.astype('f').ravel()); me.loops.add(len(t)*3); me.loops.foreach_set('vertex_index',t.astype('i').ravel()); me.polygons.add(len(t)); me.polygons.foreach_set('loop_start',np.arange(0,len(t)*3,3,dtype='i')); me.update(calc_edges=True); o=bpy.data.objects.new('m',me); bpy.context.collection.objects.link(o); bpy.context.view_layer.objects.active=o; o.select_set(True)
    m=o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=vox; bpy.ops.object.modifier_apply(modifier='r')
    import bmesh; bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); seen=set(); keep=[]      # inner pockets and crumbs out: keep the pieces whose volume is positive and large
    for v in bm.verts:
        if v.index in seen: continue
        st=[v]; seen.add(v.index); c=[]
        while st:
            a=st.pop(); c.append(a)
            for e in a.link_edges:
                b=e.other_vert(a)
                if b.index not in seen: seen.add(b.index); st.append(b)
        fs={x for a in c for x in a.link_faces}; vol=sum(x.calc_center_median().dot(x.normal)*x.calc_area() for x in fs)/3
        keep.append((vol,c))
    big=max(abs(v) for v,_ in keep); print('pieces',len(keep),[round(v) for v,_ in sorted(keep,key=lambda x:-abs(x[0]))[:6]]); sg=np.sign(max(keep,key=lambda x:abs(x[0]))[0])
    for v,c in keep:
        if v*sg<25: bmesh.ops.delete(bm,geom=c,context='VERTS')
    bm.to_mesh(o.data); bm.free(); full=o.data.copy()
    for _ in range(4):
        o.data.calc_loop_triangles(); t=len(o.data.loop_triangles)
        if t<=goal*1.02: break
        m=o.modifiers.new('d','DECIMATE'); m.ratio=goal/t; m.use_collapse_triangulate=True; bpy.ops.object.modifier_apply(modifier='d')
    M=o.data; M.calc_loop_triangles(); V=np.empty(len(M.vertices)*3,'f'); M.vertices.foreach_get('co',V); V=V.reshape(-1,3).astype(float); G=np.empty(len(M.loop_triangles)*3,'i'); M.loop_triangles.foreach_get('vertices',G); G=G.reshape(-1,3)
    # dense samples of the near level
    rg=np.random.default_rng(1); ar=np.linalg.norm(g,axis=1); i=rg.choice(len(F),400000,p=ar/ar.sum()); b=rg.dirichlet((1,1,1),400000); X=(q[i]*b[...,None]).sum(1); U=(S['U'].reshape(-1,3,2)[i]*b[...,None]).sum(1); n=(N[i]*b[...,None]).sum(1); w=b.argmax(1); vi=F[i,w]; T=cKDTree(X)
    p=V[G]; fn=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]); fn/=np.maximum(np.linalg.norm(fn,axis=1,keepdims=True),1e-9); vn=np.zeros_like(V); np.add.at(vn,G.ravel(),np.repeat(fn,3,0)); vn/=np.maximum(np.linalg.norm(vn,axis=1,keepdims=True),1e-9)
    def near(Q,D):
        d,j=T.query(Q,k=24); c=d-1.2*np.einsum('kjx,kx->kj',n[j],D)*1.; k=c.argmin(1); return j[np.arange(len(Q)),k]
    c=p.mean(1); jc=near(c,fn); e=p*.72+c[:,None]*.28; jv=near(e.reshape(-1,3),np.repeat(fn,3,0)).reshape(-1,3); u=U[jv].copy(); size=np.linalg.norm(p-c[:,None],axis=2).max(1); uu=S['U'].reshape(-1,3,2); du=uu[:,1]-uu[:,0]; dv=uu[:,2]-uu[:,0]; dens=np.sqrt(np.median(np.abs(du[:,0]*dv[:,1]-du[:,1]*dv[:,0])/np.maximum(ar,1e-9)))
    bad=np.linalg.norm(u-U[jc][:,None],axis=2).max(1)>size*dens*1.8; u[bad]=U[jc][bad][:,None]; print('far',len(G),'one colour',round(bad.mean(),2))
    k=vi[near(V,vn)]; cn=vn[G]; cn=np.where((cn*fn[:,None]).sum(-1,keepdims=True)<.35,fn[:,None],cn); o2=G
    qs=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]); out=(qs*cn.sum(1)).sum()
    if s<0: o2=G[:,::-1]; u=u[:,::-1]; cn=cn[:,::-1]
    return dict(P=V,F=o2,U=u.reshape(-1,2),N=cn.reshape(-1,3),J=S['J'][k],W=S['W'][k])
