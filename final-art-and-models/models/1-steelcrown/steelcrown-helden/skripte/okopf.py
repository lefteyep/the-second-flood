"""Orvell's head: about 60, cropped grey hair with a deep hairline, short grey beard, scar across the left side of the forehead."""
import skopf
from skopf import *
def poly(q,b=0):
    s=np.zeros((1500,1500),np.uint8); cv2.fillPoly(s,[np.array(q,np.int32)],1); return G2(s,b) if b else s
def head():
    h=Head('orv',281,95,195.,off=0.); h.dark=.80; I=h.I
    beard=(poly([(415,960),(455,1060),(520,1130),(570,1190),(600,1110),(650,1080),(750,1050),(850,1080),(900,1110),(930,1190),(985,1120),(1040,1050),(1090,960),(1105,1100),(1065,1260),(965,1390),(850,1440),(750,1450),(650,1440),(535,1390),(440,1260),(405,1110)],12)*(1-1.3*poly([(620,1165),(750,1130),(890,1165),(850,1205),(750,1218),(660,1205)],6))).clip(0,1)
    bald=poly([(440,1000),(432,700),(432,560),(455,420),(490,352),(570,360),(650,398),(740,412),(830,372),(930,322),(1000,352),(1060,440),(1085,560),(1080,700),(1075,1000),(900,1500),(600,1500)],9)
    keep=np.zeros((1500,1500),np.float32)
    for q in([(440,680),(560,650),(700,690),(690,830),(460,850)],[(820,690),(960,650),(1070,680),(1060,850),(830,830)],[(640,920),(750,880),(870,920),(880,1050),(640,1050)],[(620,1150),(750,1120),(890,1150),(850,1225),(660,1225)]): keep=np.maximum(keep,poly(q,8))
    m=(poly([(420,1000),(400,700),(420,400),(560,300),(930,300),(1080,420),(1105,700),(1085,1000),(1000,1320),(750,1420),(500,1320)],10)*bald*(1-sst(.2,.7,beard)))
    p=h.skin(m,keep,A(.36,.19,.13),.62); x,y=p.px.T; c=p.c; ear=h.lm[[234,454]]; ez,ey,ew=ear[:,2].mean(),ear[:,1].mean(),np.abs(ear[:,0]).mean(); print('ear',ez,ey,ew)
    B=h.at(beard,x,y).clip(0,1)*sst(ez-3.6,ez-1.8,c[:,2])*sst(-15.5,-12.,c[:,1]); isear=sst(ew+.7,ew+1.4,np.abs(c[:,0]))*sst(ey+6.5,ey+5.5,c[:,1])
    front=1-h.at(bald,x,y); back=sst(-8.,-6.2,c[:,1]+.25*np.clip(-c[:,2]-4,0,9)); bl=sst(ez+3.2,ez+.2,c[:,2]); H=lerp(front*sst(ey-1.8,ey-.4,c[:,1]),back,bl)*(1-isear); H=H*(1-np.exp(-((np.abs(c[:,0])-ew-.3)/1.3)**2-((c[:,1]-ey)/2.8)**2-((c[:,2]-ez+2.6)/1.5)**2)*.3); H=H.clip(0,1)
    cz=p.v[:,2]*100; full=sst(176.5,172.,cz); nn=p.normals(); cur=ridged(p.v,95,3,6); th=B*(.08+.40*full*sst(7.,2.,np.abs(p.v[:,1]*100)))+H*.30; p.v=p.v+nn*(th*(.85+.3*cur))[:,None]*c_
    def hcol(P,rg): z=P[:,2]*100; t=sst(186.5,191.5,z+1.2*P[:,0]*0); C=lerp(hexc('#b3aba2')[None],hexc('#4a433d')[None],t[:,None]); g=rg.uniform(size=len(P)) if rg is not None else .5+0*z; return C*(.55+.95*g)[:,None]
    def bcol(P,rg): g=rg.uniform(size=len(P)) if rg is not None else .5+0*P[:,0]; d=np.exp(-((P[:,2]*100-179.)/1.8)**2)*.45; return lerp(hexc('#a89f95')[None],hexc('#4d443c')[None],np.clip(d+.75*(g<.18),0,1)[:,None])*(.6+.7*g)[:,None]
    p.col=lerp(p.col,bcol(p.v,None)*.42*(.7+.6*cur)[:,None],sst(.15,.75,B)[:,None]*.85); p.col=lerp(p.col,hcol(p.v,None)*.42*(.7+.6*cur)[:,None],(sst(.15,.8,H)*.88)[:,None]); p.rough=lerp(p.rough,.8,np.maximum(B,H))
    # the scan's neck widens into shoulders: kept inside the collar
    cx=-.030; rr=np.hypot(p.v[:,0]-cx,p.v[:,1]); lim=lerp(.0665,.20,sst(170.5,175.5,cz)); q=np.where(rr>lim,lim+(rr-lim)*.02,rr)/np.maximum(rr,1e-6); p.v[:,0]=cx+(p.v[:,0]-cx)*q; p.v[:,1]*=q
    G=skopf.GAME; k=1. if G else max(ek.Q,.35)**.5
    dn=lambda P,N:np.stack([.25+0*P[:,0],.25*np.sign(P[:,1])*np.clip(np.abs(P[:,1])*22,0,1),-1+0*P[:,0]],1)
    def hd(P,N): o=P-A(-.045,0,1.93); d=o*A(1.,1.,.4); d[:,2]-=.03+.35*sst(1.90,1.82,P[:,2]); return d
    out=[p,h.hairs(p,sst(.35,.9,B),13000*k,.62,.055,dn,bcol,1,.55,.45,8,4,'beard'),h.hairs(p,sst(.05,.4,B)*sst(.95,.5,B),3500*k,.40,.03,dn,bcol,2,.4,.3,5,3,'beard'),h.hairs(p,sst(.3,.9,H),30000*k,.60,.045,hd,hcol,4,.18,.42,6,4,'hairs'),h.hairs(p,sst(.03,.35,H)*sst(.95,.4,H),3500*k,.35,.03,hd,hcol,5,.15,.3,5,3,'hairs')]
    xb=sst(.13,.05,h.at(G2(I@LUM,4),x,y)); br=((y>655)&(y<740)&(((x>455)&(x<700))|((x>800)&(x<1050))))*xb*(p.nn[:,0]>.2); up=lambda P,N:np.stack([0*P[:,0],np.sign(P[:,1])*1.,.25-9*np.clip(np.abs(P[:,1])-.040,0,1)],1); out.append(h.hairs(p,br.astype(float),650,.70,.028,up,lambda P,rg:hexc('#3a2f27')*rg.uniform(.6,1.7,len(P))[:,None],3,.12,.28,6,4,'brow'))
    lk=[h.hairs(p,sst(.45,.95,B)*sst(0,.5,B),700,.75,.20,dn,bcol,7,.35,.45,7,4,'locks',-.04)] if G else []
    return bake_merge(h,out,p,np.maximum(B,H*.8))+lk+h.eyes('#33302a','#12100d','#4a4030','#9a8d82')+[h.lashes('#1a120d')]
