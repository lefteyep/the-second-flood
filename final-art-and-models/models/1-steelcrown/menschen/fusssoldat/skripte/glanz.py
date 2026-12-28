"""glanz.py <dir> <Name> : after foot_fern.py, on the finished textures. Painted look stays; crisp steel only on blade (KLINGE) and shield rim (RAND), deep gaps between the shoulder feathers (FUGE 0..1). No new texture, no new shader."""
import sys,os,numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter as gf,distance_transform_edt as edt,binary_closing,binary_fill_holes; import texkarte; from ek import sst
D,n=sys.argv[1:3]; G=lambda k,d:float(os.environ.get(k,d)); W=np.array([.2126,.7152,.0722],np.float32)
if os.environ.get('NEU') or not os.path.exists(f'{D}/vor_glanz_C.png'):
    for k in 'CO': os.system(f'cp {D}/T_{n}_{k}.png {D}/vor_glanz_{k}.png')
L=lambda k:np.asarray(Image.open(f'{D}/vor_glanz_{k}.png').convert('RGBA')).astype(np.float32)/255; C,O=L('C'),L('O'); P,N,J,H=texkarte.map_(f'{D}/{n}.fig',C.shape[0]); c=C[...,:3]**2.2; T=C[...,3].copy(); l=np.maximum(c@W,1e-4)
def plane(i): p=P[i]; o=p.mean(0); w,U=np.linalg.eigh((p-o).T@(p-o)); q=(p-o)@U; return q[:,2],q[:,1],N[i]@U[:,0],(U,o)
def steel(i,w,to,ro,me,warm=(1.,1.,.985)):
    g=np.median(l[i][w>.5]); v=to*(np.clip(l[i]/g,.12,2.2)**.45); c[i]=c[i]*(1-w)[:,None]+w[:,None]*v[:,None]*np.array(warm,np.float32); T[i]*=1-w; O[i,1]=O[i,1]*(1-w)+w*np.clip(ro+.10*(1-np.clip(l[i]/g,0,1)),0,1); O[i,2]=O[i,2]*(1-w)+w*me; O[i,0]=np.maximum(O[i,0],.8*w)
if G('RAND',.30) and n=='Footman':
    i=H&(J==13); a,b,nn,_=plane(i); s=.002; a0,b0=a.min(),b.min(); y=((a-a0)/s).astype(int)+4; x=((b-b0)/s).astype(int)+4; m=np.zeros((y.max()+5,x.max()+5),bool); m[y,x]=1; m=binary_fill_holes(binary_closing(m,iterations=3)); d=edt(m)*s; d=d[y,x]
    f=np.sign(nn[np.argmax(T[i]*(np.abs(nn)>.9))]); w=(1-sst(G('BREIT',.026)-.003,G('BREIT',.026)+.002,d))*sst(-.55,-.25,nn*f); w[(nn*f<.2)&(d>.008)]=0; steel(i,w,G('RAND',.30),.28,.90); print('rim share',w.mean())
    k=(1-sst(.0,.006,np.abs(d-G('BREIT',.026)-.006)))*(nn*f>.3); c[i]*=(1-.7*k)[:,None]; O[i,0]*=1-.5*k
if G('KLINGE',.24):
    i=H&(J==20); 
    if n=='Footman': k=O[i,2]>.15; a,b,nn,_=plane(i); lng=a if np.abs(a.max())>np.abs(a.min()) else -a; w=k.astype(np.float32); e=np.abs(b)/np.percentile(np.abs(b[lng>0]),98); steel(i,w,G('KLINGE',.24)*1.,.20,1.); c[i]*=(1+w*(-.45*(1-sst(.10,.30,e))+.55*sst(.62,.9,e)))[:,None]; print('blade',w.mean())
    else: k=(O[i,2]>.15)&(l[i]>np.percentile(l[i][O[i,2]>.15],35)); steel(i,k.astype(np.float32),G('KLINGE',.24),.24,1.)
if G('FUGE',.7):
    i=H&(O[...,2]>.2)&np.isin(J,[2,3,6,7,10,17]); w=i.astype(np.float32); mg=lambda a,s:gf(a*w,s)/np.maximum(gf(w,s),1e-3); ll=np.log(l); x=mg(ll,3.)-mg(ll,30.); lo,hi=np.percentile(x[i],[G('FU',16),G('FO',42)]); k=(1-sst(lo,hi,x))*i*G('FUGE',.7); k2=np.maximum(k,gf(k,3.)); c*=(1-.86*k2)[...,None]; O[...,0]=np.where(i,O[...,0]*(1-.6*k2),O[...,0]); c[i]*=G('AUS',1.); print('gaps',k2[i].mean(),'mean light',l[i].mean(),'->',(c[i]@W).mean())
if G('HELM',1.)!=1 or G('ARME',1.)!=1:      # helmet and arm guards: steel instead of chalk
    for js,k in (((4,5),G('HELM',1.)),((11,18),G('ARME',1.))): i=H&np.isin(J,js)&(O[...,2]>.2); c[i]*=k
if G('ROSS',0.):      # Knight: feathers of the horse, neutral pale steel with dark gaps
    i=H&(J>=24)&(O[...,2]>.2); L_=c@W; w=i.astype(np.float32); mg=lambda a,s:gf(a*w,s)/np.maximum(gf(w,s),1e-3); x=mg(np.log(np.maximum(L_,1e-4)),3.)-mg(np.log(np.maximum(L_,1e-4)),30.); lo,hi=np.percentile(x[i],[14,40]); k=1-sst(lo,hi,x); print('horse feathers',i.mean(),np.median(c[i],0)); c[i]=(L_[...,None]*np.array([.98,1.,1.03])*G('ROSS',0.)*(1-.8*k)[...,None])[i]; O[...,0]=np.where(i,O[...,0]*(1-.5*k),O[...,0])
sv=lambda a,k:Image.fromarray((a.clip(0,1)*255+.5).astype(np.uint8)).save(f'{D}/T_{n}_{k}.png',compress_level=1); sv(np.dstack([c.clip(0,1)**(1/2.2),T]),'C'); sv(O,'O'); print('done')
