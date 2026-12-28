# python3 src/uebergang.py <volk> <quelle> <ziel>   weiche, erdige Übergänge und aufgelöste Naht in den fertigen Bodenbildern land_<volk>_c/_n (Größen und Wege bleiben)
import sys,os,numpy as np,cv2; sys.path.insert(0,'/root/w/src'); cv2.setNumThreads(2)
from ground import wege
volk,Q,Z=sys.argv[1:4]; N,L=4096,84.; res=L/N; sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)).astype(np.float32); hx=lambda h:np.array([int(h[i:i+2],16) for i in(0,2,4)],np.float32)/255
P={'menschen':dict(erde=['38342e','544d42','6b6353'],bew='56623f',kies='85837c',anteil=.55),'orcs':dict(erde=['4a3122','7a5233','9a6d43'],bew='6a4a30',kies='4a4038',anteil=.15),
   'elfen':dict(erde=['2b2119','43342a','5a4a3b'],bew='4f4f2c',kies='7a6f5c',anteil=.45),'untote':dict(erde=['36353a','505057','6c6b70'],bew='7b7c82',kies='8a8a8e',anteil=.50),
   'see':dict(erde=['3b403c','565950','76746a'],bew='4b5534',kies='a29c8c',anteil=.35),'bronzehorn':dict(erde=['33291e','53422d','77613f'],bew='7d6c36',kies='55565a',anteil=.60),'duene':dict(erde=['7b5630','a27643','c79b60'],bew='8c7a4a',kies='9a7a55',anteil=.08)}[volk]
def rau(m,seed,okt=3,mx=False):
    o=np.zeros((N,N),np.float32); a=1.; g=0
    for i in range(okt):
        k=max(3,int(L/m*2**i)); r=np.random.default_rng(seed*31+i).random((k+3,k+3),np.float32)-.5; o+=a*cv2.resize(r,(N,N),interpolation=cv2.INTER_CUBIC); g+=a; a*=.5
    return o/g*2
x=(np.arange(N,dtype=np.float32)+.5)*res; X,Y=np.meshgrid(x,L-x); X=X.astype(np.float32); Y=Y.astype(np.float32); pd=wege(X,Y).astype(np.float32); R=np.hypot(X,Y)
C=cv2.imread(f'{Q}/land_{volk}_c.webp')[...,::-1].astype(np.float32)/255; C=np.where(C<.04045,C/12.92,((C+.055)/1.055)**2.4).astype(np.float32); lin=lambda c:np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4).astype(np.float32)
H=np.load(f'/root/w/out/T_land_{volk}_H.npy').astype(np.float32); hell=float(np.median(C[(pd>1.5)&(R>50)].mean(-1)))
g1,g2,g3,g4=rau(7,1),rau(2.4,2),rau(.8,3),rau(.17,4,2); korn=rau(.06,5,1)
# Erde: drei Töne, in Mulden dunkler, dazu Kies
ton=.5+g2*.55+g3*.25+g4*.08+korn*.05; e0,e1,e2=[lin(hx(c)) for c in P['erde']]; E=e0+(e1-e0)*sm(.15,.5,ton)[...,None]; E=E+(e2-E)*sm(.55,.95,ton)[...,None]; import platten; pm=1/res; kach=platten.leg(platten.lade('ocker-erde',4.2,pm),X,Y,pm,.6).mean(-1); kach=np.clip(kach/cv2.GaussianBlur(kach,(0,0),40),.3,2.2).astype(np.float32); E=E*(kach**1.5)[...,None]; E*=np.clip(hell*.80/float(E.mean()),.5,1.6)
NEU=volk in('see','bronzehorn','duene')
if NEU:   # Erde und Bewuchs nehmen den Ton des Landes daneben an, sonst liegt ein farbiger Saum um die Wege
    ln=C[(pd<-.6)&(pd>-3.)&(R>49)]; ln=ln[ln.sum(1)>.03]; LM=np.median(ln,0); E*=LM*{'see':.92,'bronzehorn':.80,'duene':1.02}[volk]/E.mean((0,1))
def kies(seed,n,ro):
    r=np.random.default_rng(seed); B=np.zeros((N,N),np.uint8); T=np.zeros((N,N),np.uint8)
    p=r.integers(0,N,(n*4,2)); p=p[ro[p[:,1],p[:,0]]>r.random(n*4)][:n]
    for a,b in p:
        s=float(np.clip(r.lognormal(.75,.5),1.2,7.5)); t=int(r.integers(90,255)); cv2.ellipse(B,(int(a),int(b)),(int(s*1.2+.5),int(s*r.uniform(.6,.95)+.5)),float(r.uniform(0,180)),0,360,255,-1,cv2.LINE_AA); cv2.ellipse(T,(int(a),int(b)),(int(s*1.2+.5),int(s+.5)),0,0,360,int(t*.55),-1); cv2.circle(T,(int(a-s*.3),int(b-s*.3)),max(1,int(s*.6)),t,-1,cv2.LINE_AA)
    return B.astype(np.float32)/255,T.astype(np.float32)/255
breit=.45+.9*sm(-.35,.45,rau(9,8)+g2*.3); rand=pd/breit+g1*1.5+g2*1.25+g3*.6        # gebrochene Kante, überall anders
band=sm(-2.6,-.3,rand)*sm(2.7,.2,rand)          # Trampelpfad
band=np.maximum(band,sm(-1.05,-.35,pd+g3*.5)*sm(1.0,.35,pd+g3*.5)*sm(-.55,.05,g1+g2*.7+.25))   # verdeckt den gleichmäßigen Randstein, Reste bleiben stehen
band*=sm(45.9,47.2,R)
if NEU: band*=sm(-.05,.40,rau(8,51)+g2*.45+g3*.2)   # nur streckenweise, dazwischen bricht das Pflaster offen ab
if volk=='untote':
    from ground import beete
    for x0,x1,y0,y1 in beete(): band*=1-sm(-.35,-.05,np.minimum(np.minimum(X-x0,x1-X),np.minimum(Y-y0,y1-Y)))   # Beete bleiben frei
mulde=np.clip((cv2.GaussianBlur(H,(0,0),.30/res)-H)/.035,-1,1); weg=sm(-.05,.05,pd)    # Fugen liegen tiefer: Erde füllt sie zuerst, einzelne Platten schauen heraus
decke=np.clip(band*1.75-.42+(mulde*.85+g3*.35)*weg+g4*.18*(1-weg),0,1); decke=sm(.18,.62,decke)*sm(.02,.2,band)
fuge=sm(.10,.55,mulde)*sm(2.0,.3,pd+g2*1.0)*weg*sm(-.35,.25,g2+g3*.5)      # Bewuchs und Staub wachsen in die Fugen
halm=rau(.09,7,2); bew=lin(hx(P['bew']))*(.45+1.1*sm(-.45,.5,halm))[...,None]*np.clip(hell/.10,.5,1.2)*(np.array({'see':(.62,.60,.56),'bronzehorn':(.95,.95,.9),'duene':(1.,1.,1.)}.get(volk,(1.,1.,1.)),np.float32))
staub=sm(1.5,.1,pd+g1*.9+g2*.6)*weg*(.25+.35*sm(-.3,.4,g2))*(1-.8*np.clip(mulde,0,1))     # Staubschleier zum Rand hin
C=C+(E-C)*(staub*.55)[...,None]; C=C+(bew-C)*(fuge*P['anteil'])[...,None]
if NEU:   # Sand, Schlick und Erde wehen auf das Pflaster: erst voll, dann in den Fugen, dann nur noch als Schleier
    zug=pd+g1*1.5+g2*1.1+g3*.35; weh=sm(3.0,-.2,zug); lage=sm(.42,.80,weh+mulde*.30*weg+g3*.16+g4*.10)*weg; dunst=weh*weg*(.30+.25*sm(-.3,.4,g2))*(1-.6*np.clip(mulde,0,1))
    C=C+(E*1.03-C)*np.clip(lage*.94+dunst*(1-lage),0,1)[...,None]; decke=np.maximum(decke,lage*.92)
kr=np.clip(decke*1.05+staub*.06-.03,0,1)*sm(-.05,.55,g3+g2*.6); kB,kT=kies(11,26000,kr)
C=C+(E-C)*decke[...,None]; art=sm(.02,.38,rau(5.5,9)+g3*.45+halm*.10)*(.6 if volk!='orcs' else .25)/P['anteil']; tuft=np.clip(sm(.18,.42,g3*.8+g4*.5+g2*.35)*(1-weg*.6)+art,0,1.4)*decke*P['anteil'];   # streckenweise wächst es ohne Erdstreifen über die Platten
C=C+(bew*1.05-C)*(tuft*.8)[...,None]
ks=lin(hx(P['kies']))*np.clip(hell*1.15/float(lin(hx(P['kies'])).mean()),.4,1.3); C=C*(1-.45*np.clip(cv2.GaussianBlur(np.roll(kB,(2,2),(0,1)),(0,0),1.6),0,1)*(1-kB))[...,None]; C=C+(ks*(.55+.75*kT)[...,None]-C)*kB[...,None]
He=-.018+g3*.014+(kach-1)*.030; Hn=H*(1-decke)+(He-.0)*decke+fuge*.010*(.5+g4)+cv2.GaussianBlur(kB,(0,0),1.)*.022; rauh=np.maximum(decke,kB*.5); EM=np.maximum(decke*(1-.65*np.clip(tuft*.8,0,1)),staub*.45)   # EM: wo blanke Erde liegt, für die Feinkachel erde_d
# Naht: zu beiden Seiten derselbe Streifen, gespiegelt, darum passt er bei jeder Paarung der Völker. d = Abstand zur Naht, s = Weg entlang
nq=os.path.join(Q,'land_menschen_c.webp'); G=cv2.imread(nq)[...,::-1].astype(np.float32)/255; G=lin(G); gH=np.load('/root/w/out/T_land_menschen_H.npy').astype(np.float32); K=1024; GP=G[:, :K].copy(); GH=gH[:, :K].copy(); del G,gH   # Streifen X 0..21, Spalte = d, Zeile = s von oben
gl=GP.mean(-1,keepdims=True); GP=gl*np.array([1.03,1.0,.955],np.float32); GP*=.058/float(np.median(gl[N//8:N//2]))
rg=lambda m,seed:rau(m,seed)[:, :K]; m1,m2,m3,m4=rg(6,41),rg(2.2,42),rg(.75,43),rau(.17,44,2)[:, :K]; pdn=pd[:, :K]; xs=X[:, :K]
ts=.5+m2*.55+m3*.25+m4*.08; f=[lin(hx(c)) for c in('3a3630','514b43','676058')]; ES=f[0]+(f[1]-f[0])*sm(.15,.5,ts)[...,None]; ES=ES+(f[2]-ES)*sm(.55,.95,ts)[...,None]; ES*=(kach[:, :K]**1.4)[...,None]; ES*=.052/float(ES.mean())
mu=np.clip((cv2.GaussianBlur(GH,(0,0),.30/res)-GH)/.035,-1,1); spur=sm(.16,.36,m1*.9+m2*.7+mu*.35+m3*.5+m4*.12-.06); ds=np.where(pdn>0,spur,1.)
SC=GP+(ES-GP)*ds[...,None]; SC*=(1-.45*sm(.15,.7,mu)*(1-ds))[...,None]; r_=np.random.default_rng(9); SH=GH*(1-ds)+(-.015+m3*.014+m4*.01)*ds
az=sm(3.4,.5,xs+m1[:, :]*1.5*sm(0,1.2,xs)+(m2*1.6+m3*.6+mu*.5)*sm(0,1.2,xs))*sm(45.4,46.6,Y[:, :K]+0*xs)
for q in(0,1):
    if q: C=np.ascontiguousarray(C[::-1,::-1].transpose(1,0,2)); Hn=np.ascontiguousarray(Hn[::-1,::-1].T); rauh=np.ascontiguousarray(rauh[::-1,::-1].T); EM=np.ascontiguousarray(EM[::-1,::-1].T)   # Spiegelung X<->Y (Bildzeile läuft gegen Y)
    C[:, :K]+=(SC-C[:, :K])*az[...,None]; Hn[:, :K]+=(SH-Hn[:, :K])*az; rauh[:, :K]=np.maximum(rauh[:, :K]*(1-az),az*ds); EM[:, :K]=np.maximum(EM[:, :K]*(1-az),az*ds)
    if q: C=np.ascontiguousarray(C[::-1,::-1].transpose(1,0,2)); Hn=np.ascontiguousarray(Hn[::-1,::-1].T); rauh=np.ascontiguousarray(rauh[::-1,::-1].T); EM=np.ascontiguousarray(EM[::-1,::-1].T)
cv2.imwrite(f'{Z}/land_{volk}_m.webp',(np.clip(cv2.resize(EM,(1024,1024),interpolation=cv2.INTER_AREA),0,1)*255+.5).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,85])   # 8 cm je Bildpunkt genügt, den scharfen Rand macht die Feinkachel
C=np.clip(C,0,1); o=np.where(C<.0031308,C*12.92,1.055*C**(1/2.4)-.055); cv2.imwrite(f'{Z}/land_{volk}_c.webp',(o[...,::-1]*255+.5).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,82])
n=cv2.imread(f'{Q}/land_{volk}_n.webp')[...,::-1].astype(np.float32)/255; M=n.shape[0]; kl=lambda a:cv2.resize(a,(M,M),interpolation=cv2.INTER_AREA); d=lambda a:np.gradient(kl(a),L/M); a0,b0=d(H); a1,b1=d(Hn)
n[...,0]-=np.clip(.24*(b1-b0),-.35,.35); n[...,1]+=np.clip(.28*(a1-a0),-.35,.35); n[...,2]=np.maximum(n[...,2],kl(rauh)*.99); cv2.imwrite(f'{Z}/land_{volk}_n.webp',(np.clip(n,0,1)[...,::-1]*255+.5).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,82]); print(volk,'fertig',flush=True)
