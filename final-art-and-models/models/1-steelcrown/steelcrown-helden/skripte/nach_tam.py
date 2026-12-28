"""python3 nach_tam.py : after sexport.py tam and texflick.py tam, before flecken.py. Things that only show in movement:
legs above the ankle slimmer (boot and calf came through the coat), thighs left out of the battle levels (always covered), lining pulled 3 cm in and coloured like dark wool, in the battle levels left out (the game file is drawn two-sided instead: doppelseitig in its .json), brown sleeve tops coloured like wool.
Starts from HE_WarPriest.fig.vor and T_..._C.png.sauber, writes the .fig and T_..._C.png.sauber2."""
import struct,numpy as np,os,shutil,tam,ek; from PIL import Image; from scipy.spatial import cKDTree
D='/root/w/ex_tam'; f=f'{D}/HE_WarPriest.fig'; tx=f'{D}/T_HE_WarPriest_C.png'; os.path.exists(f+'.vor') or shutil.copy(f,f+'.vor'); os.path.exists(tx+'.sauber') or shutil.copy(tx,tx+'.sauber')
sst=ek.sst; b=open(f+'.vor','rb').read(); m,nl,nb,nf=struct.unpack_from('<4sIII',b); o=16; L=[]; K=(('P','n',3,'<f4',3),('J','n',3,'<f4',3),('W','n',3,'<f4',3),('F','k',3,'<i4',3),('U','k',6,'<f4',6),('N','k',9,'<f4',9))
for l in range(nl):
    n,k=struct.unpack_from('<II',b,o); o+=8; d={}
    for key,c,q,t,w in K: c=(n if c=='n' else k)*q; d[key]=np.frombuffer(b,t,c,o).reshape(-1,w).copy(); o+=c*4
    L.append(d)
tail=b[o:]; Q=tam.make(.4); T=cKDTree(np.concatenate([p.v for p in Q])); lab=np.concatenate([np.full(len(p.v),i) for i,p in enumerate(Q)]); nm=np.array([p.name for p in Q]); r=[struct.pack('<4sIII',m,nl,nb,nf)]; paint=[]
ax=lambda z:(np.interp(z,[.097,.575,.995],[-.062,-.029,-.009]),np.interp(z,[.097,.575,.995],[.263,.195,.133]))
for l,d in enumerate(L):
    p=d['P']*[1,-1,1]*.01; s=nm[lab[T.query(p)[1]]]; q=p.copy(); z=p[:,2]
    for part,k0 in(('boot',.42),('trouser',.42)):
        i=s==part; X,Y=ax(z[i]); Y=Y*np.sign(p[i,1]); g=1-k0*sst(.21,.38,z[i])*(sst(1.0,.9,z[i]) if part=='trouser' else 1); q[i,0]=X+(p[i,0]-X)*g-.022*sst(.21,.38,z[i]); q[i,1]=Y+(p[i,1]-Y)*g; q[i,0]-=.04*sst(.28,.42,z[i])*sst(.70,.52,z[i])
    e=np.where(p[:,0]>0,.103,.108); i=(s=='coat')&(np.abs(p[:,1])<e)&(z<1.06)&(z>.40); q[i,0]=p[i,0]-np.sign(p[i,0])*.022*sst(e[i],e[i]-.02,np.abs(p[i,1]))*sst(1.06,.98,z[i])*sst(.40,.46,z[i])      # wool under the blue panels
    i=s=='inner'; R=np.hypot(p[i,0]+.02,p[i,1]); g=1-.03/np.maximum(R,.08); q[i,0]=(p[i,0]+.02)*g-.02; q[i,1]=p[i,1]*g
    fs=s[d['F']]; zz=p[d['F']][:,:,2]; keep=np.ones(len(fs),bool)
    if not l: np.save(f'{D}/ohne_mass.npy',((fs=='inner').sum(1)>1)|((fs=='trouser').sum(1)>1))      # parts missing in the battle levels on purpose don't count as error
    if l: keep=~((fs=='trouser').all(1)&(zz.min(1)>.58))&~((fs=='inner').sum(1)>1)
    if l<2: paint.append((d['U'].reshape(-1,3,2),p[d['F']],np.where((fs=='inner').sum(1)>1,1,np.where(((fs=='sleeve').sum(1)>1)&(zz.mean(1)>1.30),2,np.where((fs=='padfloor').sum(1)>1,3,0)))))
    d['P']=(q*[1,-1,1]*100).astype('<f4')
    for c in'FUN': d[c]=d[c][keep]
    if l:                                                      # points without a face would count in the size check
        u,inv=np.unique(d['F'],return_inverse=True); d['F']=inv.reshape(-1,3).astype('<i4')
        for c in'PJW': d[c]=d[c][u]
    print(l,'faces',len(fs),'to',len(d['F'])); r.append(struct.pack('<II',len(d['P']),len(d['F']))); r+=[d[k[0]].astype(k[3]).tobytes() for k in K]
open(f,'wb').write(b''.join(r)+tail)
I=np.array(Image.open(tx+'.sauber').convert('RGBA')); S=I.shape[0]; M=np.zeros((S,S),np.uint8); import cv2
for U,_,w in paint:
    for k in(1,2,3): cv2.fillPoly(M,list(np.rint(U[w==k]*S-.5).astype(np.int32)),k) if (w==k).any() else None
M=cv2.dilate(M,np.ones((5,5),np.uint8)); lin=lambda a:np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4); sr=lambda x:np.where(x<=.0031308,x*12.92,1.055*np.maximum(x,1e-9)**(1/2.4)-.055); W=np.array([.2126,.7152,.0722]); wool=np.asarray(tam.LWOOL,float)
i=M==2; c=lin(I[i][:,:3]/255.); Y=c@W; med=np.median(Y); w=np.clip((c[:,0]/np.maximum(c[:,2],1e-4)-2.2)/1.2,0,1)[:,None]; w=np.maximum(w,np.clip((.62-Y/med)/.25,0,1)[:,None]); t=wool/(wool@W)*(med*np.clip(Y/med,.75,1.25))[:,None]; I[i,:3]=np.rint(sr(c*(1-w)+t*w).clip(0,1)*255); print('sleeve texels',i.sum(),'changed',w.mean().round(2))
i=M==3; I[i,:3]=np.rint(sr(wool*.62*(1+.10*np.random.default_rng(2).normal(size=(i.sum(),1)))).clip(0,1)*255); I[i,3]=0
i=M==1; I[i,:3]=np.rint(sr(wool*.42*(1+.12*np.random.default_rng(1).normal(size=(i.sum(),1)))).clip(0,1)*255); I[i,3]=0; print('lining texels',i.sum()); Image.fromarray(I).save(tx+'.sauber2',format='PNG',compress_level=1)

# baked shadow of the feathers on sleeves, padding and coat top: they come into the light once the arms move
x=f'{D}/T_HE_WarPriest_O.png'; os.path.exists(x+'.sauber') or shutil.copy(x,x+'.sauber'); O=Image.open(x+'.sauber'); mo=O.mode; O=np.array(O); i=(M==2)|(M==3); print('shadow there before',np.percentile(O[i][:,0],[10,50,90])); O[i,0]=np.maximum(O[i,0],205); Image.fromarray(O).save(x,compress_level=1)
