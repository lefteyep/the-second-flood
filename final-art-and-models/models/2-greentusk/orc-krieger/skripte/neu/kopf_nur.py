import pickle,sys,numpy as np; from flat import *; import neukopf3 as n
Q=pickle.load(open('/root/w/kopf3/kopf.pkl','rb')); 
if len(sys.argv)>1: Q=[p for p in Q if p.name not in('mane','beard')]
s_=n.KH/K
def reihe(P): s,c=scene(P); return [shot(s,c,d,tuple(n.welt(n.q3(cx,cy,445))/K),w*s_,720*s_,sc/s_) for d,cx,cy,w,sc in(((1,0,0),700,0,480,.9),((0,1,0),825,0,660,.9),((-1,0,0),700,0,480,.9))]
A1=reihe(Q)
for p in Q: p.col=np.full_like(p.col,.32); p.metal=np.zeros(len(p.v)); p.rough=np.full(len(p.v),.8)
A2=reihe(Q); b=Image.open(n.SHEET).convert('RGB'); im=Image.new('RGB',(1458,1944),(118,)*3); W=(432,594,432); x=0
for i,(l,wd) in enumerate(((37,480),(495,660),(1191,480))):
    im.paste(b.crop((l,85,l+wd,805)).resize((W[i],648)),(x,0)); im.paste(A1[i],(x,648),A1[i]); im.paste(A2[i],(x,1296),A2[i]); x+=W[i]
im.save('/root/w/kopf.png')
