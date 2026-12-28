"""umhang2: the cape as torn cloth on the left shoulder with strips over the back (python umhang2.py builds umhang2.pkl);
tausch(P): puts it on the painted warrior, paints the skin that is now visible; axt(P): bigger axe with a bright edge"""
import re,inspect,pickle,os,sys,numpy as np
import orc
from orc import *
from scipy.spatial import cKDTree
def quelle():
    s=inspect.getsource(orc.cape_sd).replace('def cape_sd','def cape2_sd')
    def r(a,b):
        nonlocal s; assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
    r('c1=a1*9.5+w*1.0','c1=a1*3.0+w*.7'); r('c2=a2*7.5+w*1.3','c2=a2*2.5+w*.8'); r('return 7.6*h+2.6*h2','return 7.*am*(t*r(c1)+(1-t)*r(c2))+1.6*(t*r(c1*2.3+1.3)+(1-t)*r(c2*2.3+.7))+1.2*noise(P,.012,55)'); r('r=lambda c:np.abs(np.sin(c*np.pi/2))**.62*2-1.25','r=lambda c:np.exp(-((((c+1)%2)-1)/.30)**2)-.2'); r('gaussian_filter(bd,4/3.5*1.6)','gaussian_filter(bd,8.)')
    r('drape(pc(742,0,298),(140,122,116),1','drape(pc(742,0,304),(130,112,104),1'); r('False,40.),14.)','False,40.),9.)'); r('arm_sd(True,3.5,False,40.)[0],13.)','arm_sd(True,3.5,False,40.)[0],9.)'); r('arm_sd(False,3.5,False,40.)[0],13.)','arm_sd(False,3.5,False,40.)[0],9.)')
    r("hl=(q-.95)*18-16*sst(40,120,z-zh); return np.maximum(np.maximum(e,n),hl)*.55","""hl=(q-.80)*18-13*sst(40,120,z-zh)
        rr=ragged(P,.034,71+layer*5,1.); top=np.clip((805-z-190)/230,0,1); yb=np.interp(top,[0,.18,.45,.75,1.],[-40,-14,20,50,72])+layer*16      # diagonal torn edge over the back: right shoulder and back muscles are free
        k1=(yb-y)+rr*np.interp(top,[0,1],[10,34]); k2=(-n)-(17+7*noise(P,.05,72)); k2=np.where(x>-10,k2,k2+30)      # a rough rim round the neck holds it
        k3=np.full(len(P),99.)
        for y0,sl,w0,t0,t1,sd in ((-26,-88,13,.05,.86,81),(6,-74,10,.30,1.12,83)):
            yc=y0+sl*(top-t0)+9*noise(P*[1,.2,1],.02,sd); wd=w0*np.clip((t1-top)/(t1-t0),0,1)**.55+rr*4; k3=np.minimum(k3,np.where((top>t0-.12)&(x<20),np.abs(y-yc)-wd,99.))
        keep=np.minimum(np.minimum(k1,k2),k3 if not layer else 99.); return np.maximum(np.maximum(np.maximum(e,n),hl),keep)*.55""")
    s=re.sub(r'\+\.8\*wr\(P,\.04,21,\.8\)','',s); return s
exec(quelle(),globals())
def baue(k): return cape2_sd(V*(.75 if not k else .8),k).mesh('cape','chest',RED,1,400,rough=.86,team=1.)
def cav(v,N,r=14):
    """hollow (+) or raised (-) in mm, from the neighbourhood"""
    s=v[::6]; t=cKDTree(s); q=s[t.query(v,40,workers=4)[1]].mean(1); return ((q-v)*N).sum(1)*1000
def tausch(P):
    old=np.concatenate([p.v[::5] for p in P if p.name=='cape']); T=cKDTree(old); new=pickle.load(open('/root/w/umhang2.pkl','rb')); out=[]
    ov=np.concatenate([p.v[::2] for p in P if p.name=='cape']); ot=cKDTree(ov); oc=np.concatenate([p.col[::2] for p in P if p.name=='cape']); keep=np.concatenate([(np.asarray(p.team)*np.ones(len(p.v)))[::2] for p in P if p.name=='cape'])>.8; ot=cKDTree(ov[keep]); oc=oc[keep]; m=np.exp(np.log(np.maximum(oc.mean(1),1e-3)).mean())
    for lg,p in enumerate(new):      # cloth: painted weave as a trace, light from the new big folds, dirt
        N=p.normals(); c=np.clip(cav(p.v,N)/3.2,-1.4,1.4); l=np.maximum(oc[ot.query(p.v,workers=4)[1]].mean(1),1e-3); Q=p.v/K; g=.30*(l/m)**.22*np.exp(-.75*c)*(1+.16*noise(Q,.05,5)+.12*noise(Q,.22,6)); d=np.clip(noise(Q,.022,8)*1.4-.15,0,1); g*=1-.30*d; g*=1+.17*noise(Q*[1,1,.10],.33,12)+.10*noise(Q*[.12,.12,1],.40,13)
        x_,y_,z_=Q.T; top=np.clip((805-z_-190)/230,0,1); d1=y_-np.interp(top,[0,.18,.45,.75,1.],[-40,-14,20,50,72])-6-16*lg; p_=745-x_; d2=z_-(805-np.interp(p_,[540,560,600,640,690,740,780,820,850,890],[446,440,418,390,354,352,384,408,440,474])); ed_=np.where(x_<30,np.minimum(d1,d2),d2); b_=np.round((y_-y_.min())/5).astype(int); lo=np.full(b_.max()+1,1e9); bk=x_<30; np.minimum.at(lo,b_[bk],z_[bk]); lo=np.where(lo>1e8,-1e9,lo); ed_=np.where(bk,np.minimum(ed_,z_-lo[b_]),ed_); tr=np.clip((24+9*noise(Q,.05,14)-ed_)/5,0,1); print('trim share',lg,(tr>.5).mean().round(3)); g=g*(1-.25*np.clip((60-ed_)/60,0,1))
        # woven dark bands with teeth, a pattern that no skin has
        bn=np.zeros(len(Q)); u_=y_+.35*z_+3*noise(Q,.03,61)
        for z0,w0,tz in ((520,9,13),(585,5,0),(455,7,11)):
            c_=z_-z0-.28*y_-4*noise(Q,.02,62); th=tz*(1-np.abs(((u_/15)%1)*2-1)); bn=np.maximum(bn,np.clip((w0+th-np.abs(c_)-np.where(c_>0,th,0))/1.6+.4*noise(Q,.3,63),0,1))
        bn*=np.where(x_<60,1,0)*(1-tr); g=g*(1+.20*np.sign(np.sin(z_*1.1))*np.sign(np.sin((x_+y_)*1.1)))
        tr=np.maximum(tr,.93*bn*np.clip(1.15+.5*noise(Q,.11,64),.55,1))
        p.col=(np.repeat(g[:,None],3,1)*(1-tr[:,None])+np.array([.034,.020,.012])*np.clip(1+.6*noise(Q,.18,15),.3,1.8)[:,None]*tr[:,None]).astype('f4'); p.team=1-tr; p.saum=tr; p.rough=np.full(len(p.v),.84); p.torn=True
    B=[p for p in P if p.name in('body','arm') and len(p.v)>5000]; S=np.concatenate([p.col[::7][T.query(p.v[::7],workers=4)[0]>.08] for p in B]); L=S.mean(1); a,b=np.percentile(L,[62,92]); base=np.median(S[(L>a)&(L<b)],0); print('skin base',base.round(3),[ (p.name,len(p.v)) for p in B])
    rg=np.random.default_rng(5)
    for p in B:
        d=T.query(p.v,workers=4)[0]; Q=p.v/K; w=np.clip((.062-d)/.022+.35*noise(Q,.05,11),0,1); i=np.flatnonzero(w>0)
        if not len(i): continue
        v=p.v[i]; q=Q[i]; N=p.normals()[i]; c=np.clip(cav(p.v,p.normals())[i]/2.6,-1.5,1.5); n1,n2,n3=noise(q,.018,21),noise(q,.07,22),noise(q,.30,23); g=np.exp(-.62*c+.18*n1+.18*n2+.18*n3); col=base*g[:,None]; dk=np.clip(noise(q,.03,25)*1.5-.3,0,1)[:,None]; col=col*(1-.35*dk)*np.array([1.,1.,1.]); yl=np.clip(-c,0,1)[:,None]*.25; col=col*(1+yl*np.array([.35,.2,-.1]))
        for _ in range(9):      # old scars
            o=q[rg.integers(len(q))]; dr=rg.normal(0,1,3)*[.4,1,1]; dr/=np.linalg.norm(dr); s=(q-o)@dr; off=np.linalg.norm(q-o-s[:,None]*dr+3*noise(q,.06,31)[:,None]*np.array([.3,1,.3]),axis=1); ln=rg.uniform(16,38); m_=np.clip(1.5-off/ (2.1*np.sqrt(np.clip(1-(s/ln)**2,1e-4,1))),0,1)*(np.abs(s)<ln); col=col*(1-m_[:,None])+m_[:,None]*np.array([.34,.27,.13])*.55
        p.col=p.col.copy(); p.col[i]=p.col[i]*(1-w[i,None])+col*w[i,None]
        for at,val in(('rough',.62),('metal',0.),('team',0.)):
            x=(np.asarray(getattr(p,at))*np.ones(len(p.v))).copy(); x[i]=x[i]*(1-w[i])+val*w[i]; setattr(p,at,x)
        print('skin painted',p.name,p.bone,round(len(i)/len(p.v),2))
    for p in P:
        if p.name!='cape': out.append(p)
    P[:]=out+new; return P
def axt(P,f=1.42):
    H=[p for p in P if p.name=='axehead'][0]; c=(H.v.min(0)+H.v.max(0))/2
    for p in P:
        if p.name in('axehead','axeblade'):
            r=np.linalg.norm(p.v-c,axis=1); p.v=c+(p.v-c)*(f if p.name=='axeblade' else 1.22)
            if p.name=='axeblade':
                h=-p.v[:,2]/K; x_=p.v[:,0]/K; q=np.round((x_-x_.min())/4).astype(int); top=np.full(q.max()+1,-1e9); np.maximum.at(top,q,h); lim=np.percentile(h,97)-60; e=np.clip(1-(top[q]-h)/(36+10*noise(p.v/K,.06,3)),0,1)**.7*(top[q]>lim)*(.8+.2*np.clip(noise(p.v/K,.2,4),-1,1)); p.col=p.col*(1-e[:,None])+e[:,None]*np.array([.50,.50,.49]); 
                for at,val in(('rough',.34),('metal',.95)): x=np.asarray(getattr(p,at))*np.ones(len(p.v)); setattr(p,at,x*(1-e)+val*e)
    return P
if __name__=='__main__':
    from multiprocessing import get_context
    with get_context('fork').Pool(2) as pool: R=pool.map(baue,[0,1],1)
    pickle.dump(R,open('/root/w/umhang2.pkl','wb'),4); print([len(p.v) for p in R])
