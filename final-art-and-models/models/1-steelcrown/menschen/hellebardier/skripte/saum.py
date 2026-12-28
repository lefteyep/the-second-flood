"""saum.py <untorn.fig> <dir> <Name> [width=.045] : tan frayed edge along the hem of the long team-cloth sheets, painted on the finished textures (same sheets as fetzen.py)"""
import sys,numpy as np,texkarte; from PIL import Image; from scipy.ndimage import gaussian_filter as gf
a,d,n=sys.argv[1:4]; B=float(sys.argv[4]) if len(sys.argv)>4 else .045; L=lambda k:np.asarray(Image.open(f'{d}/T_{n}_{k}.png').convert('RGBA')).astype(np.float32)/255; C,O=L('C'),L('O'); P,N,J,H=texkarte.map_(a,C.shape[0])
i=H&np.isin(J,[8,9,14,15,21,22,1])&(O[...,2]<.15)&(P[...,2]<.75)&(np.abs(P[...,1])<.27); p=P[i]; f=(p[:,0]>0); z=np.full(len(p),9.); team=C[...,3][i]
E=np.linspace(-.27,.27,28); b=np.clip(np.digitize(p[:,1],E)-1,0,26)
for s in (0,1):
    q=(f==s)&(team>.5); m=np.array([np.percentile(p[q&(b==k),2],.5) if (q&(b==k)).sum()>200 else np.nan for k in range(27)]); ok=~np.isnan(m); print('hem',['back','front'][s],np.round(m[ok][::4],2)); yc=(E[1:]+E[:-1])/2; z[f==s]=np.interp(p[f==s,1],yc[ok],m[ok])
r=np.random.default_rng(4); no=lambda s:(lambda x:x/x.std())(gf(r.normal(size=C.shape[:2]).astype(np.float32),s,mode='wrap')); w=B*(1+.45*no(18)[i]+.30*no(5)[i]); h=p[:,2]-z; k=np.clip((w-h)/.008,0,1)*(h>-.05)*(team>.25)*np.where(N[i][:,0]*p[:,0]+N[i][:,1]*p[:,1]>0,1.,0.); t=np.array([.50,.42,.32],np.float32)*(1+.10*no(2)[i]+.10*no(8)[i])[:,None]
t=t*(float(sys.argv[5]) if len(sys.argv)>5 else 1.)   # tone: flat hems in the sun need less
c=C[i]; c[:,:3]=c[:,:3]*(1-k[:,None])+t*k[:,None]; c[:,3]*=1-k; C[i]=c; print('painted',k.mean()); Image.fromarray((C.clip(0,1)*255+.5).astype(np.uint8)).save(f'{d}/T_{n}_C.png',compress_level=1)
