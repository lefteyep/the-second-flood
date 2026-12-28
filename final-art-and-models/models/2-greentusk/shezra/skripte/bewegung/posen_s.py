"""posen.py out.jpg clip:frac ... : quick clay pictures of the movements from the 50 degree camera (left) and from the side"""
import sys,json,numpy as np,fig2glb as f2; from PIL import Image,ImageDraw; from gemalt_splat import splat
f2.OUT='/root/w/outs'; L,A=f2.read(f2.OUT+'/Shezra.fig',4); C=f2.C; P=L['P']@C.T/100; J=L['J'].astype(int); W=L['W'].astype(float); J=np.where(W>0,J,0); W/=W.sum(1,keepdims=True); F=L['F'].reshape(-1,3)
import os;B=os.environ.get('B','/root/w/sh/bew/out/shezra'); js=json.load(open(B+'.json')); D=np.fromfile(B+'.bin','<f4').reshape(-1,js['joints'],3,4); S=300; T=[]
def bild(M,d,up):
    V=sum(W[:,k,None]*(np.einsum('nij,nj->ni',M[J[:,k],:,:3],P)+M[J[:,k],:,3]) for k in range(W.shape[1])); d=np.array(d,float); d/=np.linalg.norm(d); r=np.cross([0,1.,0],d); r/=np.linalg.norm(r); u=np.cross(d,r); s=S/3.6; c=np.array([0,1.15,.1])
    zb=np.full((S,S),-1e9,np.float32); splat(zb,F,S/2+(V-c)@r*s,S/2-(V-c)@u*s,V@d); hit=zb>-1e8; z=np.where(hit,zb,0)*s; gy,gx=np.gradient(z); n=np.dstack([-gx,gy,np.ones_like(gx)]); n/=np.linalg.norm(n,axis=2,keepdims=True); l=np.clip(n@np.array([-.45,.6,.66]),0,1); return np.where(hit,40+200*l,110).astype('u1')
for a in sys.argv[2:]:
    n,f=a.split(':'); c=[c for c in js['clips'] if c['name']==n][0]; M=D[c['start']+int(round(float(f)*(c['frames']-1)))].astype(float); im=Image.fromarray(np.hstack([bild(M,(.35,1.19,1),0),bild(M,(1,.1,.15),0)])); ImageDraw.Draw(im).text((5,5),a,fill=255); T.append(im)
k=4; h=-(-len(T)//k); o=Image.new('L',(k*2*S,h*S)); [o.paste(t,(i%k*2*S,i//k*S)) for i,t in enumerate(T)]; o.save(sys.argv[1],quality=88)
