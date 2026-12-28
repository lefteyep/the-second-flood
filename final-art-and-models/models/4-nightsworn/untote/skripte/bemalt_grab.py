"""python bemalt_grab.py GraveGuard|GraveGhoul : Nachmalen im Texturraum (Knochenton, Wachs, Eisen, Blut im Tuch, Kerzenlicht in der Laterne).
Arbeitet von spiel/roh/T_<Figur>_*_blatt.png (NEU=1: vom jetzigen Stand neu anlegen, noetig nach jedem Lauf von bemalen.py)."""
import os,sys,shutil,numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt
B=os.path.expanduser('~/un');n=sys.argv[1];F=np.float32
Z=np.load(f'{B}/cache/{n}_teile.npz');J,tt,P,N,S,namen=Z['J'],Z['tt'],Z['P'].astype(F),Z['N'].astype(F),int(Z['S']),[str(a) for a in Z['namen']]
for k in 'CO':
    a,b=f'{B}/spiel/T_{n}_{k}.png',f'{B}/spiel/roh/T_{n}_{k}_blatt.png'
    if not os.path.exists(b) or os.environ.get('NEU'): shutil.copy2(a,b)
C=np.asarray(Image.open(f'{B}/spiel/roh/T_{n}_C_blatt.png')).astype(F).reshape(-1,4)/255;O=np.asarray(Image.open(f'{B}/spiel/roh/T_{n}_O_blatt.png')).astype(F).reshape(-1,4)/255;C,O=C.copy(),O.copy()
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4);srgb=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-8)**(1/2.4)-.055);hell=lambda a:a@np.array([.2126,.7152,.0722],F)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def rausch(x,f,seed):
    r=np.random.default_rng(seed);k=r.normal(size=(7,3));k/=np.linalg.norm(k,axis=1)[:,None];y=x*f;y=y+.8*np.sin(y[:,[1,2,0]]*.7+seed);return (np.sin(y@k.T*r.uniform(.7,1.4,7)+r.uniform(0,6,7)).mean(1)/.27).astype(F)
def riss(x,f,seed,b=.09): return (1-ss(0,b,np.abs(rausch(x,f,seed))))*ss(-.2,.5,rausch(x,f*.55,seed+40))
c=lin(C[J,:3]).astype(F);o=O[J];team=C[J,3].copy();w=lambda *k:np.isin(tt,[i for i,a in enumerate(namen) if a.startswith(k)])
def ton(m,ziel,flach=.8,farbe=None):
    """Teil auf eine mittlere Helligkeit setzen; flach < 1 nimmt Spitzen weg; farbe: Farbton je Kanal"""
    h=hell(c[m]);md=np.median(h);r=np.clip(h/md,.15,2.2)**flach;q=c[m]*(ziel*r/np.maximum(h,1e-4))[:,None]
    if farbe is not None: g=hell(q)[:,None]*F(farbe);q=.35*q+.65*g
    c[m]=q;print(namen[tt[np.nonzero(m)[0][0]]],'Mitte vorher',round(float(md),3),'jetzt',round(float(np.median(hell(q))),3))
KN=[1.13,.985,.76]
if n=='GraveGuard':
    m=w('schaedel','kiefer');ton(m,.074,.75,KN);x=P[m];c[m]*=(1-.80*np.maximum(riss(x,46,11,.07),.7*riss(x,95,12,.08)))[:,None]*(1-.22*ss(.3,1.4,rausch(x,30,7)))[:,None]*(1+.10*rausch(x,140,3))[:,None]*(.62+.38*np.clip(o[m,0]*1.25,0,1))[:,None]
    ton(w('hals','hand','armknochen')&~w('halstuch'),.062,.7,KN)
    m=w('kerzenwachs');ton(m,.21,.6,[1.10,1.0,.72]);c[m]*=(.55+.45*np.clip(o[m,0]*1.2,0,1))[:,None];o[m,1]=np.minimum(o[m,1],.42)
    m=w('schulter')&~w('schulterriemen');h=np.clip(hell(c[m])/np.median(hell(c[m])),.35,2.);x=P[m];c[m]=(F([.066,.067,.069])*(h**.9*(1+.16*rausch(x,60,3)+.10*rausch(x,190,4)))[:,None])*(1-.35*ss(.5,1.6,rausch(x,22,6)))[:,None];o[m,1]=np.clip(np.maximum(o[m,1],.60)+.07*rausch(x,45,8),.50,.85);o[m,2]*=.85
    m=w('schuppen','aermel','huefte');v=ss(.02,.12,np.minimum(c[:,0],c[:,2])/np.maximum(c[:,1],1e-4)-1.)*m;c=c*(1-v[:,None])+(hell(c)*.8*v)[:,None]*F([.98,1,1.04])      # violette Reste des alten Nackentuchs auf den Schuppen
else:
    m=w('schaedel','kiefer');m&=~w('kieferfleisch','kieferhaut','kieferblut','kiefertropfen','kiefersehnen');rot=(c[:,0]/np.maximum(c[:,1],1e-4))>1.9
    ton(m&~rot,.062,.65,KN);x=P[m];c[m]*=(1-.7*riss(x,40,11,.08))[:,None]*(1-.25*ss(.3,1.4,rausch(x,26,7)))[:,None]
    ton(w('unterarmknochen','rippen','wirbel')&~w('rippenblut','rippentropfen')&~rot,.062,.65,KN)
    m=w('haut_','kopfhaut','gesaess','ohren','kieferhaut')&~rot;ton(m,.056,.6,[1.10,.985,.84]);x=P[m];c[m]*=(1-.35*ss(.4,1.5,rausch(x,19,5)))[:,None]
    m=w('arm','haut_arm','sehnen','unterarm','kopfhaut','schaedel','rippen')&(tt>=0);h=hell(c);k=h>.075;m&=k;c[m]*=(.075*(h[m]/.075)**.25/h[m])[:,None];print('Spitzen gedaempft',int(m.sum()))
    # Blut: Unterarme, Rippen und Saum des Umhangs
    m=w('unterarmknochen','haut_unterarm','rippen')&~rot;x=P[m];b=ss(.1,1.1,rausch(x,24,21)+.35*rausch(x,70,22))*.8;c[m]=c[m]*(1-b[:,None])+F([.055,.0065,.0045])*(b*(1+.3*rausch(x,90,2)))[:,None];o[m,1]=o[m,1]*(1-b)+.26*b
    m=w('mantel','bahn');x=P[m];vorn=ss(-.05,.28,x[:,0]);saum=ss(1.50,1.12,x[:,2]);b=ss(.35,1.0,rausch(x*F([1,1,.35]),17,31)*.45+.25*rausch(x,60,32)+.45*vorn+.85*saum-.55);b=np.clip(b,0,1)*.92
    b2=ss(.0,.30,b)      # Farbe deckt frueher als die Teammaske nachlaesst, sonst helle Raender
    c[m]=c[m]*(1-b2[:,None])+F([.036,.0050,.0040])*(b2*(1+.25*rausch(x,120,4)))[:,None];team[m]*=1-b;o[m,1]=o[m,1]*(1-b)+.34*b;print('Blut im Umhang',round(float(b.mean()),2))
    # Laterne: warmes Licht von innen auf Streben, Boden und Kerze
    LC=F([.702,.220,1.770]);m=w('laterne')&~w('laternenstab','laternenkette');d=P[m]-(LC-F([0,0,.03]));r=np.linalg.norm(d,axis=1);inn=np.clip(-(N[m]*d).sum(1)/np.maximum(r,1e-4),0,1);g=np.clip(inn*1.2+.10,0,1)*np.exp(-(r/.085)**2);c[m]=c[m]*(1-g[:,None])+F([1.,.46,.13])*g[:,None];o[m,3]=np.maximum(o[m,3],.55*g);print('Laterne leuchtet',round(float((g>.2).mean()),2))
    m=w('kerze');z=(P[m,2]-LC[2]+.10)/.10;c[m]=F([1.,.58,.24])*(.30+.60*np.clip(z,0,1))[:,None];o[m,3]=np.maximum(o[m,3],.25+.45*np.clip(z,0,1));m=w('flamme');c[m]=F([1.,.62,.24]);o[m,3]=1.
C[J,:3]=srgb(np.clip(c,0,1));C[J,3]=np.clip(team,0,1);O[J]=np.clip(o,0,1);vo=np.zeros(S*S,bool);vo[J]=True;ii=distance_transform_edt(~vo.reshape(S,S),return_distances=False,return_indices=True)
for k,A in(('C',C),('O',O)): Image.fromarray((np.clip(A.reshape(S,S,4)[ii[0],ii[1]],0,1)*255+.5).astype(np.uint8)).save(f'{B}/spiel/T_{n}_{k}.png')
print('fertig',n)
