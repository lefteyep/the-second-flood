"""Orvell: the bake drops the lower back of the outer collar as hidden, but it shows from behind once he bends. Adds that strip to every level of the .fig (run once after sexport.py orv)."""
import struct,numpy as np,shutil,os,srig,orv,ek
f='/root/w/ex_orv/HE_StormMage.fig'; os.path.exists(f+'.vor') or shutil.copy(f,f+'.vor'); b=open(f+'.vor','rb').read(); m,nl,nb,nf=struct.unpack_from('<4sIII',b); o=16; L=[]; K=(('P','n',3,'<f4',3),('J','n',3,'<f4',3),('W','n',3,'<f4',3),('F','k',3,'<i4',1),('U','k',6,'<f4',2),('N','k',9,'<f4',3))
for l in range(nl):
    n,k=struct.unpack_from('<II',b,o); o+=8; d={}
    for key,c,q,t,w in K: c=(n if c=='n' else k)*q; d[key]=np.frombuffer(b,t,c,o).reshape(-1,w); o+=c*4
    L.append(d)
tail=b[o:]; G=[]; s0=orv.sheet; orv.sheet=lambda P,*a,**k:(G.append(np.asarray(P)),s0(P,*a,**k))[1]; orv.make(.25,['collars'],False); Q=G[0]; nu,nv=Q.shape[:2]; sgn=ek.gnormals(Q); out=(sgn[...,0]*(Q[...,0]+.03)+sgn[...,1]*Q[...,1]).sum()>0; sgn=sgn if out else -sgn
back=np.flatnonzero(Q[:,nv//2,0]<.02); ii=np.linspace(back[0],back[-1],41).astype(int); jj=np.linspace(0,int(nv*.92),5).astype(int); S=Q[np.ix_(ii,jj)]+sgn[np.ix_(ii,jj)]*.0045; Ns=sgn[np.ix_(ii,jj)]; id_=np.arange(41*5).reshape(41,5); T=np.concatenate([np.stack([id_[:-1,:-1],id_[1:,:-1],id_[1:,1:]],-1).reshape(-1,3),np.stack([id_[:-1,:-1],id_[1:,1:],id_[:-1,1:]],-1).reshape(-1,3)]); S=S.reshape(-1,3); Ns=Ns.reshape(-1,3)
fn=np.cross(S[T[:,1]]-S[T[:,0]],S[T[:,2]]-S[T[:,0]]); T=np.where(((fn*Ns[T].sum(1)).sum(1)<0)[:,None],T[:,::-1],T); J=srig.names('orv').index('chest'); mir=np.array([1,-1,1.])
from PIL import Image
TC=np.array(Image.open('/root/w/ex_orv/T_HE_StormMage_C.png.vor').convert('RGBA')); TO=np.array(Image.open('/root/w/ex_orv/T_HE_StormMage_O.png.vor').convert('RGB'))
# a large good triangle of the collar's outside gives the cloth texture
def good(d):
    p=d['P'][d['F'].reshape(-1,3)]*mir*.01; c=p.mean(1); u=d['U'].reshape(-1,3,2); n=d['N'].reshape(-1,3,3).mean(1)*mir; r=np.flatnonzero((np.abs(c[:,1])<.10)&(c[:,2]>1.715)&(c[:,2]<1.752)&(c[:,0]<-.10)&(n[:,0]<-.3)); e=u[r,1]-u[r,0]; g=u[r,2]-u[r,0]; a=np.abs(e[:,0]*g[:,1]-e[:,1]*g[:,0])
    # only clean, unshaded cloth: judged on the textures themselves
    q=np.stack([u[r].mean(1)]+[u[r].mean(1)*.4+u[r][:,i]*.6 for i in range(3)],1)*4096; q=q.astype(int).clip(0,4095)
    c_=TC[q[...,1],q[...,0]].astype(float); o_=TO[q[...,1],q[...,0]].astype(float); lum=c_[...,:3].mean(-1).min(1); ao=o_[...,0].min(1); al=c_[...,3]
    med=np.median(lum[lum>45]); print('lum',np.percentile(lum,[5,50,95]),'ao',np.percentile(ao,[5,50,95]),'alpha',np.percentile(al,[5,50,95]))
    # one calm spot of 5 x 5 texels, enlarged by nothing: the strip stays plain cloth
    best=None
    for x,y in q.reshape(-1,2):
        if min(x,y)<8 or max(x,y)>4087: continue
        z=TC[y-4:y+5,x-4:x+5].astype(float); h=TO[y-4:y+5,x-4:x+5,0].astype(float)
        if z[...,3].min()<235: continue
        e=abs(z[...,:3].mean()-med*1.08)/med+z[...,:3].std()/40+(255-h.mean())/300
        if best is None or e<best[0]: best=(e,x,y,z[...,:3].mean(),h.mean())
    print('spot',best); x,y=best[1:3]; return (np.array([[x-2,y-2],[x+2,y-2],[x,y+2]])+.5)/4096
gu=good(L[1]); print('texture triangle',gu*4096); H=[]
for d in L:
    # winding of the file: compare with its own normals
    p=d['P'][d['F'].reshape(-1,3)]; w=(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])*d['N'].reshape(-1,3,3).sum(1)).sum(1); flip=(w<0).mean()>.5; t=T; pp=(S*100*mir); ff=np.cross(pp[t[:,1]]-pp[t[:,0]],pp[t[:,2]]-pp[t[:,0]]); same=(ff*(Ns*mir)[t].sum(1)).sum(1)>0; t=np.where((same==flip)[:,None],t[:,::-1],t); n0=len(d['P']); z=np.zeros((len(S),3)); g=gu.mean(0)+(gu-gu.mean(0))*.7
    j=z.copy(); j[:,0]=J; W=z.copy(); W[:,0]=d['W'].sum(1).max(); H.append(dict(P=np.r_[d['P'],pp],J=np.r_[d['J'],j],W=np.r_[d['W'],W],F=np.r_[d['F'],(t+n0).reshape(-1,1)],U=np.r_[d['U'],np.tile(g,(len(t),1))],N=np.r_[d['N'],(Ns*mir)[t].reshape(-1,3)]))
r=[struct.pack('<4sIII',m,nl,nb,nf)]
for d in H: r.append(struct.pack('<II',len(d['P']),len(d['F'])//3)); r+=[d[k[0]].astype(k[3]).tobytes() for k in K]
open(f,'wb').write(b''.join(r)+tail); print('added',len(T),'triangles to',nl,'levels, tail',len(tail))
