"""python bemalen.py <Figur> <Blattordner> [-gemalt|leer] : gemalte Blaetter zurueck auf die Spieltextur. Liest cache/<Figur>_spiel.pkl und spiel/T_<Figur>_C/_O (Sicherung in spiel/roh/).
Jeder Texturpunkt nimmt die Farbe aus den Ansichten, die ihn am besten sehen; Ungesehenes behaelt die eigene Farbe, im Ton je Teil angeglichen."""
import re,sys,os,json,pickle,shutil,time,numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates,minimum_filter,maximum_filter,distance_transform_edt,gaussian_filter
from scipy.spatial import cKDTree
B=os.path.expanduser('~/un');name,DIR=sys.argv[1:3];SUF=sys.argv[3] if len(sys.argv)>3 else '-gemalt';SUF='' if SUF=='leer' else SUF;T0=time.time();log=lambda *a:print(f'[{time.time()-T0:5.1f}s]',*a,flush=True)
LICHT=1.15;SP=f'{B}/spiel';os.makedirs(f'{SP}/roh',exist_ok=True)
for k in 'CO':
    a,b=f'{SP}/T_{name}_{k}.png',f'{SP}/roh/T_{name}_{k}.png';st=f'{B}/cache/{name}_spiel.pkl'
    if not os.path.exists(b) or abs(os.path.getmtime(b)-os.path.getmtime(st))>90 and abs(os.path.getmtime(a)-os.path.getmtime(st))<90: shutil.copy2(a,b)
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4);srgb=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-8)**(1/2.4)-.055)
v,f,W,uv,_=pickle.load(open(f'{B}/cache/{name}_spiel.pkl','rb'));v=v.astype(np.float32);uv=uv.reshape(-1,3,2)
def raster(X,Y,H,WI,z=None,rand=0.):
    """X, Y: [n,3] Bildpunkte der Dreiecke. Gibt Dreieck je Bildpunkt (-1 leer) und Schwerpunktsanteile; mit z gewinnt der vorderste"""
    ID=np.full(H*WI,-1,np.int32);BA=np.zeros((H*WI,3),np.float32);ZB=np.full(H*WI,-1e9,np.float32);x0=np.clip(np.floor(X.min(1)).astype(int),0,WI-1);x1=np.clip(np.ceil(X.max(1)).astype(int),0,WI-1);y0=np.clip(np.floor(Y.min(1)).astype(int),0,H-1);y1=np.clip(np.ceil(Y.max(1)).astype(int),0,H-1)
    w,h=x1-x0+1,y1-y0+1;n=w*h;D=(Y[:,1]-Y[:,2])*(X[:,0]-X[:,2])+(X[:,2]-X[:,1])*(Y[:,0]-Y[:,2]);ok=np.abs(D)>1e-9;ix=np.nonzero(ok)[0];cs=np.cumsum(n[ix]);teile=np.split(ix,np.searchsorted(cs,np.arange(4e6,cs[-1],4e6)))
    for t in teile:
        if not len(t): continue
        r=np.repeat(t,n[t]);o=np.arange(len(r))-np.repeat(np.cumsum(n[t])-n[t],n[t]);px=x0[r]+o%w[r];py=y0[r]+o//w[r];a=((Y[r,1]-Y[r,2])*(px-X[r,2])+(X[r,2]-X[r,1])*(py-Y[r,2]))/D[r];b=((Y[r,2]-Y[r,0])*(px-X[r,2])+(X[r,0]-X[r,2])*(py-Y[r,2]))/D[r];c=1-a-b;m=(a>=-rand)&(b>=-rand)&(c>=-rand);r,px,py,a,b,c=r[m],px[m],py[m],a[m],b[m],c[m];q=py*WI+px
        if z is not None: zz=a*z[r,0]+b*z[r,1]+c*z[r,2];s=np.lexsort((zz,q));r,q,a,b,c,zz=r[s],q[s],a[s],b[s],c[s],zz[s];la=np.r_[q[1:]!=q[:-1],True];r,q,a,b,c,zz=r[la],q[la],a[la],b[la],c[la],zz[la];g=zz>ZB[q];r,q,a,b,c,zz=r[g],q[g],a[g],b[g],c[g],zz[g];ZB[q]=zz
        ID[q]=r;BA[q]=np.stack([a,b,c],1)
    return ID.reshape(H,WI),BA.reshape(H,WI,3),ZB.reshape(H,WI)
C=np.asarray(Image.open(f'{SP}/roh/T_{name}_C.png')).astype(np.float32)/255;S=len(C)
ID,BA,_=raster(uv[...,0]*S-.5,(1-uv[...,1])*S-.5,S,S,rand=.02);
# sehr schmale Dreiecke treffen keine Bildpunktmitte und bekaemen sonst die Farbe der Nachbarinsel (weisse Funken im Umhang): entlang der Kanten nachtragen
_e=np.linspace(0,1,17);_w=np.concatenate([np.stack([1-_e,_e,0*_e],1),np.stack([0*_e,1-_e,_e],1),np.stack([_e,0*_e,1-_e],1)]).astype(np.float32);_x=uv[...,0]*S-.5;_y=(1-uv[...,1])*S-.5;ID=ID.ravel();BA=BA.reshape(-1,3)
for w_ in _w: q_=np.clip(np.rint(_y@w_).astype(int),0,S-1)*S+np.clip(np.rint(_x@w_).astype(int),0,S-1);n_=np.nonzero(ID[q_]<0)[0];ID[q_[n_]]=n_;BA[q_[n_]]=w_
ID=ID.reshape(S,S);BA=BA.reshape(S,S,3);J=np.nonzero(ID.ravel()>=0)[0];T=ID.ravel()[J];Q=BA.reshape(-1,3)[J][...,None];P=(v[f[T]]*Q).sum(1);fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);vn=np.stack([np.bincount(f.ravel(),np.repeat(fn[:,a],3),len(v)) for a in range(3)],1);vn/=np.linalg.norm(vn,axis=1,keepdims=True)+1e-12;N=(vn[f[T]]*Q).sum(1);N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9;log('Texturpunkte',len(J))
# Teil je Dreieck aus der Skulptur
SK=list(pickle.load(open(f'{B}/cache/{name}_{os.environ.get("DETAIL","1.8")}.pkl','rb')).values())
sys.path.insert(0,f'{B}/skripte');import skelett;_q=open(f'{B}/skripte/fig_{name}.py').read();_m=re.search(r'^MASS=([.\d]+)',_q,re.M);SK=skelett.mass(type('M',(),dict(MASS=float(_m[1]) if _m else 1.)),SK)
kp=np.concatenate([p[3][0][::9] for p in SK]);ki=np.repeat(np.arange(len(SK)),[len(p[3][0][::9]) for p in SK]);teil=ki[cKDTree(kp).query(v[f].mean(1),workers=4)[1]];del kp
# Tuch, das beim Zuordnen auf ein Nachbarteil fiel (Rohbild sagt Teamfarbe), zurueck zum naechsten Tuch, sonst bleiben helle Flecken
_tm=np.array([q_[1] in('purpur','cloth') for q_ in SK]);_ca=(C[...,3].ravel()[J]>.5);_n=np.bincount(T,minlength=len(f));_q=np.bincount(T,_ca,minlength=len(f))/np.maximum(_n,1);_f=np.nonzero((_q>.5)&~_tm[teil])[0]
if len(_f): _i=np.nonzero(_tm)[0];_kp=np.concatenate([SK[i][3][0][::9] for i in _i]);_ki=np.repeat(_i,[len(SK[i][3][0][::9]) for i in _i]);teil[_f]=_ki[cKDTree(_kp).query(v[f[_f]].mean(1),workers=4)[1]];log('zurueck zum Tuch',len(_f))
bone=np.array([p[2] for p in SK]);gr=np.where(bone=='itemL',1,np.where(bone=='itemR',2,0))[teil];log('Teile zugeordnet',np.bincount(gr))
_a=f'{B}/cache/{name}_altwachs.npy';ALTW=np.load(_a)*(float(_m[1]) if _m else 1.) if os.path.exists(_a) else None
# --- Blaetter wurden ueber die ALTE Fassung gemalt: Sichtbarkeit und Tiefe kommen vom alten Netz (cache/alt), verschobene Teile werden dorthin zurueckgerechnet
va,fa,*_=pickle.load(open(f'{B}/cache/alt/{name}_spiel.pkl','rb'));va=va.astype(np.float32);SA=list(pickle.load(open(f'{B}/cache/alt/{name}_1.8.pkl','rb')).values());_k=np.concatenate([p[3][0][::9] for p in SA]);_i=np.repeat(np.arange(len(SA)),[len(p[3][0][::9]) for p in SA]);_b=np.array([1 if p[2]=='itemL' else 2 if p[2]=='itemR' else 0 for p in SA]);gra=_b[_i[cKDTree(_k).query(va[fa].mean(1),workers=4)[1]]]
import importlib;_L=importlib.import_module('altlage_'+name).lage;PA,NA=P.copy(),N.copy()
for i_,q_ in enumerate(SK):
    m_=teil[T]==i_
    if m_.any(): PA[m_],NA[m_]=_L(q_[0],P[m_],N[m_])
WEIT=float(os.environ.get('WEIT','.030'))
acc=np.zeros((len(J),3),np.float32);ge=np.zeros(len(J),np.float32)
if os.path.exists(f'{DIR}/blatt2-waffen-kameras.json'): gr=np.minimum(gr,1);gra=np.minimum(gra,1)
for sh in('blatt1-koerper','blatt2-schild-schwert','blatt2-waffen','blatt3-schraeg-von-oben'):
    p=f'{DIR}/{sh}{SUF}.png'
    if not os.path.exists(p): log('fehlt',sh);continue
    im=Image.open(p).convert('RGB');k=im.width/1672;im=lin(np.asarray(im).astype(np.float32)/255).astype(np.float32);H,WI=im.shape[:2]
    for c in json.load(open(f'{DIR}/{sh}-kameras.json')):
        G=1 if c['name'].startswith(('schild','ding')) else 2 if c['name'].startswith('schwert') else 0;fi=np.nonzero(gra==G)[0];r,u,d=(np.array(c[x],np.float32) for x in('rechts','hoch','blick'));s=c['px_je_m']*k;X0,Y0=np.array(c['mitte_px'])*k;ca,cb=c['mitte_m'];px=lambda V:(X0+(V@r-ca)*s-.5,Y0-(V@u-cb)*s-.5,V@d)
        x,y,z=px(va);_,_,zb=raster(x[fa[fi]],y[fa[fi]],H,WI,z[fa[fi]],.03);hit=zb>-1e8;kante=distance_transform_edt(hit);sprung=(-minimum_filter(-zb,3)-minimum_filter(np.where(hit,zb,1e9),3)>.05)&hit;ds=distance_transform_edt(~sprung)
        m=np.nonzero((gr[T]==G)&(NA@d>.15))[0];x,y,z=px(PA[m]);ix,iy=np.clip(np.rint(x).astype(int),0,WI-1),np.clip(np.rint(y).astype(int),0,H-1);sicht=np.clip(1-(zb[iy,ix]-z-.006)/.008,0,1);w=sicht*np.clip((NA[m]@d-.15)/.85,0,1)**2.2*np.clip((kante[iy,ix]-1)/3,0,1)*np.clip((ds[iy,ix]-.5)/2.5,.10,1);w=w**1.5*np.clip(1-(z-zb[iy,ix]-WEIT)/.015,0,1)      # steht das neue Netz weit vor dem alten, war dort etwas anderes gemalt
        for t_ in filter(None,os.environ.get('OHNE'+sh[5],'').split(',')): w[np.array([q[0].startswith(t_) for q in SK])[teil[T[m]]]]=0      # OHNE3=schaedel: dieses Teil nur aus Blatt 3 nicht nehmen
        if ALTW is not None:      # Wachs, das auf den Blaettern anders lag als am Modell: was dort dahinter liegt, nicht vom Blatt nehmen
            ax,ay,az=px(ALTW);wm=np.full((H,WI),-1e9,np.float32);np.maximum.at(wm,(np.clip(np.rint(ay).astype(int),0,H-1),np.clip(np.rint(ax).astype(int),0,WI-1)),az);wm=maximum_filter(wm,7);w[(wm[iy,ix]>-1e8)&(z-wm[iy,ix]<.25)&(np.array([q[1]!='wax' for q in SK])[teil[T[m]]])]=0
        col=np.stack([map_coordinates(im[...,a],[y,x],order=1,mode='nearest') for a in range(3)],-1)/LICHT;acc[m]+=col*w[:,None];ge[m]+=w
    log(sh,f'gesehen {(ge>.01).mean():.0%}')
for t_ in filter(None,os.environ.get('OHNE','').split(',')): ge[np.array([q[0].startswith(t_) for q in SK])[teil[T]]]=0      # diese Teile nicht aus den Blaettern nehmen
c=acc/np.maximum(ge,1e-6)[:,None];w=np.clip(ge/.04,0,1)[:,None];roh=C.reshape(-1,4)[J];alt=lin(roh[:,:3]);team=roh[:,3].copy();neu=alt.copy();tt=teil[T]
MT=np.array([p[1] in('purpur','cloth') for p in SK]);istT=MT[tt];hell=lambda a:a@np.array([.2126,.7152,.0722],np.float32)
# violett gemalt -> Teammaske, Farbe grau; was braun gemalt ist (Schmutz), bleibt braun
vio=np.clip(((c[:,2]-c[:,1])/np.maximum(c[:,2],1e-3)-.12)/.25,0,1)
sT=istT&(ge>.01);gain=np.median(hell(alt[sT]))/max(np.median(hell(c[sT&(vio>.5)])) if (sT&(vio>.5)).any() else 1,1e-4) if sT.any() else 1;gain=min(gain,4.);log('Teamstoff: Verstaerkung',round(float(gain),2))
b=(vio*istT)[:,None];grau=np.repeat((hell(c)*gain)[:,None],3,1);c2=c*(1-b)+grau*b
for i in np.unique(tt):
    m=tt==i;s=m&(ge>.05);k=np.clip(np.median(c2[s],0)/np.maximum(np.median(alt[s],0),1e-3),.3,3) if s.sum()>200 else np.ones(3)
    neu[m]=alt[m]*k*(1-w[m])+c2[m]*w[m]
team=np.where(istT,team*(1-w[:,0])+np.maximum(b[:,0],0)*w[:,0],0)
team=np.where(istT&(roh[:,3]>.8),.80+.20*team,team)      # Staub im gemalten Tuch darf die Teamfarbe nicht wegnehmen (halbe Maske wirkt im Spiel blass und koernig)
# Ueberwurf: wie im Modellblatt oben am Guertel und unten in den Fetzen noch violett, dazwischen verblichen
for i,q in enumerate(SK):
    if q[1]=='grabtuch':
        m=np.nonzero(tt==i)[0]
        if not len(m): continue
        z=P[m,2];lo,hi=np.percentile(z,[1,99]);t=(z-lo)/(hi-lo);x=P[m]*[37,41,23];n_=.5+.25*np.sin(x[:,0]+2*np.sin(x[:,2]*.6))+.25*np.sin(x[:,1]*1.3+x[:,2]);g=.34+.50*np.clip(1-t/.42,0,1)**.8+.30*np.clip((t-.86)/.14,0,1);g=np.clip(g*(.72+.56*n_),0,.85)
        h=hell(neu[m]);ziel=np.median(hell(neu[istT&(team>.5)]));gr_=(h*np.clip(ziel/max(np.median(h),1e-4),.5,4))[:,None];neu[m]=neu[m]*(1-g[:,None])+gr_*g[:,None];team[m]=g
    if q[1] in('siegelwachs','wax','wachs','seal') :
        m=(tt==i);md=np.median(neu[m],0) if m.any() else 0;neu[m]=md*(neu[m]/np.maximum(md,1e-4))**.45      # Zeichen auf den Siegeln beruhigen, sie sahen wie Buchstaben aus
    if q[0].startswith('hosen'):
        m=(tt==i);neu[m]*=hell(lin(np.array([76,64,53],np.float32)/255))/np.median(hell(neu[m])) if m.any() else 1      # unter dem Rock kaum gesehen: Ton der Beine im Modellblatt
    if q[0]=='schildfeld':                                   # verwitterte Teamfarbe auf dem Sargdeckel, an Kanten und in Flecken bis aufs Eisen abgeplatzt (SCHILD=0 schaltet ab)
        SF=float(os.environ.get('SCHILD','1'));m=np.nonzero(tt==i)[0]
        if SF>0:
            x=P[m];rs=np.random.default_rng(4);n_=0
            for fq,am in((9,1.),(21,.8),(47,.55),(110,.35)):
                k=rs.normal(size=(5,3));k/=np.linalg.norm(k,axis=1)[:,None];n_=n_+am*np.sin(x@(k*fq).T+rs.uniform(0,6,5)+1.3*np.sin(x@(k[::-1]*fq*.6).T)).mean(1)
            h=hell(neu[m]);hm=np.median(h);kr=np.clip((h/hm-1.7)/1.2,0,1);g=SF*np.clip((n_/n_.std()+1.15)/.35,0,1)*(1-.75*kr);g=.10+.90*g
            gr_=(np.median(hell(neu[istT&(team>.5)]))*1.05*np.clip(h/hm,.45,1.6)**.8)[:,None];neu[m]=neu[m]*(1-g[:,None])+gr_*g[:,None];team[m]=g*.92
    HE=dict(schulter=1.45,schulterrand=1.4,schildrahmen=1.5,schuppen=1.35,aermelL=1.3,aermelR=1.3,huefte=1.3,stiefel=1.3,stiefelplatten=1.3,armschieneL=1.3,armschieneR=1.3).get(q[0].removesuffix('_R'))
    if HE: neu[tt==i]*=HE                                   # von weit oben war die Reihe zu dunkel
# Verdeckung: das Backen rechnet in Ruhehaltung; Beine und Kniee kommen im Gehen ans Licht, darum nie ganz schwarz
OI=np.asarray(Image.open(f'{SP}/roh/T_{name}_O.png')).astype(np.float32).copy();bo=np.array([.62 if re.match('hosen|knie|unterkleid|hals$',q[0]) else .30 for q in SK],np.float32)[tt];o=OI.reshape(-1,4);ao=o[J,0]/255;o[J,0]=255*(bo+(1-bo)*ao**.8);o[J,2]*=np.where(np.array([q[0].startswith('knie') for q in SK])[tt],.6,1)
if os.environ.get('SCHILD','1')!='0': m=np.array([q[0]=='schildfeld' for q in SK])[tt];o[J[m],2]*=.35;o[J[m],1]=np.maximum(o[J[m],1],185)
# Braun wie auf den Blaettern kuehler: Holz, Leder, Knochen, Leinen verlieren SATT Anteile Farbe; rotes Fleisch, Siegel und Leuchtendes bleiben
SATT=float(os.environ.get('SATT','.74'));sc_=srgb(np.clip(neu,0,1));rg,gb=sc_[:,0]-sc_[:,1],sc_[:,1]-sc_[:,2];braun=np.clip((gb-.30*rg)/np.maximum(.25*rg,.01),0,1)*(team<.3)*(o[J,3]<20);l_=hell(neu)[:,None];neu=neu+(l_-neu)*(braun*(1-SATT))[:,None]
rr=rg/np.maximum(sc_[:,0],.04);blut=np.clip((rr-.24)/.16,0,1)*np.clip(rg/.05,0,1)*np.clip((.45*rg-np.abs(gb))/np.maximum(.25*rg,.01),0,1)*(team<.3)*(o[J,3]<20);l_=hell(neu)[:,None];neu=np.maximum(neu+(neu-l_)*(.75*blut)[:,None],.002)*(1-.30*blut[:,None])   # altes Blut satter und dunkler
# TON=teil=.7,teil2$=.8: einzelne Teile (Namensanfang, mit $ am Ende der ganze Name) heller oder dunkler, wenn sie in der Spielsonne ausbleichen
for t_ in filter(None,os.environ.get('TON','').split(',')): a_,f_=t_.split('=');neu[np.array([(q[0]+'$').startswith(a_) for q in SK])[tt]]*=float(f_)
for t_ in filter(None,os.environ.get('METALL','').split(',')): a_,f_=t_.split('=');m=np.array([(q[0]+'$').startswith(a_) for q in SK])[tt];o[J[m],2]*=float(f_);o[J[m],1]=np.maximum(o[J[m],1],190)      # Eisen matter, sonst spiegelt es die Sonne braun
# Beim Zurueckrechnen verschwimmt die Malerei etwas: feine Striche und mittlere Formen nachziehen (SCHARF=0 schaltet ab), nur innerhalb der Stuecke
SCHARF=float(os.environ.get('SCHARF','1'))
if SCHARF>0:
    h=np.maximum(hell(neu),1e-4);L=np.zeros(S*S,np.float32);M=L.copy();L[J]=np.log(h);M[J]=1;L=L.reshape(S,S);M=M.reshape(S,S);z=0
    for sg,am in((1.3,.75),(7.,.28)): z=z+am*(L-gaussian_filter(L,sg)/np.maximum(gaussian_filter(M,sg),.05))
    neu=neu*np.exp(np.clip(SCHARF*z.reshape(-1)[J],-.7,.55))[:,None]
R=C.reshape(-1,4).copy();R[J,:3]=srgb(np.clip(neu,0,1));R[J,3]=team;R=R.reshape(S,S,4);R[...,:3]=np.clip(R[...,:3],0,1)
# Rand um die Inseln fuellen
OI=np.clip(OI,0,255).astype(np.uint8);voll=ID>=0;ii=distance_transform_edt(~voll,return_distances=False,return_indices=True);R=R[ii[0],ii[1]];Image.fromarray(OI[ii[0],ii[1]]).save(f'{SP}/T_{name}_O.png');Image.fromarray((R*255+.5).astype(np.uint8)).save(f'{SP}/T_{name}_C.png');log(f'gemalt {(w>.5).mean():.0%} der Flaeche, Teamfarbe {(team>.5).mean():.0%}')

np.savez_compressed(f'{B}/cache/{name}_teile.npz',J=J,tt=tt.astype(np.int16),S=S,P=P.astype(np.float16),N=N.astype(np.float16),ge=ge.astype(np.float16),namen=np.array(list(pickle.load(open(f'{B}/cache/{name}_{os.environ.get("DETAIL","1.8")}.pkl','rb')).keys())))
