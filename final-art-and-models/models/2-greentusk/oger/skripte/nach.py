"""nach.py OUTDIR : last touches on the finished textures (no new bake): deeper skin wrinkles, warmer glow, stray glow dots on the chimney off"""
import sys,numpy as np; from PIL import Image; from scipy import ndimage as nd; Image.MAX_IMAGE_PIXELS=None
sys.path.insert(0,'/root/o'); import fig2glb as f2, os, shutil
D=sys.argv[1]
for k in 'CO':
    p=f'{D}/T_Oger_{k}.png'
    if not os.path.exists(p+'.vor'): shutil.copy(p,p+'.vor')
C=np.array(Image.open(D+'/T_Oger_C.png.vor')); O=np.array(Image.open(D+'/T_Oger_O.png.vor')); print(C.shape,O.shape)
c=C[...,:3].astype(np.float32); Y=c@np.array([.3,.59,.11],np.float32); team=C[...,3]>90; w=(c[...,0]+c[...,1]+c[...,2])>12; g=O[...,3]
skin=(c[...,1]>c[...,0]*.91)&(c[...,1]>c[...,2]*1.18)&~team&(g<8)&(Y>10); sk=nd.gaussian_filter(skin.astype(np.float32),2)*(skin); print('skin share',skin.mean())
def low(s): a=nd.gaussian_filter(Y*w,s); b=nd.gaussian_filter(w.astype(np.float32),s); return a/np.maximum(b,1e-3)
l2,l8,l30=low(2),low(8),low(30); d=(Y-l2)*.6+(l2-l8)*.9+(l8-l30)*.35; q=np.clip((Y+d)/np.maximum(Y,4),.45,1.5); q=np.where(q>1,1+(q-1)*.55,q); q=1+(q-1)*sk
c*=q[...,None]
yy=c.mean(-1,keepdims=True); mut=np.clip(yy+(c-yy)*.62,0,255); mut=np.where(yy>70,70+(mut-70)*.72,mut)*np.array([.84,.92,.70],np.float32); c=c*(1-sk[...,None])+mut*sk[...,None]      # skin: muted grey-olive, brightest wrinkles calmed
m=g>8; e=np.clip(g/40.,0,1)[...,None]*m[...,None]; c=c*(1-e)+c*np.array([1.,.70,.45],np.float32)*e
L,A=f2.read(D+'/Oger.fig',0); F=L['F'].reshape(-1,3); H,W=g.shape; lab,n=nd.label(nd.binary_dilation(m,iterations=3)); ar=np.bincount(lab.ravel()); uv=L['U'].reshape(-1,3,2).mean(1); xy=(uv*[W,H]).astype(int).clip(0,[W-1,H-1]); l=lab[xy[:,1],xy[:,0]]; Pm=L['P'][F].mean(1); z=np.zeros(n+1); ct=np.bincount(l,minlength=n+1)
for ax in range(3): print('range',ax,Pm[:,ax].min(),Pm[:,ax].max())
z=np.bincount(l,Pm[:,2],n+1)/np.maximum(ct,1); off=[i for i in range(1,n+1) if ct[i] and z[i]>Pm[:,2].max()*.68 and ar[i]<(W/4096)**2*900]; print('parts',n,'off',[(i,int(ar[i]),round(z[i],1)) for i in off][:20])
# (dots on the chimney are gone at the source now)
C[...,:3]=np.clip(c,0,255); Image.fromarray(C).save(D+'/T_Oger_C.png',compress_level=1); Image.fromarray(O).save(D+'/T_Oger_O.png',compress_level=1)
# hair locks that caught glow from a neighbour in the texture: out
from PIL import ImageDraw
O=np.array(Image.open(D+'/T_Oger_O.png')); T=L['U'].reshape(-1,3,2)*[W,H]; t=T.mean(1).astype(int).clip(0,[W-1,H-1]); gg=O[t[:,1],t[:,0],3]; gm=np.maximum.reduce([gg]+[O[T[:,k,1].astype(int).clip(0,H-1),T[:,k,0].astype(int).clip(0,W-1),3] for k in range(3)])
r_=(306.3-Pm[:,2])/.405+84; ax_=(800-np.interp(r_,[84,215,300,440],[886,891,905,942]))*.405; rad=np.hypot(Pm[:,0]-ax_,Pm[:,1]); dom=L['J'][np.arange(len(L['P'])),L['W'].argmax(1)][F[:,0]]
haar=(gm>5)&(Pm[:,2]>150)&(rad>26)&(Pm[:,0]<55); print('hair locks',haar.sum())
C=np.array(Image.open(D+'/T_Oger_C.png')); im=Image.new('L',(W,H)); d_=ImageDraw.Draw(im); [d_.polygon([tuple(p) for p in q],fill=255) for q in T[haar]]; k=nd.binary_dilation(np.asarray(im)>0,iterations=1); O[...,3][k]=0; C[k,:3]=[40,37,33]
Image.fromarray(O).save(D+'/T_Oger_O.png',compress_level=1); Image.fromarray(C).save(D+'/T_Oger_C.png',compress_level=1)
# coals behind the small flush grate: seen from above only through narrow slots, so they glow stronger
O=np.array(Image.open(D+'/T_Oger_O.png')); im=Image.new('L',(W,H)); d_=ImageDraw.Draw(im); bauch=(gm>5)&(Pm[:,2]<150)&(Pm[:,2]>70)&(Pm[:,0]>30); [d_.polygon([tuple(p) for p in q],fill=255) for q in T[bauch]]; k=nd.binary_dilation(np.asarray(im)>0,iterations=1); print('belly coals',bauch.sum()); O[...,3][k]=np.clip(O[...,3][k].astype(float)*2.3+28,0,255); Image.fromarray(O).save(D+'/T_Oger_O.png',compress_level=1)
