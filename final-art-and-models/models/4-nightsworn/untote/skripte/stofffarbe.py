"""python stofffarbe.py <Figur> : vorlaeufige Farbe aus dem Modellblatt (blatt/<Figur>.png), solange niemand uebermalen kann.
Je Material ein Ausschnitt des Blattes: sein Farbton und seine Oberflaeche (als Muster von drei Seiten) ersetzen die gebackene Farbe; Tiefen und Kanten kommen vom Backen. Rest wie bemalen.py."""
import sys,os
_f=os.path.join(os.path.dirname(os.path.abspath(__file__)),'bemalen.py');_t=open(_f).read();_a=_t.index('acc=np.zeros');_b=_t.index('c=acc/np.maximum(ge');name=sys.argv[1];sys.argv=[_f,name,'/tmp'];exec(compile(_t[:_a],_f,'exec'))
# Material: (x0,x1,y0,y1) im Blatt oder fester Ton (r,g,b)
WAS=dict(Gaoler=(331.,dict(haut=(655,705,610,680),fleisch=(104,46,40),altknochen=(104,138,455,492),eisen=(585,622,478,500),grabstein=(120,178,112,165),klinge=(28,58,165,235),haube=(228,268,236,276),altleder=(232,300,482,500),lumpen=(236,292,585,665),siegel=(112,44,50),purpur=(960,1060,400,520))),
 CryptColossus=(160.,dict(gruft=(328,402,588,632),fuge=(58,53,49),grabstein=(238,302,300,342),schiefer=(690,755,290,306),sarg=(248,322,530,612),kette=(54,52,51),rippe=(124,112,97),purpur=(890,1090,246,284))),
 CoffinThrower=(170.,dict(haut=(435,492,602,640),fleisch=(104,46,40),nail=(118,106,92),altknochen=(104,90,76),riese=(112,98,84),holz=(62,55,50),eisen=(72,66,62),platte=(66,61,60),altleder=(545,575,525,570),seil=(108,88,66),grabtuch=(540,592,585,625),siegel=(112,44,50),seal=(112,44,50),purpur=(820,940,380,560))))
PX,TAB=WAS[name];AL=lin(np.asarray(Image.open(f'{B}/blatt/{name}.png').convert('RGB')).astype(np.float32)/255).astype(np.float32);hell=lambda a:a@np.array([.2126,.7152,.0722],np.float32)
TON=dict(CoffinThrower=dict(haut=.72,platte=.5,eisen=.62)).get(name,{})
tt=teil[T];roh=C.reshape(-1,4)[J];c0=lin(roh[:,:3]).astype(np.float32);ao=np.asarray(Image.open(f'{SP}/roh/T_{name}_O.png')).reshape(-1,4)[J,0].astype(np.float32)/255
for st,b in TAB.items():
    ii=[i for i,q in enumerate(SK) if q[1]==st]
    if not ii: continue
    m=np.nonzero(np.isin(tt,ii))[0]
    if len(b)==3: ton=lin(np.array(b,np.float32)/255);tex=np.ones((len(m),3),np.float32)
    else:
        f_=AL[b[2]:b[3],b[0]:b[1]];lf=hell(f_);gut=(lf>np.percentile(lf,20))&(lf<np.percentile(lf,97));ton=np.median(f_[gut],0);mu=np.clip(f_/np.maximum(np.stack([gaussian_filter(f_[...,a],9) for a in range(3)],-1),1e-3),.4,2.1);h,w_=mu.shape[:2]
        sp=lambda u,n:np.abs((u%(2*n-2))-(n-1));U_=P[m]*PX*(1.6 if st in('gruft','grabstein','platte','schiefer') else 1.);mu=mu**(.45 if st=='purpur' else .8);n2=np.abs(N[m])**5;n2/=np.maximum(n2.sum(1,keepdims=True),1e-9);tex=0;z=tt[m]
        for ax,(p_,q_) in enumerate(((1,2),(0,2),(0,1))): xy=[sp(U_[:,q_]+17*z,h),sp(U_[:,p_]+31*z,w_)];tex=tex+n2[:,ax:ax+1]*np.stack([map_coordinates(mu[...,a],xy,order=1) for a in range(3)],-1)
    a=hell(c0[m]);rel=np.zeros(len(m),np.float32);t=tt[m]
    for i in np.unique(t): k=t==i;rel[k]=a[k]/max(float(np.median(a[k])),1e-4)
    ton=ton*TON.get(st,1.);c0[m]=ton*tex*(np.clip(rel,.12,2.6)**.9*(.45+.55*np.clip(ao[m]/.75,0,1)))[:,None];print(st,len(ii),'Ton',(srgb(ton)*255).round())
ge=np.ones(len(J),np.float32)
exec(compile(_t[_b:].replace('c=acc/np.maximum(ge,1e-6)[:,None];','c=c0;',1).replace('gain=min(gain,4.)','gain=min(gain,2.2)').replace('b=(vio*istT)[:,None]','vio=np.ones_like(vio);b=(vio*istT)[:,None]',1),_f,'exec'))
