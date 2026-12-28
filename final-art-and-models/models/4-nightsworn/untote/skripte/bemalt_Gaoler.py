"""python bemalt_Gaoler.py : Nachmalen im Texturraum (Executioner), nach
OHNE=haube,haar,mantel,umhang,splitter,kette1,kette2,kette3,haken,halsdornen TON=kerzen=.72,zaehne=2.6,schaedel=1.35,kiefer=1.5,lippen=.4 python skripte/bemalen.py Gaoler malen/Gaoler leer
Muskelfurchen, Wunden mit Blutrand und Laufspuren, Wollfalten, Kerzenschein nach Abstand zu den Flammen (Leuchten im O-Bild, kein echtes Licht). Arbeitet immer von spiel/roh/T_Gaoler_*_blatt.png, NEU=1 legt sie neu an. Danach tuchrein.py."""
import os,sys,pickle,shutil,numpy as np
from PIL import Image
from scipy.sparse import coo_matrix
from scipy.ndimage import distance_transform_edt
from scipy.spatial import cKDTree
B=os.path.expanduser('~/un');n='Gaoler';F=np.float32
Z=np.load(f'{B}/cache/{n}_teile.npz');J,tt,P,N,S,namen=Z['J'],Z['tt'],Z['P'].astype(F),Z['N'].astype(F),int(Z['S']),[str(a) for a in Z['namen']]
for k in 'CO':
    a,b=f'{B}/spiel/T_{n}_{k}.png',f'{B}/spiel/roh/T_{n}_{k}_blatt.png'
    if not os.path.exists(b) or os.environ.get('NEU'): shutil.copy2(a,b)
C=np.asarray(Image.open(f'{B}/spiel/roh/T_{n}_C_blatt.png')).astype(F)/255;O=np.asarray(Image.open(f'{B}/spiel/roh/T_{n}_O_blatt.png')).astype(F).copy();C=C.reshape(-1,4).copy();o=O.reshape(-1,O.shape[-1])
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4);srgb=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-8)**(1/2.4)-.055);hell=lambda a:a@np.array([.2126,.7152,.0722],F);ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
c=lin(C[J,:3]).astype(F);sk=pickle.load(open(f'{B}/cache/{n}_1.8.pkl','rb'));rs=np.random.default_rng(3)
def rausch(x,f,seed):
    r=np.random.default_rng(seed);k=r.normal(size=(7,3));k/=np.linalg.norm(k,axis=1)[:,None];y=x*f;y=y+.8*np.sin(y[:,[1,2,0]]*.7+seed);return np.sin(y@k.T*r.uniform(.7,1.4,7)+r.uniform(0,6,7)).mean(1)/.27
def riss(x,f,seed,b=.11):
    """feine Sprungadern: Nulldurchgaenge eines Rauschens, stellenweise unterbrochen"""
    return (1-ss(0,b,np.abs(rausch(x,f,seed))))*ss(-.2,.5,rausch(x,f*.55,seed+40))
def krumm(q,weit):
    """Kruemmung je Skulpturpunkt, auf `weit` Meter gemittelt: + Grat, - Tal, etwa -1..1"""
    v,f=q[3];v=v.astype(np.float64);m=len(v);e=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);A=coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(m,m)).tocsr();A.data[:]=1;d=np.maximum(np.asarray(A.sum(1)).ravel(),1)[:,None];kl=np.median(np.linalg.norm(v[e[:,0]]-v[e[:,1]],axis=1))
    fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);nn=np.stack([np.bincount(f.ravel(),np.repeat(fn[:,a],3),m) for a in range(3)],1);nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-12
    s=v
    for _ in range(int(np.clip((weit/kl)**2,2,60))): s=.4*s+.6*(A@s)/d
    return ((v-s)*nn).sum(1)/weit
def an(i,weit):
    q=sk[namen[i]];m=np.nonzero(tt==i)[0]
    if len(m)==0: return m,np.zeros(0,F)
    k=krumm(q,weit);_,j=cKDTree(q[3][0]).query(P[m],k=3,workers=4);g=k[j].mean(1)
    # Vorzeichen: sdf-Netze haben die Vorderseite innen
    v,f=q[3];a,b,cc=v[f[:,0]].astype(np.float64),v[f[:,1]],v[f[:,2]]
    if not q[0].startswith(('umhang','mantel','rock')) and (np.cross(a,b)*cc).sum()<0: g=-g
    return m,(g/(np.percentile(np.abs(g),90)+1e-9)).astype(F)

teil=lambda *k:np.isin(tt,[i for i,a in enumerate(namen) if a.startswith(k)])
sys.path.insert(0,f'{B}/skripte');import fig_Gaoler as G
leucht=o[J,3].copy()
def wundfeld(p,st=400000): return np.concatenate([G.wunde(p[i:i+st].astype(F)) for i in range(0,len(p),st)])
# Haut: tiefe Furchen, helle Muskelbaeuche, violettgraue Totenflecken, Wunden mit dunklem Blut
for i,nm in enumerate(namen):
    q=sk[nm];mat=q[1];m=np.nonzero(tt==i)[0]
    if len(m)<50: continue
    x=P[m];z=x[:,2]
    if mat=='haut':
        _,k0=an(i,.075);_,k=an(i,.030);_,k2=an(i,.009);h=c[m]
        # Hautton aus dem Blatt nur dort, wo es Haut zeigt: der gemalte Umhang liegt im Blatt tiefer als am Modell und faerbte Arme und Brust violett
        l_=hell(h);vio=ss(.92,1.04,h[:,2]/np.maximum(h[:,1],1e-4))*ss(.03,.06,l_);gut=l_[(vio<.1)&(l_>.03)];r_=np.clip(l_/np.median(gut),.55,1.6)*(1-vio)+vio;r_=np.where(l_<.03,.75,r_);gl=(1+.10*rausch(x,5,51)+.07*rausch(x,19,52))
        h=F([.225,.184,.160])*(r_**.8*gl)[:,None];rot_=ss(.5,1.7,rausch(x,7,53))[:,None];h=h*(1-rot_*F([.02,.22,.20]));h=h*(1-.34*riss(x,13,61,.10)-.24*riss(x,31,62,.12))[:,None];h=h*np.exp(-.60*ss(.1,1.4,-k0)+.20*ss(.1,1.4,k0))[:,None];C[J[m],3]=0
        f=np.exp(-.95*ss(.15,1.5,-k)+.24*ss(.2,1.5,k)-.55*ss(.2,1.5,-k2)+.14*ss(.4,1.5,k2));h=h*f[:,None];fl=ss(.4,1.6,rausch(x,9,3))[:,None];h=h*(1-fl*F([.10,.20,.10]))
        d=wundfeld(x);u=x.copy();lauf=np.zeros(len(m),F)                       # Laufspuren: liegt senkrecht darueber eine Wunde?
        for s_ in(.03,.06,.10,.15,.21): u[:,2]=z+s_;lauf=np.maximum(lauf,ss(.004,-.004,wundfeld(u))*(1-s_/.26))
        ad=ss(.15,.75,rausch(x*F([1,1,.10]),70,8));lauf=lauf*ad*ss(-.002,.004,d)
        rand=ss(.022,.0,d);tief=ss(.002,-.006,d);b_=np.clip(rand*.80+.9*lauf,0,1)[:,None];h=h*(1-.88*b_)+F([.085,.012,.010])*.88*b_;h=h*(1-tief[:,None])+F([.060,.008,.007])*tief[:,None]
        o[J[m],1]=o[J[m],1]*(1-.55*np.clip(rand*.6+lauf,0,1));c[m]=h
    elif mat=='fleisch' and nm!='lippen':
        _,k=an(i,.010);h=np.clip(hell(c[m])/np.median(hell(c[m])),.4,1.8)[:,None];fa_=.80+.35*np.sin(z*260+5*rausch(x,14,2));c[m]=F([.150,.022,.018])*h*fa_[:,None]*np.exp(-.9*ss(.1,1.4,-k)+.6*ss(.4,1.5,k))[:,None];o[J[m],1]=np.minimum(o[J[m],1],95)
    elif nm.startswith('splitter'):
        _,k=an(i,.006);c[m]=F([.50,.43,.31])*(1-.45*ss(.2,1.5,-k)+.2*ss(.4,1.5,k))[:,None]*(1+.12*rausch(x,40,2))[:,None];t=ss(.05,-.02,wundfeld(x)-.02)[:,None]*.30;c[m]=c[m]*(1-t)+F([.10,.014,.011])*t
    elif mat=='haube':
        _,k=an(i,.008);g_=.0125 if nm=='haube' else .0165;c[m]=F([1.,.94,.92])*g_*(1+.25*rausch(x*F([1,1,.3]),60,3))[:,None]*np.exp(-.9*ss(.1,1.5,-k)+(.50 if nm=='haube' else 1.05)*ss(.3,1.5,k))[:,None]
        if nm=='haar': o[J[m],1]=115
    elif mat=='purpur':
        _,k=an(i,.060);_,k2=an(i,.014);h=hell(c[m]);med=.165;h=np.clip(h/np.median(h),.6,1.4)**.6*med;f=np.exp(-1.35*ss(.0,1.5,-k)+.45*ss(.0,1.5,k)-.60*ss(.1,1.6,-k2)+.32*ss(.2,1.6,k2))
        w_=1+.20*rausch(x*F([1,1,.28]),70,8)+.14*rausch(x*F([1,1,.35]),170,9)+.10*rausch(x,6,33);h=h*f*np.clip(w_,.45,1.7);c[m]=np.repeat(h[:,None],3,1)*F([1.02,1.,1.]);C[J[m],3]=np.maximum(C[J[m],3],.86);o[J[m],1]=np.maximum(o[J[m],1],225)
    elif nm in('kette1','kette2','kette3','haken','halsdornen'):
        _,k=an(i,.006);r_=ss(.3,1.3,rausch(x,30,4))[:,None];h=F([.075,.070,.066])*(1+.25*rausch(x,55,6))[:,None];h=h*(1-r_*.6)+F([.105,.052,.028])*r_*.6;c[m]=h*(1-.5*ss(.2,1.5,-k))[:,None]+F([.36,.35,.34])*(.55*ss(.5,1.6,k))[:,None]
# Violette Reste des Blatts auf Teilen ohne Stoff; Grabstein mit Rissen und Abplatzern, gehaemmerte Schneide, hellerer Lendenschurz
for i,nm in enumerate(namen):
    mat=sk[nm][1];m=np.nonzero(tt==i)[0]
    if len(m)<50 or mat in('purpur','haut','fleisch') or C[J[m],3].max()>.3 or 'siegel' in nm: continue
    h=c[m];l_=hell(h);v_=(ss(1.0,1.2,h[:,2]/np.maximum(h[:,1],1e-4))*ss(.8,1.05,h[:,0]/np.maximum(h[:,1],1e-4)))[:,None];mt=np.median(h[v_[:,0]<.2],0) if (v_[:,0]<.2).sum()>50 else F([.07,.065,.06]);c[m]=h*(1-v_)+mt*v_*np.clip(l_/max(np.median(l_),1e-4),.6,1.4)[:,None]
    x=P[m]
    if nm=='grabstein':
        _,k=an(i,.014);r1=riss(x,9,81,.07);r2=riss(x,24,82,.09);h=F([.056,.054,.053])*(1+.22*rausch(x,16,83)+.20*rausch(x,60,84)+.14*rausch(x,150,85))[:,None];c[m]=np.clip(h*(1-.8*r1-.5*r2)[:,None]*np.exp(-.7*ss(.1,1.5,-k))[:,None]+F([.12,.115,.11])*(.65*ss(.5,1.6,k))[:,None],.006,1);o[J[m],1]=np.maximum(o[J[m],1],215)
    elif nm in('schneide','blattkoerper'):
        _,k=an(i,.012);g_=(1+.09*rausch(x,22,86)+.16*rausch(x,75,87)+.13*rausch(x,170,92))[:,None];ro=ss(.6,1.6,rausch(x,11,88))[:,None]*(.12 if nm=='schneide' else .35);kr=riss(x,38,89,.10)[:,None];b_=F([.30,.29,.275]) if nm=='schneide' else F([.075,.072,.070]);h=b_*g_*(1-.35*kr);h=h*(1-ro)+F([.11,.058,.032])*g_*ro;c[m]=np.clip(h*np.exp(-.6*ss(.1,1.5,-k))[:,None]+F([.42,.41,.39])*(.5*ss(.5,1.6,k))[:,None],.006,1)
    elif nm.startswith(('rock','schurz','lende')): c[m]=np.clip(c[m]*F([1.75,1.6,1.45])*(1+.22*rausch(x*F([1,1,.3]),80,90)+.12*rausch(x,150,91))[:,None],0,.4)
# Kerzen: warme Flammen, durchscheinendes Wachs, Schein auf Rahmen und Axt
MS=G.MASS if hasattr(G,'MASS') else 1.;KF=F([(a,b,e+h+.030) for a,b,e,_,h in G.KZ])*MS
m=teil('flammen');d,j=cKDTree(KF).query(P[m]);u=np.clip((P[m][:,2]-KF[j,2]+.030)/.075,0,1)[:,None];c[m]=F([1.,.40,.09])*(1-u)+F([1.,.74,.34])*u;leucht[m]=np.maximum(leucht[m],235)
m=teil('kerzen');d,_=cKDTree(KF).query(P[m]);g=np.exp(-d/.055)[:,None];c[m]=np.clip(c[m]*F([1.05,.90,.66])*(1-.6*g)+F([1.,.55,.20])*.6*g,0,1);leucht[m]=np.maximum(leucht[m],120*g[:,0])
R0=F([1.,.52,.20])
for ks,re,st,le in((('kaefig','kaefigbrett','fesselketten','fesseln'),.17,.75,64),(('schneide','blattkoerper','grabstein','axtbaender'),.34,.42,26)):
    m=teil(*ks);D=np.linalg.norm(P[m][:,None]-KF[None],axis=2);zu=np.clip(((KF[None]-P[m][:,None])*N[m][:,None]).sum(2)/np.maximum(D,1e-3)*.7+.35,0,1);g=np.clip((np.exp(-D/re)*zu).sum(1),0,1);h=hell(c[m])[:,None];c[m]=c[m]*(1-.7*g[:,None])+(h*1.5+.05)*R0*.7*st/.75*g[:,None]+c[m]*(.7-.7*st/.75)*g[:,None];leucht[m]=np.maximum(leucht[m],le*g);print(ks[0],'Schein',g.mean().round(3),g.max().round(2))
o[J,3]=np.clip(leucht,0,255)
C[J,:3]=srgb(np.clip(c,0,1));C[:,3]=np.clip(C[:,3],0,1);vo=np.zeros(S*S,bool);vo[J]=True;ii=distance_transform_edt(~vo.reshape(S,S),return_distances=False,return_indices=True)
Image.fromarray((np.clip(C.reshape(S,S,4)[ii[0],ii[1]],0,1)*255+.5).astype(np.uint8)).save(f'{B}/spiel/T_{n}_C.png');Image.fromarray(O[ii[0],ii[1]].astype(np.uint8)).save(f'{B}/spiel/T_{n}_O.png');print('fertig')
