"""python bemalt_RibArcher.py : Nachmalen im Texturraum, nach
OHNE=schaedel,kiefer,haar,umhang,ueberwurf,unterrock,sporn,bogen,sehne python skripte/bemalen.py RibArcher malen/p_rippenschuetze
Kanten und Vertiefungen kommen aus der Kruemmung der Skulptur. Arbeitet immer von der Sicherung spiel/roh/T_RibArcher_C_blatt.png (neuer Lauf von bemalen.py legt sie neu an)."""
import os,sys,pickle,shutil,numpy as np
from PIL import Image
from scipy.sparse import coo_matrix
from scipy.ndimage import distance_transform_edt
from scipy.spatial import cKDTree
B=os.path.expanduser('~/un');n='RibArcher';F=np.float32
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
    if not q[0].startswith(('umhang','ueberwurf','rock','unterrock')) and (np.cross(a,b)*cc).sum()<0: g=-g
    return m,(g/(np.percentile(np.abs(g),90)+1e-9)).astype(F)
teil=lambda *k:np.isin(tt,[i for i,a in enumerate(namen) if a.startswith(k)])
kn=np.median(c[teil('rippen')&(hell(c)>np.percentile(hell(c[teil('rippen')]),35))],0)
erde=F([.090,.068,.046])
for i,nm in enumerate(namen):
    q=sk[nm];mat=q[1];m=np.nonzero(tt==i)[0]
    if len(m)<50: continue
    x=P[m];z=x[:,2]
    if mat=='altknochen':
        _,k=an(i,.006)
        if nm in('schaedel','kiefer','bogen'):
            h=c[m]/np.maximum(np.median(hell(c[m])),1e-4);h=np.clip(h,.4,1.7)**.7;c[m]=h/np.median(h,0)*(F([.094,.079,.058]) if nm!='bogen' else F([.115,.091,.062]))*(1+.10*rausch(x,34,1)+.08*rausch(x,90,2))[:,None]
            _,k2=an(i,.016);c[m]*=(1-.45*ss(.2,1.6,-k2)+.12*ss(.3,1.5,k2))[:,None];st=ss(.6,1.5,rausch(x,48,7))[:,None];c[m]*=1-(.46 if nm=='bogen' else .13)*st*F([.7,1,1.35])
            if nm!='bogen': c[m]*=(1-.88*np.maximum(riss(x,42,11,.07),.7*riss(x,85,12,.08)))[:,None]*(1-.16*ss(.2,1.3,rausch(x,20,19)))[:,None]
        c[m]*=(1-(.45 if nm not in('schaedel','kiefer') else .72)*ss(.3,1.6,-k)+.20*ss(.4,1.6,k))[:,None]
        t=ss(.78,.06,z+.03*rausch(x,14,5))*np.clip(.86+.16*rausch(x,42,6),0,1);c[m]=c[m]*(1-.76*t)[:,None]+erde*(.34*t)[:,None]          # Erde und Staub, zum Boden hin dunkler
    elif mat=='binde':
        _,k=an(i,.008);t=ss(.55,.0,z+.02*rausch(x,20,5));c[m]=c[m]*(.80-.42*t)[:,None]*(1-.40*ss(.2,1.5,-k)+.22*ss(.4,1.5,k))[:,None]*F([1.02,1,.95])
    elif mat=='leinen' and nm!='siegelband':
        _,k=an(i,.018)
        if nm=='unterrock': c[m]=np.clip(hell(c[m])/np.median(hell(c[m])),.5,1.6)[:,None]*F([.225,.190,.140])*(1+.12*np.sin(z*900+3*rausch(x,30,1))*np.sin((x[:,1]+x[:,0])*900+3*rausch(x,30,2)))[:,None]
        t=ss(.80,.22,z+.05*rausch(x,16,4));c[m]=c[m]*(1.05-(.50 if nm!='unterrock' else .28)*t)[:,None]*(1-.55*ss(.1,1.5,-k)+.18*ss(.3,1.5,k))[:,None]
    elif mat=='purpur':
        _,k=an(i,.022);_,k2=an(i,.008);h=hell(c[m]);med=np.median(h);h=np.clip(h/med,.5,1.5)**.7*med
        f=np.exp(-.55*ss(0,1.5,-k)+.18*ss(0,1.5,k)-.60*ss(.2,1.6,-k2)+.34*ss(.3,1.6,k2)) if nm in('umhang','ueberwurf') else np.exp(-.55*ss(0,1.5,-k)+.2*ss(0,1.5,k))
        fa=1.10+.16*rausch(x*F([1,1,.45]),330,8)+.20*rausch(x*F([1,1,.6]),800,9)+.20*rausch(x,1500,12)+.10*rausch(x,16,33)+.20*np.sin(z*760+4*rausch(x,20,3))*np.sin((x[:,1]+x[:,0])*760+4*rausch(x,20,5));t=ss(.75,.15,z)
        c[m]=np.repeat((h*f*fa*(1+.10*rausch(x,9,i+2))*(1-.26*t)*(.80 if nm=='umhang' else 1.))[:,None],3,1) if nm in('umhang','ueberwurf') else c[m]*(f*(1-.26*t))[:,None]
    elif nm=='sporn':
        _,k=an(i,.005);c[m]=F([.150,.152,.158])*(1+.25*rausch(x,60,2))[:,None]*(1-.4*ss(.3,1.5,-k))[:,None]+F([.42,.43,.45])*(.7*ss(.3,1.3,k))[:,None]
    elif mat=='haar': c[m]=F([.62,.60,.56])*(1+.12*rausch(x,70,2))[:,None]
    elif mat=='under' and nm=='rachen': c[m]*=.2
for i,nm in enumerate(namen):      # im Spiellicht brennt Knochen ueber 0,1 weiss aus
    m=np.nonzero(tt==i)[0]
    if len(m)<50: continue
    if sk[nm][1]=='altknochen' and nm not in('schaedel','kiefer','bogen'): md=np.median(hell(c[m]));c[m]*=min(1.,   .068/max(md,1e-4))
    if nm=='blattschurz': c[m]*=.62;print('dunkler',nm)
    if sk[nm][1]=='altknochen': print(nm,round(float(np.median(hell(c[m]))),3))
C[J,:3]=srgb(np.clip(c,0,1));C[:,3]=np.clip(C[:,3],0,1);vo=np.zeros(S*S,bool);vo[J]=True;ii=distance_transform_edt(~vo.reshape(S,S),return_distances=False,return_indices=True)
Image.fromarray((np.clip(C.reshape(S,S,4)[ii[0],ii[1]],0,1)*255+.5).astype(np.uint8)).save(f'{B}/spiel/T_{n}_C.png');Image.fromarray(O[ii[0],ii[1]].astype(np.uint8)).save(f'{B}/spiel/T_{n}_O.png');print('fertig')
