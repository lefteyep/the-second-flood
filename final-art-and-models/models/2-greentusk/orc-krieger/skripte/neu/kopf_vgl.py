"""head against the head sheet: front, left side, back; painting on top, model below; third row clay"""
import pickle,sys,feinschliff,numpy as np; from flat import *; from PIL import ImageDraw
P=feinschliff.fix(pickle.load(open('/root/w/painted.pkl','rb'))); H=[p for p in P if p.name=='head'][0]; print('head box',(H.v.min(0)/K).round(),(H.v.max(0)/K).round())
Q=[p for p in P if str(p.bone) in('head','jaw') or p.name in('cape','mane','unterfell','body')]
cx=(H.v[:,0].min()+H.v[:,0].max())/2/K; cz=(H.v[:,2].min()+H.v[:,2].max())/2/K+15
def reihe(P): s,c=scene(P); return [shot(s,c,d,(cx,2,cz),250,300,2.2) for d in((1,0,0),(0,1,0),(-1,0,0))]
A1=reihe(Q)
for p in Q: p.col=np.full_like(p.col,.32); p.team=0*np.asarray(p.team)*np.ones(len(p.v)); p.metal=np.zeros(len(p.v)); p.rough=np.full(len(p.v),.8)
A2=reihe(Q); sh=Image.open('/mnt/project-files/footmen/bilder/v3/koepfe-orc-krieger.png').convert('RGB').resize((1650,928)); im=Image.new('RGB',(1650,760+660*2),(118,)*3); im.paste(sh.crop((0,80,1650,840)),(0,0))
for r,L in enumerate((A1,A2)): [im.paste(q,(550*i,760+660*r),q) for i,q in enumerate(L)]
im.save('/root/w/kopf.png')
