"""umhang.py <dir> <out dir> : gives the rider the torn blue cape of the battle painting (bilder/v3/schlacht-sonnenuhr.png). Own mesh on all four levels, joints capeA/capeB (free until now), cloth from the blanket's texture, a small painted strip in an empty corner of the texture for the frayed hem"""
import sys,os,shutil,numpy as np; from PIL import Image; import figio
A,B=sys.argv[1:3]; n='Knight'; os.makedirs(B,exist_ok=True); g=figio.read(f'{A}/{n}.fig'); r=np.random.default_rng(5)
BL=(276/2048,1416/2048,108/2048,104/2048); BL=(410/2048,1732/2048,60/2048,60/2048); ST=(530/2048,1250/2048,170/2048,54/2048)   # blue patch and empty strip (x y w h, picture from the top)
flip=os.environ.get('VFLIP','0')=='1'
# torn lower edge: points and notches
K=[]; u=-1.
while u<1: K.append((u,r.uniform(.0,.07))); u+=r.uniform(.035,.06); K.append((min(u,1),r.uniform(.05,.12) if r.random()>.3 else r.uniform(.18,.36))); u+=r.uniform(.03,.075)
K.append((1.,.03)); K=np.array(sorted({a:b for a,b in K}.items())); K=K[(np.diff(K[:,0],prepend=-9)>.012)]; K[0,0]=-1; K[-1,0]=1; print('points of the hem',len(K))
def curve(v,xs,ys): from scipy.interpolate import PchipInterpolator as Q; return Q(xs,ys)(v)
def place(u,s):   # s: way down the middle, 0..1
    x=curve(s,[0,.12,.32,.5,.75,1],[-.200,-.232,-.262,-.36,-.565,-.775]); z=curve(s,[0,.12,.32,.5,.75,1],[2.205,2.09,1.885,1.745,1.620,1.530]); w=curve(s,[0,.1,.3,.6,1],[.165,.205,.245,.33,.43])
    f=(np.cos(u*9.5+.7+1.2*s)*.60+np.cos(u*17+2.2-1.5*s)*.28+np.sin(u*5.+3*s)*.35)*.055*np.clip((s-.06)/.6,0,1)**1.1; dx=np.gradient(x,axis=1); dz=np.gradient(z,axis=1); L=np.hypot(dx,dz)+1e-9; nx,nz=dz/L,-dx/L   # outward: back and up
    sd=np.abs(u)**2.2; y=w*np.sin(u*1.25)/np.sin(1.25); P=np.stack([x+nx*f+.05*sd*(1-s),y,z+nz*f-sd*(.03+.17*s)+.012*np.sin(s*14+u*6)*s],-1); return P
def sheet(sub,rows,th):
    U=np.concatenate([np.linspace(a,b,sub,endpoint=False) for a,b in zip(K[:-1,0],K[1:,0])]+[[1.]]); cut=np.interp(U,K[:,0],K[:,1]); v=np.linspace(0,1,rows)[None]**.92; u=np.repeat(U[:,None],rows,1); end=1-cut[:,None]; s=v*end; P=place(u,s); return U,u,s,end,P
def nor(P): a=np.gradient(P,axis=0); b=np.gradient(P,axis=1); N=np.cross(a,b); return N/np.maximum(np.linalg.norm(N,axis=-1,keepdims=True),1e-9)
def uv(u,s,end):
    hem=.085; e=end-s; k=e<hem; t=(u+1)*2.; m=np.abs((t%2)-1); 
    q=1-np.abs(((s*2.)%2)-1); a=np.stack([BL[0]+BL[2]*(.03+.94*m),BL[1]+BL[3]*(.03+.94*q)],-1); t2=(u+1)*1.5; m2=np.abs((t2%2)-1); b=np.stack([ST[0]+ST[2]*(.03+.94*m2),ST[1]+ST[3]*(.04+.92*(1-np.clip(e/hem,0,1)))],-1); return a,b,k
for l,(sub,rows) in enumerate(((5,90),(2,30),(1,14),(1,8))):
    d=g['L'][l]; U,u,s,end,P=sheet(sub,rows,.006); N=nor(P); 
    if N[...,0].mean()>0: N=-N
    # a row exactly on the edge of the hem strip, so that cloth and strip meet there
    j=np.argmin(np.abs((end-s)-.085),1); s2=s.copy(); s2[np.arange(len(U)),j]=end[:,0]-.085; s=np.sort(s2,1); P=place(u,s); N=nor(P); N=N*(-1 if N[...,0].mean()>0 else 1); a,b,_=uv(u,s,end)
    edge=np.minimum(np.minimum(np.arange(len(U)),np.arange(len(U))[::-1])[:,None],1)*np.minimum(np.arange(rows),np.arange(rows)[::-1])[None].clip(0,1); th=.007*edge[...,None]; V=np.concatenate([(P+N*th).reshape(-1,3),(P-N*th).reshape(-1,3)]); NN=np.concatenate([N.reshape(-1,3),-N.reshape(-1,3)]); nu=len(U); ii,jj=np.meshgrid(np.arange(nu-1),np.arange(rows-1),indexing='ij'); q=lambda i,j:(i*rows+j).ravel()
    q0,q1,q2,q3=q(ii,jj),q(ii+1,jj),q(ii+1,jj+1),q(ii,jj+1); F=np.concatenate([np.stack([q0,q1,q2],1),np.stack([q0,q2,q3],1)]); hem=np.concatenate([(end-s)[ii,jj].ravel()<=.0851]*2); F2=F[:,::-1]+nu*rows; Fa=np.concatenate([F,F2]); hm=np.concatenate([hem,hem]); T=V[Fa]; fn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); sg=(fn*NN[Fa].mean(1)).sum(1); 
    bad=np.median(sg[:len(F)])<0; Fa=Fa[:,::-1] if bad else Fa; ua,ub=np.concatenate([a.reshape(-1,2)]*2),np.concatenate([b.reshape(-1,2)]*2); UV=np.where(hm[:,None,None],ub[Fa],ua[Fa]); 
    if flip: UV=UV*[1,-1]+[0,1]
    ar=np.linalg.norm(np.cross(V[Fa][:,1]-V[Fa][:,0],V[Fa][:,2]-V[Fa][:,0]),axis=1); ok=ar>1e-9; sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); S=np.concatenate([s.ravel()]*2); ka=sm(.02,.16,S); kb=sm(.22,.50,S); W=np.stack([1-ka,ka*(1-kb),ka*kb],1); W/=W.sum(1,keepdims=True); J=np.tile([3,6,7],(len(V),1)); n0=len(d['V'])
    d['V']=np.concatenate([d['V'],V]); d['J']=np.concatenate([d['J'],J]); d['W']=np.concatenate([d['W'],W]); d['F']=np.concatenate([d['F'],Fa[ok]+n0]); d['U']=np.concatenate([d['U'],UV[ok]]); d['N']=np.concatenate([d['N'],NN[Fa[ok]]]); print(l,'cape triangles',ok.sum(),'all',len(d['F']))
figio.write(f'{B}/{n}.fig',g); shutil.copy(f'{A}/{n}.txt',f'{B}/{n}.txt')
C,O,NM=[np.asarray(Image.open(f'{A}/T_{n}_{k}.png').convert('RGBA' if k!='N' else 'RGB')).astype(np.float32)/255 for k in 'CON']; S=C.shape[0]; box=lambda R:(slice(int(R[1]*S),int((R[1]+R[3])*S)),slice(int(R[0]*S),int((R[0]+R[2])*S))); bl=C[box(BL)]; m=np.median(bl[...,:3].reshape(-1,3),0); print('blue patch',m,bl[...,3].mean(),O[box(BL)].reshape(-1,4).mean(0))
from scipy.ndimage import gaussian_filter as gf; pad=10; y,x=box(ST); y=slice(y.start-pad,y.stop+pad); x=slice(x.start-pad,x.stop+pad); h,w=y.stop-y.start,x.stop-x.start; no=lambda a,b,sd:(lambda z:(z-z.mean())/z.std())(gf(np.random.default_rng(sd).normal(size=(h,w)),(a,b),mode='wrap')); v=np.linspace(-.1,1.1,h)[:,None]
k=.55*np.clip((v-.72+.17*no(14,3,1)+.10*no(3,2,2))/.22,0,1); tan=np.array([.40,.37,.34])*(1+.13*no(8,1.2,3)+.06*no(1,1,4))[...,None]; tan*=(1-.35*np.clip(no(9,6,6)-.6,0,1))[...,None]; blue=m*(1+.06*no(1,1,7)+.05*no(12,2,8))[...,None]*(1-.40*np.clip(v-.1,0,1))[...,None]
C[y,x,:3]=blue*(1-k[...,None])+tan*k[...,None]; C[y,x,3]=.97*(1-k); O[y,x]=O[box(BL)].reshape(-1,4).mean(0); NM[y,x]=[.5,.5,1]
for k,a in (('C',C),('O',O),('N',NM)): Image.fromarray((a.clip(0,1)*255+.5).astype(np.uint8)).save(f'{B}/T_{n}_{k}.png',compress_level=1)
