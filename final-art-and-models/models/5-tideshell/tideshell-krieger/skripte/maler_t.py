"""Painted sheets -> colours of the sculpted Tideshell soldier. paint(parts): every point takes its colour from the views that see it best; unseen points take the colour of
the nearest painted points of the same material. Teal paint becomes grey x team colour, the share of teal is the team mask."""
import os,json,copy,numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates,minimum_filter,distance_transform_edt,gaussian_filter
from scipy.spatial import cKDTree
from gemalt_splat import splat
from sd import noise,fbm,K
DIR=os.environ.get('BLATT_DIR','/root/w/bl'); SHEETS=(('blatt1-koerper',1.),('blatt3-schraeg-von-oben',1.),('blatt2-harpunenbogen',2.),('blatt4-kopf',3.)) if os.environ.get('FIG')=='harp' else (('blatt1-koerper',1.),('blatt3-schraeg-von-oben',1.),('blatt2-grosse-schere',2.),('blatt4-kleine-schere-und-hut',3.)) if os.environ.get('FIG')=='kralle' else (('blatt1-koerper',1.),('blatt3-schraeg-von-oben',1.),('blatt2-schild-speer',1.),('blatt4-kopf',3.)); LIGHT=1.15; CLOTH=float(os.environ.get('CLOTH','.24')); RELIEF=.45*K
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
PK=os.environ.get('PKO','/root/w/roh.pkl'); BAND=('shield','backplate')
KIND={'claw':'schale','finger':'schale','band':'eisen','cuff':'leder','knob':'horn','limb':'horn','backplate':'schale','face':'haut','lid':'haut','eye':'auge','brow':'haar','beard':'haar','strapq':'leder','bracer':'leder','stockw':'holz','deck':'eisen',**{k:'schale' for k in('helm','pad','lame','chest','tasset','greave','vambrace')},'spike':'horn','barn':'pocken',**{k:'eisen' for k in('rivet','visor','chestrim','buckle','frame','handplate','toecap','bootplate','instep','shield','shieldrim','boss','bossspike','blade','collar2')},'ring':'ring','mail':'ring',**{k:'tuch' for k in('cape','loinF','loinB','scarf')},**{k:'leder' for k in('jerkin','girdle','belt','loop','padstrap','cuff','strap','sleeve','glove','boot','sole','grip')},'hood':'wolle','trousers':'wolle','rope':'seil','haft':'holz'}
def group(P,l):
    b=lambda p:str(p.bone)
    if os.environ.get('FIG')=='kralle':
        if l.startswith('schere'): return [p for p in P if b(p) in('handR','itemR')]
        if l.startswith('klein'): return [p for p in P if b(p) in('handL','itemL')]
        if l.startswith('hut'): return [p for p in P if b(p)=='head' and p.name!='hood']
        return [p for p in P if b(p) not in('handL','itemL','handR','itemR')]
    if l.startswith('schild'): return [p for p in P if b(p)=='itemL']
    if l.startswith('speer'): return [p for p in P if b(p)=='itemR']
    if l.startswith('bogen'): return [p for p in P if b(p) in('itemL','itemR','limbL','limbR','string')]
    if l.startswith('kopf') and os.environ.get('FIG')=='harp': return [p for p in P if b(p)=='head' or p.name=='scarf']
    if l.startswith('kopf'): return [p for p in P if b(p)=='head' or p.name=='scarf' or b(p).startswith('pad')]
    return [p for p in P if not b(p).startswith('item') and b(p) not in('limbL','limbR','string')]
def project(P,log=print):
    acc=[[np.zeros((len(p.v),3)),np.zeros(len(p.v)),np.zeros(len(p.v))] for p in P]; ix_={id(p):i for i,p in enumerate(P)}; nor=[np.nan_to_num(p.normals()) for p in P]
    for sh,gain in SHEETS:
        f=f'{DIR}/{sh}-gemalt.png'
        if not os.path.exists(f): log('missing',sh); continue
        im=Image.open(f).convert('RGB'); k=im.width/1672; im=lin(np.asarray(im).astype(np.float32)/255).astype(np.float32); H,W=im.shape[:2]; lum=im.mean(2); hp=np.log(lum+.01)-gaussian_filter(np.log(lum+.01),5*k)
        for c in json.load(open(f'{DIR}/{sh}-kameras.json')):
            r,u,d=(np.array(c[x]) for x in('rechts','hoch','blick')); S=c['px_je_m']*k; X0,Y0=np.array(c['mitte_px'])*k; ca,cb=c['mitte_m']; pos={}; zb=np.full((H,W),-1e9,np.float32); G=group(P,c['name'])
            for p in G:
                x=X0+(p.v@r-ca)*S-.5; y=Y0-(p.v@u-cb)*S-.5; z=p.v@d; pos[id(p)]=(x,y,z); splat(zb,p.f,x,y,z)
            hit=zb>-1e8; edge=distance_transform_edt(hit); jump=(-minimum_filter(-zb,3)-minimum_filter(np.where(hit,zb,1e9),3)>.04)&hit; dj=distance_transform_edt(~jump)
            for p in G:
                i=ix_[id(p)]; x,y,z=pos[id(p)]; a,b=np.clip(np.rint(x).astype(int),0,W-1),np.clip(np.rint(y).astype(int),0,H-1); thin=p.name in('ring','rivet','buckle','barn')
                vis=np.clip(1-(zb[b,a]-z-(.010 if thin else .006))/.010,0,1); face=np.clip((nor[i]@d-.12)/.88,0,1)**2.2
                w=vis*face*np.clip((edge[b,a]-1)/3,.05 if thin else 0,1)*np.clip((dj[b,a]-.5)/2.5,.10,1); w=gain*(.10 if sh.startswith('blatt3') else 1.)*w**2.6; col=np.stack([map_coordinates(im[...,q],[y,x],order=1,mode='nearest') for q in range(3)],-1)/LIGHT
                # paint that slipped over a border: teal on parts that aren't cloth, and the other way round
                teal=np.clip(((np.minimum(col[:,1],col[:,2])-col[:,0])/np.maximum(col[:,1],1e-3)-.35)/.25,0,1); w=w*(1-.97*(1-teal if KIND.get(p.name)=='tuch' else (0*teal if p.name in BAND else teal)))
                acc[i][0]+=col*w[:,None]; acc[i][1]+=w; acc[i][2]+=w*map_coordinates(hp,[y,x],order=1,mode='nearest')
    return acc
def paint(P,log=print):
    acc=project(P,log); K_={}; n=g=0
    for i,p in enumerate(P): K_.setdefault(KIND.get(p.name,p.name),[]).append(i)
    for kind,I in K_.items():
        V=np.concatenate([P[i].v for i in I]); C=np.concatenate([acc[i][0] for i in I]); w=np.concatenate([acc[i][1] for i in I]); h=np.concatenate([acc[i][2] for i in I]); old=np.concatenate([P[i].col for i in I]); s=w>.004; n+=len(s); g+=s.sum()
        if kind=='auge': continue
        if s.sum()<30: log('unpainted kind',kind); continue
        C=C/np.maximum(w,1e-6)[:,None]; h=h/np.maximum(w,1e-6)*np.clip(w/.01,0,1); f=np.clip(w/.01,0,1)[:,None]; q=np.flatnonzero(s); q=q[::max(1,len(q)//60000)]; far=np.flatnonzero(f[:,0]<1); D,J=cKDTree(V[q]).query(V[far],12,workers=-1); W=1/(D+.01)**2; fill=(C[q][J]*W[...,None]).sum(1)/W.sum(1)[:,None]; C[far]=C[far]*f[far]*s[far,None]+fill*(1-f[far]*s[far,None]); a=0
        for i in I:
            p=P[i]; b=a+len(p.v); c=C[a:b].copy(); hh=h[a:b]
            if kind=='tuch' or p.name in BAND:
                t=np.clip(((np.minimum(c[:,1],c[:,2])-c[:,0])/np.maximum(c[:,1],1e-3)-.30)/.30,0,1); t=t if kind=='tuch' else np.clip(p.team*(1.-.45*np.clip((fbm(p.v/K,.05,4,21)-.12)*3,0,1)),0,1); lu=c@np.array([.1,.6,.3]); lm=np.median(lu[t>.5]) if (t>.5).any() else .05; lu=lm*np.clip(lu/lm,.05,4)**1.25; p.team=t; c=c*(1-t)[:,None]+(lu*CLOTH/lm*(1.7 if p.name in BAND else 1.))[:,None]*t[:,None]
            if kind in('schale','eisen','leder','horn'): p.v=p.v+np.nan_to_num(p.normals())*(np.clip(hh,-.7,.5)*RELIEF*(1. if kind=='schale' else .6))[:,None]
            p.col=np.clip(c,0,1.5); a=b
    log(f'painted points {g/n:.0%}'); import pickle; pickle.dump(P,open(PK,'wb'),4); finish(P); return P
def edges(p,it=14):
    q=copy.copy(p); n=np.nan_to_num(p.normals()); q.v=p.v.copy(); q.smooth(it); h=((p.v-q.v)*n).sum(1); s=np.percentile(np.abs(h),88)+1e-6; return np.clip(h/s,-1,1)
SH=float(os.environ.get('SHELL_','.175')); FE=float(os.environ.get('IRON_','.040'))
def ax(p):
    c=p.v.mean(0); u,s,w=np.linalg.svd(p.v[::3]-c,full_matrices=False); d=w[0]; r=np.linalg.norm((p.v-c)-((p.v-c)@d)[:,None]*d,axis=1); return d if np.corrcoef((p.v-c)@d,r)[0,1]<0 else -d      # towards the thin end
def finish(P):
    """match every material to the light of the game: matte shell well below white, dark rough iron with worn edges and rust"""
    import tide; tide.warts(P)
    med={}
    for p in P: med.setdefault(KIND.get(p.name,p.name),[]).append(p.col.mean(1)[::20])
    med={k:max(float(np.median(np.concatenate(v))),1e-3) for k,v in med.items()}; print({k:round(v,3) for k,v in med.items()})
    for p in P:
        kd=KIND.get(p.name,p.name); c=edges(p) if len(p.v)>200 else np.zeros(len(p.v)); up,dn=np.clip(c,0,1),np.clip(-c,0,1); n3=lambda f,s:noise(p.v/K,f,s); one=np.ones(len(p.v))
        if kd=='auge': p.rough=0*one+.25; p.metal=0*one; continue
        if kd in('schale','pocken','horn'):
            keep_=p.col.copy(); bt=p.team[:,None] if p.name=='backplate' else 0*one[:,None]
            y=p.col.mean(1); t=SH*{'schale':1.,'pocken':1.05,'horn':.80}[kd]; z=np.clip(y/med[kd],.05,3)**1.12*t; z=np.where(z>t*1.25,t*1.25+(z-t*1.25)*.35,z); g_=y[:,None]*np.array([1.06,1.,.88]); p.col=(.5*p.col+.5*g_)*(z/np.maximum(y,1e-4))[:,None]*((1+.14*up)*(1-.38*dn))[:,None]; 
            if kd=='horn': L=z/t; L=np.clip(L/np.median(L),.55,1.35); hue=np.array([1.13,1.0,.80]); q=p.v@ax(p); q=(q-q.min())/max(np.ptp(q),1e-6); tone=SH*1.45*(1-.22*np.clip(q-.45,0,1)/.55); p.col=np.clip(L,.35,1.5)[:,None]*tone[:,None]*hue*(1-.30*dn)[:,None]
            
            if kd=='schale': wa=getattr(p,'wart',0*one); ed=np.clip(.55*up**1.3+.9*wa,0,1)*np.clip(.75+1.2*n3(.05,31),.25,1); p.col=p.col*(1+ed[:,None]*(np.array([1.16,.88,.52])-1))*(1-.16*np.clip(fbm(p.v/K,.05,4,33)*3,0,1))[:,None]
            p.rough=np.clip(.80-.06*up+.1*dn,.7,.95); p.metal=0*one; p.col=p.col*(1-bt)+keep_*bt
        elif kd in('eisen','ring'):
            band=p.team if p.name=='shield' else 0*one; y=p.col.mean(1); z=FE*(1.25 if kd in('ring',) or p.name=='shield' else 1.)*np.clip(y/med[kd],.05,4)**.85; ru=np.clip((fbm(p.v/K,.035,4,9)+.35*n3(.3,8)-.08)*2.2,0,1)*(1-.8*up)*(.62 if p.name=='shield' else .45); q=p.col/np.maximum(y,1e-4)[:,None]; m=.5*q+.5*np.array([.96,1.,1.05]); c_=m*z[:,None]+np.array([.13,.13,.135])*(up**1.4)[:,None]*(.8 if kd=='eisen' else .5); c_=c_*(1-.35*dn)[:,None]; c_=c_*(1-ru)[:,None]+np.array([.095,.038,.015])*ru[:,None]
            p.col=p.col*band[:,None]+c_*(1-band)[:,None]; p.metal=.45*(1-.7*ru)*(1-band); p.rough=np.clip(.84-.12*up+.08*ru,.62,.95)
        elif kd=='tuch':
            w_=np.clip(up*.8+.9*np.clip(fbm(p.v/K,.07,4,41)-.10,0,1)*2,0,1)*np.clip(.5+1.5*n3(.02,43),.1,1); fl=np.clip((n3(.35,45)-.46)*5,0,1)*.7       # rubbed ridges, pale salt flecks, dirt towards the lower hem
            z0,z1=np.percentile(p.v[:,2],[1,99]); hem=np.clip(1-(p.v[:,2]-z0)/(.22*(z1-z0)+1e-6)+.5*n3(.05,47),0,1)*(p.name!='scarf'); y=p.col*((1+.10*up)*(1-.42*dn))[:,None]; y=y*(1-.30*w_)[:,None]; dirt=np.array([.105,.088,.062])
            mix=np.clip(.20*w_+.55*fl+.30*hem,0,.62); p.col=y*(1-mix)[:,None]+dirt*mix[:,None]; p.team=p.team*(1-.85*mix); p.rough=0*one+.95; p.metal=0*one
        else: p.col=p.col*((1+.16*up)*(1-.32*dn))[:,None]*(1.25 if kd in('leder','wolle') else 1.); p.rough=np.clip(p.rough,.78,1); p.metal=0*one
        p.col=np.clip(p.col,0,1)
