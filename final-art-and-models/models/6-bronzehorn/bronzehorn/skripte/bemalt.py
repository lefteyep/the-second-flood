"""python3 bemalt.py in.glb out.glb SHEET [OUTDIR|ox] : lays the painted sheet (bl/SHEET-gemalt-b.png) onto the texels of the finished figure, no new bake.
Seen texels take the painting, hidden ones the change of tone of their painted neighbours; red team cloth takes only light and weave; locks take the painted tone per strand picture.
OUTDIR holds fellgrund.pkl (points of the wool coat); `ox` paints only the ox half of a rider file."""
import sys,os,json,pickle,time,io,struct,numpy as np,cv2
from PIL import Image
from scipy.ndimage import map_coordinates,minimum_filter,distance_transform_edt
from scipy.spatial import cKDTree
import glbsicht as g, wolle
from gemalt_splat import splat
fi,fo,sheet,od=sys.argv[1:5]; OX=od=='ox'; BR=float(os.environ.get('HELL','.62')); REL=float(os.environ.get('RELIEF','1.0')); t0=time.time(); T=lambda *a:print(*a,round(time.time()-t0),flush=True)
lin=lambda x:np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4); srgb=lambda x:np.where(x<=.0031308,x*12.92,1.055*np.maximum(x,1e-8)**(1/2.4)-.055); Y=np.array([.3,.59,.11],np.float32); bl=lambda a,s:cv2.GaussianBlur(a.astype(np.float32),(0,0),s)
G=g.G(fi); names=[x['name'] for x in G.j['images']]; IM={k:G.img(names.index(k)).copy() for k in('base','normal','orm','glow')}; H,W=IM['base'].shape[:2]; S=max(H,W)
P,N,U,F=G.mesh(0,'idle',.1); P0=G.mesh(0)[0]; tu=U[F]*[W,H]; e1,e2=tu[:,1]-tu[:,0],tu[:,2]-tu[:,0]; ar=np.abs(e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0])/2
# locks share their strand picture: many triangles over the same texel
ce=tu.mean(1)/16; ij=np.clip(ce.astype(int),0,[W//16-1,H//16-1]); d=np.zeros((H//16,W//16)); np.add.at(d,(ij[:,1],ij[:,0]),ar/256); lock=d[ij[:,1],ij[:,0]]>4; cx,cy=tu.mean(1).T; mine=(cx<2048) if OX else np.ones(len(F),bool); lock=np.where(cx<2048,((cx>1196)&(cy<512))|((cx<500)&(cy>510)&(cy<1272)),lock) if OX else lock; print('triangles',len(F),'locks',int(lock.sum()))
sol=F[~lock&mine]; X,M=wolle.raster(P[sol],N[sol],U[sol]*[W/S,H/S],S); X0,_=wolle.raster(P0[sol],N[sol],U[sol]*[W/S,H/S],S); X,M,X0=X[:H,:W],M[:H,:W],X0[:H,:W]; ok=np.isfinite(X[...,0]); yx=np.nonzero(ok); fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); fn/=np.maximum(np.linalg.norm(fn,axis=1,keepdims=True),1e-12); fn*=np.where((fn*N[F].sum(1)).sum(1)<0,-1,1)[:,None]; _,Mf=wolle.raster(P[sol],np.repeat(fn[~lock&mine][:,None],3,1),U[sol]*[W/S,H/S],S); nf=Mf[:H,:W][ok]      # true face direction: folded cloth has bent shading normals
V=X[ok].astype(np.float64); n=M[ok]/np.maximum(np.linalg.norm(M[ok],axis=1,keepdims=True),1e-9); V0=X0[ok]; T('texels',len(V))
b=IM['base'].astype(np.float32)/255; old=lin(b[...,:3]).astype(np.float32); team=b[...,3]; gl=cv2.resize(IM['glow'][...,:3].max(2),(W,H),interpolation=cv2.INTER_LINEAR)>26
if OX: a_,b_=yx; coat=((b_<500)&(a_>1000))|((a_<520)&(b_<1230))
else:
    SC=__import__({'out_axt':'axttraeger','out_heldin':'heldin','out_ruf':'ruferin','out_bog':'bogenschuetze'}[od]+'_spiel').SCALE; q=pickle.load(open(f'{od}/fellgrund.pkl','rb')); v=V0/SC; df=cKDTree(q['fur']).query(v,distance_upper_bound=.02,workers=-1)[0]; dr=cKDTree(q['ohne']).query(v,distance_upper_bound=.02,workers=-1)[0]; coat=df<dr
lb=np.zeros(len(P),bool); lb[F[lock].ravel()]=True; T('wool coat',round(coat.mean(),2))
C=np.zeros((len(V),3)); WW=np.zeros(len(V)); C2=C.copy(); W2=WW.copy(); im=lin(np.asarray(Image.open(f'bl/{sheet}-gemalt-b.png').convert('RGB'))/255.).astype(np.float32); alt=lin(np.asarray(Image.open(f'bl/{sheet}.png').convert('RGB'))/255.).astype(np.float32); mk=np.asarray(Image.open(f'bl/{sheet}-maske.png').convert('L'))>127; hh,ww=mk.shape
red=lambda c:np.clip(((c[...,0]-c[...,1])/np.maximum(c[...,0],1e-3)-.62)/.16,0,1)*np.clip((.22-(c[...,1]-c[...,2])/np.maximum(c[...,0],1e-3))/.08,0,1)
nr=mk&(red(im)<.5)&(red(alt)<.5); wb=lambda a,m,s:bl(np.where(m,a,0),s)/np.maximum(bl(m*1.,s),1e-3)
la,lg=wb(alt@Y,nr,26),wb(im@Y,nr,26); ga=np.clip((np.maximum(la,.004)/np.maximum(lg,.004))**BR,.6,1.9)*(bl(nr*1.,26)>.02); ga=np.where(ga>0,ga,1.); im2=im*ga[...,None]; print('kept brightness, gain median',np.round(np.percentile(ga[nr],[10,50,90]),2))
Lk=[]; vc=P[F[lock&mine]].mean(1); vn=N[F[lock&mine]].mean(1); lu=tu[lock&mine].mean(1); LC=np.zeros((len(vc),3)); LA=np.zeros((len(vc),3)); LW=np.zeros(len(vc)); LI=np.zeros(len(V)); LO=np.zeros((len(V),3))
for c in json.load(open(f'bl/{sheet}-kameras.json'))['ansichten']:
    r,u,dd=(np.array(c[x]) for x in('rechts','hoch','blick')); s=c['px_je_m']; x0,y0=c['mitte_px']; ca,cb=c['mitte_m']; px=lambda v:(x0+(v@r-ca)*s-.5,y0-(v@u-cb)*s-.5); bx=c['kasten']
    zs=np.full((hh,ww),-1e9,np.float32); zl=zs.copy(); splat(zs,F[~lock],*px(P),P@dd); splat(zl,F[lock],*px(P),P@dd); zb=np.maximum(zs,zl); hit=zb>-1e8; edge=distance_transform_edt(hit&mk); jump=(-minimum_filter(-zb,3)-minimum_filter(np.where(hit,zb,1e9),3)>.045)&hit; dj=distance_transform_edt(~jump)
    def smp(v,f): x,y=px(v); A,B=np.clip(np.rint(x).astype(int),0,ww-1),np.clip(np.rint(y).astype(int),0,hh-1); return f(x,y,A,B)
    nd=n@dd; ng=nf@dd; nd=np.where((ng>.2)&(nd<ng*.7),ng*.7,nd); i=np.flatnonzero(nd>.12); v=V[i]; x,y=px(v); A,B=np.clip(np.rint(x).astype(int),0,ww-1),np.clip(np.rint(y).astype(int),0,hh-1); z=v@dd; e=np.clip((edge[B,A]-1)/3,0,1); j_=np.clip((dj[B,A]-.5)/2.5,.06,1)
    vis=np.clip(1-(zb[B,A]-z-.008)/.010,0,1); wo=np.where(coat[i],np.clip(1-(zs[B,A]-z-.02)/.02,0,1)*np.clip(1-(zl[B,A]-z-.06)/.03,0,1),0); w=np.maximum(vis,wo)*e*np.where(coat[i],np.maximum(j_,.5),j_)*np.clip((nd[i]-.12)/.88,0,1)**2.2; w=w**2.4
    k=w>1e-6; i=i[k]; w=w[k]; co=np.stack([map_coordinates(im2[...,q],[y[k],x[k]],order=1,mode='nearest') for q in range(3)],-1); C[i]+=co*w[:,None]; WW[i]+=w; LO[i]+=np.stack([alt[B[k],A[k],q] for q in range(3)],-1)*w[:,None]
    i=np.flatnonzero(nd<-.12); v=V[i]; x,y=px(v); A,B=np.clip(np.rint(x).astype(int),0,ww-1),np.clip(np.rint(y).astype(int),0,hh-1); w=np.clip(1-(zb[B,A]-v@dd-.002)/.004,0,1)*np.clip((edge[B,A]-1)/3,0,1)*np.clip(-nd[i],0,1)**2; k=w>1e-3; i=i[k]; w=w[k]; C2[i]+=np.stack([map_coordinates(im2[...,q],[y[k],x[k]],order=1,mode='nearest') for q in range(3)],-1)*w[:,None]; W2[i]+=w      # lining that pokes out between folds
    x,y=px(vc); A,B=np.clip(np.rint(x).astype(int),0,ww-1),np.clip(np.rint(y).astype(int),0,hh-1); k=(zb[B,A]-vc@dd<.01)&(edge[B,A]>2); LC[k]+=im2[B[k],A[k]]; LA[k]+=alt[B[k],A[k]]; LW[k]+=1; T(c['name'])
q=(WW<.002)&(W2>.05); C[q]=C2[q]/W2[q][:,None]; LO[q]=0; WW[q]=1; print('lining painted',int(q.sum())); g_=np.maximum(WW,1e-9)[:,None]; C/=g_; LO/=g_; w=np.clip(WW/.002,0,1); o=old[ok]; tm=team[ok]; T('painted share',round((w>.5).mean(),3))
s_=(w>.9)&(tm<.05)&~q; LG=np.median((LO[s_]@Y)/np.maximum(o[s_]@Y,.004)) ; print('sheet light',round(float(LG),2)); C=C/LG
nah=lambda k:cv2.dilate((team>.35).astype(np.uint8),np.ones((k,k)))[ok]>0; near=nah(9)|(nah(int(os.environ.get('NAH','9')))&(V[:,2]<.95)&~gl[ok]);   # NAH: wider search, only for the lower coat
R=red(C); m2=np.where(near,R,tm*(w<1)); m2=np.where(near,m2,0); m2=np.where(near,np.clip((m2-.2)/.6,0,1),m2); mn=tm*(1-w)+np.where(near,m2,0)*w
gt=np.median(o[(tm>.9)]@Y) if (tm>.9).any() else .235; rr=C[:,0]; k=(R>.8)&(w>.8)&near; mr=np.median(rr[k]) if k.any() else 1; grau=gt*np.clip(rr/mr,.35,2.2)**.65; Cn=C*(1-m2[:,None])+(grau*m2)[:,None]*(m2[:,None]+(1-m2[:,None])*np.array([1.22,.975,.60])); print('cloth grey',round(float(gt),3),'red',round(float(mr),3))
keep=gl[ok]; ab=keep&(w>.05); am=o.copy(); am[ab]=o[ab]*(1-.8*w[ab,None])+np.clip(C[ab]*1.35,0,1)*.8*w[ab,None]; wk=w*(~keep); 
# hidden texels: the change of tone of the nearest painted texels of like colour
rg=np.random.default_rng(2); src=np.flatnonzero((w>.7)&~keep&((tm>.5)==(m2>.5))); src=rg.choice(src,min(160000,len(src)),replace=False); fe=lambda i:np.c_[V0[i]*1.,.06*np.log(o[i]+.01),.25*(tm[i,None]>.5),.12*coat[i,None]].astype(np.float32); dst=np.flatnonzero((wk<.98)&~keep); dd_,nn=cKDTree(fe(src)).query(fe(dst),k=12,workers=-1); ra=np.log((Cn[src]+.004)/(o[src]+.004)); ra=np.clip(ra,-1.4,1.0); q=1/(dd_+.01)**2; ro=np.exp((ra[nn]*q[...,None]).sum(1)/q.sum(1)[:,None]); new=o.copy(); new[dst]=o[dst]*ro; new=new*(1-wk[:,None])+Cn*wk[:,None]; new[keep]=am[keep]; ck=coat&~keep&(new@Y>.05); yk=(new[ck]@Y)[:,None]; new[ck]=new[ck]*.85+yk*.15*np.array([1.03,1.,.93]); T('hidden texels toned')
out=b.copy(); full=np.zeros((H,W,3),np.float32); full[ok]=srgb(np.clip(new,0,1)); out[...,:3][ok]=full[ok]; al=team.copy(); al[ok]=np.where(keep,tm,mn); 
nrm_=IM['normal'].astype(np.float32); a3=ok.astype(np.float32); L=np.zeros((H,W),np.float32); L[ok]=np.log(new@Y+.012); wm=np.zeros((H,W),np.float32); wm[ok]=w*(~keep); wn=bl(wm,3)
hp=(bl(np.where(ok,L,0),.7)/np.maximum(bl(a3,.7),1e-3)-bl(np.where(ok,L,0),7)/np.maximum(bl(a3,7),1e-3)); hp=np.clip(hp,-.8,.8)*ok; ein=cv2.erode(ok.astype(np.uint8),np.ones((3,3))); gx=np.gradient(hp,axis=1)*ein; gy=np.gradient(hp,axis=0)*ein; q=nrm_[...,:3]/127.5-1; q[...,0]-=gx*wm*REL*1.1; q[...,1]+=gy*wm*REL*1.1; q/=np.linalg.norm(q,axis=2,keepdims=True); nrm_[...,:3]=(q*.5+.5)*255
# locks: tone per strand picture
isl=ok.copy(); x_=lu[:,0].astype(int); tag=np.zeros((H,W),bool); 
np.savez(f'/tmp/lock_{sheet}.npz',lu=lu,LC=LC,LA=LA,LW=LW,vc=vc); 
def col(x0,x1,y0,y1,k):
    k=k&(LW>0)
    if k.sum()<60: return
    f=np.median(LC[k]/LW[k][:,None],0)/LG; f=f if x0<900 or x0>1500 or 'HAARF' not in os.environ else (f@Y)*np.array([float(x) for x in os.environ['HAARF'].split(',')]); s=out[y0:y1,x0:x1,:3]; l=lin(s); u=l@Y; m=np.median(l.reshape(-1,3),0); oldv=np.median(LA[k]/LW[k][:,None],0)/LG; fa=np.clip((f@Y)/max(oldv@Y,1e-3),.45,1.9); mm=l.mean((0,1)); f=kuehl(f) if x0==0 else f; fa=fa*(f/(f@Y))/np.maximum(mm/(mm@Y),1e-3); print('  strands',x0,x1,y0,y1,int(k.sum()),'factor',np.round(fa,2)); out[y0:y1,x0:x1,:3]=srgb(np.clip(l*fa,0,1))
def straehnen(h,w,n,rg,welle=.16,per=1.6,tief=.40):
    """light and dark of thin strands side by side in one lock (root above)"""
    u=np.linspace(-1,1,w)[None]; y=np.linspace(0,1,h)[:,None]; f=np.full((h,w),tief); ph=rg.uniform(0,6.3)
    for j in range(n+2):
        c=((j+.5)/n*2-1)*.9 if j<n else rg.uniform(-.7,.7); d=(u-c-welle*np.sin(y*per*6.283+ph+rg.normal(0,.5))-.04*np.sin(y*per*14+j))/(1.15/n); r_=np.clip(1-d*d,0,1)**.5; f=np.maximum(f,r_*rg.uniform(.78,1.28))
    return f
def linien(h,w,rg,st=.45):
    """fine long hairs: lines that run almost straight from root to tip"""
    q=rg.normal(size=(h//40+2,w)); q=cv2.resize(q.astype(np.float32),(w,h),interpolation=cv2.INTER_LINEAR); q=.7*bl(q,.8)/.5+.6*np.repeat(bl(rg.normal(size=(1,w)).repeat(9,0),1.6)[4:5],h,0)/.35; return np.exp(st*np.clip(q,-2,2))
RG=np.random.default_rng(8); ENT=.15      # the warm game sun turns cream wool orange, so its own colour is held back a little
kuehl=lambda c:(lambda y:c*(1-ENT)+y*ENT*np.array([1.03,1.,.93]))((c@Y)[...,None])
if not OX:
    ns=19; wd=W/ns
    for i in range(9):      # wool: dark edges and roots part the curls as in the painting, light and dark pictures lie further apart
        a,b_=int(i*wd),int((i+1)*wd); l=lin(out[W:H,a:b_,:3]); m=l.mean((0,1)); uu=np.linspace(-1,1,b_-a)[None,:,None]; yy=np.linspace(0,1,H-W)[:,None,None]; f=(.55+.55*(1-np.abs(uu)**2.2))*(.70+.42*np.clip(yy*1.3,0,1)); l=l*f; l*=(m@Y)/(l.mean((0,1))@Y); out[W:H,a:b_,:3]=srgb(np.clip(l*(np.exp((i-5)/6*.22) if i>1 else .85),0,1))
    frei=bool(os.environ.get('FREI')); a,b_=int(9*wd),int(14*wd); l=lin(out[W:H,a:b_,:3]); l=l*(linien(H-W,b_-a,RG)*np.linspace(.8,1.2,H-W)[:,None])[...,None]; out[W:H,a:b_,:3]=out[W:H,a:b_,:3] if frei else srgb(np.clip(l,0,1))
    for a,m in((0,9),(9,5),(16,3)): col(int(a*wd),int((a+m)*wd),W,H,(lu[:,0]>=a*wd)&(lu[:,0]<(a+m)*wd))
else:
    k=(lu[:,0]<222)&(LW>0); hell=LC[k]/LW[k][:,None]; hell=kuehl(hell[hell.mean(1)>.12].mean(0)/LG)*.88; k=(lu[:,0]>=222)&(LW>0); dk=(LC[k]/LW[k][:,None]).mean(0)/LG; print('mane',np.round(hell,3),'dark wool',np.round(dk,3))
    for i in range(8):
        a,e=round(i*27.7),round((i+1)*27.7); f=straehnen(760,e-a,3,RG,.22,1.6,.2)*np.clip(.45+np.linspace(0,1,760)[:,None]*2.2,0,1.12)*np.exp((i-3.5)/7*.8); f=f*(1+.32*np.sin(np.linspace(0,1,760)*6.283*1.3+i*2.4))[:,None]*np.linspace(1.08,.8,760)[:,None]; f=f/f.mean()*np.exp((i-3.5)/7*.8); f=np.minimum(f,2.4); out[512:1272,a:e,:3]=srgb(np.clip(f[...,None]*hell*np.array([1.07,1,.92])*float(os.environ.get('MH','1.08')),0,1))
    l=lin(out[512:1272,222:480,:3]); u=l@Y; l=(np.clip(u/u.mean(),0,6)**1.15*linien(760,258,RG,.3))[...,None]*dk*(.75*(l/np.maximum(u,1e-4)[...,None])/(l.mean((0,1))/u.mean())+.25); out[512:1272,222:480,:3]=srgb(np.clip(l,0,1))
    q=lin(out[yx[0][coat],yx[1][coat],:3]); q=q*(1-(1-float(os.environ.get('GRUND','.6')))*np.clip((q@Y-.03)/.06,0,1))[:,None]; out[yx[0][coat],yx[1][coat],:3]=srgb(q)   # cream coat below the mane darker, so the locks stand out in the game sun
# islands grow a little so no old edge colour bleeds in
nt=cv2.dilate(ok.astype(np.uint8),np.ones((7,7)))>0; ix=distance_transform_edt(~ok,return_distances=False,return_indices=True); g2=nt&~ok; g2[:, 2048 if OX else W:]=False
if not OX and not os.environ.get('FREI'): g2[W:]=False
out[...,:3][g2]=out[...,:3][ix[0][g2],ix[1][g2]]; al[g2]=al[ix[0][g2],ix[1][g2]]
out=np.dstack([out[...,:3],al]); IM['base']=(np.clip(out,0,1)*255+.5).astype(np.uint8); IM['normal']=np.clip(nrm_+.5,0,255).astype(np.uint8)
gr=np.ones((H,W,3),np.float32); gr[ok]=np.where(keep[:,None],np.clip((srgb(np.clip(am,0,1))+.02)/(srgb(o)+.02),.3,2),1); gw=IM['glow']; hg,wg=gw.shape[:2]; IM['glow']=np.clip(gw[...,:3]*cv2.resize(gr,(wg,hg),interpolation=cv2.INTER_AREA),0,255).astype(np.uint8)
def save(G,IM,fo,extra={}):
    """same file, new pictures"""
    j=G.j; nb=bytearray(); re={}; 
    for i,x in enumerate(j['images']): 
        if x['name'] in IM or x['name'] in extra: a=IM[x['name']] if x['name'] in IM else extra[x['name']]; B=io.BytesIO(); Image.fromarray(a).save(B,'WEBP',quality=88 if x['name']!='orm' else 84,method=4,exact=True); re[x['bufferView']]=B.getvalue()
    for i,v in enumerate(j['bufferViews']):
        raw=re.get(i) or bytes(G.b[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']])
        while len(nb)%4: nb.append(0)
        v['byteOffset']=len(nb); v['byteLength']=len(raw); nb.extend(raw)
    while len(nb)%4: nb.append(0)
    j['buffers']=[{'byteLength':len(nb)}]; J=json.dumps(j,separators=(',',':')).encode(); J+=b' '*(-len(J)%4); open(fo,'wb').write(struct.pack('<III',0x46546C67,2,28+len(J)+len(nb))+struct.pack('<II',len(J),0x4E4F534A)+J+struct.pack('<II',len(nb),0x004E4942)+bytes(nb))
save(G,{k:IM[k] for k in('base','normal','glow')},fo,dict(team=IM['base'][...,3])); T(fo)
