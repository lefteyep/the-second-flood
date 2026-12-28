"""foot_fern.py <dir> : last pass of the Footman for the battle camera, on finished textures (after spielfarbe.py), as in the battle painting:
light helmet and shoulder feathers with bright upper edges and dark gaps, calm feather faces, dark scale skirt, full team colour on cloth and shield."""
import sys,os,numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter as gf; import texkarte; from ek import sst
D=sys.argv[1]; G=lambda k,d:float(os.environ.get(k,d)); n=sys.argv[2] if len(sys.argv)>2 else 'Footman'; W=np.array([.2126,.7152,.0722],np.float32)
for k in 'CNO':
    if not os.path.exists(f'{D}/vor_fern_{k}.png'): os.system(f'cp {D}/T_{n}_{k}.png {D}/vor_fern_{k}.png')
L=lambda k,m:np.asarray(Image.open(f'{D}/vor_fern_{k}.png').convert(m)); C=L('C','RGBA').astype(np.float32)/255; O=L('O','RGBA').astype(np.float32)/255; NM=L('N','RGB').astype(np.float32); S=C.shape[0]
P,N,J,H=texkarte.map_(f'{D}/{n}.fig',S); c=C[...,:3]**2.2; l=np.maximum(c@W,1e-4); z=P[...,2]; m=H&(O[...,2]>.2)
names=['root','hips','spine','chest','head','jaw','capeA','capeB','skirtF','skirtB']   # first joints as in game.rig()
def mg(a,s,w): return gf(a*w,s)/np.maximum(gf(w.astype(np.float32),s),1e-3)
w=m.astype(np.float32); ll=np.log(l); a=mg(ll,G('S0','2.5'),w); b=mg(ll,G('S1','26'),w); fein=ll-a; mitte=a-b
up=sst(-.35,.95,N[...,2]); helm=m&np.isin(J,[4,5]); schulter=m&np.isin(J,[2,3,6,7,10,17]); schuppen=m&np.isin(J,[0,1,8,9,14,21])&((z>.55)|(n=='Knight')); rest=m&~helm&~schulter&~schuppen&~np.isin(J,[13,20]) if n!='Footman' else m&~helm&~schulter&~schuppen; ross=m&(J>=24); rest&=~ross; an=helm|schulter|schuppen|rest|ross
q=l.copy()
for i,t,k in ((helm,G('HELM','.075'),1.2),(schulter,G('SCHULTER','.085'),G('KANTE','1.5')),(schuppen,G('SCHUPPEN','.022'),1.2),(rest,G('REST','.055'),1.1),(ross,G('ROSS','.034'),1.5)):
    if i.any(): g=np.median(b[i]); q[i]=t*np.exp(.55*(b[i]-g)+k*mitte[i]+.35*fein[i])*(.62+.95*up[i]); print(t,i.sum(),'was',round(float(np.exp(g)),3))
c=np.where(an[...,None],np.array([1.05,1.,.93],np.float32)*(.65*q[...,None])+.35*c*(q/l)[...,None],c)
bl=C[...,3]>.3; c[bl]*=G('TUCHM','1.0');
if G('TUCHZ',0): k=c[bl]@W; k=G('TUCHZ',0)*(np.maximum(k,1e-4)/np.median(k))**.75; c[bl]=k[:,None]*np.array([1.,1.,1.02],np.float32)
T=C[...,3].copy(); T[bl]=np.maximum(T[bl],G('MASKE','.97'))
if G('LACK',0):   # skirt scales in worn team lacquer, steel shows at the edges
    i=schuppen; cl=np.median(c[bl]@W); ck=np.median(c[bl],axis=0); g=np.median(b[i]); x=(mitte+.6*fein)[i]; e=sst(.45,.80,x)*sst(-.2,.6,N[...,2][i]*.5+.5); v=cl*G('LACKHELL','1.0')*np.exp(.4*(b[i]-g)+1.2*mitte[i]+.35*fein[i])*(.62+.8*up[i]); c[i]=c[i]*e[:,None]+(1-e)[:,None]*np.clip(v,.004,.5)[:,None]*(ck/cl); T[i]=.97*(1-e); O[i,2]=O[i,2]*e; O[i,1]=np.maximum(O[i,1],.74-.2*e); print('lacquer',i.sum(),'steel left',e.mean())
B=np.stack([mg(NM[...,k],3.,H) for k in range(3)],-1); r=(m&~(J==20))[...,None]*G('RUHE','.6'); NM=NM*(1-r)+B*r; v=NM/127.5-1; NM=(v/np.maximum(np.linalg.norm(v,axis=2,keepdims=True),1e-3)+1)*127.5
O[...,0]=np.maximum(O[...,0],G('AOMIN','.3'))
sv=lambda a,k:Image.fromarray((a.clip(0,1)*255+.5).astype(np.uint8)).save(f'{D}/T_{n}_{k}.png',compress_level=1); sv(np.dstack([c.clip(0,1)**(1/2.2),T]),'C'); sv(O,'O'); Image.fromarray(NM.clip(0,255).astype(np.uint8)).save(f'{D}/T_{n}_N.png',compress_level=1)
print('done')
