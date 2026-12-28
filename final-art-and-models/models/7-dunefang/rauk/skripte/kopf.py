"""python kopf.py OUT.jpg [clay] : the head beside the head sheet, front and left profile, jaw closed by CL degrees as in the game's calm clips"""
import os,sys,rauk,sicht,numpy as np; from sdr import *; from PIL import Image
P=rauk.load(['body','head','scarf','fur']); CL=float(os.environ.get('CL','20')); clay='clay' in sys.argv
from rauk import J
def jw(v):      # same weights as game_rauk.w_head
    x,y,z=v.T/K; p=SX-x; r=FL-z; q=(p-522)/55; st=sst; return st(-2.5,3,r-lerp(259,243,q))*(1-st(577,606,p))
def turn(v,w,b,a):
    o=b*K; d=v-o; c,s=np.cos(a),np.sin(a); R=np.stack([d[:,0]*c-d[:,2]*s,d[:,1],d[:,0]*s+d[:,2]*c],1)+o; return v+(R-v)*w[:,None]
HP=float(os.environ.get('HP','-14'))      # the sheet looks further down than the bind pose
for p in P:
    if clay: p.col=np.full((len(p.v),3),.32); p.metal=np.zeros(len(p.v)); p.rough=np.full(len(p.v),.75); p.team=np.zeros(len(p.v)); p.glow=np.zeros(len(p.v))
    if p.name in('head','tongue','mane') or p.bone in('jaw',): 
        v=getattr(p,'root',p.v); w=jw(v) if p.name in('head','mane') else np.ones(len(p.v)); p.v=turn(p.v,w,J['jaw'],np.radians(CL))
s,c=sicht.scene(P); im=[]; sh=Image.open('/mnt/project-files/footmen/bilder/v4/dune/paulo/koepfe-rauk.png').convert('RGB')
W=200; u=np.radians(-HP)
for d,cen,box in(((np.cos(u),0,np.sin(u)),(100,0,754-207),(12,0,552,594)),((0,1,0),(680-583,0,754-207),(535,0,1145,594))):
    h=W*594/(box[2]-box[0]); a=sicht.shot(s,c,d,cen,W,h,3.4,'/tmp/k.png'); a=a.rotate(-HP,Image.BICUBIC) if d[1] else a
    i=Image.new('RGB',a.size,(125,125,125)); i.paste(a,(0,0),a); b=sh.crop(box).resize(a.size,Image.LANCZOS); o=Image.new('RGB',(a.width,a.height*2)); o.paste(b,(0,0)); o.paste(i,(0,a.height)); im.append(o)
o=Image.new('RGB',(sum(i.width for i in im),max(i.height for i in im))); x=0
for i in im: o.paste(i,(x,0)); x+=i.width
o.save(sys.argv[1],quality=90)
