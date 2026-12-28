"""python blatt.py [kralle] : the four painted sheets of the harpoon shooter (or claw fighter) -> colour per texel (OUTD/blatt.npz), looked up in the shape the sheets were drawn from (before the new beard and the lowered scarf)"""
import os,sys; KR='kralle' in sys.argv; BD='/root/w/bl_k' if KR else '/root/w/bl_h'; os.environ.update(FIG='kralle' if KR else 'harp',BLATT_DIR=BD)
import json,pickle,time,numpy as np,maler_t,fig2glb as f2
from PIL import Image; from sd import K; from tide import FLOOR
from scipy.ndimage import map_coordinates,minimum_filter,distance_transform_edt,gaussian_filter; from scipy.spatial import cKDTree; from gemalt_splat import splat
import pocken
t0=time.time(); OUT='/root/w/outk' if KR else '/root/w/outh'; NAME='TI_ClawFighter' if KR else 'TI_Harpooner'; z=np.load(f'{OUT}/ort.npz'); H,I,V=z['H'],z['I'],z['V'].astype(np.float64); tri=H.ravel()[I]; L,_=f2.read(f'{OUT}/{NAME}_glatt.fig',0); n=(L['N'].reshape(-1,3,3).mean(1)*[1,-1,1]); n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9); NT=n[tri]
P=pickle.load(open('/root/w/painted_k.pkl' if KR else '/root/w/painted_h.pkl','rb')); names=[p.name for p in P]; own=np.repeat(np.arange(len(P)),[len(p.v) for p in P]).astype(np.int32); T=cKDTree(np.concatenate([p.v for p in P]).astype(np.float32),balanced_tree=False,compact_nodes=False); d,j=T.query(V,1,workers=-1); del T; pid=own[j]; st=np.r_[0,np.cumsum([len(p.v) for p in P])]
off=np.zeros((len(own),3),np.float32)
if not KR: import harpun,harpun_alt
for k,p in enumerate(P):
    if KR: break
    if p.name=='scarf': o=harpun_alt.scarf()[0].v-harpun.scarf()[0].v
    elif p.name in('strapq','jerkin','chest','chestrim','rivet') and p.bone=='chest':
        q=p.v/K; w=np.clip((286-(FLOOR-q[:,2]))/26,0,1)*(q[:,0]>-5); o=np.zeros_like(p.v); o[:,0]=(17 if p.name=='strapq' else 9)*w*K
    else: continue
    off[st[k]:st[k+1]]=o; p.v=p.v+o
V=V+off[j]; print('ready',round(time.time()-t0),flush=True); C=np.zeros((len(V),3)); WW=np.zeros(len(V)); HP=np.zeros(len(V)); gix={id(p):k for k,p in enumerate(P)}; kd=np.array([maler_t.KIND.get(x,x) for x in names]); thin_=np.isin(names,['ring','rivet','buckle','barn']); lin=maler_t.lin
for sh,gain in maler_t.SHEETS:
    im=lin(np.asarray(Image.open(f'{BD}/{sh}-gemalt.png').convert('RGB')).astype(np.float32)/255).astype(np.float32); hh,ww=im.shape[:2]; lum=im.mean(2); mk=np.asarray(Image.open(f'{BD}/{sh}-maske.png').convert('L'))>127; a=gaussian_filter(np.where(mk,np.log(lum+.01),0),6)/np.maximum(gaussian_filter(mk*1.,6),1e-3); hp=(np.log(lum+.01)-a)*mk
    for c in json.load(open(f'{BD}/{sh}-kameras.json')):
        r,u,dd=(np.array(c[x]) for x in('rechts','hoch','blick')); S=c['px_je_m']; X0,Y0=c['mitte_px']; ca,cb=c['mitte_m']; zb=np.full((hh,ww),-1e9,np.float32); G=maler_t.group(P,c['name']); inn=np.zeros(len(P),bool)
        for p in G: splat(zb,p.f,X0+(p.v@r-ca)*S-.5,Y0-(p.v@u-cb)*S-.5,p.v@dd); inn[gix[id(p)]]=True
        s=np.flatnonzero(inn[pid]&((NT@dd)>.12)); hit=zb>-1e8; edge=distance_transform_edt(hit&mk); jump=(-minimum_filter(-zb,3)-minimum_filter(np.where(hit,zb,1e9),3)>.04)&hit; dj=distance_transform_edt(~jump); X=V[s]; x=X0+(X@r-ca)*S-.5; y=Y0-(X@u-cb)*S-.5; zz=X@dd; A,B=np.clip(np.rint(x).astype(int),0,ww-1),np.clip(np.rint(y).astype(int),0,hh-1); th=thin_[pid[s]]
        vis=np.clip(1-(zb[B,A]-zz-np.where(th,.010,.006))/.010,0,1); w=vis*np.clip((NT[s]@dd-.12)/.88,0,1)**2.2*np.clip((edge[B,A]-1)/3,np.where(th,.05,0),1)*np.clip((dj[B,A]-.5)/2.5,.10,1); w=gain*(.10 if sh.startswith('blatt3') else 1.)*w**2.6
        co=np.stack([map_coordinates(im[...,q],[y,x],order=1,mode='nearest') for q in range(3)],-1)/1.15; teal=np.clip(((np.minimum(co[:,1],co[:,2])-co[:,0])/np.maximum(co[:,1],1e-3)-.35)/.25,0,1); t2=np.clip(((np.minimum(co[:,1],co[:,2])-co[:,0])/np.maximum(co[:,1],1e-3)-.10)/.12,0,1); w=w*(1-np.where(kd[pid[s]]=='tuch',1-teal,np.where(np.array(names)[pid[s]]=='backplate',0,t2)))
        C[s]+=co*w[:,None]; WW[s]+=w; HP[s]+=w*map_coordinates(hp,[y,x],order=1,mode='nearest'); print(c['name'],'mask',round(float((hit&mk).sum()/max((hit).sum(),1)),3),round(time.time()-t0),flush=True)
g=np.maximum(WW,1e-9); B_,I_,cl=pocken.choose(P); bi=[k for k,x in enumerate(names) if x=='barn']; clo=np.isin(pid,[bi[k] for k in cl])
np.savez(f'{OUT}/blatt.npz',c=(C/g[:,None]).astype(np.float32),h=(HP/g).astype(np.float32),w=np.clip(WW/.0015,0,1).astype(np.float32),pid=pid.astype(np.int16),names=np.array(names),clo=clo); print('painted share',(WW>.0015).mean().round(3),'closed barnacles',len(cl),'of',len(bi),round(time.time()-t0))
for k in np.unique(kd): m=np.isin(pid,np.flatnonzero(kd==k)); print(k,m.sum(),(WW[m]>.012).mean().round(2))
