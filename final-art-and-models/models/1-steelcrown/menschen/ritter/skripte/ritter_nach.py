"""ritter_nach.py : last colour pass of the knight on the finished textures, place by place (after spielfarbe.py): blanket with weave, faded folds, tan flecks and dirty hem; tail and mane in strands; light edge along the horse's back."""
import numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter
from ek import noise,fbm,sst
D='/root/w/rb1'; k=np.load(D+'/karte.npz'); J=k['J']; C=np.asarray(Image.open(D+'/T_Knight_C.png').convert('RGBA')).copy(); NM=np.asarray(Image.open(D+'/vor_nach_N.png' if __import__('os').path.exists(D+'/vor_nach_N.png') else D+'/T_Knight_N.png').convert('RGB')).copy(); Image.fromarray(NM).save(D+'/vor_nach_N.png',compress_level=1)
W=np.array([.2126,.7152,.0722]); lin=lambda i:(C[i][:,:3]/255.)**2.2
def put(i,c,a=None):
    C[i[0],i[1],:3]=(np.clip(c,0,1)**(1/2.2)*255+.5).astype(np.uint8)
    if a is not None: C[i[0],i[1],3]=(np.clip(a,0,1)*255+.5).astype(np.uint8)
def nrml(i,dx,dy): v=NM[i].astype(np.float32); v[:,0]+=dx; v[:,1]+=dy; NM[i[0],i[1]]=np.clip(v,0,255).astype(np.uint8)
T=C[...,3]/255.
# --- blanket
i=np.nonzero(np.isin(J,[24,25,31,32])&(T>.45)); P=k['P'][i].astype(float); c=lin(i); t=T[i].astype(float); l=c@W; m=np.median(l); z=P[:,2]; print('blanket',len(z),'z',np.percentile(z,[1,50,99]),'x',np.percentile(P[:,0],[1,99]))
lo=np.percentile(z,1); hem=sst(lo+.42,lo+.04,z+.07*fbm(P,9,4,3)); s=P[:,0]*1.+P[:,1]*.35
wv=.5*np.sin((P[:,2]+P[:,0]*.5)*900)+.5*np.sin((P[:,0]-P[:,2]*.5+P[:,1])*900); knub=noise(P,120,5); big=fbm(P,5,4,6); fold=noise(np.stack([P[:,0]*15,P[:,1]*15,P[:,2]*1.6],1),1.,7)*sst(1.45,1.1,z); f2=noise(np.stack([P[:,0]*34,P[:,1]*34,P[:,2]*3.],1),1.,8)*sst(1.4,1.,z)
n=np.clip(1.32*(1+.10*wv+.24*knub+.30*big+.42*fold+.22*f2),.35,2.6); q=c*n[:,None]
fl=sst(.20,.42,noise(P*[1,1,1.6],62,11)*.6+.5*noise(P,140,12)+.16*hem)*sst(-.35,.25,fbm(P,8,3,13)+.45*hem); fl=np.clip(fl*(.55+.45*hem),0,1); dirt=np.clip(hem*(.52+.5*sst(-.1,.35,fbm(P,26,4,14))),0,.85); e=np.maximum(fl*.8,dirt); tan=np.array([.17,.105,.060])*(1+.4*knub+.25*wv*.5)[:,None]; q=q*(1-e)[:,None]+tan*e[:,None]; put(i,q,t*(1-e*.92)); nrml(i,10*wv+22*knub+26*f2,14*noise(P,130,15)-10*wv)
# --- tail and mane: strands
i=np.nonzero(np.isin(J,[53,54])&(T<.4)); P=k['P'][i].astype(float); c=lin(i); a=np.arctan2(P[:,1],P[:,0]-np.median(P[:,0])); st=noise(np.stack([P[:,0]*95,P[:,1]*95,P[:,2]*3.2],1),1.,21); s2=noise(np.stack([P[:,0]*240,P[:,1]*240,P[:,2]*6],1),1.,22); g=np.exp(.75*st+.45*s2); l=np.maximum(c@W,1e-4); m=np.median(l); q=np.array([.022,.019,.0165])*(g*np.clip(l/m,.3,2.5)**.7)[:,None]; tip=sst(.9,.4,P[:,2])[:,None]; put(i,q*(1+.35*tip)); print('tail',len(l),'before',m)
# --- coat: lighter where it looks up, softly brushed
i=np.nonzero(np.isin(J,[24,25,26,27,28,33,34,35,36,37,38,39,40,41,42,43,44,45,46,47,48,55,56])&(T<.3)); N=k['N'][i].astype(float); P=k['P'][i].astype(float); c=lin(i); l=c@W; dark=sst(.075,.03,l)*(np.abs(c[:,0]-c[:,2])<.06); up=np.clip(N[:,2],0,1); f=1+dark*(.25+.9*up**1.5+.35*noise(P*[60,60,20],1.,31)); put(i,c*f[:,None]*(1+dark*.05)[:,None]); print('coat',dark.mean())
Image.fromarray(C).save(D+'/T_Knight_C.png',compress_level=1); Image.fromarray(NM).save(D+'/T_Knight_N.png',compress_level=1)
