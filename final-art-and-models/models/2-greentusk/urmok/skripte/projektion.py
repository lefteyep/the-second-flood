"""projektion.py shezra|urmok painted.pkl out.pkl : lays the painted sheets (bilder/v6/orc-helden) back onto the finished parts.
Each painting is first pulled onto its own render (dense flow), then every point takes colour from the views that see it; colours that don't fit the material are left out, unseen places keep the calculated colour in the same tone."""
import sys,os,json,glob,pickle,numpy as np,cv2; from scipy.ndimage import gaussian_filter as G, map_coordinates, maximum_filter, distance_transform_edt as EDT; from scipy.sparse import coo_matrix
who,inp,out=sys.argv[1:4]; O='/mnt/project-files/footmen/bilder/v6/orc-helden/'; SHZ=who=='shezra'
B_=set((os.environ.get('B') or ('shezra-2-kopf,shezra-3-oben,shezra-4-glefe' if SHZ else 'urmok-1-koerper,urmok-2-kopf,urmok-3-oben')).split(','))
SKIN=('body','arm','head'); CLOTH=('rock','sash','tuch','brust','streifen','wrap','robe','mantel','lage'); IRON=('kamm','schiene','axeblade','axehead','kessel','band'); HAIR=('maehne','mane','zopf'); OTHER=('claw','tusk','haft','binde','fetzen','glocke','knochen','stein','chain')
grp=lambda n:'skin' if n in SKIN else 'cloth' if n in CLOTH else 'hair' if n in HAIR else 'iron' if n in IRON else n
STR=dict(skin=.95,cloth=.85,hair=.6,iron=.85,chain=.6); SKIP=('eye','ring','zunge','kohle','glut','rivet','schnur','tooth')+(() if SHZ else ('glocke','knochen','stein'))      # Urmok's charms hang elsewhere than on the sheets
P=pickle.load(open(inp,'rb')); lum=lambda c:c@np.array([.25,.6,.15]); unit=lambda a:a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9); ss=lambda a,b,t:(lambda u:u*u*(3-2*u))(np.clip((t-a)/(b-a),0,1))
GL=('haft','axeblade','axehead'); gl={id(p) for p in P if p.name in GL or (SHZ and p.name in('wrap','rivet','band') and p.v[:,1].mean()<-.26 and .62<p.v[:,2].mean()<.82)}
def glatt(p,k,a):      # takes the even scale pattern out of the skin relief
    n=len(p.v); f=np.asarray(p.f); e=np.vstack([f[:,[i,(i+1)%f.shape[1]]] for i in range(f.shape[1])]); e=np.vstack([e,e[:,::-1]]); M=coo_matrix((np.ones(len(e),np.float32),(e[:,0],e[:,1])),(n,n)).tocsr(); M.data[:]=1; d=np.maximum(np.asarray(M.sum(1)).ravel(),1)[:,None]; v=p.v.astype(np.float32).copy()
    for i in range(k): v=v+.55*(M@v/d-v); v=v-.50*(M@v/d-v) if i%3==2 else v
    N=np.nan_to_num(p.normals()); h=((v-p.v)*N).sum(1); p.v=(p.v+N*(h*a)[:,None]).astype(p.v.dtype)
for p in P:
    if p.name in SKIN: glatt(p,14,.45 if SHZ else .75)
Vs=[p.v.astype(np.float32) for p in P]; Ns=[np.nan_to_num(p.normals()).astype(np.float32) for p in P]; acc=[np.zeros((len(v),3),np.float32) for v in Vs]; ww=[np.zeros(len(v),np.float32) for v in Vs]; hh=[np.zeros(len(v),np.float32) for v in Vs]
def warp(im,re,m):
    pr=lambda a:np.clip(((lambda l:(l-G(l,12))/(np.sqrt(G((l-G(l,12))**2,12))+3))(cv2.cvtColor(a,cv2.COLOR_RGB2GRAY).astype(np.float32)))*42+128,0,255).astype(np.uint8)
    D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); f=D.calc(pr(re),pr(im),None); k=G(m.astype(np.float32),9)+1e-3; f=np.dstack([G(f[...,i]*m,9)/k for i in(0,1)]); f=np.clip(f,-9,9); s=np.hypot(f[...,0],f[...,1])[m]; print('   shift px median %.1f, 95%% %.1f'%(np.median(s),np.percentile(s,95)))
    y,x=np.mgrid[:m.shape[0],:m.shape[1]].astype(np.float32); return cv2.remap(im,x+f[...,0].astype(np.float32),y+f[...,1].astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
for cam in sorted(glob.glob(O+f'auftrag/{who}-*-kameras.json')):
    name=os.path.basename(cam)[:-13]; f=O+f'ergebnis/{name}-gemalt'+('-b' if name in B_ else '')+'.png'
    if not os.path.exists(f): f=O+f'ergebnis/{name}-gemalt.png'
    if not os.path.exists(f): print('missing',name); continue
    print(os.path.basename(f)); im=np.asarray(Image.open(f).convert('RGB')) if 0 else cv2.cvtColor(cv2.imread(f),cv2.COLOR_BGR2RGB); re=cv2.cvtColor(cv2.imread(O+f'auftrag/{name}.png'),cv2.COLOR_BGR2RGB); m=cv2.imread(O+f'auftrag/{name}-maske.png',0)>128; J=json.load(open(cam)); H,W=m.shape; im=cv2.resize(im,(W,H)) if im.shape[:2]!=m.shape else im
    im=warp(im,re,m); L=(im/255.)**2.2; L=L.astype(np.float32); l=np.log(lum(L)+.006).astype(np.float32); hp=np.clip(l-G(l,5),-.8,.8); ins=ss(.5,3.,EDT(m)).astype(np.float32); art=name.split('-')[2]
    for vw in J['views']:
        d=unit(np.array(vw['direction'],float)); up=np.array([0,0,1.]) if abs(d[2])<.98 else np.array([1.,0,0]); r=unit(np.cross(up,d)); u=np.cross(d,r); c=np.array(vw['centre_m']); s=vw['metres_per_pixel']; x0,_,x1,_=vw['pixel_box']; cx=(x0+x1)/2; zb=np.full((H,W),-1e9,np.float32); proj=[]
        for p,v,n in zip(P,Vs,Ns):
            if art=='glefe' and id(p) not in gl or art!='glefe' and id(p) in gl or (art=='kopf' and who=='urmok' and p.bone not in('head','jaw')): proj.append(None); continue
            q=v-c; x=cx+q@r/s; y=H/2-q@u/s; z=(q@d).astype(np.float32); ok=(x>x0+1)&(x<x1-2)&(y>1)&(y<H-2); np.maximum.at(zb,(y[ok].astype(int),x[ok].astype(int)),z[ok]); proj.append((x,y,z,ok))
        zb=maximum_filter(zb,3)
        for i,(p,pr) in enumerate(zip(P,proj)):
            if pr is None or p.name in SKIP or hasattr(p,'fest') or p.name=='axehead': continue
            x,y,z,ok=pr; g=grp(p.name); nd=Ns[i]@d; k=np.flatnonzero(ok&(nd>.12)); k=k[zb[y[k].astype(int),x[k].astype(int)]-z[k]<(.004 if g in('hair','chain') else .011)]
            if not len(k): continue
            if SHZ and p.name=='tuch' and abs(d[1])>.6:
                k=k[Vs[i][k,1]*d[1]>0]
                if d[1]<0: continue      # right sleeve comes from the mirrored left view below
            X,Y=x[k]-.5,y[k]-.5; o=dict(order=1,mode='nearest'); c_=np.stack([map_coordinates(L[...,j],[Y,X],**o) for j in range(3)],1); w=nd[k]**2.2*map_coordinates(ins,[Y,X],**o)
            R,Gr,Bl=c_.T; sat=(c_.max(1)-c_.min(1))/(c_.max(1)+.004)
            if g=='skin': w*=ss(.50,.68,Gr/(R+1e-3))
            elif g=='cloth': w*=ss(1.5,2.2,R/(Gr+1e-3))
            elif g=='hair': w*=1-ss(.45,.7,sat)
            elif g in('iron','chain','binde','fetzen','stein'): w*=(1-ss(1.0,1.12,Gr/(R+1e-3)))*(1-ss(.93,.97,sat))
            if not SHZ and g in('iron','chain'): w*=1-ss(1.45,1.9,R/(Gr+1e-3))      # red cloth of an older sheet must not land on kettle and chains
            if g in('tusk','knochen'): w*=ss(.05,.12,lum(c_))
            if os.environ.get('DBG') and len(Vs[i])>1e5: print('    ',p.name,vw['view'],'facing',round(float((ok&(nd>.12)).mean()),2),'seen',round(len(k)/len(nd),2),'weight',round(float(w.mean()),2))
            w*=dict(koerper=1.,oben=.7,kopf=5.,glefe=1.)[art]; acc[i][k]+=c_*w[:,None]; ww[i][k]+=w; hh[i][k]+=map_coordinates(hp,[Y,X],**o)*w
            if SHZ and p.name=='tuch' and d[1]>.6:      # mirror onto the right sleeve
                from scipy.spatial import cKDTree
                a=np.flatnonzero(Vs[i][:,1]<-.02); T=cKDTree(Vs[i][k]*[1,-1,1]); D,j=T.query(Vs[i][a],distance_upper_bound=.03,workers=4); t=np.isfinite(D); a=a[t]; j=j[t]; e=w[j]*(1-ss(.012,.03,D[t])); acc[i][a]+=c_[j]*e[:,None]; ww[i][a]+=e; hh[i][a]+=0
# one brightness per material, taken from the colours already tuned in the game
S={}
for i,p in enumerate(P):
    if p.name in SKIP or hasattr(p,'fest') or p.name=='axehead': continue
    b=ww[i]>.3
    if b.sum()<5: continue
    j=np.flatnonzero(b)[::7]; S.setdefault(grp(p.name),[]).append((lum(p.col[j]),lum(acc[i][j]/ww[i][j,None]),p.col[j],acc[i][j]/ww[i][j,None]))
gain={k:float(np.median(np.concatenate([a[0] for a in v]))/np.median(np.concatenate([a[1] for a in v]))) for k,v in S.items()}; hue={k:np.median(np.vstack([a[3] for a in v]),0)*gain[k]/np.maximum(np.median(np.vstack([a[2] for a in v]),0),1e-4) for k,v in S.items()}; print('gain',{k:round(v,2) for k,v in gain.items()}); print('hue',{k:v.round(2).tolist() for k,v in hue.items()})
for i,p in enumerate(P):
    g=grp(p.name)
    if g not in gain: continue
    w=ww[i]; c=acc[i]/np.maximum(w,1e-6)[:,None]*gain[g]; a=np.clip(w/.22,0,1)*STR.get(g,.8); a=a*(p.glow<.02) if p.name=='kessel' else a; seen=round(float((a>.5).mean()),2)
    if g=='cloth': y=c[:,0]*np.median(p.col[:,0])/max(np.median(c[a>.4,0]) if (a>.4).any() else 1,1e-4); base=p.col/np.maximum(p.col[:,:1],1e-3); m_=np.median(p.col[:,0]); y=m_*(y/m_)**1.55*np.clip(p.col[:,0]/m_,.25,2.2)**.55; y=np.clip(y,.02,.75); p.col=p.col*(1-a[:,None])+y[:,None]*base*a[:,None]
    else: alt=p.col*(hue[g]**.8 if g in('skin','iron','hair') else 1); p.col=np.clip(alt*(1-a[:,None])+c*a[:,None],0,1)
    if g in('skin','cloth','iron'): h=hh[i]/np.maximum(w,1e-6); amp=dict(skin=.0011 if p.name=='head' else .0013,cloth=.0008,iron=.0007)[g]; p.v=(p.v+Ns[i]*(amp*h*a)[:,None]).astype(p.v.dtype)
    if g=='skin': p.rough=np.clip(p.rough-.06*np.clip(hh[i]/np.maximum(w,1e-6),-.6,.6)*a,.34 if SHZ else .42,.88)
    if g=='skin' and hasattr(p,'musk'): p.col=np.clip(p.col*(.94+.30*p.musk*a)[:,None],0,1)      # keep the light on the muscles over the painted colour
    if len(p.v)>20000: print(p.name,'painted share',seen)
if SHZ:      # dark, dirty contact line where the chains lie on cloth and skin
    from scipy.spatial import cKDTree
    T=cKDTree(np.concatenate([p.v[::2] for p in P if p.name=='chain']))
    for p in P:
        if p.name in('tuch','brust','rock','sash','body'): d=np.minimum(T.query(p.v,distance_upper_bound=.05,workers=4)[0],.05); p.col=p.col*(1-(.72 if p.name!='body' else .35)*np.exp(-(d/.0105)**2)-.18*np.exp(-(d/.024)**2))[:,None]
if SHZ:      # the slanting bands of the breast cloth, drawn in as well; same lines as in shezra.py
    from sd import noise; sst=lambda a,b,t:ss(a,b,t)
    for p in P:
        if p.name in('tuch','brust'):
            q=p.v/.0031; x,y,z=q.T
            if p.name=='tuch': fr=sst(-6,20,x)*(1-sst(28,48,np.abs(y))); w=noise(q,.02,3)*.55+noise(q,.05,5)*.22; b=(z*.62+.80*y)*.052+.30*w; fi=(z*.62+.80*y)*.55+1.2*w
            else: fr=sst(-10,12,x); w=noise(q,.03,3)*1.3+noise(q,.08,4)*.35; b=(z+.42*y)*.070+.22*w; fi=(z+.42*y)*.62+.7*w
            u=b-np.floor(b); f=.78+.55*u-.62*np.exp(-((1-u)/.09)**2)-.35*np.exp(-(u/.07)**2)+.10*np.sin(fi*np.pi); p.col=np.clip(p.col*(1+(np.clip(f,.3,1.4)*1.18-1)*fr)[:,None],0,1)
        if p.name=='body': q=p.v/.0031; k=ss(455,490,q[:,2])*ss(-5,15,q[:,0]); p.col=np.clip(p.col*(1+.55*k)[:,None],0,1)
if not SHZ:      # warm light of the coals on rim, chains, hair and shoulders, painted in instead of a real lamp (a lamp costs time in every pixel)
    import urmok as U_; K_=.0031; c0,ax=U_.RC*K_,U_.RN
    for p in P:
        if p.name in('glut','kohle','eye'): continue
        if p.name=='kessel': y_=lum(p.col)[:,None]; z_=(1-np.clip(p.glow*2.2,0,1))[:,None]; p.col=p.col*(1-.72*z_)+y_*np.array([1.10,1.,.92])*1.75*.72*z_      # grey stone, rust only as a breath
        hair=p.name in HAIR; q=p.v-c0-ax*.02; h=q@ax; rad=q-h[:,None]*ax; l=np.linalg.norm(rad,axis=1); near=rad*np.minimum(1,.262/np.maximum(l,1e-6))[:,None]; to=near-q; d=np.linalg.norm(to,axis=1); N=np.nan_to_num(p.normals()); L=.75 if hair else np.clip((N*to).sum(1)/np.maximum(d,1e-6)*.75+.25,0,1); L=np.where((l<.262)&(h>-.2)&(not hair),np.maximum(L,.55),L)
        e=np.exp(-d/(.13 if hair else .075))*L*np.clip((h+(.42 if hair else .16))/.12,0,1); e=np.where(e<.03,0,e)*(.38 if hair else 1.35)
        if p.name=='kessel': tief=(l<.262)&(h<.005)&(h>-.21); e=np.where(tief,np.maximum(e,.55+1.1*np.clip(-h/.12,0,1)),e)      # inner wall lit by the coals below
        if hair: p.col=p.col*(1-.6)+lum(p.col)[:,None]*np.array([1.03,1.,.97])*.6; p.col=p.col*(1+.45*np.clip((p.v[:,2:]/K_-560)/40,0,1))      # silver grey up to the crown
        if e.max()<.05: continue
        p.col=np.clip(p.col*(1+1.2*e[:,None]*np.array([1.6,.7,.2]))+e[:,None]*np.array([.30,.085,.014]),0,1); p.glow=np.maximum(p.glow,np.clip(e*.55,0,.6)).astype(np.float32); print('warm',p.name,round(float(e.max()),2)) if len(p.v)>20000 else 0
if not SHZ:      # war paint: old, cracked, rubbed off down to the green; lit eye hollows
    from sd import noise
    for p in P:
        if p.name!='head': continue
        q=p.v/.0031; mx,mn=p.col.max(1),p.col.min(1); wm=(1-ss(.22,.42,(mx-mn)/(mx+1e-4)))*ss(.10,.20,lum(p.col))*ss(4,-3,q[:,1]); print('white paint share',round(float((wm>.5).mean()),3))
        w_=np.stack([noise(q,.05,s) for s in(1,2,3)],1)*7; cr=np.minimum(np.abs(noise(q+w_,.075,101)),np.abs(noise(q-w_,.12,102))*1.25); riss=np.exp(-(cr/.045)**2); ab=ss(.26,.48,noise(q,.055,103)+.45*noise(q,.17,104)+.25*noise(q,.5,105))
        gr=np.median(p.col[(wm<.05)&(lum(p.col)>.05)],0); y=np.clip(lum(p.col)/.35,.25,1.3)[:,None]; c=p.col*np.array([1.02,.98,.88])/np.maximum(1,(lum(p.col)[:,None]/.40)); c=c*(1-.8*riss[:,None])+gr*.35*riss[:,None]; c=c*(1-.85*ab[:,None])+gr*(.55+.6*y)*.85*ab[:,None]; p.col=p.col*(1-wm[:,None])+c*wm[:,None]; p.rough=np.where(wm>.4,.88,p.rough)
        px=770-q[:,0]; r=865-q[:,2]; e=np.exp(-(((px-541)/13)**2+((np.abs(q[:,1])-28)/15)**2+((r-350.5)/9)**2)); p.col=np.clip(p.col+e[:,None]*np.array([.20,.09,.015]),0,1); p.glow=np.maximum(p.glow,np.where(e>.25,.36*e,0)).astype(np.float32)
pickle.dump(P,open(out,'wb'),4)
