"""python3 reiter_glb.py ox.glb(unpacked) rider.glb out.glb riderwidth : one mesh, one material per level; the rider hangs on the ox joint `sattel`"""
import sys,io,json,struct,numpy as np
from PIL import Image
import glbsicht as g
DUNKEL=1.
def bau(oxf,rf,out,rb=1536,sattel=35,q=88):
    O,R=g.G(oxf),g.G(rf); no,nr=len(O.ib),len(R.ib); bin_=bytearray(); views=[]; acc=[]
    def view(raw,t=None):
        while len(bin_)%4: bin_.append(0)
        views.append({'buffer':0,'byteOffset':len(bin_),'byteLength':len(raw),**({'target':t} if t else {})}); bin_.extend(raw); return len(views)-1
    def ac(a,ty,co,t=None,mm=False): acc.append({'bufferView':view(a.tobytes(),t),'componentType':co,'count':len(a),'type':ty,**({'min':np.atleast_1d(a.min(0)).tolist(),'max':np.atleast_1d(a.max(0)).tolist()} if mm else {})}); return len(acc)-1
    # textures side by side
    def im(G,nm):
        for i,x in enumerate(G.j['images']):
            if x['name']==nm: return G.img(i)
    A={}; oi={k:im(O,k) for k in('base','normal','orm')}; ri={k:im(R,k) for k in('base','normal','orm','glow')}; ow,oh=oi['base'].shape[1],oi['base'].shape[0]; rh=round(ri['base'].shape[0]*rb/ri['base'].shape[1]); H=max(oh,rh); W=ow+rb
    if DUNKEL<1:      # dark wool of the ox deeper and less red, cream mane, horn and amber stay
        x=oi['base'].copy(); y=x[...,:3]@np.array([.3,.59,.11]); k=1-np.clip((y-80)/30,0,1); k=(k*k*(3-2*k)*((x[...,0].astype(int)-x[...,2])<85))[...,None]; x[...,:3]=np.clip(x[...,:3]*(1-k*(1-DUNKEL*np.array([.94,1.,1.06]))),0,255); oi['base']=x
    rs=lambda a,w,h:a if a.shape[:2]==(h,w) else np.dstack([np.asarray(Image.fromarray(a[...,i]).resize((w,h),Image.LANCZOS)) for i in range(a.shape[2])])
    imgs=[]
    for k,c in(('base',4),('normal',3),('orm',3)):
        a=np.zeros((H,W,c),np.uint8); a[...]=np.array([90,80,70,0] if c==4 else ([128,128,255] if k=='normal' else [255,200,0]),np.uint8); x=oi[k]; x=rs(x,ow,oh); a[:oh,:ow]=x[...,:c]; a[:rh,ow:]=rs(ri[k],rb,rh)[...,:c]; b=io.BytesIO(); Image.fromarray(a).save(b,'WEBP',quality=q,method=4,exact=True); imgs.append({'name':k,'mimeType':'image/webp','bufferView':view(b.getvalue())})
    gl=np.zeros((H//2,W//2,3),np.uint8); og=im(O,'glow') if any(x['name']=='glow' for x in O.j['images']) else None
    if og is None and 'emissiveTexture' in O.j['materials'][0]: og=O.img(O.j['textures'][O.j['materials'][0]['emissiveTexture']['index']].get('extensions',{}).get('EXT_texture_webp',{}).get('source',O.j['textures'][O.j['materials'][0]['emissiveTexture']['index']].get('source')))
    if og is not None: gl[:oh//2,:ow//2]=rs(og[...,:3],ow//2,oh//2)
    x=rs(ri['glow'],rb//2,rh//2); gl[:rh//2,ow//2:ow//2+rb//2]=x; b=io.BytesIO(); Image.fromarray(gl).save(b,'WEBP',quality=80); imgs.append({'name':'glow','mimeType':'image/webp','bufferView':view(b.getvalue())})
    S0=np.array(O.j['nodes'][sattel]['translation'],float); seat=np.array([0,SEAT,0.]); shift=S0-seat; meshes=[]; info=[]
    for l in range(3):
        pr=[]
        for G,ofs,j0,u in((O,0*S0,0,((0,ow/W),(0,oh/H))),(R,shift,no,((ow/W,rb/W),(0,rh/H)))):
            p=G.j['meshes'][min(l,len(G.j['meshes'])-1)]['primitives'][0]; a=p['attributes']; P,N,U,J,Wt=[g.acc(G.j,G.b,a[k]) for k in('POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0')]; F=g.acc(G.j,G.b,p['indices']).reshape(-1,3).astype(np.uint32); pr.append((P+ofs,N,np.stack([u[0][0]+U[:,0]*u[0][1],u[1][0]+U[:,1]*u[1][1]],-1),np.where(Wt>0,J.astype(int)+j0,0),Wt,F))
        n0=len(pr[0][0]); C=[np.concatenate([a,b]) for a,b in zip(pr[0][:5],pr[1][:5])]; F=np.concatenate([pr[0][5],pr[1][5]+n0]); at={'POSITION':ac(C[0].astype('<f4'),'VEC3',5126,34962,True),'NORMAL':ac(C[1].astype('<f4'),'VEC3',5126,34962),'TEXCOORD_0':ac(C[2].astype('<f4'),'VEC2',5126,34962),'JOINTS_0':ac(C[3].astype(np.uint8),'VEC4',5121,34962),'WEIGHTS_0':ac(C[4].astype('<f4'),'VEC4',5126,34962)}
        fm=round(float(np.exp(np.interp(np.log(len(F)),np.log([15015,29967,51995,94958,167594]),np.log([15.,8.,5.3,2.,.9])))),1); meshes.append({'name':f'LOD{l}','extras':{'fehlerMm':fm,'dreiecke':len(F)},'primitives':[{'attributes':at,'indices':ac(F.astype('<u4').ravel(),'SCALAR',5125,34963),'material':0}]}); info.append((len(pr[0][5]),'ox',len(pr[1][5]),'rider',len(F),'together'))
    Hr=np.array([x['translation'] for x in R.j['nodes'][:nr]],float); Ho=np.array([x.get('translation',[0,0,0]) for x in O.j['nodes'][:no]],float); Ha=np.r_[Ho,Hr+shift]; I=np.r_[O.ib,R.ib].copy(); I[no:,:3,3]=-Ha[no:]; ibm=ac(I.transpose(0,2,1).reshape(-1,16).astype('<f4'),'MAT4',5126); an=[]
    ra={a['name']:a for a in R.j['animations']}
    def kan(G,a):
        T,Q={},{}
        for c in a['channels']: x=g.acc(G.j,G.b,a['samplers'][c['sampler']]['output']).astype(float); (T if c['target']['path']=='translation' else Q)[c['target']['node']]=x
        return T,Q
    import fig2glb as f2
    for a in O.j['animations']:
        nm=a['name']
        if nm not in ra: continue
        To,Qo=kan(O,a); Tr,Qr=kan(R,ra[nm]); m=max(len(v) for v in To.values()); mr=len(next(iter(Tr.values()))); assert m==mr,(nm,m,mr); t=ac((np.arange(m)/30).astype('<f4'),'SCALAR',5126,mm=True); sm=[]; cc=[]
        def ch(node,path,v): sm.append({'input':t,'output':ac(v.astype('<f4'),'VEC3' if path=='translation' else 'VEC4',5126),'interpolation':'LINEAR'}); cc.append({'sampler':len(sm)-1,'target':{'node':node,'path':path}})
        ex=lambda v:np.repeat(v,m,0) if len(v)==1 else v
        for b in range(no): ch(b,'translation',ex(To.get(b,Ho[b:b+1]))); ch(b,'rotation',ex(Qo.get(b,np.array([[0,0,0,1.]]))))
        Rs=g.rot(ex(Qo[sattel])); Ts=ex(To[sattel]); Rm=np.stack([g.rot(ex(Qr.get(b,np.array([[0,0,0,1.]])))) for b in range(nr)],1); P=np.stack([ex(Tr.get(b,Hr[b:b+1])) for b in range(nr)],1); Tw=np.einsum('fij,fbj->fbi',Rs,P-seat)+Ts[:,None]; Qw=f2.quat(np.einsum('fij,fbjk->fbik',Rs,Rm))
        for f in range(1,m): Qw[f][(Qw[f]*Qw[f-1]).sum(-1)<0]*=-1
        for b in range(nr): ch(no+b,'translation',Tw[:,b]); ch(no+b,'rotation',Qw[:,b])
        an.append({'name':nm,'samplers':sm,'channels':cc})
    n=no+nr; nodes=[{'name':f'b{i}','extras':{'joint':(O if i<no else R).j['nodes'][i if i<no else i-no].get('extras',{}).get('joint',f'ox{i}') if i>=no else ('sattel' if i==sattel else f'ox{i}')},'translation':Ha[i].tolist()} for i in range(n)]; ms=[{'name':f'LOD{i}','mesh':i,'skin':0} for i in range(3)]
    nmn=NAME; tex=[{'sampler':0,'extensions':{'EXT_texture_webp':{'source':i}}} for i in range(4)]; mat={'name':nmn,'extras':{'baseColorAlpha':'teamMask'},'doubleSided':True,'pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicRoughnessTexture':{'index':2}},'normalTexture':{'index':1},'occlusionTexture':{'index':2},'emissiveTexture':{'index':3},'emissiveFactor':[1,1,1]}
    js={'asset':{'version':'2.0','generator':'bronzehorn reiter_glb.py'},'scene':0,'scenes':[{'nodes':list(range(n+3))}],'nodes':nodes+ms,'meshes':meshes,'skins':[{'joints':list(range(n)),'inverseBindMatrices':ibm}],'materials':[mat],'textures':tex,'samplers':[{'magFilter':9729,'minFilter':9987}],'images':imgs,'animations':an,'accessors':acc,'bufferViews':views,'extensionsUsed':['EXT_texture_webp'],'extensionsRequired':['EXT_texture_webp']}
    while len(bin_)%4: bin_.append(0)
    js['buffers']=[{'byteLength':len(bin_)}]; J=json.dumps(js,separators=(',',':')).encode(); J+=b' '*(-len(J)%4); open(out,'wb').write(struct.pack('<III',0x46546C67,2,28+len(J)+len(bin_))+struct.pack('<II',len(J),0x4E4F534A)+J+struct.pack('<II',len(bin_),0x004E4942)+bytes(bin_)); print(out,f'{(28+len(J)+len(bin_))/1e6:.1f} MB',W,'x',H,n,'joints'); [print('  level',i,*x) for i,x in enumerate(info)]
if __name__=='__main__':
    import sitz,importlib; m=importlib.import_module(sys.argv[5]); SEAT=sitz.ZS*sitz.K*m.SCALE; DUNKEL=getattr(m,'OXDUNKEL',1.); NAME=m.NAME+'_auf_Ochse'; bau(sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]))
