"""python skripte/tuchrand_Mourner.py : Naht zwischen Teamtuch und dunkler Robe, laeuft nach kopf_einbau.py und vor glut_Mourner.py auf spiel/mitkopf/ (selka_web.sh ruft es auf).
Teamtuch ist im Farbbild hellgrau und wird erst im Spiel gefaerbt. Wo die Maske (Alpha) zwischen Tuch und Robe halb gilt, blieb das Hellgrau stehen und sah von nahem aus wie blasse Schlitze.
1. einzelne dunkle Dreiecke mitten im Tuch werden Tuch, 2. Tuch wird auf den letzten Bildpunkten vor der Grenze so dunkel wie die Robe."""
import os,struct,numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt as edt
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
B=os.path.expanduser('~/un');Z=B+'/spiel/mitkopf';t=open(os.path.dirname(os.path.abspath(__file__))+'/bemalen.py').read();exec(t[t.index('def raster('):t.index("C=np.asarray(Image.open(f'{SP}/roh")])
b=open(Z+'/Mourner.fig','rb').read();n,k=struct.unpack_from('<II',b,16);o=24;P=np.frombuffer(b,'<f4',n*3,o).reshape(-1,3);o+=n*36;F=np.frombuffer(b,'<i4',k*3,o).reshape(-1,3);U=np.frombuffer(b,'<f4',k*6,o+k*12).reshape(-1,3,2)
C=np.asarray(Image.open(f'{Z}/T_Mourner_C.png')).astype(np.float32).copy();O=np.asarray(Image.open(f'{Z}/T_Mourner_O.png'));S=len(C);ID=raster(U[...,0]*S-.5,U[...,1]*S-.5,S,S,rand=.35)[0];inn=ID>=0
# Anteil Tuch je Dreieck, Nachbarn ueber gemeinsame Kanten (Punkte nach Ort verschweisst)
an=np.bincount(ID[inn],C[...,3][inn]>128,k)/np.maximum(np.bincount(ID[inn],minlength=k),1);c=U.mean(1)*S;c=np.clip(c.astype(int),0,S-1);an=np.where(np.bincount(ID[inn],minlength=k)>0,an,C[c[:,1],c[:,0],3]/255);tuch=an>.5;_,w=np.unique(np.round(P*100).astype(np.int64),axis=0,return_inverse=True);G=w.ravel()[F]
e=np.sort(np.concatenate([G[:,[0,1]],G[:,[1,2]],G[:,[2,0]]]),1);f=np.tile(np.arange(k),3);key=e[:,0].astype(np.int64)*(w.max()+1)+e[:,1];r=np.argsort(key,kind='stable');m=key[r][1:]==key[r][:-1];i,j=f[r][:-1][m],f[r][1:][m]
fl=np.linalg.norm(np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]),axis=1)/2;d=~tuch[i]&~tuch[j];nk,la=connected_components(coo_matrix((np.ones(d.sum()),(i[d],j[d])),(k,k)),directed=False)
gr=np.bincount(la,fl,nk);x=tuch[i]!=tuch[j];dun=np.where(tuch[i],j,i)[x];grenz=np.bincount(la[dun],minlength=nk);innen=np.bincount(la[i[d]],minlength=nk)
rand=np.bincount(la,minlength=nk)*3-2*innen;zu=~tuch&(gr[la]<float(os.environ.get('LOCH','14')))&(grenz[la]>=.7*rand[la]);print('dunkle Dreiecke im Tuch geschlossen',int(zu.sum()),'Flaeche',round(float(fl[zu].sum()),1),'cm2')
M=inn&zu[np.maximum(ID,0)]&(C[...,3]<128);q=inn&(C[...,3]>200)&(edt(C[...,3]>200)>3);ix=edt(~q,return_distances=False,return_indices=True)
C[M]=C[ix[0][M],ix[1][M]]*(1,1,1,0)+(0,0,0,255)
# Rand: helles Tuch zur Grenze hin auf den Ton der Robe
u=np.round(np.concatenate([U.reshape(-1,2)*16384,F.reshape(-1,1)],1)).astype(np.int64);_,ue=np.unique(u,axis=0,return_inverse=True);ue=ue.ravel().reshape(-1,3);_,ins=connected_components(coo_matrix((np.ones(2*k),(np.repeat(ue[:,0],2),ue[:,1:].ravel())),(ue.max()+1,)*2),directed=False);karte=np.where(inn,ins[ue[np.maximum(ID,0),0]],-1)
L=np.maximum(C[...,:3].max(-1),1);T=C[...,3]>128;g=np.zeros((S,S),np.float32)
for a_,b_ in((T&inn,~T&inn),(~T&inn,T&inn)):       # nur Grenzen innerhalb derselben Insel im Bild, sonst entstuenden dunkle Striche an den Bildnaehten
    di,(iy,ix)=edt(~b_,return_indices=True);g=np.maximum(g,np.clip((3.6-di)/1.6,0,1)*(a_&(karte==karte[iy,ix])))
g*=O[...,3]<8;print('Randpunkte',int((g>0).sum()));C[...,:3]*=(1-g*(1-np.minimum(1,38/L)))[...,None]
_,(iy,ix)=edt(~inn,return_indices=True);C[~inn]=C[iy[~inn],ix[~inn]]        # Zwischenraum neu auffuellen
Image.fromarray(C.clip(0,255).astype(np.uint8)).save(f'{Z}/T_Mourner_C.png')
