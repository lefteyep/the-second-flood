exec(open('patch1.py').read().split("rep(\"from footbase")[0])
rep("np.arange(len(L)),L)-755)*tuch.K","np.arange(len(L)),L))*tuch.K")
rep("cl=lambda m:tuch.binary_erosion(tuch.binary_opening(m,iterations=1),iterations=2)","cl=lambda m:tuch.binary_erosion(tuch.binary_closing(np.pad(tuch.binary_opening(m,iterations=1),9),iterations=5)[9:-9,9:-9]&B.fg&~B.blue,iterations=2)")
rep("~B.box(712,800,0,941),box=(560,770,540,820)","(B.xx<733+(y-600)*.09),box=(560,770,540,820)")
rep("A(1.,.80,.645)","A(1.,.785,.60)")
rep("LWOOL=","LWOOL=.93*")
rep("[.74,.88,1.,.97,.76,.46,.20,.03]","[.66,.84,1.,.93,.72,.47,.22,.03]")
rep("5.2),(.14,.43,16,5.6),(.29,.60,18,5.9),(.45,.77,19,6.1),(.61,.94,19,6.3)","4.9),(.14,.43,16,5.1),(.29,.60,18,5.4),(.45,.77,19,5.6),(.61,.94,19,5.8)")
rep("metal(p,seed,STEEL,k,.32,.8,.40)","metal(p,seed,STEEL*A(.80,.83,.87),k,.25,.8,.42)")
rep("150.5,131.,121.]","150.,129.,118.]")
rep("[9.2,9.8,11.4,13.9,16.6,19.6,20.2,17.8])*(1-.05*as_)","[9.2,9.8,11.4,14.4,18.2,21.6,22.6,21.2])*(1-.10*as_)")
rep("P=C(-.6+r*.93*c,r*1.02*s,z)","P=C(-.6+r*.93*c,r*lerp(1.02,1.0,bk)*s,z)")
rep("end=156.0+15.5*np.clip(as_/.86,0,1.15)**1.12","end=154.6+14.5*np.clip(as_/.86,0,1.15)**1.1")
rep("metal(p,70,STEEL,.80,.75,.9,.50)","metal(p,70,STEEL,.52,.75,.9,.50)")
rep("R=2.45; q=r*R","R=2.85; q=r*R"); rep("g_(q-2.1,.18)","g_(q-2.5,.18)"); rep("g_(q-1.75,.1)","g_(q-2.1,.1)"); rep("metal(p,75,GOLD*.55","metal(p,75,hexc('#8f6c49')*.6")
# sleeve
i=s.index("    fo=lambda t,a:arm.crump(a,t*230"); j=s.index("    B='foreL'; f=nrm")
s=s[:i]+'''    fo=lambda t,a:arm.crump(a,t*230,51,1.25,.55,.6)*sst(.0,.25,t)*c_
    q=tube(Cc,lambda t:np.interp(t,[0,.12,.35,.6,.78,.90,.96,1],[4.7,5.3,6.0,7.2,8.3,8.7,7.9,6.3])*c_,900,320,up=(1,0,0),bone='armL',name='sleeve',disp=fo)
    P=q.v-A(0,0,0); d,f,z=P[:,1]*100,P[:,0]*100,P[:,2]*100; y=ypx(SH_,z); n=q.normals(); wf=np.clip(n[:,0],0,1)**2; wb=np.clip(-n[:,0],0,1)**2; ws=np.clip(n[:,1],0,1)**2+.02; w=np.stack([wf,ws,wb]); w/=w.sum(0); L=[tex('sf')(SH_.cx[0]+d/tuch.K,y),tex('ss')(SH_.cx[1]-(f-X0)/tuch.K,y),tex('sb')(SH_.cx[2]-d/tuch.K,y)]; rel=sum(q_[0]*w_[:,None] for q_,w_ in zip(L,w)); h=sum((q_[1]+q_[2])*w_ for q_,w_ in zip(L,w))
    WA=lambda P:(lambda t:{'armL':1-t,'foreL':t})(sst(-.05,.06,(P-EL)@nrm(WR-SH))); q.v=q.v+n*(h*c_)[:,None]; a_,b_=fuzz(q,30,.8); q.col=LWOOL*rel*(1+.07*a_+.10*b_)[:,None]; q.rough=np.clip(.92+.04*b_,.85,1); q.metal[:]=0; q.team[:]=0; q.mat='pad'; q.wfun=WA; both(q)
'''+s[j:]
rep("both(tooled(lea(p,53,GLOVE,1.,.9),153,85.))",'''both(tooled(lea(p,53,GLOVE,1.,.9),153,85.,.5))
    for k_,(s0,bw,bk_) in enumerate(((8.6,1.15,1),(12.6,1.15,1),(L-3.2,.8,0))):     # two buckled straps and the seam roll at the wrist
        a,v=grid(620,60,-np.pi,np.pi,0,1,wrap=True); vv=(v-.5)*2*bw; e=(1-np.abs(2*v-1))*bw; P=q3(a,s0+vv,rd(s0+vv)+.85-.25*(2*v-1)**2); q=sheet(P,.35*c_,(.09*sst(.45,.25,e)-.06*g_(e-.45,.08)+.05*np.sin(a*3+k_))*c_,wu=True,c=cc,bone=B,name='strap'); lea(q,54+k_,GLOVE,1.35,1.); both(q)
        if bk_:
            n0=len(parts)
            a0=1.9-.5*k_; o=q3(A(a0),A(s0),rd(A(s0))+1.0)[0]; n=nrm(f*np.cos(a0)+sd*np.sin(a0)); buckle(o,np.cross(n,axl),axl,n,3.0,3.3,.24,56+k_,None,B); nb=parts[n0:]; parts.extend([x.mirror() for x in nb])''')
fn('legs','''
def legs():
    P=arm.make(ek.Q,('leg','seat'),True,False); P=[p for p in P if p.bone[-1] in 'LR' and p.bone[:4] in('thig','shin','foot') and p.name not in('hand','wrist','strap','seat','buckle')]
    for p in P:
        sg=1 if p.bone[-1]=='L' else -1; z=p.v[:,2]
        if p.name in('boot','sole'):
            p.v=p.v.copy(); z0=z*100; p.v[:,1]-=sg*.058*sst(.62,.30,z); p.v[:,0]+=.022*sst(.62,.30,z); n=np.nan_to_num(p.normals()); d=p.v[:,1]*100*sg; f=p.v[:,0]*100; y=ypx(SH_,z0); m=n*A(1,sg,1); w=np.stack([np.clip(m[:,0],0,1)**2,np.abs(m[:,1])**2+.03,np.clip(-m[:,0],0,1)**2+.3*np.clip(m[:,2],0,1)*0]); w/=w.sum(0); L=[tex('bf')(SH_.cx[0]+d/tuch.K+3,y),tex('bs')(SH_.cx[1]-(f-X0)/tuch.K,y),tex('bb')(SH_.cx[2]-d/tuch.K,y)]
            rel=sum(a[0]*b[:,None] for a,b in zip(L,w)); h=sum((a[1]+a[2])*b for a,b in zip(L,w)); lea(p,90,hexc('#372b24'),1. if p.name!='sole' else .75,.4); k=sst(26,22,z0); p.v=p.v+n*(h*k*c_*(p.name=='boot'))[:,None]; p.col=p.col*lerp(np.ones(3),rel**.85,k[:,None]); p.rough+=.10*sst(.12,.02,z)
        elif p.name=='trouser': p.v=p.v.copy(); q=sst(.62,.30,z); p.v[:,1]-=sg*.058*q; p.v[:,0]+=.022*q; lea(p,92,hexc('#2b2420'),1.,.1); p.rough[:]=.85; p.f=p.f[(p.v[p.f][:,:,2]<.82).all(1)]
    add(*P)
''')
rep("HL=138.; GRIP=52.","HL=147.; GRIP=52."); rep("HR,HS=.86,.66","HR,HS=1.02,.78"); rep("H0=HL-17.*HR","H0=HL-17.6*HR")
rep("head_centre_from_grip=round((HL-8.8*.86-GRIP)*.01,3),head_length=.28,head_radius=.077","head_centre_from_grip=round((HL-9.4*1.02-GRIP)*.01,3),head_length=.33,head_radius=.092")
open('tam.py','w').write(s)
t=open('tuch.py').read().replace("binary_opening,binary_erosion","binary_opening,binary_closing,binary_erosion"); open('tuch.py','w').write(t)
