"""python blattfarbe.py <Figur> : vorlaeufige Farbe direkt aus dem Modellblatt (blatt/<Figur>.png), solange niemand uebermalen kann.
Nur fuer Figuren, die in Haltung und Massstab ihres Blattes gebaut sind (RibArcher: 466 px je m, siehe ansichten() in fig_RibArcher.py).
Tuch, Schuppen, Schaedeldach, Koecher werden projiziert; alles andere bekommt den gemessenen Farbton des Blattes und dessen Oberflaeche als Muster. Rest laeuft wie bemalen.py."""
import sys,os
_f=os.path.join(os.path.dirname(os.path.abspath(__file__)),'bemalen.py');_t=open(_f).read();_a=_t.index('acc=np.zeros');_b=_t.index('c=acc/np.maximum')
name=sys.argv[1]
import shutil      # bemalen.py haelt die rohen Texturen bis 15 Minuten nach einem neuen Export fuer gueltig; dann passt die Abwicklung nicht mehr
_S=os.path.expanduser('~/un/spiel');_z=os.path.getmtime(os.path.expanduser(f'~/un/cache/{name}_spiel.pkl'));os.makedirs(_S+'/roh',exist_ok=True)
for _k in 'CO':
    _r,_n=f'{_S}/roh/T_{name}_{_k}.png',f'{_S}/T_{name}_{_k}.png'
    if not os.path.exists(_r) or abs(os.path.getmtime(_r)-_z)>90:
        assert abs(os.path.getmtime(_n)-_z)<90,'rohe Texturen fehlen: zuerst spiel.py neu laufen lassen';shutil.copy2(_n,_r)
sys.argv=[_f,name,'/tmp'];exec(compile(_t[:_a],_f,'exec'))
import fig_RibArcher as fg
hh,sd,L,A=fg.blatt_();AL=lin(A/255).astype(np.float32);yy,xx=np.mgrid[:A.shape[0],:A.shape[1]];bg=np.abs(A-112).max(-1)<15;g3=lambda x:gaussian_filter(x,1.)
viol=(np.minimum(g3(A[...,0])-g3(A[...,1]),g3(A[...,2])-g3(A[...,1]))>4.5)&~bg
E=lambda M:np.clip((distance_transform_edt(M)-.5)/2.5,0,1).astype(np.float32)
KL=dict(tuch=E(viol&(L<140)),leinen=E(~viol&~bg&(yy>505)&(yy<770)&(L>38)&((A[...,0]-A[...,2])>14)),schuppe=E(~viol&~bg&(yy>432)&(yy<548)&(np.abs(A[...,0]-A[...,2])<16)),kopf=E(~viol&~bg&(yy<76)&((A[...,0]-A[...,2])>12)),koecher=E(~viol&~bg&(xx>1096)&(xx<1200)&(yy>190)&(yy<358)))
WAS=dict(umhang='tuch',ueberwurf='tuch',rockpurpur='tuch',rockleinen='leinen',blattschurz='schuppe',schaedel='kopf',koecher='koecher',koecherbeschlag='koecher')
nm=[q[0] for q in SK];tt=teil[T];acc=np.zeros((len(J),3),np.float32);ge=np.zeros(len(J),np.float32)
Ci,wi=fg.ansichten(P,N);vor=[]
# Sichtbarkeit nur innerhalb des Teils' eigener Gruppe: Tuchlagen gegen alles andere
fc=np.arange(len(f))
for vi,(d,r) in enumerate((((1,0,0),(0,1,0)),((0,1,0),(-1,0,0)),((0,-1,0),(-1,0,0)),((-1,0,0),(0,-1,0)))):
    d,r=np.array(d,np.float32),np.array(r,np.float32);k=(0,1,1,2)[vi];s=BP=466.;WI,H=1100,941;X=lambda V:((V@r)*s+550,900-V[:,2]*s,V@d);x,y,z=X(v);_,_,zb=raster(x[f],y[f],H,WI,z[f],.03)
    for t in set(WAS.values()):
        if t=='koecher' and vi!=3 or t=='leinen' and vi==3: continue
        m=np.nonzero(np.isin(tt,[i for i,n in enumerate(nm) if WAS.get(n)==t])&(N@d>.12))[0]
        if not len(m): continue
        x,y,z=X(P[m]);sicht=np.clip(1-(zb[np.clip(np.rint(y).astype(int),0,H-1),np.clip(np.rint(x).astype(int),0,WI-1)]-z-.008)/.02,0,1)
        if t=='tuch': sicht=.25+.75*sicht       # innere Lage bekommt dieselbe Malerei
        c_=[Ci[k][1][m],Ci[k][0][m]];w=(np.clip((N[m]@d-.12)/.88,0,1)**1.6*sicht*map_coordinates(KL[t],c_,order=1,mode='constant'))**1.3
        acc[m]+=np.stack([map_coordinates(AL[...,a],c_,order=1,mode='nearest') for a in range(3)],-1)*w[:,None];ge[m]+=w
log(f'projiziert {(ge>.05).mean():.0%}')
# Farbton und Muster je Material (Spalten x0,x1, Zeilen y0,y1 im Blatt)
FL=dict(altknochen=(745,800,28,72),altleder=(232,262,240,290),sargholz=(1118,1152,235,320),blech=(243,268,345,385),blattstahl=(160,235,470,510),binde=(120,150,745,850),leinen=(175,235,560,680),purpur=(1040,1190,480,700),wax=(278,298,505,528),haar=(815,830,40,90),schnur=(130,200,350,362))
TON=dict(altknochen=(141,124,102),altleder=(66,48,41),sargholz=(62,53,48),blech=(84,84,84),blattstahl=(64,65,66),binde=(98,84,71),leinen=(104,94,78),wax=(168,150,122),haar=(150,146,140),schnur=(104,86,68))      # am Blatt abgelesen, sRGB
c=acc/np.maximum(ge,1e-6)[:,None];wv=np.clip(ge/.06,0,1)[:,None];roh=C.reshape(-1,4)[J];alt=lin(roh[:,:3]);hell=lambda a:a@np.array([.2126,.7152,.0722],np.float32);erg=np.zeros_like(c)
for i,q in enumerate(SK):
    m=np.nonzero(tt==i)[0]
    if not len(m): continue
    a=alt[m];med=np.median(a,0);b=FL.get(q[1])
    if b is None: erg[m]=a;continue
    f_=AL[b[2]:b[3],b[0]:b[1]];lf=hell(f_);gut=(lf>np.percentile(lf,25))&(lf<np.percentile(lf,97));ton=lin(np.array(TON[q[1]],np.float32)/255) if q[1] in TON else np.median(f_[gut],0);mu=np.clip(lf/np.maximum(gaussian_filter(lf,7),1e-3),.45,1.9)
    h,w_=mu.shape;sp=lambda u,n:np.abs((u%(2*n-2))-(n-1));U_=P[m]*466.;n2=np.abs(N[m])**4;n2/=n2.sum(1,keepdims=True);tex=0
    for ax,(p_,q_) in enumerate(((1,2),(0,2),(0,1))): tex=tex+n2[:,ax]*map_coordinates(mu,[sp(U_[:,q_]+17*i,h),sp(U_[:,p_]+31*i,w_)],order=1)
    rel=np.clip(hell(a)/max(float(np.median(hell(a))),1e-4),.15,2.2)**.85;erg[m]=ton*(rel*tex)[:,None]
for i,q in enumerate(SK):      # projizierte Teile: Ton ans Blatt angleichen, Tuch durchgehend violett (halbe Teammaske wird im Spiel weiss)
    m=np.nonzero((tt==i)&(ge>.05))[0]
    if len(m)<50: continue
    if q[1] in TON: c[m]*=np.clip(lin(np.array(TON[q[1]],np.float32)/255)/np.maximum(np.median(c[m],0),1e-3),.5,1.6)
    if q[1]=='purpur': c[m]*=np.array([1.,.74,1.12],np.float32)
ao=np.asarray(Image.open(f'{SP}/roh/T_{name}_O.png')).reshape(-1,4)[J,0].astype(np.float32)/255;kn=np.array([q[1]=='altknochen' for q in SK])[tt];dk=1-np.clip((.60-ao)/.60,0,1)[:,None]*np.array([.52,.57,.62],np.float32)*np.where(kn,1.,.5)[:,None].astype(np.float32);erg*=dk      # Schmutz in den Vertiefungen
c=c*wv+erg*(1-wv);ge=np.ones_like(ge)
# Teammaske im ganzen Tuch voll: halbe Masken werden im Spiel fast weiss
exec(compile('c0=c\n'+_t[_b:].replace('c=acc/np.maximum(ge,1e-6)[:,None];','c=c0;',1).replace('b=(vio*istT)[:,None]','vio=np.ones_like(vio);b=(vio*istT)[:,None]',1),_f,'exec'))
