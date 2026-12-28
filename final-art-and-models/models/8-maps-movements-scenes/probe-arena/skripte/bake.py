"""Leichte Netze + eingebackene Texturen. Ausgabe: out/kit/*.png, kit_low.npz, kit_high.npz"""
import sys,os,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import geo,scene,bpy,numpy as np; from geo import mesh
os.makedirs('/root/w/out/kit',exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; scene.BAKE=True; scene.banner_tex()
geo.LOW=True; scene.kit(); LO={k:v for k,v in scene.RAW.items() if len(v[0])==4}; geo.LOW=False; scene.RAW.clear(); scene.COL.clear(); K=scene.kit(); HI={k:v for k,v in scene.RAW.items() if len(v[0])==4}
G={'stein':(['Werkstein'],4096,1.),'fels':(['Fels'],4096,1.),'metall':(['Eisen','Messing'],1024,1.)}
def pack(names,px):
    """Regalpacker: Inseln aller Teile in ein Quadrat"""
    ch=[]
    for n in names:
        uv,ci=LO[n][0][2:]
        for c in np.unique(ci): q=uv[ci==c].reshape(-1,2); ch.append((n,c,q.min(0),np.ptp(q,axis=0)))
    lo,hi=1e-3,3.
    def tryp(s,emit=False):
        g=6/px; x=y=g; row=0; out={}
        for n,c,m,d in sorted(ch,key=lambda t:-min(t[3])):
            rot=d[1]>d[0]; w,h=(d[::-1] if rot else d)*s
            if x+w+g>1: x=g; y+=row+g; row=0
            if x+w+g>1 or y+h+g>1: return None
            out[n,c]=(m,rot,np.array([x,y])); x+=w+g; row=max(row,h)
        return out
    for _ in range(26):
        mid=(lo+hi)/2; lo,hi=(mid,hi) if tryp(mid) else (lo,mid)
    return lo,tryp(lo)
def apply(uv,ci,n,s,pl):
    o=np.empty_like(uv)
    for c in np.unique(ci): m,rot,p=pl[n,c]; q=(uv[ci==c]-m)*s; o[ci==c]=(q[...,::-1] if rot else q)+p
    return o
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=6; sc.cycles.use_denoising=False; low={};high={}
def img(name,px,col): i=bpy.data.images.new(name,px,px,alpha=False); i.colorspace_settings.name='sRGB' if col else 'Non-Color'; return i
for g,(mats,px,_) in G.items():
    names=[n for n in HI if HI[n][1] in mats]; s,pl=pack(names,px); print(g,len(names),'px/m',round(s*px)); t=time.time()
    ho=[];parts=[];U=[]; x=0
    for n in names:
        (p,f,uv,ci),mat=HI[n]; r=np.ptp(p,axis=0).max(); x+=r/2+2; o=bpy.data.objects.new(n,K[n]); o.location=(x,0,0); sc.collection.objects.link(o); ho.append(o)
        uh=apply(uv,ci,n,s,pl); (p2,f2,uv2,ci2),_m=LO[n]; ul=apply(uv2,ci2,n,s,pl); low[n]=(p2,f2,ul,g); high[n]=(p,f,uh,g); parts.append((p2+np.array([x,0,0],np.float32),f2)); U.append(ul); x+=r/2+2
    import pickle; pickle.dump((low,high),open('/root/w/out/kit/kit.pkl','wb')) if g=='metall' or len(sys.argv)<2 else 0
    p,f=geo.join(parts); lm=bpy.data.materials.new('Low'+g); lm.use_nodes=True; nt=lm.node_tree; tn=nt.nodes.new('ShaderNodeTexImage'); nt.nodes.active=tn
    lo=bpy.data.objects.new('low',mesh('low',p,f,np.concatenate(U).reshape(-1,2),lm)); sc.collection.objects.link(lo); bpy.context.view_layer.update()
    for o in ho: o.select_set(True)
    lo.select_set(True); bpy.context.view_layer.objects.active=lo
    for typ in('EMIT','NORMAL'):
        fn=f'/root/w/out/kit/T_{g}_{"C" if typ=="EMIT" else "N"}.png'
        if os.path.exists(fn): continue
        sc.cycles.samples=6 if typ=='EMIT' else 2
        for mn in mats: m,c,sh=scene.COL[mn]; on=[q for q in m.t.nodes if q.type=='OUTPUT_MATERIAL'][0]; m.t.links.new(m.n('Emission',{0:c}).outputs[0] if typ=='EMIT' else sh,on.inputs[0])
        im=img(g+typ,px,typ=='EMIT'); tn.image=im; ce,rd={'stein':(.05,.12),'fels':(.45,1.1),'metall':(.05,.12)}[g]
        bpy.ops.object.bake(type=typ,use_selected_to_active=True,cage_extrusion=ce,max_ray_distance=rd,margin=5,normal_space='TANGENT'); im.filepath_raw=f'/root/w/out/kit/T_{g}_{"C" if typ=="EMIT" else "N"}.png'; im.file_format='PNG'; im.save(); print(typ,round(time.time()-t,1),flush=True)
    for o in ho+[lo]: bpy.data.objects.remove(o)

