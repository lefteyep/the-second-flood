"""Ogre: colour and fine relief straight from the painted sheet, one class at a time (hide, cloth, iron, wood); gaps under other things are filled from the nearest painted spot of the same class"""
import pickle,os,sys,numpy as np; import oger as w; from oger import *; from scipy.ndimage import gaussian_filter as Gs,binary_erosion as er,binary_dilation as di
lin=(S8/255.)**2.2; L8=S8.mean(2); R8,G8,B8=S8.transpose(2,0,1); Hh,Ww=L8.shape; UU,RR=np.meshgrid(np.arange(Ww),np.arange(Hh)); bg=(np.abs(S8-128).max(2)<20)|((np.abs(R8-G8)<6)&(np.abs(G8-B8)<6)&(L8>100)&(RR<835))
VIEW=dict(f=(4,576),s=(577,987),b=(988,1503)); orange=di((R8>150)&(R8>G8*1.7)&(B8<70),iterations=1); red=di(binary_opening(rot_,iterations=1),iterations=2)
skin=~bg&~red&~orange&(G8>R8*.80)&(B8<R8*.92)&(L8>16)&(RR>300)
horn=di((L8>125)&(R8>G8*1.04)&(R8>B8*1.25)&(RR>370)&(RR<420),iterations=1)
def box(m,*b):
    for a,c,d,e in b: m[d:e,a:c]=0
    return m
sk=skin.copy(); box(sk,(222,372,340,456),(212,250,330,372),(330,376,330,372),(577,700,300,455),(214,386,530,652),(590,645,530,652),(1222,1345,300,560)); sk=binary_opening(sk,iterations=1)
kopf=~bg&~red&~horn; box(kopf,(221,271,374,433),(322,373,374,433),(594,653,372,431)); kopf&=~((L8<62)&(RR<362)&(np.abs(R8-B8)<22)); kopf=er(kopf,iterations=1)
kopf_=np.zeros_like(kopf); kopf_[352:456,224:370]=1; kopf_[338:372,216:252]=1; kopf_[338:372,328:372]=1; kopf_[332:454,578:694]=1; kopf&=kopf_
iron=~bg&~red&~orange&(L8<150)&(R8<=B8*1.45); ik=np.zeros_like(iron)
for a,b_,c,d in((236,344,88,226),(836,948,88,250),(1228,1336,88,545)): ik[c:d,a:b_]=1
hk=np.zeros_like(iron)
for a,b_,c,d in((215,385,245,330),(120,215,255,300),(385,470,255,300),(650,860,240,300),(1100,1225,250,320),(1345,1410,250,320)): hk[c:d,a:b_]=1
# scars: the reddish strokes of the painting, view by view (the belly takes them from the front, the arms from front and side)
narbe=(R8>G8*1.22)&(R8>55)&(R8-B8>22)&~red&~orange&~horn&~bg; NB=dict(body=dict(f=((155,226,500,576),(365,440,505,576),(410,436,660,690)),s=((822,880,642,674),),b=((1165,1190,605,640),)),arm=dict(f=((30,76,490,576),(505,566,490,596)),s=((765,886,420,586),),b=()))
def narben(nm):
    o={}
    for k,(a,b) in VIEW.items():
        m=np.zeros(L8.shape,np.float32)
        for x0,x1,y0,y1 in NB[nm][k]: m[y0:y1,x0:x1]=narbe[y0:y1,x0:x1]
        t=Gs(binary_opening(Gs(m,1.2)>.28).astype(np.float32),1.0); d=np.where(t>.3,np.log(L8+6)-Gs(np.log(L8+6),5),0); o[k]=(np.dstack([t,t,t,d])[:,a:b],a)
    return o
def fuell(im,ok):
    """soft inpainting: wider and wider means of the painted spots, plus a little grain of the same hide"""
    d,i=EDT(~ok,return_indices=True); near=im[i[0],i[1]]; o=near.copy(); w0=ok.astype(np.float32); done=np.zeros(ok.shape,np.float32)
    acc=0; tot=0
    for s_,k in((5,1.),(14,.12),(40,.01)): w_=Gs(w0,s_); acc=acc+k*np.dstack([Gs(im[...,c]*w0,s_) for c in range(3)]); tot=tot+k*w_
    m=acc/np.maximum(tot,1e-7)[...,None]; g=np.random.default_rng(1).normal(0,1,ok.shape); g=Gs(g,1.6)*4+Gs(g,4)*9; f=np.clip(d/4,0,1)[...,None]; return lerp(near,m*np.exp(.16*g)[...,None],f)
def hol(im,u,v): return np.stack([map_coordinates(im[...,k],[v,u],order=1,mode='nearest') for k in range(im.shape[2])],1) if im.ndim==3 else map_coordinates(im,[v,u],order=1,mode='nearest')
def quelle(mask,sig,flat=.6):
    """per view: filled colour with the painted light taken out, and the fine relief"""
    o={}
    for k,(a,b) in VIEW.items():
        m=np.zeros_like(mask); m[:,a:b]=mask[:,a:b]
        if m.sum()<50: continue
        c=fuell(lin,m)[:,a:b]; l=np.log(c.mean(2)+.003); lo=Gs(l,sig); c=c*np.exp(-flat*(lo-np.median(l[m[:,a:b]])))[...,None]; far=EDT(~m)[:,a:b]; h=np.clip(l-Gs(l,6),-1,1)*np.exp(-(far/9)**2); o[k]=(np.dstack([c,h]),a)
    return o
def proj(p,Q,pw=2.5,cen=0.):
    q=p.v/K; n=np.nan_to_num(p.normals()); W=np.clip(np.stack([n[:,0],np.abs(n[:,1])*.9,-n[:,0]],1),0,1)**pw+1e-5; W/=W.sum(1,keepdims=True); r=np.clip(G0-q[:,2],0,Hh-1); o=0
    for i,k in enumerate('fsb'):
        if k not in Q: W[:,i]=0
    W/=np.maximum(W.sum(1,keepdims=True),1e-9)
    for k,u,i in(('f',C0+q[:,1],0),('s',X0-q[:,0],1),('b',ub(q[:,1]),2)):
        if k not in Q: continue
        im,a=Q[k]; o=o+hol(im,np.clip(u-a,0,im.shape[1]-1),r)*W[:,i:i+1]
    return o[:,:3],o[:,3],n
def kante(p,it=12):
    import copy; q=copy.copy(p); n=np.nan_to_num(p.normals()); q.v=p.v.copy(); q.smooth(it); h=((p.v-q.v)*n).sum(1); return np.clip(h/(np.percentile(np.abs(h),88)+1e-6),-1,1)
def eisen(p,c=None,h=None,tone=1.):
    e=kante(p,26); e=np.sign(e)*np.clip(np.abs(e)-.25,0,1)*1.33; q=p.v/K; n1=noise(q,.05,41); n2=.5*noise(q,.22,42); base=np.array([.044,.044,.046]); g=np.exp(.30*n1+.35*n2)[:,None]; own=base*g
    if c is not None: y=c.mean(1,keepdims=True); own=lerp(own,(c/np.median(y))*.044,.8)
    ro=np.clip(noise(q,.035,43)*1.8+.7*noise(q,.15,44)-.25,0,1)[:,None]*.75; own=lerp(own,np.array([.085,.034,.014])*g,ro)
    p.col=np.clip(own*tone+np.array([.15,.148,.142])*(np.clip(e-.25,0,1)**1.5)[:,None],0,.5)*(1-.55*np.clip(-e,0,1))[:,None]; p.rough=np.clip(.76-.20*np.clip(e,0,1)+.1*ro[:,0],.5,.95); p.metal=0*p.metal+.5*(1-ro[:,0])
def clean(p):
    """faces that use a point twice make the simplifier hang"""
    f=p.f; 
    if f.shape[1]==4:
        s=np.sort(f,1); bad=(s[:,1:]==s[:,:-1]).any(1); L=[]
        for q in f[bad]:
            u=list(dict.fromkeys(q.tolist())); len(u)==3 and L.append(u+[u[-1]])
        f=np.concatenate([f[~bad],np.array(L,int).reshape(-1,4)])
    else: s=np.sort(f,1); f=f[(s[:,1:]!=s[:,:-1]).all(1)]
    z=p.v[f]; a=np.linalg.norm(np.cross(z[:,1]-z[:,0],z[:,2]-z[:,0]),axis=1)+(np.linalg.norm(np.cross(z[:,2]-z[:,0],z[:,3]-z[:,0]),axis=1) if f.shape[1]==4 else 0); p.f=f[a>1e-13]; return p
HAUT=float(os.environ.get('HAUT','1.12'))
def main():
    P=w.load(); Qs=quelle(sk,34,.42); Qk=quelle(kopf,22,.75); Qh=quelle(~bg&~red&~orange&(L8<95)&(np.abs(R8-B8)<26)&hk,20,.7); Qi=quelle(iron&(ik>0),30,.75); lt=np.log(L8+6); 
    red_=er(rot_&(L8>30),iterations=1); Qt=quelle(red_,16,.8); out=[]
    for p in P:
        nm=p.name; q=p.v/K
        if nm=='body':      # the belly gives way for the grate: a pocket behind it and a soft swollen rim of skin around it
            cg=w.qc(600,8,592); e=(np.hypot((q[:,1]-cg[1]+1)/71,(q[:,2]-cg[2]+2)/55)-1)*60; v_=q[:,0]>cg[0]-55; n0=np.nan_to_num(p.normals()); s_=lambda a,b,t:(lambda u:u*u*(3-2*u))(np.clip((t-a)/(b-a),0,1)); p.v=(p.v+n0*(np.where(v_,-19*(1-s_(-6,1.5,e))+4.2*np.exp(-((e-6)/5.5)**2),0)*K)[:,None]).astype(p.v.dtype); q=p.v/K;
        if nm in('body','arm'):
            c,h,n=proj(p,Qs); y=c.mean(1); c=c*HAUT; e=kante(p,30); po=.6*noise(q,.55,71)+.4*noise(q,1.1,72); c=c*np.exp(.10*e+.07*po)[:,None]*np.array([.95,1.12,.84]); r=G0-q[:,2]; dirt=np.clip((r-735)/110+.5*noise(q,.04,3),0,1)*.45; c=lerp(c,c.mean(1,keepdims=True)*np.array([.85,.62,.40]),dirt[:,None]); ns,nh,_=proj(p,narben(nm),4.); t=np.clip(ns[:,0]*1.5,0,1); rand=np.clip(1-np.abs(t-.45)/.4,0,1); yy=c.mean(1,keepdims=True); c=lerp(c,np.array([.235,.088,.058])*np.exp(1.0*np.clip(nh,-.6,.6))[:,None],(.88*t)[:,None]); c=c*(1-.35*rand*(1-t))[:,None]; h=h*(1-t)+t*(1.7+1.4*nh); p.col=np.clip(c,0,.6); p.rough=np.clip(.68-.08*e,.55,.85); p.v=p.v+n*((1.15*h+.10*po)*K)[:,None]
        elif nm=='head':
            q2=p.v.copy(); c,h,n=proj(p,Qk,3.); c=c*HAUT*np.array([.94,1.10,.84])*.95; y=c.mean(1); po=noise(q,.9,71); p.col=np.clip(c*np.exp(.06*po+.10*kante(p,20))[:,None],0,.6); p.rough=0*p.rough+.62; p.v=p.v+n*((.75*h+.06*po)*K)[:,None]
        elif nm in('cape','loinF','loinB','sash','knot','tail'):
            c,h,n=proj(p,Qt); y=c@np.array([.8,.1,.1]); y=y/np.median(y); f=.36*np.clip(y,.25,2.4)**.8; r=G0-q[:,2]; e=kante(p,8); f=f*np.exp(.16*e+.10*noise(q*[1,1,.2],.9,5)); hem=cover(q,None) if nm=='cape' else -40+0*r; d=np.clip(1.1+hem/14+.6*noise(q,.05,7),0,1)*.45+np.clip(noise(q,.022,8)*1.5-.4,0,1)*.3; 
            if nm!='cape': d=np.clip((r-730)/110+.4*noise(q,.05,9),0,1)*.45
            p.col=np.clip(lerp(f[:,None]*np.array([1,.98,.95]),f[:,None]*np.array([.42,.30,.20]),d[:,None]),0,.62); p.team=1-.25*d; p.rough=0*p.rough+.9; p.v=p.v+n*(((1.45 if nm=='cape' else 1.1)*h)*K)[:,None]
        elif nm in('kamin',):
            c,h,n=proj(p,Qi); eisen(p,c,h); p.v=p.v+n*(.8*h*K)[:,None]; k=p.riss[:,None]; p.col=lerp(p.col,np.array([.95,.15,.012]),k); p.glow=.8*p.riss; i=p.innen*np.clip(1-(G0-q[:,2]-84)/70,.15,1); p.col=lerp(p.col,np.array([.9,.16,.015])*np.clip(.5+noise(q,.08,3),.15,1)[:,None],(p.innen*.75)[:,None]); p.glow=np.maximum(p.glow,p.innen*np.clip((G0-q[:,2]-90)/55,0,1)*1.6*np.clip(.6+noise(q,.08,3),.2,1)); r=G0-q[:,2]; b=np.clip((r-470)/25,0,1); p.col=p.col*(1-.6*b)[:,None]; p.rough=lerp(p.rough,.95,b); p.metal=p.metal*(1-b)
        elif nm=='glut':
            r=G0-q[:,2]; g=np.clip(.55+1.3*noise(q,.10,8)+.5*noise(q,.25,9),0,1)
            if str(p.bone)=='belly': g=.62*g*np.clip(.12+((r-546)%30)/36,0,1.)**1.6
            p.col=lerp(np.array([.05,.012,.006]),np.array([1.,.22,.02]),g[:,None]); p.glow=g*1.0
        elif nm in('beschlag','rost','chain','rivet','band','stud'): eisen(p,None,None,1.25 if nm in('chain','rivet') else 1.); 
        elif nm in('amboss','haft','knauf'):
            Rm=np.stack([A(0,0,1.),A(1.,0,0),A(0,1.,0)],1); s_=((p.v/K-grip(False))@Rm)/HK+HG; c=hol(np.dstack([fuell(lin,~er(~(~bg),iterations=2)&~bg&(UU>1418)),np.log(L8+6)-Gs(np.log(L8+6),5)]),s_[:,0],np.clip(-s_[:,1],0,Hh-1)); h=np.clip(c[:,3],-1,1); c=c[:,:3]; n=np.nan_to_num(p.normals())
            if nm=='haft': e=kante(p); y=c.mean(1,keepdims=True); p.col=np.clip(c/np.median(y)*.052*np.exp(.4*e+.25*noise(q*[.05,1,1],.6,3))[:,None]*np.array([1.05,.98,.88]),0,.4); p.rough=0*p.rough+.82; p.metal=0*p.metal
            else: eisen(p,c,h,1.15); p.metal=p.metal*1.1
        elif nm in('mane','unterfell'):
            c,h,n=proj(p,Qh); g=c.mean(1,keepdims=True); g=g/np.median(g)*.021*(p.col.mean(1,keepdims=True)/np.median(p.col.mean(1)))**.8; p.col=np.clip(g*np.array([1.1,1.,.92])*(1. if nm=='mane' else .75),0,.2); p.v=p.v+n*(((2.2*h) if nm=='unterfell' else 0*h)*K)[:,None]; p.rough=0*p.rough+.8
        elif nm=='claw': p.col=np.clip(np.array([.042,.036,.032])*np.exp(.5*noise(q*[.4,1,1],.4,3)+.35*kante(p))[:,None],0,.3); p.rough=0*p.rough+.45
        elif nm in('tusk','tooth'): z=p.v[:,2]; t=(z-z.min())/np.ptp(z); st=1+.45*noise(q*[1,1,.10],.45,61)+.35*noise(q*[1,1,.12],1.1,62); p.col=np.clip(lerp(np.array([.13,.078,.040]),np.array([.48,.37,.23]),(t**.8)[:,None])*np.clip(st,.45,1.5)[:,None],0,1); p.rough=0*p.rough+.46
        out.append(p)
    for p in out:
        for a in('col','rough','metal','glow','team'): setattr(p,a,np.nan_to_num(getattr(p,a)))
    out=[clean(p) for p in out]
    pickle.dump(out,open('/root/o/gemalt.pkl','wb'),4); print({p.name:tuple(np.median(p.col,0).round(3)) for p in out})
    Image.fromarray(np.concatenate([sk[:,:1420]*255,kopf[:,:1420]*255]).astype(np.uint8)).save('masken.png')
if __name__=='__main__': main()
