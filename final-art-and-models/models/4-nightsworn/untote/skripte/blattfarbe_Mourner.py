"""python blattfarbe_Mourner.py : vorlaeufige Farbe fuer Selka direkt aus blatt/Mourner.png, bis die gemalten Blaetter da sind. Weg wie blattfarbe.py (RibArcher).
Tuch (violett und schwarz) wird aus drei Ansichten projiziert, alles andere bekommt Ton und Oberflaechenmuster des Blattes. Rest laeuft wie bemalen.py. Ohne Kopf: den setzt danach kopf_einbau.py ein."""
import sys,os,shutil
os.environ.setdefault('SCHARF','0')      # Schaerfen gilt nur fuer zurueckgerechnete Blaetter, hier macht es das Tuch grieselig
_f=os.path.join(os.path.dirname(os.path.abspath(__file__)),'bemalen.py');_t=open(_f).read().replace('.values())',".items())",1).replace('sys.path.insert(0','SK=[q for k_,q in SK if k_ not in "schaedel kiefer rachen haut kieferhaut wachstraenen haarkappe locken haarfein".split()];sys.path.insert(0',1);_a=_t.index('acc=np.zeros');_b=_t.index('c=acc/np.maximum');name='Mourner'
sys.argv=[_f,name,'/tmp'];exec(compile(_t[:_a],_f,'exec'))
A=np.asarray(Image.open(f'{B}/blatt/{name}.png').convert('RGB')).astype(np.float32);AL=lin(A/255).astype(np.float32);g3=lambda x:gaussian_filter(x,1.);L=A.mean(-1);H,WI=L.shape
bg=(np.abs(A-np.median(A[:6].reshape(-1,3),0)).max(-1)<16);bg=distance_transform_edt(~bg)<1.5
vi_=(np.minimum(g3(A[...,0])-g3(A[...,1]),g3(A[...,2])-g3(A[...,1]))>9)&~bg;dk_=~vi_&~bg&(L<72)&(np.abs(A[...,0]-A[...,2])<26)
E=lambda M:np.clip((distance_transform_edt(M)-.5)/2.5,0,1).astype(np.float32);KL=dict(purpur=E(vi_),kleid=E(dk_))
tt=teil[T];mat=np.array([q[1] for q in SK]);acc=np.zeros((len(J),3),np.float32);ge=np.zeros(len(J),np.float32);BP=340.
# vorn, hinten, Seite (gespiegelt, fuer beide Seiten): Spalte im Blatt, Blickrichtung
for d,sp_ in (((1,0,0),lambda V:228+V[:,1]*BP),((-1,0,0),lambda V:1029-V[:,1]*BP),((0,-1,0),lambda V:580-V[:,0]*BP),((0,1,0),lambda V:580-V[:,0]*BP)):
    d=np.array(d,np.float32);x=sp_(v);y=905-v[:,2]*BP;z=v@d;_,_,zb=raster(x[f],y[f],H,WI,z[f],.03)
    for t in KL:
        m=np.nonzero((mat[tt]==t)&(N@d>.10))[0];x,y,z=sp_(P[m]),905-P[m][:,2]*BP,P[m]@d
        s=.3+.7*np.clip(1-(zb[np.clip(np.rint(y).astype(int),0,H-1),np.clip(np.rint(x).astype(int),0,WI-1)]-z-.01)/.03,0,1)
        w=(np.clip((N[m]@d-.10)/.9,0,1)**1.8*s*map_coordinates(KL[t],[y,x],order=1,mode='constant'))**1.3*(1 if abs(d[0]) else .8)
        acc[m]+=np.stack([map_coordinates(AL[...,a],[y,x],order=1,mode='nearest') for a in range(3)],-1)*w[:,None];ge[m]+=w
tu=np.isin(mat[tt],list(KL));log(f'Tuch projiziert {(ge[tu]>.05).mean():.0%}')
# Flecken im Blatt (Spalten, Zeilen) fuer Ton und Muster
FL=dict(schaedelbein=(560,590,72,100),altknochen=(560,590,72,100),mumie=(206,226,68,92),haar=(600,614,72,140),eisen=(290,318,130,190),deckel=(290,318,130,190),deckelrand=(290,318,130,190),rand=(290,318,130,190),altleder=(290,318,130,190),glocke=(45,112,622,650),kleid=(110,150,650,790),purpur=(212,262,620,800),wax=(186,206,474,500),parch=(190,204,560,600))
TON=dict(schaedelbein=(150,133,110),altknochen=(126,110,90),mumie=(70,50,40),haar=(112,107,104),eisen=(58,54,54),deckel=(52,48,50),deckelrand=(118,106,94),rand=(98,88,79),altleder=(50,45,46),glocke=(80,66,53),wax=(132,118,98),parch=(116,101,80))
hell=lambda a:a@np.array([.2126,.7152,.0722],np.float32);c=acc/np.maximum(ge,1e-6)[:,None];wv=np.clip(ge/.08,0,1)[:,None];alt=lin(C.reshape(-1,4)[J][:,:3]);erg=alt.copy()
for i,q in enumerate(SK):
    m=np.nonzero(tt==i)[0];b=FL.get(q[1])
    if not len(m) or b is None: continue
    f_=AL[b[2]:b[3],b[0]:b[1]];lf=hell(f_);gut=(lf>np.percentile(lf,25))&(lf<np.percentile(lf,97));ton=lin(np.array(TON[q[1]],np.float32)/255) if q[1] in TON else np.median(f_[gut],0);ton=ton*(.62 if q[1]=='kleid' else 1);mu=np.clip(lf/np.maximum(gaussian_filter(lf,7),1e-3),.5,1.8)
    h,w_=mu.shape;sp=lambda u,n:np.abs((u%(2*n-2))-(n-1));U_=P[m]*BP;n2=np.abs(N[m])**4;n2/=n2.sum(1,keepdims=True);tex=0
    for ax,(p_,q_) in enumerate(((1,2),(0,2),(0,1))): tex=tex+n2[:,ax]*map_coordinates(mu,[sp(U_[:,q_]+17*i,h),sp(U_[:,p_]+31*i,w_)],order=1)
    a=hell(alt[m]);rel=np.clip(a/max(float(np.median(a)),1e-4),.15,2.2)**(.45 if q[1] in KL or q[1] in('mumie','schaedelbein') else .85);erg[m]=ton*(rel*tex)[:,None]
    if q[1] in KL:                                       # projizierte Lagen auf denselben mittleren Ton wie das Blatt
        s=m[ge[m]>.05]
        if len(s)>50: c[s]*=np.clip(ton/np.maximum(np.median(c[s],0),1e-4),.4,1.7)
ao=np.asarray(Image.open(f'{SP}/roh/T_{name}_O.png')).reshape(-1,4)[J,0].astype(np.float32)/255;kn=np.isin(mat[tt],['altknochen','schaedelbein','mumie']);erg*=1-np.clip((.60-ao)/.60,0,1)[:,None]*np.array([.50,.56,.62],np.float32)*np.where(kn,1.,.5)[:,None].astype(np.float32)
erg[mat[tt]=='flame']=lin(np.array([255,168,76],np.float32)/255)      # Flammen warm, waren im Spiel reinweiss
c=c*wv+erg*(1-wv);ge=np.ones_like(ge)
exec(compile('c0=c\n'+_t[_b:].replace('c=acc/np.maximum(ge,1e-6)[:,None];','c=c0;',1).replace('b=(vio*istT)[:,None]','vio=np.ones_like(vio);b=(vio*istT)[:,None]',1),_f,'exec'))
