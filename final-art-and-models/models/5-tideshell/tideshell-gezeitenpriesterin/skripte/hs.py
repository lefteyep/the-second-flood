"""python hs.py out.jpg clip:t[:yaw] ... : schnelle Haltungsbilder (Punkte mit Tiefenbild), dazu tiefster Punkt je Teil"""
import sys,pickle,numpy as np,pbau as b
from PIL import Image,ImageDraw
from scipy.ndimage import grey_dilation
K=pickle.load(open('klein.pkl','rb')); M=b.Moves(b.R); TC=np.array([.006,.13,.115]); W,H=520,560
v0=np.concatenate([q['v'] for q in K]); WW=np.concatenate([q['W'] for q in K]); n0=np.cumsum([0]+[len(q['v']) for q in K]); F=np.concatenate([q['f'][:,:3]+n0[i] for i,q in enumerate(K)])
full=lambda q,a,d:np.broadcast_to(np.asarray(q[a],float).reshape((-1,d) if d>1 else (-1,1)),(len(q['v']),d)); C=np.concatenate([full(q,'col',3)*(1-full(q,'team',1))+full(q,'team',1)*TC*(full(q,'col',3).mean(1,keepdims=True)/.27) for q in K]); NM=np.array([q['name'] for q in K]); ID=np.repeat(np.arange(len(K)),np.diff(n0))
B1=np.array([[1/3]*3,[.66,.17,.17],[.17,.66,.17],[.17,.17,.66]])
def bild(c,t,yaw,el=14):
    A=M.frame(c,t).skin(); T=np.einsum('nb,bij->nij',WW,A); v=np.einsum('nij,nj->ni',T[...,:3],v0)+T[...,3]; z=v[:,2]; lo={}
    for i in np.unique(ID[z<-.012]): lo[str(NM[i])]=min(lo.get(str(NM[i]),0),round(float(z[ID==i].min()),2))
    a,e=np.radians(yaw),np.radians(el); d=np.array([np.cos(a)*np.cos(e),np.sin(a)*np.cos(e),np.sin(e)]); r=np.array([-np.sin(a),np.cos(a),0]); u=np.cross(d,r); big=c.startswith('swept'); s=W/(4.4 if big else 2.7); cz=1.1; tri=v[F]; n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12
    L=b.nrm(d*.6+r*.5+np.array([0,0,.8])); sh=(.35+.75*np.clip(n@L,0,1))[:,None]; im=np.full((H*W,3),.10); zb=np.full(H*W,-9.); g=np.array([[x,y,0] for x in np.linspace(-1.2,1.2,500) for y in np.linspace(-1.2,1.2,500)]); 
    def put(P,c):
        x=((P@r)*s+W/2).astype(int); y=(H/2-(P@u-cz*np.cos(e))*s).astype(int); dd=P@d; ok=(x>=0)&(x<W)&(y>=0)&(y<H); i=(y*W+x)[ok]; o=np.argsort(dd[ok],kind='stable'); i,dd,cc=i[o],dd[ok][o],c[ok][o]; m=np.zeros(H*W,int)-1; m[i]=np.arange(len(i)); h=m>=0; q=h&(np.where(h,dd[m],-9)>zb); im[q]=cc[m[q]]; zb[q]=dd[m[q]]
    put(g,np.full((len(g),3),.16)); f=(n@d)>-.2; cf=C[F[f]].mean(1)*sh[f]; tr=tri[f]
    for w in B1: put(np.einsum('j,njk->nk',w,tr),cf)
    ar=np.linalg.norm(np.cross(tr[:,1]-tr[:,0],tr[:,2]-tr[:,0]),axis=1)*s*s/2; m=np.minimum((ar*1.6).astype(int),60); k=np.repeat(np.arange(len(tr)),m); rg=np.random.default_rng(0); ab=rg.random((len(k),2)); fl=ab.sum(1)>1; ab[fl]=1-ab[fl]; put(tr[k,0]+(tr[k,1]-tr[k,0])*ab[:,:1]+(tr[k,2]-tr[k,0])*ab[:,1:],cf[k])
    i=Image.fromarray((np.clip(im.reshape(H,W,3)*1.5,0,1)**(1/2.2)*255).astype('u1')); ImageDraw.Draw(i).text((8,8),f'{c} {t}  unter Boden {lo}',fill=(255,255,255)); return i
I=[]
for a in sys.argv[2:]: q=a.split(':'); I.append(bild(q[0],float(q[1]),float(q[2]) if len(q)>2 else 50,float(q[3]) if len(q)>3 else 14))
n=4; S=Image.new('RGB',(W*n,H*((len(I)+n-1)//n))); [S.paste(i,(W*(k%n),H*(k//n))) for k,i in enumerate(I)]; S.save(sys.argv[1],quality=88)
