import json,base64,gzip,re,sys,os,numpy as np
from PIL import Image,ImageDraw
from multiprocessing import Pool
HIER=os.path.dirname(os.path.abspath(__file__)); A=HIER+'/../game/assets/arena/'  # python3 tools/loch.py <Bild.png> [Volk,Volk]: Kasernen von vorn, Durchblicke rosa, dunkle Füllflächen blau
TORE=json.loads(re.search(r'TORE = (\{.*?\n\});',open(HIER+'/../game/js/render/arena/tore.js').read(),re.S)[1])
D=dict(menschen=(1728,1664,192,192),orcs=(1856,1728,192,192),untote=(256,1536,256,128),see=(768,1024,256,512),duene=(1408,832,448,576))
def b(s,t):
    d=base64.b64decode(s); d=gzip.decompress(d) if d[:2]==b'\x1f\x8b' else d
    return np.frombuffer(d,t)
def lade(v):
    d=json.load(open(A+f'bau_{v}.json')); d=d[0] if isinstance(d,list) else d; o={}
    for n,q in d['teile'].items():
        if 'fest' in q: o[n]=(b(q['p'],np.int16).reshape(-1,3)/32767*q['fest'],b(q['uv'],np.uint16).reshape(-1,2)/65535*2048,b(q['i'],np.uint16).reshape(-1,3))
    for n,t in TORE.items():
        if n in o: p,uv,i=o[n]; x0,x1,y0,y1,z,a,c=t[:7]; k=len(p); o[n]=(np.r_[p,[[x0,y0,z],[x1,y0,z],[x1,y1,z],[x0,y1,z]]],np.r_[uv,[[a,2048-c]]*4],np.r_[i.astype(int),[[k,k+1,k+2],[k,k+2,k+3]]])
    return o
W,H=420,300
def bild(p,uv,tri,r,ziel,yaw,h,dist,fov=30):
    a=np.radians(yaw); cam=ziel+np.array([np.sin(a)*dist,h,np.cos(a)*dist]); f=ziel-cam; f/=np.linalg.norm(f); R=np.cross(f,[0,1,0]); R/=np.linalg.norm(R); U=np.cross(R,f)
    q=p-cam; k=H/2/np.tan(np.radians(fov/2)); z=q@f; x=W/2+q@R/z*k; y=H/2-q@U/z*k; T=tri[(z[tri]>.2).all(1)]
    X,Y,Z=x[T],y[T],1/z[T]; ar=(X[:,1]-X[:,0])*(Y[:,2]-Y[:,0])-(X[:,2]-X[:,0])*(Y[:,1]-Y[:,0]); g=(ar<-1e-6)&(X.max(1)>0)&(X.min(1)<W)&(Y.max(1)>0)&(Y.min(1)<H); T,X,Y,Z,ar=T[g],X[g],Y[g],Z[g],ar[g]
    zb=np.zeros((H,W)); id=np.full((H,W),-1)
    for i in range(len(T)):
        x0,x1=max(0,int(np.ceil(X[i].min()-.5))),min(W-1,int(np.floor(X[i].max()-.5))); y0,y1=max(0,int(np.ceil(Y[i].min()-.5))),min(H-1,int(np.floor(Y[i].max()-.5)))
        if x1<x0 or y1<y0: continue
        gx=np.arange(x0,x1+1)+.5; gy=(np.arange(y0,y1+1)+.5)[:,None]; w1=((X[i,2]-X[i,0])*(Y[i,0]-gy)-(X[i,0]-gx)*(Y[i,2]-Y[i,0]))/ -ar[i]*-1; 
        w1=((gx-X[i,0])*(Y[i,2]-Y[i,0])-(X[i,2]-X[i,0])*(gy-Y[i,0]))/ar[i]; w2=((X[i,1]-X[i,0])*(gy-Y[i,0])-(gx-X[i,0])*(Y[i,1]-Y[i,0]))/ar[i]; m=(w1>=0)&(w2>=0)&(w1+w2<=1)
        zz=Z[i,0]+w1*(Z[i,1]-Z[i,0])+w2*(Z[i,2]-Z[i,0]); s=zb[y0:y1+1,x0:x1+1]; m&=zz>s; s[m]=zz[m]; id[y0:y1+1,x0:x1+1][m]=i
    n=np.cross(p[T[:,1]]-p[T[:,0]],p[T[:,2]]-p[T[:,0]]); n/=np.maximum(np.linalg.norm(n,axis=1),1e-9)[:,None]; c=(120+100*(n@np.array([.4,.5,.76])))[:,None].repeat(3,1).clip(30,230)
    if r: V=2048-uv[:,1]; m=((uv[:,0]>=r[0])&(uv[:,0]<=r[0]+r[2])&(V>=r[1])&(V<=r[1]+r[3]))[T].all(1); c[m]=c[m]*[.3,.5,1.]
    im=np.where((id>=0)[...,None],c[id],[255,0,255]).astype(np.uint8); lo=(id<0)&(np.arange(H)[:,None]>30)&(np.arange(H)[:,None]<H*.72); return im,int(lo.sum())
ZIEL=dict(menschen=(0,1.6,3.6),orcs=(0,1.7,3.),untote=(0,2.2,3.),see=(-1.15,1.5,4.4),duene=(0,1.9,3.6),elfen=(0,2,3.5),bronzehorn=(0,1.8,3.5))
def eins(a):
    v,n=a; P=[q for k,q in lade(v).items() if f'_{n}_' in k]; o=np.cumsum([0]+[len(q[0]) for q in P]); p=np.concatenate([q[0] for q in P]); uv=np.concatenate([q[1] for q in P]); i=np.concatenate([q[2].astype(int)+k for q,k in zip(P,o)]); im=Image.new('RGB',(W*5,H))
    for j,(y,h,d) in enumerate([(-38,.6,7),(-18,.4,7),(0,.3,7),(22,.5,7),(40,1.5,7)]):
        t,l=bild(p,uv,i,D.get(v),np.array(ZIEL[v],float),y,h,d); im.paste(Image.fromarray(t),(j*W,0)); ImageDraw.Draw(im).text((j*W+4,4),f'{v} {n} {y} offen {l}',fill='yellow')
    return im
if __name__=='__main__':
    L=[]
    L=[(v,n) for v in D for n in '123' if len(sys.argv)<3 or v in sys.argv[2]]
    print(L)
    with Pool(4) as P: B=P.map(eins,L)
    o=Image.new('RGB',(W*5,H*len(B)))
    for i,b_ in enumerate(B): o.paste(b_,(0,i*H))
    o.save(sys.argv[1])
