"""python bemal_r.py : lays the five painted sheets (bl/*-gemalt.png) onto the crab and the lance, point by point, before the export.
teile.pkl -> teile_g.pkl, lance parts of reiter.pkl -> lanze_g.pkl. Parts keep their order, so skeleton and weights stay."""
import pickle,json,time,numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates,gaussian_filter,distance_transform_edt,minimum_filter
from scipy.spatial import cKDTree
from ek import *; from gemalt_splat import splat
SAT=dict(claw=(1.32,1.02),leg=(1.32,1.08),tooth=(1.15,1.25),spike=(1.15,1.2),mouth=(1.2,1.2),strap=(1.2,1.25),plate2=(1.3,1.1),carapace=(1.25,1.05),blanket=(1.,1.95),stalk=(1.1,1.2))      # saturation, brightness
t0=time.time(); lin=lambda x:np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4); TEAM=hexc('#0f7f68')/.27
C=pickle.load(open('teile.pkl','rb')); E=pickle.load(open('reiter.pkl','rb'))['E']
C=[p for p in C if not(p.name=='plate2' and p.v[:,0].mean()>0)]      # torn front plates left black slits, the shell below is smooth as painted
B=[p for p in C if p.name=='barnacle']; ce=[p.v.mean(0) for p in B]; ra=[np.linalg.norm(p.v-c,axis=1).max() for p,c in zip(B,ce)]; weg=set()
for i in sorted(range(len(B)),key=lambda i:-ra[i]):      # barnacles inside each other left dark holes: the smaller one goes
    if any(np.linalg.norm(ce[i]-ce[j])<.85*(ra[i]+ra[j]) for j in range(len(B)) if j!=i and j not in weg and (ra[j],j)>(ra[i],i)): weg.add(i)
weg={id(B[i]) for i in weg}; C=[p for p in C if id(p) not in weg]; print('barnacles',len(B),'removed',len(weg))
cl=lambda p:str(p.bone)[:4] in('claw','pinc','wris') or str(p.bone) in('armL','armR')
LEIB=[p for p in C if not cl(p)]; GR=[p for p in C if cl(p) and str(p.bone).endswith('R')]; KL=[p for p in C if cl(p) and str(p.bone).endswith('L')]; LA=[p for p in E if str(p.bone)=='lance']
JOB=[('blatt1-krabbe-vorn-links',LEIB,1.),('blatt2-krabbe-hinten-rechts',LEIB,1.),('blatt3-krabbe-von-oben',LEIB,.8),('blatt4-grosse-schere',GR,1.),('blatt5-kleine-schere-lanze',None,1.)]
ALL=C+LA; S=[]
for p in ALL: p.n0=p.normals(); p.c_=np.zeros_like(p.v); p.w_=np.zeros(len(p.v)); p.h_=np.zeros(len(p.v))
for sh,G_,gain in JOB:
    im=lin(np.asarray(Image.open(f'bl/{sh}-gemalt.png').convert('RGB')).astype('f')/255); H,W=im.shape[:2]; mk=np.asarray(Image.open(f'bl/{sh}-maske.png').convert('L'))>127
    lum=np.log(im.mean(2)+.01); a=gaussian_filter(np.where(mk,lum,0),5)/np.maximum(gaussian_filter(mk*1.,5),1e-3); hp=(lum-a)*mk
    for c in json.load(open(f'bl/{sh}-kameras.json')):
        L=G_ or (LA if c['name'].startswith('lanze') else KL); r,u,d=(np.array(c[k]) for k in('rechts','hoch','blick')); s=c['px_je_m']; X0,Y0=c['mitte_px']; ca,cb=c['mitte_m']; zb=np.full((H,W),-1e9,'f')
        for p in L: splat(zb,p.f,X0+(p.v@r-ca)*s-.5,Y0-(p.v@u-cb)*s-.5,p.v@d)
        hit=zb>-1e8; ed=distance_transform_edt(hit&mk); jump=(-minimum_filter(-zb,3)-minimum_filter(np.where(hit,zb,1e9),3)>.05)&hit; dj=distance_transform_edt(~jump)
        for p in L:
            x=X0+(p.v@r-ca)*s-.5; y=Y0-(p.v@u-cb)*s-.5; z=p.v@d; A=np.clip(np.rint(x).astype(int),0,W-1); B=np.clip(np.rint(y).astype(int),0,H-1); th=p.name in('rivet','barnacle','ring','rope','feeler','spike','tooth')
            f=(p.n0@d); w=np.clip(1-(zb[B,A]-z-.010)/.012,0,1)*np.clip((f-.12)/.88,0,1)**2*np.clip((ed[B,A]-1)/3,.05 if th else 0,1)*np.clip((dj[B,A]-.5)/2.5,.1,1); w=gain*w**2.4
            p.c_+=np.stack([map_coordinates(im[...,q],[y,x],order=1,mode='nearest') for q in range(3)],-1)/1.15*w[:,None]; p.w_+=w; p.h_+=w*map_coordinates(hp,[y,x],order=1,mode='nearest')
        print(c['name'],'overlap',round(float((hit&mk).sum()/(hit|(mk&(np.arange(W)>=c['kasten'][0])&(np.arange(W)<c['kasten'][2])&(np.arange(H)[:,None]>=c['kasten'][1])&(np.arange(H)[:,None]<c['kasten'][3]))).sum()),3),round(time.time()-t0),flush=True)
# tones: same material, unseen places: own colour moved to the painted mean of its kind
from collections import defaultdict
Q=defaultdict(list)
for p in ALL: Q[p.name].append(p)
for n,L in Q.items():
    w=np.concatenate([p.w_ for p in L]); c=np.concatenate([p.c_ for p in L])/np.maximum(w,1e-9)[:,None]; o=np.concatenate([p.col for p in L]); tm=np.concatenate([p.team for p in L]); ok=w>.004
    if n in('eye','joint') or ok.sum()<20: print(n,'kept',ok.mean().round(2)); continue
    if n=='blanket':
        g=(c.mean(1)/TEAM.mean())[:,None]*[1.,1.,1.]; c=lerp(c,g,tm[:,None]); print('blanket grey',np.percentile(g[ok&(tm>.5)],[5,50,95]).round(3),'before',o[tm>.5].mean(0).round(3))
    k=c[ok].mean(0)/np.maximum(o[ok].mean(0),1e-4) if n!='blanket' else np.array([1,1,1.])*c[ok&(tm>.5)].mean()/o[ok&(tm>.5)].mean()
    print(n,'painted',ok.mean().round(2),'mean',c[ok].mean(0).round(3),'was',o[ok].mean(0).round(3)); i=0
    V=np.concatenate([p.v for p in L])
    hidden=np.flatnonzero(~ok); fill=o*k
    if len(hidden) and n in('leg','claw','carapace','plate2','strap','seat','joint','body','blade','haft'):      # close to painted places take their colour over, farther away the moved own colour
        src=np.flatnonzero(ok)[::3]; dd,j=cKDTree(V[src]).query(V[hidden],workers=-1); t=np.exp(-(dd/.05)**2)[:,None]; fill[hidden]=fill[hidden]*(1-t)+c[src[j]]*t
    b=np.clip(w/.03,0,1)[:,None]; c=np.where(ok[:,None],c,0)*b+fill*(1-b)
    if n in SAT: q_=c.mean(1,keepdims=True); c=np.clip((q_+(c-q_)*SAT[n][0])*SAT[n][1],.003,.75)
    if n in('carapace','plate2'):      # ochre cracks and rim of the own shape come back, as on the picture of the whole rider
        oc=o[:,0]/np.maximum(o[:,2],1e-3); f=np.clip((oc-2.2)/2.,0,1)[:,None]*.75; c=lerp(c,np.maximum(c,o*1.25),f)
    h=np.concatenate([p.h_ for p in L])/np.maximum(w,1e-9)*b[:,0]
    for p in L:
        m=len(p.v); p.col=np.clip(c[i:i+m],0,1); hh=np.clip(h[i:i+m],-1.2,.9); i+=m
        if n in('claw','leg','carapace','plate2','strap','seat','blanket'): p.v=p.v+p.n0*(hh*{'claw':.0035,'leg':.0030,'carapace':.0030,'plate2':.003,'strap':.002,'seat':.003,'blanket':.0030}[n])[:,None]
        p.rough=np.clip(p.rough-.10*hh,.3,.97)
for p in C:
    if p.name!='blanket': continue      # hanging folds on both flanks, wider towards the hem
    x,y,z=p.v.T; a=np.abs(y); f=np.clip((a-.45)/.40,0,1); f=f*f*(3-2*f); sg=np.sign(y); ph=x*2*np.pi*4.6+1.1*np.sin(x*6.+sg)+.5*sg+.35*np.sin(z*3+x*9); w=.5+.5*np.sin(ph); w=w**.75; side=np.stack([0*x,sg,0*x+.25],1)
    p.v=p.v+side*((w-.25)*.080*f)[:,None]; p.col=np.clip(p.col*(1-f*(1-(.50+.72*w)))[:,None],0,1)
for p in ALL:
    for k in('n0','c_','w_','h_'): delattr(p,k)
pickle.dump(C,open('teile_g.pkl','wb'),4); pickle.dump(LA,open('lanze_g.pkl','wb'),4); print('done',round(time.time()-t0))
