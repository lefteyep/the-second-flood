"""joins the painted crab, the rider and the lance: alles_g.pkl (pictures) and reiter_g.pkl + teile_k.pkl (for rbau.py); small claw made smaller about its wrist, rider's tones, painted lance moved into the new hand"""
# lanze_g.pkl belongs to the OLD hand position (alt_griff.pkl), because the painted sheets were rendered there: do not make it again from the new rider.py; both lie in quelle/
import pickle,sys,numpy as np,rkrab as k; from ek import *
D=pickle.load(open('reiter.pkl','rb')); C=pickle.load(open('teile_g.pkl','rb')); L=pickle.load(open('lanze_g.pkl','rb')); alt=pickle.load(open('alt_griff.pkl','rb')); mv=D['gr']['R']+A(-.12,0,0)-alt
for p in L: p.v=p.v+mv
it=iter(L); neu=[]
for p in D['E']:
    q=next(it) if str(p.bone)=='lance' else p
    if p.name=='rope' and str(p.bone)=='lance' and p.v[:,0].mean()<1: p.col=np.clip(p.col*[.8,.72,.6],0,1); q=p      # new winding at the grip
    neu.append(q)
D['E']=neu
E,W,_,_=k.CL['L']; ax=nrm(W-E); n=np.linalg.norm(W-E)
for p in C:
    if str(p.bone) in('clawL','pinchL'): p.v=W+(p.v-W)*k.KLEIN
    elif str(p.bone)=='wristL':
        t=(p.v-E)@ax; c=E+t[:,None]*ax; f=1-(1-k.KLEIN)*np.clip(t/n,0,1.05); f=f*.92; p.v=c+(p.v-c)*f[:,None]
for p in D['P']:
    t=p.team[:,None]; p.col=p.col*(1-.38*t)
    if p.name in('pad','chest','lame','greave','vambrace') and p.col.mean()>.06: p.col=np.clip(p.col*[1.28,1.14,.92],0,1)
pickle.dump(C,open('teile_k.pkl','wb'),4)
if 'bild' not in sys.argv: pickle.dump(D,open('reiter_g.pkl','wb'),4)
for p in D['P']: del p.W
pickle.dump(C+D['P']+D['E'],open('alles_g.pkl','wb'),4)
