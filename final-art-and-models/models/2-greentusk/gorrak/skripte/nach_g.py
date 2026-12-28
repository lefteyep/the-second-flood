"""nach_g.py OUTDIR : last tones on the finished textures, no new bake. Parts are found as connected pieces of the finished shape. Keeps the baked state as *.vor"""
import sys,os,shutil,numpy as np; from PIL import Image,ImageDraw; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; from scipy import ndimage as nd
import fig2glb as f2; Image.MAX_IMAGE_PIXELS=None; D=sys.argv[1]
for k in 'CO': p=f'{D}/T_Gorrak_{k}.png'; os.path.exists(p+'.vor') or shutil.copy(p,p+'.vor')
C=np.array(Image.open(D+'/T_Gorrak_C.png.vor')); O=np.array(Image.open(D+'/T_Gorrak_O.png.vor')); S=C.shape[0]
L,A=f2.read(D+'/Gorrak.fig',0); F=L['F'].reshape(-1,3); P=L['P']; U=L['U'].reshape(-1,3,2); _,u=np.unique(np.round(P,3),axis=0,return_inverse=True); G=u.ravel()[F]; m=G.max()+1; e=np.r_[G[:,:2],G[:,1:]]; n,l=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(m,m)),False); c=l[G[:,0]]
import game_gorrak as g; nm=list(g.R.names); dom=L['J'][np.arange(len(P)),L['W'].argmax(1)].astype(int)[F[:,0]]; t=(U.mean(1)*S).astype(int).clip(0,S-1); col=C[t[:,1],t[:,0]].astype(float); z=P[F].mean(1)[:,2]; ct=np.bincount(c,minlength=n); mean=lambda a:np.bincount(c,a,n)/np.maximum(ct,1); kz=mean(z); R_,G_,B_,T_=[mean(col[:,i]) for i in range(4)]; kd=np.zeros(n,int); kd[c]=dom
def flaeche(ok):
    im=Image.new('L',(S,S)); d=ImageDraw.Draw(im)
    for q in U[ok]*S: d.polygon([tuple(v) for v in q],fill=255)
    return nd.binary_dilation(np.asarray(im)>0,iterations=1)
gr=np.flatnonzero(ct>1500)
if '-v' in sys.argv:
    for i in gr: print(nm[kd[i]],ct[i],round(kz[i],1),[round(x[i]) for x in(R_,G_,B_,T_)])
f=C[...,:3].astype(np.float32)
sk=[i for i in np.flatnonzero(ct>400) if nm[kd[i]]=='head' and R_[i]>G_[i]>B_[i]*1.08 and kz[i]>165 and T_[i]<20]; print('skull pieces',[(int(ct[i]),round(kz[i])) for i in sk])
M=flaeche(np.isin(c,sk)); y=f[M].mean(1); w=np.median(y[y>40]); k=(y/w)**1.35; f[M]=np.clip(np.stack([122*k,107*k,83*k],1)*float(os.environ.get('SKULL','.66')),0,175)
ha=(ct<1500)&np.isin(kd,[nm.index(x) for x in('head','neck','chest','capeA')])&(np.abs(R_-B_)<22)&(T_<20)&(kz>150)&(R_<120); H=flaeche(ha[c]&True); print('hair pieces',int(ha.sum())); f[H]*=float(os.environ.get('HAAR_','.62'))
tm=C[...,3]>128; tu=flaeche(np.isin(c,[i for i in gr if T_[i]>120])); zz=np.zeros((S,S),np.uint8); im=Image.new('L',(S,S)); d=ImageDraw.Draw(im); ok=np.isin(c,[i for i in gr if T_[i]>120])
for q,h in zip(U[ok]*S,z[ok]): d.polygon([tuple(v) for v in q],fill=int(np.clip(h,1,255)))
h=nd.maximum_filter(np.asarray(im),3).astype(np.float32); X=tu&tm; y=f[X].mean(1); hh=h[X]; ziel=np.interp(hh,[60,110,150,190],[1.22,1.08,.84,.78]); f[X]*=ziel[:,None]
hk=flaeche(np.isin(c,[i for i in gr if G_[i]>B_[i]*1.45 and R_[i]<G_[i]*1.18 and T_[i]<20 and nm[kd[i]]!='head']))&(C[...,3]<60)&(C[...,1]>C[...,2]*1.12); y=f[hk].mean(1,keepdims=True); f[hk]=y+(f[hk]-y)*.84      # skin: muted grey-olive as painted
a=O[...,3].astype(np.float32)/255; gl=a>.02; s=np.clip(a/max(np.percentile(a[gl],99),.01),0,1)[...,None]; heat=np.array([235,46,4])*(1-s)+np.array([255,112,16])*s; auge=flaeche(np.isin(c,[i for i in range(n) if nm[kd[i]] in('head','jaw')])); gg=gl&~auge; f[gg]=f[gg]*(1-np.clip(s[gg]**1.6*1.3,0,1))+heat[gg]*np.clip(s[gg]**1.6*1.3,0,1); a[gg]*=np.clip(s[gg][:,0]*1.15,0,1)**1.5*float(os.environ.get('GLUT','.46')); O[...,3]=np.clip(a*255,0,255)
C[...,:3]=np.clip(f,0,255); Image.fromarray(C).save(D+'/T_Gorrak_C.png',compress_level=1); Image.fromarray(O).save(D+'/T_Gorrak_O.png',compress_level=1)
