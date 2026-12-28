"""python game.py SIZE : high ox (ox.pkl) -> one texture set, low solids with baked wool, game wool per level, skinned GLB.
Texture layout: wool strips x 0..0.25 under y 0.25; cloth x 0..0.5875 above y 0.75; everything else baked into x 0.25..1, y 0..0.75 (y counted from the bottom)."""
import sys,time,json,struct,io,pickle,os,numpy as np,bpy; from base import *; import look,ox,gear as ge,weights as wt,wool as wo
from PIL import Image
T0=time.time(); log=lambda *a:print(round(time.time()-T0,1),*a,flush=True)
def tris(o): return sum(len(p.vertices)-2 for p in o.data.polygons)
def arr(me,what='vertices',key='co',k=3,ty='f'): a=np.empty(len(getattr(me,what))*k,ty); getattr(me,what).foreach_get(key,a); return a.reshape(-1,k) if k>1 else a
def active(*o): bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in o]; bpy.context.view_layer.objects.active=o[0]
def deci(o,want):
    for _ in range(4):
        t=tris(o)
        if t<=want*1.03: break
        d=o.modifiers.new('d','DECIMATE'); d.ratio=want/t; d.use_collapse_triangulate=True; active(o); bpy.ops.object.modifier_apply(modifier='d')
    return o
# name: triangles near, texture density, name of the mirrored twin shares the texture
PKL=os.environ.get('PKL','/root/w/ox.pkl'); OUT_=os.environ.get('PRE','/root/w/'); TENT='tent' in PKL; RAM='ram' in PKL
PLAN=dict(plank=(40,.8),rail=(1300,.8),beam=(70,.7),post=(26,.8),lash=(22,.6),wall=(900,.55),roof=(2600,1.25),dome=(700,1.3),pole=(110,1.),banner=(800,1.25),hem=(60,.8),tassel=(28,.8),pennant=(150,.9),chestrope=(520,.9),buckle=(130,1.2),wrap=(300,1.3),gem=(90,1.3),shell=(6500,.55),headskin=(6500,1.75),legshell=(2300,.8),hoof=(330,1.1),horn=(2300,1.5),brow=(2600,2.0),eye=(220,2.2),rope=(None,1.0),ring=(130,1.),strap=(700,1.),amber=(170,1.35),cap=(90,1.),hook=(60,.8),stud=(24,.8),saddle=(900,1.),cantle=(260,1.),ear=(110,1.))
if TENT: PLAN.update(hook=(14,.5),stud=(12,.5),cap=(36,.7),amber=(90,1.),shell=(5500,.6),legshell=(2300,.8),hem=(36,.5),gem=(60,1.))
if RAM: PLAN.update(shell=(7500,.55),brow=(5200,2.3),cape=(6400,1.35),plate=(620,1.45),tip=(420,1.1),strap=(340,.9),stud=(26,.7),amber=(200,1.2),gem=(60,1.),buckle=(170,1.2),hook=(40,.5),cap=(70,.8),wrap=(340,1.3),horn=(2600,1.4))
def lows(O):
    """list of (name, mesh object, high source indices, mirror flag, bone)"""
    out=[]; P=O['parts']; seen=set(); T,L=O['T'],O['L']
    def ob(n,v,f): u=np.unique(f); m=np.full(len(v),-1); m[u]=np.arange(len(u)); return look.ob(look.me_(n,v[u],m[f]))   # loose points stop the reduction
    W=Vol(T.lo,T.lo+(T.n-1)*T.vox,T.vox); W.d=T.d-F(.045); v,f=W.mesh(); f=orient(v,f); c=v[f].mean(1); hid=c[:,2]>9 if RAM else (c[:,0]<0)&(c[:,2]>1.52) if TENT else (c[:,0]<-.16)&(c[:,2]>.90); hid|=(c[:,2]<1.36)&(not TENT)&(np.abs(c[:,1])<.17)&(c[:,2]>.85)&(c[:,2]<1.36)&(c[:,0]>.93); f=f[~hid]; out.append(('shell',deci(ob('shell',v,f),PLAN['shell'][0]),'torso',False))
    for k in 'FH':
        V=O['L'][k]; W=Vol(V.lo,V.lo+(V.n-1)*V.vox,V.vox); z=W.z[None,None,:]; W.d=V.d-(.012+.026*st(.12,.24,z)+.006).astype(F); v,f=W.mesh(); f=orient(v,f); c=v[f].mean(1); f=f[(c[:,2]>.075)&(c[:,2]<1.02)]; out.append(('legshell',deci(ob('leg'+k,v,f),PLAN['legshell'][0]),'leg'+k+'L',True))
    n=0; i=0
    while i<len(P):
        p=P[i]; nm=p['n']; tw=i+1<len(P) and P[i+1]['n']==nm and len(P[i+1]['v'])==len(p['v']) and np.allclose(P[i+1]['v'][:50]*[1,-1,1],p['v'][:50],atol=1e-6)
        if nm not in ('skin','legskin','blanket','lid'):
            f=p['f']; v=p['v']; want=PLAN[nm][0]
            if nm=='rope': want=max(120,int(len(f)*.055))
            o=ob(nm,v,f); o['src']=i; out.append((nm,deci(o,want),p['b'],tw))
        i+=2 if tw else 1
    return out
def cage_groups(O):
    pass
def strip_uv(uv): return np.c_[uv[:,0]*.25,uv[:,1]*.746+.002]
def make(SIZE=2048):
    O=pickle.load(open(PKL,'rb')); rg=np.random.default_rng(4); look.clear(); sc=bpy.context.scene; L=lows(O); log('low parts',len(L),sum(tris(o) for _,o,_,_ in L)); cnt={}; [cnt.__setitem__(n,cnt.get(n,0)+tris(o)) for n,o,_,_ in L]; print(cnt)
    # ---- unwrap all solids into one square
    dens=[]; 
    for k,(n,o,b,m) in enumerate(L): a=o.data.attributes.new('part','INT','FACE'); a.data.foreach_set('value',np.full(len(o.data.polygons),k,'i'))
    J=[]; 
    for n,o,b,m in L: c=o.copy(); c.data=o.data.copy(); bpy.context.collection.objects.link(c); J.append(c)
    active(*J); bpy.ops.object.join(); A=bpy.context.object; A.data.validate(); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=float(os.environ.get('AL','1.25')),island_margin=0,area_weight=.3,scale_to_bounds=False); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
    pt=np.empty(len(A.data.polygons),'i'); A.data.attributes['part'].data.foreach_get('value',pt); uvl=A.data.uv_layers.active; u=np.empty(len(A.data.loops)*2,'f'); uvl.uv.foreach_get('vector',u); u=u.reshape(-1,2); lt=np.array([p.loop_total for p in A.data.polygons]); s=np.array([PLAN[L[k][0]][1] for k in range(len(L))])[np.repeat(pt,lt)]; uvl.uv.foreach_set('vector',(u*s[:,None]).astype('f').ravel()); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True,margin=float(os.environ.get('MG','.0005' if TENT else '.0014')),shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT'); uvl=A.data.uv_layers.active; uvl.uv.foreach_get('vector',u.ravel()) if False else None
    u=np.empty(len(A.data.loops)*2,'f'); uvl.uv.foreach_get('vector',u); u=u.reshape(-1,2); u=u*([.748,.996] if TENT else [.748,.748])+[.251,.001]; uvl.uv.foreach_set('vector',u.astype('f').ravel()); A.data.update(); log('unwrapped, filled',round(float(uvarea(A)),3))
    if SIZE<9:
        import bmesh; bm=bmesh.new(); bm.from_mesh(A.data); ul=bm.loops.layers.uv.active; lay=bm.faces.layers.int['part']; seen=set(); from collections import Counter; c=Counter()
        for q in bm.faces:
            if q.index in seen: continue
            st_=[q]; seen.add(q.index); c[L[q[lay]][0]]+=1
            while st_:
                g=st_.pop()
                for l in g.loops:
                    for m in l.edge.link_loops:
                        if m.face.index not in seen and (m.link_loop_next[ul].uv-l[ul].uv).length<1e-6: seen.add(m.face.index); st_.append(m.face)
        print(c); return
    # ---- high side: solids with attributes, wool with strips; soft shadow per point
    hi=[]; V_=[]; N_=[]
    for i,p in enumerate(O['parts']): V_.append(p['v']); N_.append(normals(p['v'],p['f']))
    R=[]
    for g in O['wool']: v,f,uv,N,_=ox.ribs(g,np.random.default_rng(1)); R.append((g,v,f,uv,N)); V_.append(v); N_.append(g['N'][_] if True else N)
    ao=occl(V_,N_); log('soft shadow')
    z=np.load('/root/w/strips.npz'); im=look.image('sc',z['c'],False); inn=look.image('sn',z['n'],False)
    ms,mw=bakemat(None,None),bakemat(im,inn); n=len(O['parts'])
    for i,p in enumerate(O['parts']): me=look.me_('H'+p['n'],p['v'],p['f']); look.attr(me,'C',np.c_[srgb(p['C']),ao[i]]); look.attr(me,'M',np.c_[p['M'][:,:3],p['t']]); me.materials.append(ms); o=look.ob(me); o['b']=p['b']; o['n']=p['n']; hi.append(o)
    for (g,v,f,uv,N),a in zip(R,ao[n:]): me=look.me_('W'+g['n'],v,f,uv,N); look.attr(me,'C',np.c_[np.ones((len(v),3)),a]); look.attr(me,'M',np.c_[np.tile([.78,0,0],(len(v),1)),0*a]); me.materials.append(mw); o=look.ob(me); o['b']=g['b']; o['n']='W'+g['n']; hi.append(o)
    # ---- bake part by part so that neighbours never leak in
    rounds=[]
    for k,(nm,o,b,m) in enumerate(L):
        if nm=='shell': src=[h for h in hi if h['n'] in ('Wmane','Wbody')]; ex=.13
        elif nm=='legshell': src=[h for h in hi if (h['n']=='Wleg'+b[3] or h['n']=='legskin') and h['b']==b]; ex=.06
        elif nm=='headskin': src=[h for h in hi if h['n'] in ('Wface','headskin','lid')]; ex=.035
        else: src=[hi[o['src']]]; ex=.006 if nm in ('amber','cap','hook','stud','ring','rope','eye','ear') else .012
        rounds.append((k,src,ex))
    # small separate parts can share one round when they cannot reach each other
    img=bake(A,pt,rounds,hi,SIZE); log('baked')
    # ---- cloth painted straight into its corner, strips copied in
    S=SIZE; C,OR,NO,TT=img; tm=TT[...,0].copy()
    if not TENT: tm=paint(O,S,C,OR,NO)
    strips(z,S,C,OR,NO); save(A,u,pt,L,C,OR,NO,tm)
def paint(O,S,C,OR,NO):
    w,h=int(S*.5875),int(S*.25); cl=O['cloth']; pm=cl['P'].max(); Pp=np.linspace(-pm,pm,w)[None,:]*np.ones((h,1)); SS=np.linspace(0,ge.SMAX-.004,h)[:,None]*np.ones((1,w)); hem,cream,cc,team,wv=ge.pattern(Pp,SS,-pm,pm); th=.0085
    wx,wy=.034,.026; xx=Pp/wx+.10*noise(np.stack([Pp*2,SS*2,0*SS],-1).reshape(-1,3),1.5,6).reshape(Pp.shape); fx=np.abs((xx%1)-.5)*2; ph=(SS/wy-.55*(1-fx)+.13*np.sin(np.floor(xx)*2.4))%1; loop=np.sqrt(np.clip(1-(2*ph-1)**2,0,1)); leg=np.clip(1-((fx-.52)/.52)**2,0,1); knit=np.clip(loop*.6+.4,0,1)*leg**.7   # knitted stitches, one V per column
    H=knit*.0042+cream*.004+.0018*gaussian_filter(np.random.default_rng(2).random((h,w)),1.0); red=(~cream.astype(bool))&(team>.5); yv=cc.mean(-1); yv=np.clip(yv/np.median(yv[red]),.7,1.3); cc=np.where(red[...,None],.44*yv[...,None]*np.array([1.45,.86,.66]),np.where(cream.astype(bool)[...,None],np.array([.611,.407,.246])*.74,cc)); ch=1; warp=.15+.95*knit; weft=warp
    H=gaussian_filter(H,(.6,.6)); px=2*pm/w; gx,gy=np.gradient(H,axis=1)/px,np.gradient(H,axis=0)/((ge.SMAX-.004)/h); nn=nrm(np.dstack([-gx,gy,np.ones_like(H)]))*.5+.5; fz=noise(np.stack([Pp*3,SS*30,0*SS],-1).reshape(-1,3),1,4).reshape(Pp.shape)*.10; cc=cc*(.62+.42*np.where(ch>0,warp,weft)+fz)[...,None]; pel=1-.55*np.exp(-np.maximum(SS-.36,0)/.05)*(SS>.30); aoC=np.clip(pel,0,1)*np.where(SS<.36,.45,1)
    tm=np.zeros((S,S),F); tm[:h,:w]=np.where(cream,0,np.where(red,1.,team)); C[:h,:w]=srgb(np.clip(cc,0,1)); OR[:h,:w]=np.dstack([aoC,.93*np.ones_like(H),0*H]); NO[:h,:w]=nn
    return tm
def strips(z,S,C,OR,NO):
    sw,sh=S//4,int(S*.75); f=lambda a:np.dstack([np.asarray(Image.fromarray(a[...,k].astype(F)).resize((sw,sh),Image.BOX)) for k in range(3)]); C[S-sh:,:sw]=f(z['c']); nz=nrm(f(z['n'])*2-1); NO[S-sh:,:sw]=nz*.5+.5; hh=np.asarray(Image.fromarray(z['h']).resize((sw,sh),Image.BOX)); t=np.linspace(0,1,sh)[:,None]; OR[S-sh:,:sw]=np.dstack([np.clip((.50+.5*st(0,.45,t))*(.75+.3*hh),0,1),.80-.12*hh,0*hh])
def save(A,u,pt,L,C,OR,NO,tm):
    np.savez(OUT_+'tex.npz',C=C.astype(F),O=OR.astype(F),N=NO.astype(F),T=tm)
    # ---- low solids as arrays
    me=A.data; me.calc_loop_triangles(); lt_=np.empty(len(me.loop_triangles)*3,'i'); me.loop_triangles.foreach_get('loops',lt_); lp=np.empty(len(me.loops),'i'); me.loops.foreach_get('vertex_index',lp); pi=np.empty(len(me.loop_triangles),'i'); me.loop_triangles.foreach_get('polygon_index',pi)
    pickle.dump(dict(v=arr(me).astype(float),f=lp[lt_].reshape(-1,3),uv=u[lt_].reshape(-1,3,2),part=pt[pi],meta=[(n,b,m) for n,_,b,m in L]),open(OUT_+'low.pkl','wb')); bpy.ops.wm.save_as_mainfile(filepath='/root/w/low.blend') if 0 else None; log('done')
srgb=lambda C:np.where(C<=.0031308,C*12.92,1.055*np.maximum(C,1e-8)**(1/2.4)-.055)
def uvarea(A):
    u=np.empty(len(A.data.loops)*2,'f'); A.data.uv_layers.active.uv.foreach_get('vector',u); u=u.reshape(-1,2); A.data.calc_loop_triangles(); t=np.empty(len(A.data.loop_triangles)*3,'i'); A.data.loop_triangles.foreach_get('loops',t); q=u[t].reshape(-1,3,2); a=q[:,1]-q[:,0]; b=q[:,2]-q[:,0]; return np.abs(a[:,0]*b[:,1]-a[:,1]*b[:,0]).sum()/2
def occl(V,N,cell=.012):
    P=np.concatenate([v[::1] for v in V]); lo=P.min(0)-.2; n=np.ceil((P.max(0)+.2-lo)/cell).astype(int)+1; i=((P-lo)/cell+.5).astype(int); g=np.zeros(n,F); g[i[:,0],i[:,1],i[:,2]]=1; lev=[(gaussian_filter(g,s),d,k) for s,d,k in ((1.4,.028,1.5),(4.,.075,2.0))]; out=[]
    for v,m in zip(V,N):
        o=0
        for G,d,k in lev: o=o+k*np.clip(map_coordinates(G,((v+m*d-lo)/cell).T,order=1)-.30*map_coordinates(G,((v-m*d-lo)/cell).T,order=1),0,1)
        out.append(np.clip(1-o,.15,1))
    return out
def bakemat(tex,nor):
    m=bpy.data.materials.new('bk'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; Lk=nt.links.new; c=N('ShaderNodeAttribute'); c.attribute_name='C'; k=N('ShaderNodeAttribute'); k.attribute_name='M'; s=N('ShaderNodeSeparateColor'); Lk(k.outputs[0],s.inputs[0]); col=c.outputs[0]
    if tex: i=N('ShaderNodeTexImage'); i.image=tex; col=i.outputs[0]
    mu=N('ShaderNodeMath'); mu.operation='MULTIPLY_ADD'; Lk(c.outputs['Alpha'],mu.inputs[0]); mu.inputs[1].default_value=.42; mu.inputs[2].default_value=.60; x=N('ShaderNodeVectorMath'); x.operation='SCALE'; Lk(col,x.inputs[0]); Lk(mu.outputs[0],x.inputs['Scale']); cm=N('ShaderNodeCombineColor'); Lk(c.outputs['Alpha'],cm.inputs[0]); Lk(s.outputs[0],cm.inputs[1]); Lk(s.outputs[1],cm.inputs[2])
    e=N('ShaderNodeEmission'); e.name='E'; b=N('ShaderNodeBsdfDiffuse'); o=N('ShaderNodeOutputMaterial'); o.name='O'; Lk(x.outputs[0],e.inputs[0]); r1=N('NodeReroute'); r1.name='rc'; Lk(x.outputs[0],r1.inputs[0]); r2=N('NodeReroute'); r2.name='ro'; Lk(cm.outputs[0],r2.inputs[0]); b.name='B'; r3=N('NodeReroute'); r3.name='rt'; Lk(k.outputs['Alpha'],r3.inputs[0])
    if nor: i=N('ShaderNodeTexImage'); i.image=nor; q=N('ShaderNodeNormalMap'); q.inputs[0].default_value=.9; Lk(i.outputs[0],q.inputs[1]); Lk(q.outputs[0],b.inputs['Normal'])
    Lk(e.outputs[0],o.inputs[0]); return m
def bake(A,pt,rounds,hi,S):
    sc=bpy.context.scene; sc.render.engine='CYCLES'; cy=sc.cycles; cy.device='CPU'; cy.use_denoising=False; cy.max_bounces=0; b=sc.render.bake; b.use_selected_to_active=True; b.margin=0; b.use_clear=False; tm=bpy.data.materials.new('t'); tm.use_nodes=True; tex=tm.node_tree.nodes.new('ShaderNodeTexImage'); tm.node_tree.nodes.active=tex
    # merge rounds: small far apart parts together
    G=[]; 
    for r in rounds:
        big=r[2]>.012
        if big: G.append([r]); continue
        def box(q): v=np.concatenate([arr(h.data) for h in q[1]]); return v.min(0)-.03,v.max(0)+.03
        bx=box(r); 
        for g in G:
            if g[0][2]<=.012 and all(((bx[0]>o[3][1])|(bx[1]<o[3][0])).any() for o in g): g.append((*r,bx)); break
        else: G.append([(*r,bx)])
    log('bake rounds',len(G)); lows=[]
    for g in G:
        l=A.copy(); l.data=A.data.copy(); bpy.context.collection.objects.link(l); import bmesh; bm=bmesh.new(); bm.from_mesh(l.data); keep={r[0] for r in g}; lay=bm.faces.layers.int['part']; bmesh.ops.delete(bm,geom=[q for q in bm.faces if q[lay] not in keep],context='FACES'); bm.to_mesh(l.data); bm.free(); l.data.materials.clear(); l.data.materials.append(tm); l.hide_render=True; lows.append(l)
    A.hide_render=True; res=[]
    for h in hi: h.hide_render=True
    for ch,sp in (('c',6),('o',4),('n',5),('t',2)):
        i=bpy.data.images.new(ch,S,S,alpha=False,float_buffer=True); i.colorspace_settings.name='Non-Color'; i.pixels.foreach_set(np.full(S*S*4,-9,F)); i.update(); tex.image=i; cy.samples=sp
        for m in {h.data.materials[0].name for h in hi}:
            nt=bpy.data.materials[m].node_tree; nt.links.new(nt.nodes['B' if ch=='n' else 'E'].outputs[0],nt.nodes['O'].inputs[0]); nt.links.new(nt.nodes[dict(o='ro',t='rt').get(ch,'rc')].outputs[0],nt.nodes['E'].inputs[0])
        for g,l in zip(G,lows):
            src=[]; [src.append(h) for r in g for h in r[1] if not any(h is q for q in src)]
            for h in src: h.hide_render=False
            l.hide_render=False; b.cage_extrusion=max(r[2] for r in g); b.max_ray_distance=b.cage_extrusion*2+.04; active(l,*src); bpy.ops.object.bake(type='NORMAL' if ch=='n' else 'EMIT'); l.hide_render=True
            for h in src: h.hide_render=True
        a=np.empty(S*S*4,F); i.pixels.foreach_get(a); a=a.reshape(S,S,4)[::-1,:,:3].copy(); ok=a[...,0]>-5; from scipy.ndimage import distance_transform_edt as dt; j=dt(~ok,return_distances=False,return_indices=True); a=a[j[0],j[1]]; res.append(np.clip(a,0,1)); log('channel',ch,round(ok.mean(),3))
    return res
if __name__=='__main__': make(int(sys.argv[1]) if len(sys.argv)>1 else 2048)
