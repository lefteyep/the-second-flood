"""werfer08.py: version 0.8 of the axe thrower after Paulo's verdict: painted_w.pkl -> painted_w8.pkl"""
import pickle,numpy as np,werfer as w; from werfer import *; from scipy.spatial import cKDTree
P=pickle.load(open('/root/w/painted_w.pkl','rb')); OUT=[]; ax={'axtkopf':0,'stiel':0,'wrap':0}; weg=(0,4); f=.87
fb=w.beam; 
for p in P:
    if p.name in ax and str(p.bone)=='chest':
        k=ax[p.name]; ax[p.name]+=1
        if k in weg: continue
        t=q3(*FAN[k][0])*K; d=nrm(q3(*FAN[k][1])-q3(*FAN[k][0])); p.v=p.v+d*.02
        if p.name=='axtkopf': c=(p.v.min(0)+p.v.max(0))/2; p.v=c+(p.v-c)*f
    OUT.append(p)
P=OUT; g=gripR()*K
for p in P:
    if str(p.bone)=='itemR':
        if p.name=='axtkopf':      # head larger, the grip stays in the hand; bright worn cutting edge
            c=p.v.mean(0); p.v=g+(p.v-g)*np.array([1.25,1.25,1.5]); h=-p.v[:,2]/K; x=p.v[:,0]/K; q=np.round((x-x.min())/4).astype(int); top=np.full(q.max()+1,-1e9); np.maximum.at(top,q,h); e=np.clip(1-(top[q]-h)/(17+5*noise(p.v/K,.06,3)),0,1)**.7*(top[q]>np.percentile(h,97)-30); e=e*(.8+.2*noise(p.v/K,.2,4)); p.col=p.col*(1-e[:,None])+e[:,None]*np.array([.46,.46,.45])
            for at,val in(('rough',.36),('metal',.95)): y=np.asarray(getattr(p,at))*np.ones(len(p.v)); setattr(p,at,y*(1-e)+val*e)
        else: p.v=g+(p.v-g)*np.array([1.25,1.,1.])
    if p.name=='cape':      # dark leather trim along hem and collar, so the team cloth stands off the skin
        q=p.v/K; x,y,z=q.T; s=X0-x; ay=np.abs(y); hem=np.interp(s,[545,570,600,640,680,720,760,800,840],[455,448,420,388,372,392,432,470,492])+18*sst(105,140,ay); d=np.clip((z-(G0-hem)),-50,99); r=G0-z; n=(s-np.interp(r,[230,265,295,340,390,430,455],[640,622,594,573,563,558,552])); m=np.maximum(np.clip((25+7*noise(q,.05,3)-d)/4,0,1),np.clip((13+3*noise(q,.06,4)-n)/3,0,1)); l=np.clip(p.col.mean(1)/np.median(p.col.mean(1)),.4,1.7); p.col=p.col*(1-m[:,None])+(np.array([.040,.024,.014])*l[:,None])*m[:,None]; p.team=np.asarray(p.team)*np.ones(len(q))*(1-m); print('trim',round((m>.5).mean(),2))
    if p.name in('loinF','loinB'):      # hangs bent, each strip a little differently
        q=p.v/K; z=q[:,2]; u=np.clip((z.max()-30-z)/np.ptp(z),0,1); sg=1 if p.name=='loinF' else -1; a=noise(np.stack([q[:,1],0*z,0*z],-1),.035,7); q[:,0]+=sg*(34*u**1.8+(15*a+9*np.sin(u*6+q[:,1]*.05))*u); q[:,1]+=(20+10*a)*u**1.7+5*np.sin(u*7+1)*u; p.v=q*K
b,_,wr_=arm_sd(True,2.5,False,20.); R=[]
for k,(r0,rr) in enumerate(((446,6.4),(457,7.),(468,6.6),(478,5.6))):
    a=np.linspace(0,2*np.pi,41); c0=lerp(A(X0-645,112,G0-410),A(X0-630,126,G0-470),(r0-410)/60); D=np.stack([np.cos(a),np.sin(a),.25*np.cos(a+.8)],-1); r=np.full(41,40.); [r.__isub__(np.clip(b.at(c0+D*r[:,None])-3.5,-5,5)*.7) for _ in range(40)]; t=twist(c0+D*r[:,None],rr,'armL','armband',.03,240,24,.18); t.team=np.ones(len(t.v)); t.col=np.repeat((.30*np.clip(1+.5*noise(t.v/K,.12,5),.4,1.5))[:,None],3,1); t.rough=np.full(len(t.v),.85); R.append(t)
P+=R; pickle.dump(P,open('/root/w/painted_w8.pkl','wb'),4); print(len(P))
import sys; from flat import *
s,c=scene(P,team=(.02,.20,.06)); L=[]
for y,el in((25,35),(180,50),(-60,40)): e=np.radians(el); L.append(shot(s,c,(np.cos(np.radians(y))*np.cos(e),np.sin(np.radians(y))*np.cos(e),np.sin(e)),(20,0,360),760,860,.8))
im=Image.new('RGB',(1824,688),(118,)*3); [im.paste(q,(608*i,0),q) for i,q in enumerate(L)]; im.save('/root/w/nahw.png')
