"""posen.py out.jpg clip:frac ... : quick clay pictures, 50 degree camera from the front left and side view"""
import sys,json,numpy as np; from PIL import Image,ImageDraw; sys.path.insert(0,'/root/g'); from gemalt_splat import splat
Z=np.load('/root/o/bew/mesh.npz'); P,J,W,F=[Z[k] for k in 'PJWF']; js=json.load(open('/root/o/bew/out/oger.json')); D=np.fromfile('/root/o/bew/out/oger.bin','<f4').reshape(-1,js['joints'],3,4); S=300; T=[]; F=F.astype(int)
Pv=P[F].reshape(-1,3); Jv=J[F].reshape(-1,4); Wv=W[F].reshape(-1,4); dom=Jv[np.arange(len(Jv)),Wv.argmax(1)]; FL=np.arange(len(Pv)).reshape(-1,3)
def bild(M,d):
    V=sum(Wv[:,k,None]*(np.einsum('nij,nj->ni',M[Jv[:,k],:,:3],Pv)+M[Jv[:,k],:,3]) for k in range(4)); d=np.array(d,float); d/=np.linalg.norm(d); r=np.cross([0,1.,0],d); r/=np.linalg.norm(r); u=np.cross(d,r); s=S/4.2; c=np.array([0,1.25,.2]); im=Image.new('L',(S,S),110); dr=ImageDraw.Draw(im)
    x=S/2+(V-c)@r*s; y=S/2-(V-c)@u*s; g=(110-(0-1.25)*-u[1]*s*0); t=V[FL]; n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9); l=np.abs(n@np.array([-.35,.7,.6]))*(.5+.5*(n@d>0)); dep=(t.mean(1)@d); it=np.isin(dom[::3],[20]); ix=np.argsort(dep)
    gy=S/2+1.25*u[1]*s; dr.rectangle([0,gy,S,S],fill=95) if d[1]<.3 else None
    for i in ix: a=FL[i]; dr.polygon([(x[a[0]],y[a[0]]),(x[a[1]],y[a[1]]),(x[a[2]],y[a[2]])],fill=int((60+190*l[i])*(.55 if it[i] else 1)))
    return np.asarray(im)
for a in sys.argv[2:]:
    n,f=a.split(':'); c=[c for c in js['clips'] if c['name']==n][0]; M=D[c['start']+int(round(float(f)*(c['frames']-1)))].astype(float); im=Image.fromarray(np.hstack([bild(M,(.45,1.19,1)),bild(M,(1,.12,.25))])); ImageDraw.Draw(im).text((5,5),a,fill=255); T.append(im)
k=3; h=-(-len(T)//k); o=Image.new('L',(k*2*S,h*S)); [o.paste(t,(i%k*2*S,i//k*S)) for i,t in enumerate(T)]; o.save(sys.argv[1],quality=88)
