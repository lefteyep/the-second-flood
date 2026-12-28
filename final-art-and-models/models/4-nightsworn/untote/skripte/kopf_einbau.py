"""python skripte/kopf_einbau.py : setzt den neuen Kopf (KOPF, Standard modelle/untote/selka-kopf) an den Koerper aus spiel/. Nach spiel_kopf.py und blattfarbe_Mourner.py laufen lassen.
Liest den Koerper ohne Kopf aus spiel/ und schreibt nach spiel/mitkopf/, der Koerper bleibt unveraendert (sonst kaeme der Kopf beim naechsten Lauf doppelt hinein). HELL = Helligkeit von Knochen/Wachs im Spiellicht, HAAR = Helligkeit der Haare."""
import os,struct,shutil,numpy as np
from PIL import Image
B=os.path.expanduser('~/un');SP=B+'/spiel';K=os.environ.get('KOPF','/mnt/project-files/footmen/modelle/untote/selka-kopf');OK=SP;ZI=SP+'/mitkopf';os.makedirs(ZI,exist_ok=True)
HELL,HAAR=float(os.environ.get('HELL','.8')),float(os.environ.get('HAAR','.8'));pl=np.load(B+'/cache/Mourner_kopfplatz.npz')
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4);srgb=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-8)**(1/2.4)-.055)
# ---- Texturen
T={k:np.asarray(Image.open(f'{OK}/T_Mourner_{k}.png')).astype(np.float32).copy()/255 for k in 'CNO'};S=len(T['C'])
def rahmen(e): o,a,b=e[0],e[1]-e[0],e[3]-e[0];return o,np.stack([a,b],1)      # uv = o + M @ lokal
for t,(datei,f) in dict(kopf=('SelkaKopf',HELL),haar=('SelkaHaar',HAAR)).items():
    o,M=rahmen(pl[t].astype(float));Mi=np.linalg.inv(M);la=np.linalg.norm(M,axis=0)*S;print(t,'Platz',la.round(),'Spiegelung' if np.linalg.det(M)<0 else '')
    e=pl[t]*S;x0,x1=int(e[:,0].min())-3,int(e[:,0].max())+4;y0,y1=int(e[:,1].min())-3,int(e[:,1].max())+4;xx,yy=np.meshgrid(np.arange(max(x0,0),min(x1,S)),np.arange(max(y0,0),min(y1,S)))
    q=(np.stack([(xx+.5)/S,(yy+.5)/S],-1)-o)@Mi.T;r=1.4/la;m=((q>-r)&(q<1+r)).all(-1);q=np.clip(q[m],0,1);zi,sp=S-1-yy[m],xx[m];dreh=M/np.linalg.norm(M,axis=0)
    for k in 'CNO':
        im=Image.open(f'{K}/T_{datei}_{k}.png').convert('RGB');W,H=im.size
        if la[0]<W: im=im.resize((max(8,int(round(la[0]))),max(8,int(round(la[1])))),Image.LANCZOS)
        a=np.asarray(im).astype(np.float32)/255;H,W=a.shape[:2];x=np.clip(q[:,0]*W-.5,0,W-1.001);y=np.clip((1-q[:,1])*H-.5,0,H-1.001);i,j=x.astype(int),y.astype(int);fx,fy=(x-i)[:,None],(y-j)[:,None];c=(a[j,i]*(1-fx)+a[j,i+1]*fx)*(1-fy)+(a[j+1,i]*(1-fx)+a[j+1,i+1]*fx)*fy
        if k=='C': z=np.c_[srgb(lin(c)*f),np.zeros(len(c))]
        elif k=='O': z=np.c_[c[:,:2],np.zeros((len(c),2))]
        else: n=c*2-1;n[:,:2]=n[:,:2]@dreh.T;n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9;n[:,1]*=-1;z=np.c_[n*.5+.5,np.ones(len(c))]      # Spielbilder: Gruen nach unten
        T[k][zi,sp]=z[:,:T[k].shape[2]]
for k in 'CNO': Image.fromarray((T[k].clip(0,1)*255+.5).astype(np.uint8)).save(f'{ZI}/T_Mourner_{k}.png')
# ---- Netz, je Stufe
import pickle;from scipy.spatial import cKDTree
SK={k:q[3][0][::1] for k,q in pickle.load(open(B+'/cache/Mourner_1.8.pkl','rb')).items() if k not in 'schaedel kiefer rachen haut kieferhaut wachstraenen haarkappe locken haarfein'.split()};BS,BR=(cKDTree(np.concatenate([v for k,v in SK.items() if k.startswith('schleier')==w])) for w in(True,False))
ss=lambda x:(lambda t:t*t*(3-2*t))(np.clip(x,0,1));JO=dict(head=4,jaw=5);b=open(f'{OK}/Mourner.fig','rb').read();m,nl,nb,nf=struct.unpack_from('<4sIII',b);assert nb==25;assert struct.unpack_from('<II',b,16)[1]<int(os.environ.get('KOERPER','130000')),'Koerper hat schon einen Kopf';o=16;out=[b[:16]]
for l in range(nl):
    n,k=struct.unpack_from('<II',b,o);o+=8;P,J,W=(np.frombuffer(b,'<f4',n*3,o+i*n*12).reshape(-1,3) for i in range(3));o+=n*36;F=np.frombuffer(b,'<i4',k*3,o).reshape(-1,3);o+=k*12;U=np.frombuffer(b,'<f4',k*6,o).reshape(-1,3,2);o+=k*24;N=np.frombuffer(b,'<f4',k*9,o).reshape(-1,3,3);o+=k*36
    # Schleier oben an den Kopf statt an die Brust, sonst wandert seine Vorderkante beim Neigen ueber die Augen
    J,W=J.astype(int),W.astype(float);W5=np.zeros((n,nb));[np.add.at(W5,(np.arange(n),J[:,i]),W[:,i]) for i in range(3)];g=ss((P[:,2]/100-2.02)/.30)*(BS.query(P*(.01,-.01,.01))[0]<np.where(BD:=(BR.query(P*(.01,-.01,.01))[0]<.004),0,.03));ca=W5[:,3]*g;W5[:,3]-=ca;W5[:,4]+=ca;J=np.argsort(-W5,1)[:,:3];W=np.take_along_axis(W5,J,1);W/=W.sum(1,keepdims=True)
    d=np.load(f'{K}/kopf_{l}.npz',allow_pickle=True);A=[[P],[J],[W],[F],[U],[N]];z=n
    for t in d['joints']:
        t,j=t.split(':');v,f,uv,nn=(d[f'{t}_{x}'] for x in('v','f','uv','n'));e=pl['haar' if t=='haar' else 'kopf'].astype(float);o_,M=rahmen(e);q=o_+uv@M.T;q=np.stack([q[:,0],1-q[:,1]],1);w=np.zeros((len(v),3));jj=np.full((len(v),3),JO[j]);w[:,0]=1
        if j=='jaw': w[:,0]=w[:,1]=.5;jj[:,1]=4      # halber Weg: die Bewegungen oeffnen bis 40 Grad, der Kiefer steht schon 22 Grad offen und ginge sonst in den Hals
        if t=='haar': g=.65*ss((2.26-v[:,2])/.16);w[:,0]=1-g;w[:,1]=g;jj[:,1]=3      # untere Straehnen haengen halb an der Brust
        [a.append(x) for a,x in zip(A,(v*(100,-100,100),jj,w,f+z,q[f],(nn*(1,-1,1))[f]))];z+=len(v)
    A=[np.concatenate(a) for a in A];out+=[struct.pack('<II',len(A[0]),len(A[3]))]+[a.astype('<i4' if i==3 else '<f4').tobytes() for i,a in enumerate(A)];print('Stufe',l,k,'+',len(A[3])-k,'=',len(A[3]))
out.append(b[o:]);assert len(b)-o==nf*nb*48;open(f'{ZI}/Mourner.fig','wb').write(b''.join(out))
