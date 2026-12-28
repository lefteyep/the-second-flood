"""python orcglb.py Name out.glb texture levels(0,1,2): .fig + textures -> skinned GLB with flat joints b0.. (SKELETT.md; NEST=1: named and nested), several detail levels (LOD0..),
team mask in the alpha of the colour texture (game format) and as extras.teamMask"""
import sys,os,io,json,struct,numpy as np
from PIL import Image
import fig2glb as f2, importlib; g=importlib.import_module(os.environ.get('RIG','game_orc'))
Image.MAX_IMAGE_PIXELS=None; FLAT=not os.environ.get('NEST'); f2.OUT=os.environ.get('OUTD','/root/w/out')
def far(L,name,goal=8000):
    """farthest level: chain links and the smallest loose pieces go until the goal is met; body, cloth, anvil, head and most of the mane stay"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    F=L['F'].reshape(-1,3); P=L['P']; _,u=np.unique(np.round(P,2),axis=0,return_inverse=True); u=u.ravel(); G=u[F]; m=u.max()+1; e=np.r_[G[:,:2],G[:,1:]]; k,l=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(m,m)),False); c=l[G[:,0]]; t=np.bincount(c,minlength=k)
    o=np.asarray(Image.open(f'{f2.OUT}/T_{name}_O.png').convert('RGBA'))[...,2]; U=L['U'].reshape(-1,3,2).mean(1); s=o.shape[0]; me=o[np.clip(((1-U[:,1])*s).astype(int),0,s-1),np.clip((U[:,0]*s).astype(int),0,s-1)]>90; mt=np.bincount(c,me,k)/np.maximum(t,1)>.6; me_=np.bincount(c,o[np.clip((U[:,1]*s).astype(int),0,s-1),np.clip((U[:,0]*s).astype(int),0,s-1)]>90,k)/np.maximum(t,1)>.6
    lo=np.full((k,3),1e9); hi=-lo; Q=P[F].reshape(-1,3); q=np.repeat(c,3); np.minimum.at(lo,q,Q); np.maximum.at(hi,q,Q); d=np.linalg.norm(hi-lo,axis=1); print('small metal pieces',int(((t<60)&mt).sum()),int(((t<60)&me_).sum())); mt=mt if ((t<60)&mt).sum()>((t<60)&me_).sum() else me_
    r=len(F); gone=np.zeros(k,bool)
    for i in sorted(np.flatnonzero((t>0)&(t<60)),key=lambda i:(not mt[i],d[i])):
        if r<=goal: break
        gone[i]=1; r-=t[i]
    ok=np.repeat(~gone[c],3); L=dict(L); L['F']=L['F'][ok]; L['U']=L['U'][ok]; L['N']=L['N'][ok]; return L
def fetzen(L,name):
    """cloth scraps that hang on nothing (small loose pieces of the cape below the shoulders) go"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    F=L['F'].reshape(-1,3); P=L['P']; _,u=np.unique(np.round(P,2),axis=0,return_inverse=True); G=u.ravel()[F]; m=G.max()+1; e=np.r_[G[:,:2],G[:,1:]]; k,l=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(m,m)),False); q=l[G[:,0]]; t=np.bincount(q,minlength=k)
    cape=np.isin(L['J'][F[:,0],0],[g.R.names.index(b) for b in('capeA','capeB')]); ca=np.bincount(q,cape,k)/np.maximum(t,1); hi=np.full(k,-1e9); np.maximum.at(hi,np.repeat(q,3),P[F].reshape(-1,3)[:,2]); go=(t>0)&(t<500)&(ca>.5)&(hi<145); print('scraps',int(go.sum()),int(t[go].sum()))
    ok=np.repeat(~go[q],3); L=dict(L); L['F']=L['F'][ok]; L['U']=L['U'][ok]; L['N']=L['N'][ok]; return L
def write(name,out,size,levels,clips=None,q=88):
    C=f2.C; names=g.R.names; nb=len(names); H=np.array([g.R.head[b] for b in names]); S=np.diag([1,-1,1.]); Hg=(H*[1,-1,1])@C.T; par=[None if g.R.parent[b] is None else names.index(g.R.parent[b]) for b in names]; par=[None]*nb if FLAT else par
    bin_=bytearray(); views=[]; acc=[]
    def view(raw,t=None):
        while len(bin_)%4: bin_.append(0)
        views.append({'buffer':0,'byteOffset':len(bin_),'byteLength':len(raw),**({'target':t} if t else {})}); bin_.extend(raw); return len(views)-1
    def ac(a,ty,co,t=None,mm=False,norm=False): acc.append({'bufferView':view(a.tobytes(),t),'componentType':co,'count':len(a),'type':ty,**({'normalized':True} if norm else {}),**({'min':np.atleast_1d(a.min(0)).tolist(),'max':np.atleast_1d(a.max(0)).tolist()} if mm else {})}); return len(acc)-1
    meshes=[]; info=[]
    for n,lv in enumerate(levels):
        L,A=f2.read(f'{f2.OUT}/{name}.fig',lv); L=far(L,name) if lv==int(os.environ.get('FERN','7')) else L; L=fetzen(L,name); L=__import__('loch').dicht(L,g.R.names); L=__import__('loch').loeschen(L,f2.OUT,name); P=L['P']@C.T/100; N=L['N']@C.T; N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9); F=L['F'].reshape(-1,3); p=P[F]; fn=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]); fn/=np.maximum(np.linalg.norm(fn,axis=1,keepdims=True),1e-12); sg=np.sign(np.sign((fn*N.reshape(-1,3,3).sum(1)).sum(1)).sum()) or 1; fr=np.repeat(fn*sg,3,0); bad=((fr*N).sum(1)<.15)&(np.abs(fr).sum(1)>0); N=np.where(bad[:,None],fr,N)
        key=np.c_[F.reshape(-1),np.round(L['U']*8192),np.round(N*60)].astype(np.int64); _,first,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); tri=inv.ravel().reshape(-1,3); vi=F.reshape(-1)[first]; tri=tri if sg>0 else tri[:,::-1]
        w=L['W'][vi]; j=np.where(w>0,L['J'][vi].astype(int),0); at={'POSITION':ac(P[vi].astype('<f4'),'VEC3',5126,34962,True),'NORMAL':ac(N[first].astype('<f4'),'VEC3',5126,34962),'TEXCOORD_0':ac(L['U'][first].astype('<f4'),'VEC2',5126,34962),'JOINTS_0':ac(np.c_[j,0*j[:,:1]].astype(np.uint8),'VEC4',5121,34962),'WEIGHTS_0':ac(np.c_[w,0*w[:,:1]].astype('<f4'),'VEC4',5126,34962)}
        meshes.append({'name':f'LOD{n}','primitives':[{'attributes':at,'indices':ac(tri.astype('<u4').ravel(),'SCALAR',5125,34963),'material':0}]}); info.append((len(tri),len(vi)))
    ch={k:[x for x in Image.open(f'{f2.OUT}/T_{name}_{k}.png').convert('RGBA').split()] for k in 'CON'}; rs=lambda x,s:np.asarray(x.resize((s,s),Image.BOX)); c=np.dstack([rs(x,size) for x in ch['C']]); o=np.dstack([rs(x,size) for x in ch['O'][:3]]); n=np.dstack([rs(x,size) for x in ch['N'][:3]]).copy(); n[...,1]=255-n[...,1]; images=[]
    def img(a,nm,ql): b=io.BytesIO(); Image.fromarray(a).save(b,'WEBP',quality=ql,method=4,exact=True); images.append({'name':nm,'mimeType':'image/webp','bufferView':view(b.getvalue())})
    img(c,'base',q); img(n,'normal',q); img(o,'orm',q-4); img(c[...,3],'team',80)
    ga=rs(ch['O'][3],size//2).astype(float)/255 if os.environ.get('GLOW') else None
    if ga is not None: img(np.clip(np.dstack([rs(x,size//2) for x in ch['C'][:3]])*np.where(ga<.04,0,ga)[...,None]*3.,0,255).astype(np.uint8),'glow',90)
    tex=[{'sampler':0,'extensions':{'EXT_texture_webp':{'source':i}}} for i in range(5 if ga is not None else 4)]; mat={'name':'OR_Warrior','extras':{'baseColorAlpha':'teamMask','teamMask':3},'doubleSided':True,'pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicRoughnessTexture':{'index':2}},'normalTexture':{'index':1},'occlusionTexture':{'index':2},**({'emissiveTexture':{'index':4},'emissiveFactor':[1,1,1]} if ga is not None else {})}
    I=np.tile(np.eye(4),(nb,1,1)); I[:,:3,3]=-Hg; ibm=ac(I.transpose(0,2,1).reshape(nb,16).astype('<f4'),'MAT4',5126)
    R_=C@S@g.kit.bake_clips(g.Moves(g.R))[...,:3]@S@C.T; M=g.kit.bake_clips(g.Moves(g.R)); T=(M[...,3]*[1,-1,1])@C.T; W=np.einsum('fbij,bj->fbi',R_,Hg)+T   # world place of each joint
    Rl=R_.copy(); Tl=W.copy()
    for b,p_ in enumerate(par):
        if p_ is not None: Rl[:,b]=np.einsum('fji,fjk->fik',R_[:,p_],R_[:,b]); Tl[:,b]=np.einsum('fji,fj->fi',R_[:,p_],W[:,b]-W[:,p_])
    Q=f2.quat(Rl)
    for f in range(1,len(Q)): Q[f][(Q[f]*Q[f-1]).sum(-1)<0]*=-1
    nodes=[{'name':f'b{i}' if FLAT else b,'extras':{'joint':b},'translation':(Hg[i]-(Hg[par[i]] if par[i] is not None else 0)).tolist(),**({'children':[k for k in range(nb) if par[k]==i]} if i in par else {})} for i,b in enumerate(names)]; roots=[i for i in range(nb) if par[i] is None]; ms=[{'name':f'LOD{i}','mesh':i,'skin':0} for i in range(len(levels))]; an=[]
    for cl,(s,m) in g.kit.CLIPS.items():
        if clips and cl not in clips: continue
        t=ac((np.arange(m)/30).astype('<f4'),'SCALAR',5126,mm=True); sm=[];cc=[]
        for b in range(nb):
            for path,a,ty in(('translation',Tl[s:s+m,b],'VEC3'),('rotation',Q[s:s+m,b],'VEC4')):
                if path=='translation' and np.ptp(a,axis=0).max()<1e-6 and np.abs(a[0]-nodes[b]['translation']).max()<1e-6: continue
                sm.append({'input':t,'output':ac(a.astype('<f4'),ty,5126),'interpolation':'LINEAR'}); cc.append({'sampler':len(sm)-1,'target':{'node':b,'path':path}})
        an.append({'name':cl,'samplers':sm,'channels':cc})
    js={'asset':{'version':'2.0','generator':'orcglb'},'scene':0,'scenes':[{'nodes':roots+list(range(nb,nb+len(ms)))}],'nodes':nodes+ms,'meshes':meshes,'skins':[{'joints':list(range(nb)),'inverseBindMatrices':ibm}],'materials':[mat],'textures':tex,'samplers':[{'magFilter':9729,'minFilter':9987}],'images':images,'animations':an,'accessors':acc,'bufferViews':views,'extensionsUsed':['EXT_texture_webp'],'extensionsRequired':['EXT_texture_webp']}
    while len(bin_)%4: bin_.append(0)
    js['buffers']=[{'byteLength':len(bin_)}]; J=json.dumps(js,separators=(',',':')).encode(); J+=b' '*(-len(J)%4); os.makedirs(os.path.dirname(os.path.abspath(out)),exist_ok=True); open(out,'wb').write(struct.pack('<III',0x46546C67,2,28+len(J)+len(bin_))+struct.pack('<II',len(J),0x4E4F534A)+J+struct.pack('<II',len(bin_),0x004E4942)+bytes(bin_)); print(out,'levels (triangles, points)',info,f'{(28+len(J)+len(bin_))/1e6:.1f} MB')
if __name__=='__main__': write(sys.argv[1],sys.argv[2],int(sys.argv[3]),[int(x) for x in sys.argv[4].split(',')])
