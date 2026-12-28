"""python skripte/glut_Mourner.py : Kerzenschein auf Rippen und Wachs, Glut in den Augenhoehlen. Laeuft nach kopf_einbau.py auf spiel/mitkopf/ (selka_web.sh ruft es auf). Leuchten = Farbe x Alpha von T_Mourner_O.
Umgebung: SCHEIN (Kerzenschein), AUGEN (Augenglut), 0 schaltet ab. Das Flackern macht das Spiel (spiel-patch/kerzen.patch)."""
import os,struct,numpy as np
from PIL import Image
B=os.path.expanduser('~/un');Z=B+'/spiel/mitkopf';t=open(os.path.dirname(os.path.abspath(__file__))+'/bemalen.py').read();exec(t[t.index('def raster('):t.index("C=np.asarray(Image.open(f'{SP}/roh")])
SCHEIN,AUGEN=float(os.environ.get('SCHEIN','1.0')),float(os.environ.get('AUGEN','.68'))
b=open(Z+'/Mourner.fig','rb').read();n,k=struct.unpack_from('<II',b,16);o=24;P=np.frombuffer(b,'<f4',n*3,o).reshape(-1,3)*(.01,-.01,.01);J=np.frombuffer(b,'<f4',n*3,o+n*12).reshape(-1,3).astype(int);o+=n*36;F=np.frombuffer(b,'<i4',k*3,o).reshape(-1,3);o+=k*12;U=np.frombuffer(b,'<f4',k*6,o).reshape(-1,3,2);o+=k*24;N=np.frombuffer(b,'<f4',k*9,o).reshape(-1,3,3)*(1,-1,1)
C,O=(np.asarray(Image.open(f'{Z}/T_Mourner_{c}.png')).astype(np.float32).copy() for c in 'CO');S=len(C);ID,BA,_=raster(U[...,0]*S-.5,U[...,1]*S-.5,S,S,rand=.35);q=np.nonzero(ID.ravel()>=0)[0];T=ID.ravel()[q];w=BA.reshape(-1,3)[q][...,None];p=(P[F[T]]*w).sum(1);nn=(N[T]*w).sum(1);C=C.reshape(-1,4);O=O.reshape(-1,4)
fl=(O[q,3]>200)&(p[:,0]>.08)&(abs(p[:,1])<.2)&(p[:,2]>1.75)&(p[:,2]<2.05);assert fl.sum()>50,'keine Flammen gefunden';f=p[fl];M=[f[0]]
for x in f[::5]:
    if min(np.linalg.norm(x-m) for m in M)>.05: M.append(x)
M=[f[np.linalg.norm(f-m,axis=1)<.05].mean(0) for m in M];M=[m for i,m in enumerate(M) if all(np.linalg.norm(m-x)>.04 for x in M[:i])];print('Flammen',np.round(M,3).tolist())
s=0
for m in M: d=m-p;r=np.linalg.norm(d,axis=1);s=s+np.exp(-(r/.105)**2)*(.35+.65*np.clip((d*nn).sum(1)/np.maximum(r,1e-4),0,1))
s=np.clip(s,0,1)*SCHEIN*(C[q,3]<60)*~fl;m=s>.01;warm=np.array([255,178,92],np.float32)/255;C[q[m],:3]*=1-(s[m]/max(SCHEIN,1e-3)*.75)[:,None]*(1-warm);O[q[m],3]=np.maximum(O[q[m],3],255*s[m]);print('Schein auf',int(m.sum()),'Bildpunkten')
# Augenhoehlen: Kopfrahmen wie in selka-kopf/skripte/s_form.py (cm: x links, a vorn, b oben)
TH=np.radians(36.);BA_=np.stack([[1.,0,0],[0,-np.cos(TH),np.sin(TH)],[0,np.sin(TH),np.cos(TH)]]);h=(np.stack([p[:,1]*100,-p[:,0]*100,(p[:,2]-2.33)*100],1)-[1.4,4.7,8.5])@BA_.T;kopf=np.isin(J[F[T,0],0],[4])
e=(np.abs(h[:,0])-3.7)/2.5,(h[:,2]+.1)/2.2;g=np.clip(1.25-np.hypot(*e),0,1)*np.clip((2.6-h[:,1])/1.8,0,1)*np.clip((h[:,1]+5)/2,0,1)*kopf;g=np.clip(g*1.5,0,1)**1.3*AUGEN;m=g>.02;print('Augen auf',int(m.sum()),'Bildpunkten')
C[q[m],:3]=C[q[m],:3]*(1-g[m,None])+np.array([255,150,52],np.float32)*g[m,None];O[q[m],3]=np.maximum(O[q[m],3],255*g[m])
Image.fromarray(C.reshape(S,S,4).clip(0,255).astype(np.uint8)).save(Z+'/T_Mourner_C.png');Image.fromarray(O.reshape(S,S,4).clip(0,255).astype(np.uint8)).save(Z+'/T_Mourner_O.png')
