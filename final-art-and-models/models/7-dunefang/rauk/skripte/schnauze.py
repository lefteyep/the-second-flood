"""Rauk's head, sculpted straight in the pixels of the painted head sheet (bilder/v4/dune/paulo/koepfe-rauk.png, 1672 px wide).
u = column in the profile (small = towards the nose), v = row in the profile, y = distance from the middle of the face, all in sheet pixels.
q(u,y,v) gives the place in the figure (figure pixels, rauk.py); back(P) goes the other way. The sculpt keeps the mouth of the sheet."""
import numpy as np
from sdr import *
SC=2.85; TILT=np.radians(14); EYE=pc(552.8,0,208)                 # figure pixels; the figure carries its head 14 degrees higher than the sheet
_c,_s=np.cos(TILT),np.sin(TILT); T=np.array([[_c,0,-_s],[0,1,0],[_s,0,_c]])      # local (forward, left, up) -> figure
LANG=1.12      # the muzzle in front of the eyes this much longer than on the sheet: the play camera shortens it
def q(u,y,v): u=u if u>690 else 690-(690-u)*LANG; return EYE+T@A((700-u)/SC,y/SC,(280-v)/SC)
def back(P): L=(np.asarray(P)-EYE)@T; u=700-L[:,0]*SC; return np.where(u>690,u,690-(690-u)/LANG),L[:,1]*SC,280-L[:,2]*SC
def vf(v): return np.interp(v,[20,280,330,375,395,435,470,500,600],[22,285,337,384,404,445,482,512,612])      # row of the profile -> row of the front view
I=np.interp
def vtop(u): return I(u,[566,575,590,605,625,645,658,668,690],[381,371,355,339,319,299,287,276,262])      # bridge of the nose
def vlip(u): return I(u,[566,574,590,606,620,640,665,690,704,720,760],[418,424,434,435,431,425,417,409,406,402,395])      # lower edge of the upper lip
def wlip(u): return I(u,[566,574,590,610,640,670,705,740,780],[20,30,41,49,54,59,68,84,96])      # half width at the whisker pads
def vjaw(u): return I(u,[612,620,640,660,680,700,720,760],[464,463,458,450,437,419,404,392])      # rim of the lower lip
def vchin(u): return I(u,[612,618,630,645,665,690,720,750,790],[472,479,487,491,488,479,467,458,455])
def wjaw(u): return I(u,[612,616,624,636,655,680,705,740,790],[12,20,29,35,40,46,53,68,78])
def vsep(u): return .5*(vlip(u)+vjaw(u))+I(u,[600,640,700],[2,2,0])
LIPL=np.array([(613.5,8,469),(617,20,466.5),(628,31,461.5),(648,38,455),(668,42,446),(686,47,432),(700,52,416),(703,54,409),(696,54,404)],float); LIPU=np.array([(604,30,433),(622,43,428),(645,48,421),(670,51,412),(694,54,404)],float)
def loft(g,u0,u1,top,bot,half,prof,k,op='+',soft=.72):
    c=[q(u,s*half(np.array([u]))[0],v) for u in(u0,(u0+u1)/2,u1) for s in(1,-1) for v in(top(np.array([u]))[0],bot(np.array([u]))[0])]; sl=g.box_(np.min(c,0),np.max(c,0),k+3); X=np.stack(np.meshgrid(*[g.ax[i][sl[i]] for i in range(3)],indexing='ij'),-1).reshape(-1,3); u,y,v=back(X); a,b=top(u),bot(u); t=(v-a)/np.maximum(b-a,1); W=half(u)*I(t,*prof); e=6.
    d=np.maximum.reduce([(np.abs(y)-W)*soft,a-v,v-b,u0-u,u-u1])/SC; return g.put(sl,d.reshape([s.stop-s.start for s in sl]).astype(F),k,op)
def head_sd(vox,fine=True):
    import rauk; g=S3(pc(690,-85,320),pc(475,85,105),vox,m=8)
    def ell(u,y,v,r,k,deg=0,op='+',R=None): g.ell(q(u,y,v),(r[0]/SC,r[1]/SC,r[2]/SC),k,T@(rot('y',deg) if R is None else R),op=op)
    def cap(a,b,ra,rb,k,op='+'): g.cap(q(*a),q(*b),ra/SC,rb/SC,k,op=op)
    ell(794,0,212,(106,92,90),1); g.cap(pc(620,0,206),pc(672,0,215),44,56,20)                        # skull, neck
    ell(730,0,264,(62,60,46),14)                                                                      # forehead down to the eyes
    loft(g,570,770,vtop,vlip,wlip,([-.05,.0,.06,.16,.32,.52,.72,.88,1.,1.05],[.12,.22,.34,.44,.60,.82,.98,1.,.84,.6]),7)
    for s in(1,-1):
        ell(756,s*60,328,(58,38,58),18); ell(628,s*36,402,(40,20,24),8,14)                              # cheek, whisker pad
        # brow: a heavy inner bulge over the bridge, running up and out over the eye
        ell(668,s*25,268,(25,19,27),7,-20); cap((672,s*30,272),(697,s*84,240),17,13,7); cap((688,s*34,250),(735,s*74,205),20,20,12)
        cap((664,s*13,296),(645,s*15,312),9,8,6)
        # eye socket
        ell(695,s*60,283,(17,23,11.5),2.5,0,'-',rot('z',s*-30)@rot('x',s*-14))
        cap((688,s*40,297),(711,s*83,287),5.5,6.5,2.5); cap((683,s*38,283),(709,s*82,264),9,8.5,2.5)      # lower and upper lid
        cap((672,s*36,306),(700,s*70,314),6,8,6); cap((656,s*22,304),(674,s*40,314),10,10,7); cap((668,s*30,292),(676,s*42,300),8,8,5)
        # ear: hollow to the front and outside
        b=q(838,s*98,178); t=q(806,s*146,8); ax=nrm(t-b); f=T@nrm(A(.80,s*.60,.1)); f=nrm(f-ax*(f@ax)); R=np.stack([f,np.cross(ax,f),ax],1)
        for w in np.linspace(0,1,16): wd=20.*(1-w)**.72*(1+.45*w)+.8; c=lerp(b,t,w)-f*5*w*(1-w)*2; g.ell(c,(max(wd*.55,1.4),wd,7),5,R)
        for w in np.linspace(.12,.84,13): wd=15.4*(1-w)**.80*(1+.45*w); c=lerp(b,t,w)-f*5*w*(1-w)*2+f*(wd*.62+1.6); g.ell(c,(wd*.62,wd*.74,6),1.5,R,op='-')
        g.ell(pc(634,s*31,212),(36,29,50),16)                                                         # the mass of the mane behind the cheeks
    # lower jaw, short, under the nose, with a real chin
    loft(g,614,775,vjaw,vchin,wjaw,([-.05,0,.12,.35,.6,.85,1.,1.05],[.85,.93,1.,1.,.90,.68,.42,.3]),2.0)
    ell(645,0,478,(26,26,15),6,18); g.cap(q(735,0,425),pc(668,0,256),22,40,14)                       # chin, throat
    loft(g,618,712,lambda u:vlip(u)-I(u,[600,640,700,712],[7,10,9,2]),lambda u:vjaw(u)+I(u,[618,630,680,712],[5,13,13,2]),lambda u:np.minimum(wjaw(u),wlip(u))-I(u,[618,640,690,712],[7,8.5,8,16]),([0,.15,.6,.85,1.],[.8,.96,1.,.9,.6]),.8,'-',.9)      # inside of the mouth
    for s in(1,-1):      # rolled dark lip along the lower jaw, round the corner
        C=LIPL*[1,s,1]
        for a,b in zip(C[:-1],C[1:]): cap(a,b,5.,5.,1.2)
        D=LIPU*[1,s,1]
        for a,b in zip(D[:-1],D[1:]): cap(a,b,4.2,4.2,2.5)
    cap((613.5,-8,469),(613.5,8,469),5.4,5.4,1.2)
    # nose: a broad blunt block with a flat front, two wings and a groove
    g.bx(q(568,0,395),(19/SC,25/SC,17/SC),2,T@rot('y',20),4.2)
    for s in(1,-1): ell(567,s*15,391,(21,16.5,17.5),2.2,20); ell(573,s*21,403,(13,11.5,12),2.5)
    cap((566,0,412),(584,0,426),12,16,4); [cap((568,s*12,414),(586,s*20,424),9,13,4) for s in(1,-1)]; [ell(571,s*13,381,(19,16,14),5,-25) for s in(1,-1)]
    for s in(1,-1): ell(550,s*14,406,(8,6.6,5.2),1.,0,'-',rot('x',s*-20)); cap((553,s*18,406),(572,s*31,402),3.,1.8,1.,'-')
    cap((545,0,398),(549,0,416),1.6,2.,1.,'-'); cap((550,0,416),(566,0,426),1.6,1.4,1.2,'-')
    b=q(838,98,178); t=q(806,146,8); ax=nrm(t-b); f=T@nrm(A(.80,.60,.1)); f=nrm(f-ax*(f@ax)); o_=np.cross(ax,f); o_=o_*np.sign(o_[1]); [g.ell(lerp(b,t,w_)+o_*w,(12,r_,r_*.9),.6,np.stack([f,o_,ax],1),op='-') for w_,w,r_ in((.66,13.4,4.4),(.72,11.,3.1),(.50,16.8,2.5))]      # old notch in his left ear
    def folds(P):      # the snarl: folds that run from the bridge down over the muzzle, as in the front view of the sheet
        from scipy.spatial import cKDTree; u,y,v=back(P); ay=np.abs(y); o=0*u; W=np.c_[ay,v]
        for C,h in((((6,300),(18,303),(32,312),(40,322)),1.),(((8,315),(22,314),(34,324),(40,342)),.8),(((26,331),(42,326),(52,336),(57,352)),1.),(((12,318),(18,332),(24,350)),.7),(((40,345),(46,362),(47,382)),.6)):
            C=spline(np.array([(a,b,0.) for a,b in C]),30)[:,:2]; d,k=cKDTree(C).query(W); w=np.sin(np.pi*np.clip((k+3)/35,0,1))**.6; o+=h*w*(-1.05*np.exp(-(d/2.6)**2)+.75*np.exp(-((d-6.5)/3.8)**2))
        o*=sst(705,680,u)*sst(575,592,u); return .8*np.tanh(o/.8)-.9*np.exp(-(y/2.6)**2)*sst(385,360,v)*sst(225,262,v)*(u<715)
    if fine: g.band(folds,8); g.band(lambda P:(lambda u:.5*rauk.fhead(P)*sst(715,800,u)+.10*rauk.skin(P,1.)*sst(720,690,u))(back(P)[0]),6)
    return g
def lipmask(u,y,v):      # dark lips: rim of the lower jaw, corner, a thin edge of the upper lip
    from scipy.spatial import cKDTree; W=np.c_[u,np.abs(y),v]; g=lambda C,r:np.exp(-(cKDTree(spline(C,90)).query(W)[0]/r)**6); return np.maximum(g(np.r_[[(613.5,0,469)],LIPL],I(u,[620,650,700],[8.,7.,5.2])),.8*g(LIPU,5.5))
def nosemask(u,y,v): return np.exp(-(((u-567)/27)**2+(y/34)**2+((v-388)/29)**2)**4)
def head_col(p):
    import rauk,malen; P=p.v/K; u,y,v=back(P); ay=np.abs(y); n=p.normals(); N=n@T; sk=(1+.45*noise(P*[.22,1,1],.55,4)+.40*noise(P*[.18,1,1],1.1,8)+.25*noise(P,.12,6)).clip(.2)
    c=lerp(rauk.FUR*.95*np.ones((len(P),3)),hexc('#5a463a')*sk[:,None],sst(760,690,u)[:,None]); rough=np.full(len(P),.8)
    lin,hp,_=malen.data(); inner=((u>610)&(u<714)&(v>vlip(u)-14)&(v<vjaw(u)+16)&(ay<np.minimum(wjaw(u),wlip(u))-3)&(N[:,1]*np.sign(y)<.25)&((v>vlip(u)+1)|(N[:,2]<-.2)|(N[:,1]*np.sign(y)<-.3))&~((u<634)&(N[:,0]>.05)&(v>vjaw(u)-4)))*1.
    p.inner=inner; p.col=c; malen.paint(p); c=p.col; P=p.v/K
    dk=sst(418,430,v)*sst(655,632,u)*(v<vlip(u)+20); c=lerp(c,hexc('#2c211b')*np.ones(3),(dk*.85)[:,None]); nz=nosemask(u,y,v); c=lerp(c,np.minimum(c,.012)*[.95,.97,1.05]+.003,nz[:,None]); lp=lipmask(u,y,v); c=lerp(c,hexc('#14100e')*np.ones(3),(lp*.92)[:,None]); c=lerp(c,hexc('#421512')*(.75+.5*noise(P,.2,3))[:,None].clip(.3),(inner*.95*(1-lp*.8))[:,None]); hole=np.minimum(1,np.exp(-(((u-554)/12)**2+((ay-16)/9)**2+((v-404)/7)**2)**2)*1.2); c=c*(1-.85*hole)[:,None]; e=np.exp(-((np.hypot((u-698)/1.2,np.hypot((ay-60)*.62,(v-284)))/19)**2)**1.5); c=c*(1-.72*e)[:,None]
    rough=lerp(rough,.62,np.maximum(nz,lp*.2)); rough=lerp(rough,.3,inner); cv=np.clip(p.curv(2)*3,-1,1); c=c*(1+.35*np.clip(cv,0,1)-.55*np.clip(-cv,0,1))[:,None]; p.col=np.clip(c,.002,1); p.rough=rough; return p
def bits():
    from rauk import hexc as h_; P=[]
    for s in(1,-1):
        c=q(706,s*57.5,281); n=26; aa,bb=np.meshgrid(np.linspace(0,np.pi,n),np.linspace(0,2*np.pi,2*n,endpoint=False),indexing='ij'); D=np.stack([np.cos(aa),np.sin(aa)*np.cos(bb),np.sin(aa)*np.sin(bb)],-1).reshape(-1,3)@rot('z',s*20).T@rot('y',4).T@T.T
        p=Part((c+D*7.2)*K,grid_f(n,2*n,False,True),hexc('#e08a14'),rough=.12,bone='head',name='eye').orient(); w=aa.ravel(); iris=np.clip(1-w/.66,0,1); p.col=np.where((w<.66)[:,None],hexc('#e8890f')*(.45+.95*iris)[:,None],hexc('#2a1508')*np.ones(3)); p.col[w<.27]=.003; p.glow=np.where((w>.27)&(w<.66),1.,0.); P.append(p)
        L=(D@T)*[1,s,1]      # lids: caps around the eyeball, cut straight; the upper one slants down to the nose, that is the angry look
        for nn,d0 in((nrm(A(.10,-.50,1)),-.02),(nrm(A(.05,-.12,-1)),.56)):
            h=L@nn; X=L*1.17+nn*np.maximum(d0-h*1.17,0)[:,None]; P.append(Part((c+(X*[1,s,1])@T.T*7.2)*K,grid_f(n,2*n,False,True)[:,::int(s)] if False else grid_f(n,2*n,False,True),hexc('#1c1411'),rough=.7,bone='head',name='lid').orient())
        def tooth(b,t,r,bone,bow=0,e=1.9):
            b,t=A(*b),A(*t); m=lerp(b,t,.5)+A(-bow,0,0); P.append(tube(np.array([q(*b),q(*m),q(*t)])*K,lambda w,r=r:K*r/SC*np.sqrt(np.clip(1-w**e,.006,1)),n=20,m=14,col=hexc('#b8935f'),rough=.36,bone=bone,name='tooth')); z=P[-1]; w_=z.v/K; z.col=np.clip(lerp(hexc('#5a3518')*np.ones((len(w_),3)),hexc('#c2a071')*(1+.30*noise(w_*[1,1,.4],.5,int(abs(b[0]*7))))[:,None],np.clip(z.t*2.4-.15,0,1)[:,None]),.003,1)
        tooth((625,s*38,420),(647,s*34.5,463),9.4,'head',7); tooth((639,s*25,466),(627,s*29,433),7.8,'jaw',3)                     # four fangs
        for u,y,l,r in((607,4.8,441,4.6),(608,13.,441.5,4.6),(611,21.5,444,5.)): tooth((u+3,s*y,430),(u,s*y,l+(s>0)*1.),r,'head',0,3.2)
        for u,y,l,r in((619,3.4,459,3.4),(620,10.,458,4.2),(624,17.4,454,5.)): tooth((u+2,s*y,468),(u,s*y,l+(s<0)*1.2),r,'jaw',0,3.4)
        for u,y,l,r in((657,36,441,4.5),(672,40.5,429,7.),(687,46,420,6.)): tooth((u,s*y,l+15),(u-1,s*y,l),r,'jaw')
        for u,y,l,r in((660,45,427,5.5),(676,50,420,6.)): tooth((u,s*y,l-15),(u+1,s*y,l),r,'head')
    t=tube(np.array([q(735,0,408),q(705,0,418),q(675,0,430),q(650,0,443),q(634,0,453)])*K,lambda w:K*np.interp(w,[0,.3,.8,1],[7,8.6,7.2,2.2]),n=60,m=28,flat=1.5,col=hexc('#4c1b19'),rough=.42,bone='jaw',name='tongue',up=(0,0,1)); w=t.v/K; t.v[:,2]-=K*1.6*np.exp(-(w[:,1]/2.)**2); P.append(t); return P
JAW=q(748,0,392)
def openj(P,deg):      # parts of rauk.load with the mouth opened by deg, for pictures
    o=JAW*K; c,s=np.cos(np.radians(deg)),np.sin(np.radians(deg))
    for p in P:
        if p.name in('head','mane') or p.bone=='jaw':
            w=np.ones(len(p.v)) if p.bone=='jaw' else jaw(getattr(p,'root',p.v)/K); d=p.v-o; p.v=p.v+(np.stack([d[:,0]*c+d[:,2]*s,d[:,1],-d[:,0]*s+d[:,2]*c],1)+o-p.v)*w[:,None]
    return P
def jaw(P):      # share of the lower jaw, 0..1
    u,y,v=back(P); return sst(-3,4,v-vsep(u))*(1-sst(708,765,u))
