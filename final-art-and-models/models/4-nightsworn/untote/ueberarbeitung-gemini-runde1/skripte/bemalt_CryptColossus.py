"""python bemalt_CryptColossus.py : Nachmalen im Texturraum, nach
OHNE=schaedel,kiefer,bogen,tuchOben,umhang,bahn,aermeltuch,rippe,kerzen python skripte/bemalen.py CryptColossus malen/p_gruftkoloss
Kanten und Vertiefungen kommen aus der Kruemmung der Skulptur. Arbeitet immer von der Sicherung spiel/roh/T_CryptColossus_C_blatt.png (neuer Lauf von bemalen.py legt sie neu an)."""
import os,sys,pickle,shutil,numpy as np
from PIL import Image
from scipy.sparse import coo_matrix
from scipy.ndimage import distance_transform_edt
from scipy.spatial import cKDTree
B=os.path.expanduser('~/un');n='CryptColossus';F=np.float32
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
    if not q[0].startswith(('tuch','umhang','bahn','aermel','schurz','hueft')) and (np.cross(a,b)*cc).sum()<0: g=-g
    return m,(g/(np.percentile(np.abs(g),90)+1e-9)).astype(F)
dach=F([.118,.112,.103])
for i,nm in enumerate(namen):
    q=sk[nm];mat=q[1]
    if mat in('gruft','grabstein') :
        m,k=an(i,.030);
        if not len(m): continue
        l_=hell(c[m])[:,None];c[m]=(.30*c[m]+.70*l_)*F([1.12,1.0,.875])*(1+.16*rausch(P[m],2.6,i+60)+.10*rausch(P[m],7,i+61))[:,None];x=P[m];g=ss(.25,1.4,k)*np.clip(.65+.45*rausch(x,16,i),0,1);t=ss(.2,1.5,-k);h=c[m]
        if nm.startswith('bogen'): h=h*(np.median(hell(c[np.isin(tt,[a for a,b in enumerate(namen) if b.startswith(('dach','krag','mauer'))])]))*1.45/np.median(hell(h)))
        kopf=nm in('schaedel','kiefer')
        if kopf:                                                                                  # Schaedel: warmes Grau wie gemalt, Mulden rauchig dunkel, Flecken
            med=np.median(hell(h));h=np.repeat(hell(h)[:,None],3,1)/np.maximum(med,1e-4);h=np.clip(h,.35,1.8)**.8*F([.200,.182,.158]);h=h*(1+.13*rausch(x,5,1)+.09*rausch(x,14,2))[:,None]
            _,k2=an(i,.085);h=h*(1-.52*ss(.1,1.5,-k2)+.16*ss(.2,1.4,k2))[:,None];st=ss(.5,1.3,rausch(x*F([1,1,.35]),12,7))[:,None];h=h*(1-.45*st*F([.88,1,1.12]));s2=ss(.3,1.4,rausch(x*F([1,1,.6]),5.5,17))[:,None];h=h*(1-.34*s2*F([.92,1,1.08]));h=h*(1-.72*np.maximum(riss(x,4.2,11),.7*riss(x,9,12)))[:,None]
        h=h*(1-.72*t)[:,None];h=h+(F([.395,.377,.342]) if not kopf else F([.50,.46,.40]))*(g*(.34 if not kopf else .30))[:,None]
        if nm=='schaedel':                                                                        # Augenhoehlen tiefschwarz, ohne Glut
            w_=np.radians(-12);X=(x-F([.37,-.05,2.375]))/.0520;X=np.stack([X[:,0]*np.cos(w_)-X[:,2]*np.sin(w_),np.abs(X[:,1]),X[:,0]*np.sin(w_)+X[:,2]*np.cos(w_)],1);a_=np.radians(31);y_,z_=X[:,1]*(1+.17*ss(1.,-6.,X[:,2]))-3.65,X[:,2]+.05;u_,v_=y_*np.cos(a_)+z_*np.sin(a_),-y_*np.sin(a_)+z_*np.cos(a_)
            in_=ss(1.25,.85,(u_/2.8)**2+(v_/1.7)**2)*ss(9.5,8.7,X[:,0]);h=h*(1-.98*in_[:,None]);o[J[m],0]*=1-.9*in_;o[J[m],1]=np.maximum(o[J[m],1],255*in_)
        c[m]=h
    elif mat=='rippe':
        m,k=an(i,.03);c[m]=np.clip(hell(c[m])/np.median(hell(c[m])),.3,2)[:,None]*F([.350,.300,.225])*(1-.5*ss(.2,1.5,-k)+.25*ss(.3,1.4,k))[:,None]*(1+.10*rausch(P[m],22,4))[:,None]*(.86 if nm=='rippenR' else .36)
    elif mat=='purpur':
        m,k=an(i,.075);
        if not len(m): continue
        _,k2=an(i,.022);x=P[m];h=hell(c[m]);med=np.median(h);h=np.clip(h/med,.5,1.5)**.7*med;f=np.exp(-1.25*ss(0,1.5,-k)+.42*ss(0,1.5,k)-.40*ss(.2,1.6,-k2)+.16*ss(.3,1.6,k2))
        fa=1+.12*rausch(x*F([1,1,.45]),180,8)+.14*rausch(x*F([1,1,.6]),420,9)+.12*rausch(x,800,12)+.09*np.sin(x[:,2]*430+4*rausch(x,9,3))*np.sin((x[:,1]+x[:,0])*430+4*rausch(x,9,5));h=h*f*np.clip(fa,.5,1.6)*(1+.10*rausch(x,4,i+2));c[m]=np.repeat(h[:,None],3,1);C[J[m],3]=np.maximum(C[J[m],3],.0)
    elif mat=='seal': c[tt==i]*=F([.50,.46,.48])
    elif mat=='parch': m=tt==i;o[J[m],0]=np.maximum(o[J[m],0],190);c[m]=F([.215,.180,.130])*(1+.16*rausch(P[m],26,i)+.10*rausch(P[m],70,2))[:,None]
    elif mat=='leere': c[tt==i]*=.05;o[J[tt==i],1]=255;o[J[tt==i],0]*=.2
    elif mat=='wax':
        m,k=an(i,.02);c[m]=np.clip(hell(c[m])/np.median(hell(c[m])),.5,1.6)[:,None]*F([.52,.48,.40])*(1-.45*ss(.2,1.5,-k)+.18*ss(.3,1.4,k))[:,None]
C[J,:3]=srgb(np.clip(c,0,1));C[:,3]=np.clip(C[:,3],0,1);vo=np.zeros(S*S,bool);vo[J]=True;ii=distance_transform_edt(~vo.reshape(S,S),return_distances=False,return_indices=True)
Image.fromarray((np.clip(C.reshape(S,S,4)[ii[0],ii[1]],0,1)*255+.5).astype(np.uint8)).save(f'{B}/spiel/T_{n}_C.png');Image.fromarray(O[ii[0],ii[1]].astype(np.uint8)).save(f'{B}/spiel/T_{n}_O.png');print('fertig')
