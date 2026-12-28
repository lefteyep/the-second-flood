"""python skripte/kerzenschein.py <Figur> : nach bemalen_alt.py. Warmer Kerzenschein im Material (kein Licht im Spiel): Leuchten = Farbe x Alpha von T_<Figur>_O.
Totenbeschwoerer dazu: Geister malen. Kennzeichen fuer das Spiel: Rauheit (O.G) = 0 heisst durchscheinend, O.B = Dichte 0..1 (sonst ist Rauheit nie unter 13/255)."""
import os,sys,pickle,numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt
from scipy.spatial import cKDTree
B=os.path.expanduser('~/un');n=sys.argv[1];z=np.load(f'{B}/cache/{n}_teile.npz');J,tt,S=z['J'],z['tt'],int(z['S']);P,N=z['P'].astype(np.float32),z['N'].astype(np.float32);na=[str(s) for s in z['namen']]
D=pickle.load(open(f'{B}/cache/{n}_1.8.pkl','rb'));D=list(D.values());mat=np.array([p[1] for p in D]);name=np.array([p[0] for p in D])
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4);srgb=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-8)**(1/2.4)-.055);hexc=lambda h:lin(np.array([int(h[i:i+2],16) for i in(1,3,5)],np.float32)/255)
FC,FO=f'{B}/spiel/T_{n}_C.png',f'{B}/spiel/T_{n}_O.png'
for f in(FC,FO):      # immer vom gemalten Stand aus, damit man es wiederholen kann
    g=f.replace('/spiel/','/spiel/gemalt/');os.makedirs(os.path.dirname(g),exist_ok=True)
    if '--neu' in sys.argv: Image.open(f).save(g,compress_level=1)
C=np.asarray(Image.open(FC.replace('/spiel/','/spiel/gemalt/'))).astype(np.float32).reshape(-1,4)/255;O=np.asarray(Image.open(FO.replace('/spiel/','/spiel/gemalt/'))).astype(np.float32).reshape(-1,4);c=lin(C[J,:3]);o=O[J].copy();T=C[J,3].copy();m_=mat[tt]
# Flammen finden
fl=m_=='flame';p=P[fl];M=[]
while len(p): k=np.linalg.norm(p-p[p[:,2].argmin()],axis=1)<.085;k&=np.linalg.norm((p-p[p[:,2].argmin()])[:,:2],axis=1)<.035;M.append(p[k].mean(0));p=p[~k]
print('Flammen',np.round(M,2).tolist())
R,KR=(.115,1.) if n=='Necromancer' else (.13,1.)
s=np.zeros(len(J),np.float32)
for f in M:
    brust=n=='GraveKing' and f[0]>.05;r0=.27 if brust else R;d=f-P;r=np.linalg.norm(d,axis=1);l=np.clip((d*N).sum(1)/np.maximum(r,1e-4),-1,1);s+=(2.3 if brust else 1.)*np.exp(-(r/r0)**2)*np.clip(.30+.70*l,.08 if not brust else .30,1)
wx=m_=='wax';weg=fl|np.isin(m_,['seele','seelendunkel','augenfeuer']);s=1-np.exp(-1.25*s);s[weg]=0
# Wachs: durchscheinend, unter der Flamme am hellsten, nach unten auslaufend
for f in M:
    d=f-P;q=np.hypot(d[:,0],d[:,1]);s=np.where(wx,np.maximum(s,.80*np.exp(-(q/.034)**2)*np.exp(-np.maximum(d[:,2]-.02,0)/.055)),s)
warm=np.array([1.,.56,.20],np.float32);s=s[:,None];hell=(c@np.array([.2126,.7152,.0722],np.float32))[:,None]
ziel=warm*np.clip(hell*1.7+.03,0,.62);ziel=np.where(wx[:,None],np.array([1.,.53,.17],np.float32)*np.clip(hell*1.15,0,.66),ziel);st=np.where(wx[:,None],.74,.72)
tuch=(T>.3)[:,None];c=np.where(weg[:,None],c,c*(1-st*s*~tuch)+ziel*st*s*~tuch);o[:,3]=np.where(weg,o[:,3],np.maximum(o[:,3],255*np.clip(s[:,0]*np.where(wx,.60,.62)*np.where(tuch[:,0],.25,1),0,1)))
if n=='GraveKing':      # Brustkerze: von oben sieht man die Flamme kaum, darum traegt das Wachs selbst den Schein, dazu Rippen und die Bruchkanten ringsum
    for f in M:
        if f[0]<=.05: continue
        d=P-f;q=np.hypot(d[:,0],d[:,1]);k=wx&(q<.11);h=np.exp(-np.maximum(-d[:,2]-.03,0)/.13)[:,None]
        c=np.where(k[:,None],np.array([1.,.50,.15],np.float32)*(.50+.40*h)*np.clip(hell/max(np.median(hell[k]),.01),.7,1.25),c);o[k,3]=(120+110*h[k,0])
        r=np.linalg.norm(d,axis=1);l=np.clip(-(d*N).sum(1)/np.maximum(r,1e-4),0,1);e=np.exp(-(r/.24)**2)*(.35+.65*l)*~k*~weg*~tuch[:,0]
        c=c*(1-.55*e[:,None])+warm*(np.clip(hell*1.6+.05,0,.6))*.55*e[:,None];o[:,3]=np.maximum(o[:,3],np.clip(235*e,0,215)*~weg*~tuch[:,0])
# Flamme: unten orange, oben golden; je Bildpunkt die naechste Flamme
if len(M):
    g=np.nonzero(fl)[0];w=np.argmin(np.linalg.norm(P[g][:,None]-np.array(M)[None],axis=2),1)
    for k in range(len(M)):
        q=g[w==k]
        if len(q): h=np.clip((P[q,2]-P[q,2].min())/max(np.ptp(P[q,2]),1e-4),0,1)[:,None];c[q]=np.array([1.,.27,.04])*(1-h)+np.array([1.,.56,.17])*h
if n=='Necromancer':
    # Bildpunkte, die beim Zuordnen auf die Kette fielen, obwohl sie zum Geist gehoeren (leuchten schon im Rohbild)
    e_=np.isin(name[tt],['seele1','seele2']);k_=np.nonzero((np.asarray(Image.open(f'{B}/spiel/roh/T_{n}_O.png')).reshape(-1,4)[J,3]>60)&~weg)[0];q_=cKDTree(P[e_]).query(P[k_]);k2=k_[q_[0]<.03];tt=tt.copy();tt[k2]=tt[np.nonzero(e_)[0][q_[1][q_[0]<.03]]];print('Geist nachgetragen',len(k2))
    for i in(1,2):
        g=np.nonzero((name[tt]==f'seele{i}')|(name[tt]==f'seelengesicht{i}'))[0];d=P[(name[tt]==f'seelengesicht{i}')];F=d.mean(0);x=P[g];zl,zh=x[:,2].min(),x[:,2].max()
        u=np.where(x[:,2]<F[2]-.05,(F[2]-.05-x[:,2])/(F[2]-.05-zl),np.clip((x[:,2]-F[2]-.06)/max(zh-F[2]-.06,.02),0,1)*.8);dicht=np.clip(1-.80*u**1.1,.12,1)
        a=np.arctan2(x[:,1]-F[1]-.02*np.sin(9*x[:,2]),x[:,0]-F[0]);w=.5+.5*np.sin(7*a+22*x[:,2]+2.1*np.sin(13*x[:,2]+i));w=w*np.clip(u*3,0,1)
        dunkel=(name[tt[g]]==f'seelengesicht{i}');ab=cKDTree(d).query(x)[0];sa=np.exp(-(ab/.007)**2)*~dunkel
        k_=hexc('#C6BBDD')*(1-w[:,None]*.45)+hexc('#8474AC')*(w[:,None]*.45);k_=k_*(1-.55*sa[:,None]);k_=np.where(dunkel[:,None],hexc('#2A1C42'),k_)
        c[g]=k_;o[g]=np.stack([np.full(len(g),255.),np.zeros(len(g)),255*np.where(dunkel,1.,dicht*(1-.35*w)),np.where(dunkel,20.,52.)],1)
    # Umhang: untere Lage dunkler, Saum der oberen Lage ausgefranst heller, damit die Stufen lesbar sind
    u=name[tt]=='umhangU';c[u]*=(.42+.30*np.clip((.62-P[u,2])/.5,0,1))[:,None]
    g=np.nonzero(name[tt]=='umhang')[0];v=P[g];ph=np.arctan2(v[:,1],-v[:,0]);b=np.clip(((ph+1.9)/3.8*48).astype(int),0,47);t=np.array([v[b==k,2].min() if (b==k).any() else 0 for k in range(48)]);e=np.clip(1-(v[:,2]-t[b])/.22,0,1);c[g]*=(1+.55*e**1.5)[:,None]
if n=='GraveKing':      # dunkle Platten: gebackene Kantenlichter in die gemalte Farbe heben, dazwischen bleibt es dunkel
    roh=lin(np.asarray(Image.open(f'{B}/spiel/roh/T_{n}_C.png')).astype(np.float32).reshape(-1,4)[J,:3]/255)@np.array([.2126,.7152,.0722],np.float32)
    # Schal: Falten, die zum Kinn laufen, und dunkle Taeler, sonst wirkt er vorn wie glatte Blaetter
    g=np.nonzero(np.isin(name[tt],['kapuzenring','schultertuch']))[0];x=P[g];a=np.arctan2(x[:,1],x[:,0]-.10);r=np.hypot(x[:,1],x[:,0]-.10);k=a*15+2.2*np.sin(a*4+1)+7*(x[:,2]-2.2)+1.2*np.sin(17*r+3*a);w=.5+.5*np.sin(k);w2=.5+.5*np.sin(k*2.7+1.7*np.sin(9*x[:,2]));fa=np.sin(np.stack([x[:,0]*410+a*30,x[:,1]*390,x[:,2]*430],1)).sum(1)/3
    med=np.median(hell[g]);c[g]=np.repeat(np.clip(hell[g],med*.35,med*1.5),3,1)*(.36+.50*w**1.3+.16*w2+.05*fa)[:,None]
    # Knochen: altes Elfenbein statt Kreide. In der Spielsonne brennt schon ein Median von .10 weiss aus; Risse und Hoehlen bekommen mehr Abstand
    for m in('altknochen','schaedelbein'):
        g=np.nonzero((mat[tt]==m)&~weg)[0];q=hell[g,0];md=np.median(q);ziel_=.080 if m=='altknochen' else .084;h=np.clip(q/max(md,1e-4),.08,2.0);h=np.where(h<1,h**1.35,1+(h-1)*.70)*ziel_
        w=np.clip(s[g,0]*1.0,0,1);b_=np.clip(c[g]/np.maximum(q,1e-3)[:,None],.4,1.8);f_=(.55*np.array([1.16,.98,.66],np.float32)+.45*b_)*h[:,None];c[g]=np.where(w[:,None]>.02,c[g]*w[:,None]*.8+f_*(1-w[:,None]*.8),f_);o[g,1]=np.maximum(o[g,1],175);print(m,'Median vorher',round(float(md),3))
    # Haar: deutlich dunkler als der Schaedel, sonst verschwindet der Kiefer
    g=np.nonzero(mat[tt]=='haar')[0];md=np.median(hell[g]);c[g]*=min(1.,.043/max(md,1e-4));o[g,1]=np.maximum(o[g,1],190);print('haar Median vorher',round(float(md),3))
    for i in np.unique(tt):
        if mat[i] not in('blech','rand') : continue
        g=np.nonzero(tt==i)[0];md=np.median(roh[g]);e=np.clip((roh[g]/max(md,1e-4)-1.5)/2.2,0,1)[:,None];c[g]=c[g]*(1-.52*e)+hexc('#B5AA98')*(.52*e);o[g,1]=np.where(e[:,0]>.3,np.minimum(o[g,1],105),o[g,1])
C[J,:3]=srgb(np.clip(c,0,1));O[J]=np.clip(o,0,255);ID=np.zeros(S*S,bool);ID[J]=1;ii=distance_transform_edt(~ID.reshape(S,S),return_distances=False,return_indices=True)
Image.fromarray((C.reshape(S,S,4)[ii[0],ii[1]].clip(0,1)*255+.5).astype(np.uint8)).save(FC);Image.fromarray(O.reshape(S,S,4)[ii[0],ii[1]].astype(np.uint8)).save(FO);print('fertig',int((s[:,0]>.05).sum()))
