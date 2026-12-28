"""One 4096 sheet for every Bronzehorn building: colour c, normal n, x (rough, metal, team up to .45 / glow above .5). Everything is worked out per texel."""
import sys; sys.path.insert(0,'/root/w/ox')
from base import *; import roofpaint as rp
from PIL import Image
S=4096
RECT=dict(A=(0,0,2048,2048),B=(2048,0,1024,1024),C=(3072,0,1024,1024),ox=(2048,1024,1024,1024),ground=(3072,1024,1024,1024),col=(0,2048,1536,1024),top=(1536,2048,512,512),stone=(1536,2560,512,512),log=(2048,2048,512,1024),plank=(2560,2048,512,1024),horn=(3072,2048,512,1024),bronze=(3584,2048,512,1024),wall=(0,3072,512,1024),wache=(512,3072,512,640),dome=(512,3712,512,384),banner=(1024,3072,512,1024),lintel=(1536,3072,1024,512),amber=(1536,3584,256,512),rope=(1792,3584,128,512),pennant=(1920,3584,640,256),door=(1920,3840,256,256),glow=(2560,3072,512,1024),grass=(3072,3072,1024,512),gold=(3072,3584,512,512),plate=(3584,3584,512,512))
rp.CREAM=np.array([.60,.49,.34]); srgb=rp.srgb; RED=rp.RED; CREAM=rp.CREAM   # felt on the buildings keeps its own cream
WO=np.array([.195,.104,.050]); BAS=np.array([.112,.076,.047]); GOLD=np.array([.44,.27,.085])
def grid(n,w,h):
    """metres across and down inside a rectangle"""
    x,y,a,b=RECT[n]; u,v=np.meshgrid((np.arange(a)+.5)/a*w,(np.arange(b)+.5)/b*h); return u.ravel(),v.ravel(),(b,a)
def main(ox_npz='/root/w/tex.npz'):
    C=np.full((S,S,3),.1,F); N=np.zeros((S,S,3),F); N[...]=(.5,.5,1); X=np.zeros((S,S,3),F); X[...,0]=.9
    def put(n,c,h,rough,metal=0.,team=0.,glow=0.,w=1.,k=1.,mask=None):
        x,y,a,b=RECT[n]; g=lambda q:np.broadcast_to(np.asarray(q,float),(a*b,)).reshape(b,a); C[y:y+b,x:x+a]=np.clip(c,0,1).reshape(b,a,3); H=np.asarray(h,float).reshape(b,a); gy,gx=np.gradient(H); m=w/a; N[y:y+b,x:x+a]=nrm(np.stack([-gx/m*k,gy/m*k,np.ones((b,a))],-1))*.5+.5; t=g(team)*.45; q=g(glow); X[y:y+b,x:x+a]=np.dstack([g(rough),g(metal),np.where(q>.02,.5+.5*q,t)])
    P3=lambda u,v,s=0.:np.stack([u,v,0*u+s],-1)
    # roofs: seen from straight above, radius = way down the slope
    for n,m,k,cuts,per,panels,cover,seed in (('A',4.9,2.55,[(.015,.215),(.27,.395),(.45,.68),(.735,.80),(.86,.965)],1.15,24,.30,3),('B',3.4,2.35,[(.03,.27),(.35,.50),(.58,.90)],1.05,18,.26,5),('C',2.2,2.0,[(.05,.33),(.42,.60),(.68,.95)],.80,14,.20,7)):
        u,v,sh=grid(n,2*m,2*m); u=u-m; v=v-m; r=np.hypot(u,v); hole=.36*m if n=='A' else .30*m if n=='B' else .12*m; s=(r-hole)/(m*.985-hole); th=np.arctan2(v,u); q=dict(r1=(hole,hole),r0=(m,m),z1=.55*(m-hole),z0=0.,cuts=cuts,per=per,step=per/12,rise=per/10.5,band=(.50,.74),w=.085*k/2.3,cover=cover,panels=panels,k=k); R_=hole+(m-hole)*124/199; nz_=dict(A=17,B=13,C=9)[n]; q.update(cuts=[(-1,2)],per=2*np.pi*R_/nz_); q['step']=q['per']/12; q['rise']=q['per']/10.5; q['w']=.118*k/2.3; c,t,h=rp.art(th,np.clip(s,0,1),q,seed); pw=np.stack([u,v,0*u],-1); wq=pw+.035*np.stack([noise(pw,9,71),noise(pw,9,72),0*u],-1); fl=np.abs(noise(wq,17,73)); fl=1-np.clip(fl/.34,0,1); fl2=noise(wq,46,74); cr_=(t<.01)&(s>.05)&(s<.95); we=st(.15,.75,noise(pw,2.1,76)+.35*noise(pw,8,77))*.42; c=np.where(cr_[:,None],c*.80*(1-we)[:,None]+np.array([.19,.105,.062])*we[:,None],c); c=c*(1-.34*fl+.22*fl2+.10*noise(pw,2.3,75))[:,None]; h=h-.020*fl+.008*fl2; put(n,srgb(c),h,.93,0,t*(1-.0*s),w=2*m,k=.8)
    # riding ox, whole sheet at half size
    T=np.load(ox_npz); f=lambda a:np.dstack([np.asarray(Image.fromarray(a[...,i].astype(F)).resize((1024,1024),Image.BOX)) for i in range(a.shape[2])]); x,y,a,b=RECT['ox']; sys.argv=[sys.argv[0]]
    import glb; import pickle; T=glb.crownpaint(dict(T),pickle.load(open('/root/w/low.pkl','rb'))); import game,gear as ge; O_=pickle.load(open('/root/w/ox.pkl','rb')); ge.SEAT[:]=O_['seat']; w_,h_=int(T['C'].shape[0]*.5875),int(T['C'].shape[0]*.25); T={k:x_.copy() for k,x_ in T.items()}; tm=game.paint(O_,T['C'].shape[0],T['C'],T['O'],T['N']); T['T'][:h_,:w_]=tm[:h_,:w_]; T=glb.gamelight(T); C[y:y+b,x:x+a]=f(T['C']); N[y:y+b,x:x+a]=nrm(f(T['N'])*2-1)*.5+.5; X[y:y+b,x:x+a]=np.dstack([f(T['O'])[...,1],f(T['O'])[...,2],f(T['T'][...,None].repeat(3,2))[...,0]*.45]); OXAO=f(T['O'])[...,0]; C[y:y+b,x:x+a]*=(.55+.45*OXAO)[...,None]
    # ground: trodden earth in the middle and to the front, steppe grass outside
    u,v,sh=grid('ground',14,14); p=P3(u,v); r=np.hypot(u-7,v-7); path=np.exp(-((u-7)/1.25)**2)*st(6.5,9.,v); e=np.clip(st(5.2,3.9,r)+path+.45*noise(p,1.3,3),0,1); bl=noise(p*[3,.7,1],9,4); g=np.array([.20,.145,.055])*(1+.5*bl+.35*noise(p,2.,5))[:,None]; d=np.array([.115,.075,.042])*(1+.35*noise(p,5,6)+.25*noise(p,16,7))[:,None]; peb=st(.55,.75,noise(p,11,8,1)); d=d*(1-peb)[:,None]+np.array([.10,.10,.105])*peb[:,None]; put('ground',srgb(g*(1-e)[:,None]+d*e[:,None]),.02*noise(p,9,6)+.03*peb+.03*(1-e)*bl,.95,w=14)
    # basalt columns: six side strips, each its own stone, worn paler edges near the top
    u,v,sh=grid('col',6*.36*2,3.0); k=(u/.72).astype(int); q=P3(u*1.,v,k*3.7); lay=np.floor(v/.62+.35*np.sin(k*2.3)+.05*noise(q,3,1)); crack=np.exp(-(((v/.62+.35*np.sin(k*2.3)+.05*noise(q,3,1))%1)/.02)**2); n1=noise(q,2.2,2); n2=noise(q,13,3); n3=noise(q*[1,.25,1],22,4); lit=st(.8,0,v); c=BAS*(1+.30*n1+.30*n2+.22*n3+.25*np.sin(lay*7.1+k))[:,None]; li=st(.45,.8,noise(q,4,9))*.5; c=c*(1-li)[:,None]+np.array([.13,.125,.10])*li[:,None]; moss=st(2.0,3.0,v+.5*n1)*.6; c=c*(1-moss)[:,None]+np.array([.085,.070,.035])*moss[:,None]; c*=(1-.6*crack)[:,None]*(1+.5*lit)[:,None]; fa=(u/.36*2)%1; ed=np.exp(-(np.minimum(fa,1-fa)/.05)**2); c*=(1+.55*ed*(.6+.5*n2))[:,None]; put('col',srgb(c),.012*n2+.010*n3-.020*crack+.02*n1,.86-.1*n2,w=6*.72)
    for n,sd in (('top',1),('stone',2)): u,v,sh=grid(n,.9,.9); p=P3(u,v,sd); n1,n2=noise(p,5,sd),noise(p,18,sd+3); c=BAS*(1.55+.4*n1+.4*n2)[:,None]; li=st(.35,.8,noise(p,7,sd+7))*.55; c=c*(1-li)[:,None]+np.array([.15,.145,.11])*li[:,None]; put(n,srgb(c),.014*n2+.02*n1,.88,w=.9)
    # logs (4 strips) and planks (4 boards)
    u,v,sh=grid('log',4*.5,3.); k=np.floor(u/.5); p=P3(u,v,k*5.); g=noise(p*[1,.09,1],34,1); g2=noise(p*[1,.2,1],9,2); kn=st(.72,.95,noise(p*[1,.6,1],3.6,6)); cr=st(.55,.9,noise(p*[1,.05,1],20,8)); c=WO*(1+.45*g+.35*g2+.2*np.sin(k*2))[:,None]*(1-.55*kn)[:,None]*(1-.6*cr)[:,None]; gy=st(.1,.8,g2)*.35; c=c*(1-gy)[:,None]+np.array([.17,.14,.105])*gy[:,None]; put('log',srgb(c),.008*g+.012*g2-.02*cr,.86,w=2.)
    u,v,sh=grid('plank',4*.3,2.4); k=np.floor(u/.3); fr=(u/.3)%1; p=P3(u,v,k*5.); g=noise(p*[1,.08,1],38,11); g2=noise(p*[1,.2,1],7,12); gap=np.exp(-(np.minimum(fr,1-fr)/.045)**2); nail=((np.hypot((fr-.5)*.3,(v%1.2)-.08)<.018)); c=WO*1.15*(1+.45*g+.35*g2+.25*np.sin(k*2.6))[:,None]*(1-.85*gap)[:,None]; c[nail]=[.03,.028,.028]; put('plank',srgb(c),.007*g+.008*g2-.035*gap+.01*nail,.84,w=1.2)
    # big horn: rings toward the root, darker tip (v runs from root to tip)
    u,v,sh=grid('horn',1.,1.); p=P3(np.cos(u*6.283)*.25,v*3,np.sin(u*6.283)*.25); n1=noise(p,4,21); g=noise(p*[1,.15,1],20,22); ring=np.sin(v*150*(1-.35*v)+2.*n1)*st(.75,.1,v); t=v; c=np.array([.34,.235,.13])*(1-st(0,.55,t))[:,None]+np.array([.56,.45,.29])*st(0,.55,t)[:,None]; tip=st(.82,1.,t); c=c*(1-tip)[:,None]+np.array([.20,.135,.08])*tip[:,None]; c*=(1+.22*n1+.16*g+.14*ring)[:,None]; put('horn',srgb(c),.012*ring+.006*g+.01*n1,.46,w=1.6,k=1.)
    # bronze: hammered, worn bright, green in the dents
    def bronze(p,s=1.,sd=0): a=noise(p,14*s,31+sd,2); b=noise(p,4*s,32+sd); d=st(.05,.75,-a); c=GOLD*(1+.35*b+.25*a)[:,None]; gr=(d*st(-.2,.5,-b)*.7); c=c*(1-gr)[:,None]+np.array([.060,.085,.060])*gr[:,None]; return c,-.012*d/s,np.clip(.40+.15*d-.08*b,.3,.8),1-gr
    u,v,sh=grid('bronze',1.,2.); c,h,r,m=bronze(P3(u,v)); step=(np.abs(((v/.5)%1)-.5)<.05)|(np.abs(((v/.5)%1)-.5)>.46); h=h+.02*step; c=c*(1-.35*(~step)*.5)[:,None]; put('bronze',srgb(c),h,r,m,w=1.)
    u,v,sh=grid('gold',1.,1.); c,h,r,m=bronze(P3(u,v,3),1.6,5); put('gold',srgb(c*1.1),h,r,m,w=1.)
    # brow plate over the gate: raised rim and three plain stepped chevrons
    u,v,sh=grid('lintel',3.,1.5); c,h,r,m=bronze(P3(u,v,9),1.2,7); a=np.abs(u-1.5); k=np.floor(a/.06); z=np.zeros(u.shape,bool)
    for y0 in (.36,.72): z|=(np.abs(v-(y0+k*.036))<.085)&(a<(.72 if y0<.5 else .95))&(v<1.4)
    z|=(v>1.36)
    dark=~z; c=c*np.where(dark,.36,1.25)[:,None]; put('lintel',srgb(c),h+.05*z,r,m,w=3.)
    u,v,sh=grid('plate',1.,1.); c,h,r,m=bronze(P3(u,v,12),1.4,9); put('plate',srgb(c*.42),h,r+.1,m,w=1.)
    # hide wall: stitched skins, dark
    u,v,sh=grid('wall',3.,3.); p=P3(u,v); n1=noise(p,2,41); n2=noise(p,12,42); k=np.floor(u/.75+.12*np.sin(v*3)); fr=(u/.75+.12*np.sin(v*3))%1; se=np.exp(-(np.minimum(fr,1-fr)/.02)**2); fo=np.sin(u*2*np.pi/.375+1.2*n1); c=np.array([.135,.060,.036])*(1+.3*n1+.2*n2+.25*np.sin(k*4.1)+.25*fo)[:,None]*(1-.6*se)[:,None]; put('wall',srgb(c),.02*n1+.006*n2+.035*fo-.02*se,.9,w=3.)
    # banner in team colour: border, stepped mountain, two stepped chevrons
    u,v,sh=grid('banner',1.2,2.4); x=np.abs(u-.6); p=P3(u,v); wv=np.sin(u*2*np.pi/.02)*np.sin(v*2*np.pi/.02); fz=noise(p,30,51); b2=noise(p,3,52); q=.045; k=np.floor(x/q+.5)*q; z=(x>.525)|(v>2.27)|(v<.07)
    for y0,t in ((.62,.115),(1.12,.115)): z|=(np.abs(v-(y0+k*.95))<t)&(x<.43)
    c=np.where(z[:,None],CREAM*.9,RED)*(1+.2*fz+.22*b2)[:,None]; di=st(1.7,2.4,v+.2*b2)*.5; c=c*(1-di)[:,None]+np.array([.10,.065,.04])*di[:,None]*.5; put('banner',srgb(c*1.55),.006*z+.0012*wv+.004*fz,.94,0,(~z)*1.,w=1.2)
    # amber: glowing core, darker rim, small inclusions
    u,v,sh=grid('amber',1.,2.); p=P3(np.cos(u*6.283)*.2,v*.6,np.sin(u*6.283)*.2); n1=noise(p,7,61); n2=noise(p,22,62); inc=np.clip(st(.62,.95,n2)*.6+st(.40,.85,noise(p*[1,1.6,1],8,64))*.8,0,1); c=np.array([.46,.135,.005])*(1+.55*n1)[:,None]*(1-.85*inc)[:,None]; put('amber',srgb(c),.01*n1,.22+.2*0,0,0,np.clip(.21+.22*n1-.24*inc+.10*np.sin(v*1.57),.0,.38),w=1.)
    u,v,sh=grid('dome',6.,1.7); a_=u/6*2*np.pi; p=P3(np.cos(a_)*(1.02-.5*v/1.7),v*1.1,np.sin(a_)*(1.02-.5*v/1.7)); n1=noise(p,2.3,161); n2=noise(p+.12*n1[:,None],6.5,162); ve=1-np.clip(np.abs(noise(p+.10*n2[:,None],3.1,163))/.16,0,1); inc=np.clip(st(.55,.9,noise(p*[1,1.5,1],13,164))+.8*st(.5,.8,noise(p,5.,165)),0,1); em=np.clip(.52+.42*n1+.30*n2+.35*ve*(n1>-.2),.12,1)*(1-.72*inc); c=np.array([.46,.125,.004])*(.30+.85*em)[:,None]+np.array([.30,.17,.01])*(ve*st(.55,.95,em)*.5)[:,None]; c=c*(1-.8*inc)[:,None]; put('dome',srgb(c),.02*n2+.015*ve,.24,0,0,np.clip((.02+.44*em**2.2)*(1-.8*inc),.0,.36),w=6.)
    # guard: the finished mask warrior's own pictures
    sys.path.insert(0,'/root/w/wache/py'); import glbsicht as gs; g_=gs.G('/root/w/wache/w.glb'); x,y,a,b=RECT['wache']; rz=lambda A:np.dstack([np.asarray(Image.fromarray(A[...,i].astype(F)).resize((a,b),Image.BOX)) for i in range(A.shape[2])]); c0=rz(g_.img(0)/255.); o0=rz(g_.img(2)[...,:3]/255.); C[y:y+b,x:x+a]=c0[...,:3]; N[y:y+b,x:x+a]=nrm(rz(g_.img(1)[...,:3]/255.)*2-1)*.5+.5; X[y:y+b,x:x+a]=np.dstack([o0[...,1],o0[...,2],c0[...,3]*.45])
    u,v,sh=grid('rope',1.,4.); t=(v*2.5+u*1.)%1; h=np.sqrt(np.clip(1-(2*t-1)**2,0,1)); n2=noise(P3(u,v),30,71); c=np.array([.27,.165,.080])*(.45+.6*h+.25*n2)[:,None]; put('rope',srgb(c),.05*h+.008*n2,.92,w=1.)
    u,v,sh=grid('pennant',2.5,1.); p=P3(u,v); n1=noise(p,3,81); wv=noise(p,30,82); fo=np.sin(u*7+1.5*n1); c=RED*(1+.25*n1+.2*wv+.25*fo)[:,None]; put('pennant',srgb(c),.03*fo+.004*wv,.94,0,1.,w=2.5)
    # doorway: firelit boards
    u,v,sh=grid('glow',1.,2.); fr=(u*5)%1; gap=np.exp(-(np.minimum(fr,1-fr)/.06)**2); n1=noise(P3(u,v),3,91); fire=np.exp(-((u-.5)/.42)**2)*st(-.4,1.5,v); c=np.array([.55,.22,.045])*(.35+.9*fire+.2*n1)[:,None]*(1-.7*gap)[:,None]; put('glow',srgb(c),-.03*gap,.8,0,0,np.clip(.62*fire+.10*n1-.25*gap,.03,.75),w=1.)
    u,v,sh=grid('door',1.,1.); p=P3(u,v); wv=noise(p*[1,.35,1]+.05*noise(p,4,171)[:,None],17,172); w2=noise(p*[1,.4,1],36,173); put('door',srgb(np.array([.40,.31,.20])*(1+.40*wv+.25*w2)[:,None]*(1-.45*st(.1,.7,-wv))[:,None]),.02*wv+.008*w2,.95,w=1.)
    # grass blades (tips up): eight tones side by side
    u,v,sh=grid('grass',8.,1.); k=np.floor(u); fr=u%1; c=np.array([.27,.195,.075])*(.45+.75*(1-v))[:,None]*(1+.25*np.sin(k*2.7))[:,None]*(1+.3*noise(P3(u*4,v*.4),3,95))[:,None]; put('grass',srgb(c),.1*np.sin(fr*3.14),.95,w=8.)
    np.savez('/root/w/bau/tex.npz',C=C,N=N,X=X); return C,N,X
if __name__=='__main__':
    import time; t=time.time(); C,N,X=main(); print(round(time.time()-t,1)); W=np.hstack([C[::4,::4],N[::4,::4],X[::4,::4]]); Image.fromarray((np.clip(W,0,1)*255).astype('u1')).save('/root/w/out/bt.jpg',quality=90)
