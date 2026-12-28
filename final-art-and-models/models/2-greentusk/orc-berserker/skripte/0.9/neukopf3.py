"""neukopf3.py: the warrior's head after bilder/v3/koepfe-orc-krieger.png (front, left side, back at one scale). Sculpted in the pixels of that sheet,
fine relief and colours taken from the painting. python neukopf3.py -> /root/w/kopf3/kopf.pkl, already at its final place (part.fertig=True)"""
import pickle,sys,time,numpy as np,orc
from orc import *
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter,binary_dilation
from gemalt_splat import splat
KH=.00142; AUGE=np.array([.845,.007,1.512]); PX,ROW=622.,460.      # world point of the eye line in the middle, and where it lies on the sheet
FX=277.; SHEET='/mnt/project-files/footmen/bilder/v3/koepfe-orc-krieger.png'; BX=1431.      # middle of front and back view
q3=lambda px,y,r:A(PX-px,y,ROW-r)
welt=lambda v:v*KH+AUGE
VK=float(__import__('os').environ.get('VK','1.5'))
def kopf_sd(vox=VK):
    g=S3(q3(1090,-215,800),q3(520,215,225),vox,m=30)
    g.ell(q3(835,0,415),(172,142,160),1); g.cap(q3(770,0,410),q3(652,0,446),118,78,40); g.ell(q3(690,0,530),(98,112,108),40)
    g.cap(q3(860,0,520),q3(965,0,690),122,125,60)      # neck
    for s in(1,-1):
        g.cap(q3(772,s*78,470),q3(742,s*92,600),52,46,34); g.cap(q3(742,s*92,600),q3(640,s*70,652),46,36,30)      # jaw muscle, jaw
        g.cap(q3(880,s*88,500),q3(980,s*70,660),46,56,26)
        g.cap(q3(588,s*24,441),q3(601,s*66,432),26,31,12); g.cap(q3(601,s*66,432),q3(652,s*112,428),31,24,14); g.cap(q3(652,s*112,428),q3(715,s*126,415),20,16,18)      # brow
        g.ell(q3(660,s*96,494),(56,30,24),16,rot('z',s*24)); g.cap(q3(640,s*100,505),q3(740,s*112,470),18,22,18)      # cheekbone
        g.ell(q3(604,s*68,470),(26,32,17),6,rot('z',s*24),op='-')
        g.cap(q3(606,s*38,467),q3(626,s*92,455),8,6,5); g.cap(q3(608,s*42,484),q3(628,s*92,481),5.5,6,5)      # lids
    g.ell(q3(618,0,574),(72,90,46),22); g.ell(q3(582,0,505),(36,50,34),12); g.cap(q3(605,0,478),q3(640,0,440),24,26,14)
    for s in(1,-1):
        g.ell(q3(568,s*36,516),(26,25,32),8); g.ell(q3(566,s*31,496),(24,22,14),6); g.cap(q3(530,s*28,515),q3(585,s*38,511),14.5,8,5,op='-'); g.cap(q3(560,s*66,528),q3(600,s*88,600),5,5,5,op='-')      # wings, nostrils, fold beside the nose
        for k in range(4): g.cap(q3(586+9*k,s*(58+9*k),500+3*k),q3(612+10*k,s*(84+5*k),560+6*k),2.6,2.6,3,op='-')
        g.ell(q3(640,s*92,600),(36,24,34),12)      # the bulge round the tusk
    g.cap(q3(541,0,532),q3(546,0,592),2.6,2.6,3,op='-')
    g.ell(q3(622,0,668),(76,88,38),16)
    L=[q3(548,0,640),q3(556,45,638),q3(588,86,646),q3(640,104,640)]
    for s in(1,-1):
        M=[l*A(1,s,1) for l in L]; [g.cap(a,b,ra,rb,9) for a,b,ra,rb in zip(M[:-1],M[1:],(19,20,22),(20,22,16))]
    g.bx(q3(570,0,612),(44,66,11),6,None,8,op='-'); g.ell(q3(618,0,612),(50,60,15),4,op='-')
    for s in(1,-1):      # ear: cupped, opened to the front and side, notched lower edge
        b=q3(766,s*128,416); t=q3(872,s*206,336); ax=nrm(t-b); n=nrm(A(.62,s*.72,-.05)); n=nrm(n-ax*(n@ax)); R=np.stack([n,np.cross(ax,n),ax],1); L_=np.linalg.norm(t-b); m=lerp(b,t,.42)
        g.ell(m,(13,43,L_*.60),8,R); g.cap(m,t,13,3,8); g.cap(b,q3(745,s*112,400),26,26,16); g.ell(m+n*12,(12,33,L_*.49),3,R,op='-'); g.cap(m+n*12,lerp(b,t,.88)+n*7,9,3,3,op='-'); g.ell(lerp(b,t,.14)+n*8,(16,18,20),5,R,op='-')
        lo=np.cross(ax,n); lo=lo*np.sign(-lo[2]); rg=np.random.default_rng(8)
        for u in(.22,.40,.56,.70,.83): c=lerp(b,t,u)+lo*(42*np.sqrt(max(1-((u-.42)/.62)**2,.05))+3); g.cap(c-n*20,c+n*20,rg.uniform(5,9),None,3,op='-')
    g.band(lambda P:.9*wr(P,.05,11)+.45*wr(P,.12,14),8); return g
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
TV=[(100,500),(112,575),(104,560),(108,620),(150,660),(200,655),(225,640),(205,575),(190,575),(190,605),(165,590),(158,560),(147,545),(142,497),(130,500)]
TS=[(540,520),(532,600),(560,640),(610,652),(652,628),(652,592),(612,580),(588,565),(566,520)]
def farbe(v,f,N,teil='haut'):
    """colour and fine relief from the three views"""
    im=lin(np.asarray(Image.open(SHEET).convert('RGB')).astype('f4')/255); H,W=im.shape[:2]; l=np.log(im.mean(2)+.01); hp=l-gaussian_filter(l,7); M=Image.new('L',(W,H)); d=ImageDraw.Draw(M)
    if teil=='haut':
        d.polygon(TV,fill=255); d.polygon([(2*FX-x,y) for x,y in TV],fill=255); d.rectangle((196,572,358,634),fill=255); d.polygon(TS,fill=255); d.rectangle((500,520,540,625),fill=255)
        for x in(208,346): d.ellipse((x-14,453,x+14,479),fill=255)
        d.ellipse((610,446,634,472),fill=255)
    no=binary_dilation(np.asarray(M)>0,iterations=3); C=np.zeros((len(v),3)); w_=np.zeros(len(v)); h_=np.zeros(len(v)); r=ROW-v[:,2]
    for D,x,di in(((1,0,0),FX+v[:,1],'v'),((0,1,0),PX-v[:,0],'l'),((0,-1,0),PX-v[:,0],'r'),((-1,0,0),BX-v[:,1],'h')):
        z=v@A(*D); zb=np.full((H,W),-1e9,np.float32); splat(zb,f,x,r,z); a,b=np.clip(np.rint(x).astype(int),0,W-1),np.clip(np.rint(r).astype(int),0,H-1); vis=np.clip(1-(zb[b,a]-z-6)/8,0,1); fa=np.clip((N@A(*D)-.12)/.88,0,1); w=vis*fa**2.6*(1.5 if di=='v' else 1.); w*=~no[b,a]
        if di=='v': w*=np.where((v[:,0]<PX-745),.25,1)
        g_=im[b,a]; grau=(np.abs(g_-lin(np.array([.475]*3))).max(1)<.02)|(r>690)|((r>655)&(di=='h'))|((r>640)&(g_[:,0]>1.35*g_[:,1])); w*=~grau; c=np.stack([map_coordinates(im[...,q],[r,x],order=1,mode='nearest') for q in range(3)],-1); C+=c*w[:,None]; w_+=w; h_+=w*map_coordinates(hp,[r,x],order=1,mode='nearest')
    ok=w_>.03; C[ok]/=w_[ok,None]; h_[ok]/=w_[ok]; T=cKDTree(v[ok][::5]); bad=np.flatnonzero(~ok); d_,i=T.query(v[bad],24); g=np.exp(-d_/12)+1e-9; g/=g.sum(1)[:,None]; j=np.random.default_rng(3).integers(0,24,len(bad)); Ck=C[ok][::5]; C[bad]=.55*(Ck[i]*g[...,None]).sum(1)+.45*Ck[i[np.arange(len(bad)),j]]; h_[bad]=0; print(teil,'seen',round(ok.mean(),2)); return C,h_,ok
from scipy.spatial import cKDTree
def stueck(pts,r,n,m,col,name,bone='jaw',metal=0.,rough=.45,raw=False):
    p=tube(np.array([q3(*q) for q in pts]),lambda t:np.interp(t,np.linspace(0,1,len(r)),r),n=n,m=m,raw=raw,col=np.asarray(col,float),rough=rough,metal=metal,bone=bone,name=name); return p
def zaehne():
    P=[]; H_=np.array([.50,.36,.17])
    for s in(1,-1):
        path=[(668,s*74,606),(632,s*90,622),(598,s*106,630),(574,s*126,614),(562,s*141,584),(553,s*146,548),(549,s*138,497)]; C=spline(np.array(path,float),200); t0=[0,.16,.33,.5,.66,.83,1.]
        rad=lambda u:np.interp(u,[0,.15,.35,.5,.66,.83,1],[27,29,28,26,22,14,1])
        def zug(a,b,ex,n,name,col,metal,rough): u=np.linspace(a,b,40); return stueck(C[np.clip((u*199).astype(int),0,199)],[rad(x)+(ex(x) if callable(ex) else ex) for x in u],n,36,col,name,'jaw',metal,rough)
        p=zug(0,.56,0,70,'tusk',H_,0.,.42); tt=p.v; p.col=H_*np.clip(1+.16*noise(p.v*[.4,1,1],.09,2)+.12*noise(p.v,.35,3)-.35*np.exp(-((p.v[:,0]-(PX-650))/16)**2),.35,1.4)[:,None]; P.append(p)
        P.append(zug(.72,1.,1.5,60,'tusk',np.array([.30,.29,.27]),.55,.40)); P[-1].col=P[-1].col*np.clip(1+.35*noise(P[-1].v*[1,1,.2],.12,4),.4,1.5)[:,None]
        b=zug(.52,.74,lambda x:4.5+2.2*(x<.545)+2.2*(x>.715),44,'band',np.array([.075,.077,.082]),.8,.5); b.col=b.col*np.clip(1+.4*noise(b.v,.10,5)+.3*noise(b.v,.4,6),.4,1.8)[:,None]; P.append(b)
        c=C[int(.63*199)]; ax=nrm(q3(*C[int(.68*199)])-q3(*C[int(.58*199)])); e1=nrm(np.cross(ax,A(0,0,1.))); e2=np.cross(ax,e1)
        for k in range(6): a=k/6*6.28+.4; o=q3(*c)+(e1*np.cos(a)+e2*np.sin(a))*(rad(.63)+4.5); z=orc.ball((0,0,0),1.,'jaw',np.array([.30,.30,.30]),'stud',8); z.v=z.v/K*5.2+o; P.append(z)
        for y,r0,h,rr,px in((70,640,62,13.,574),(52,636,25,9.2,566),(35,634,31,9.6,558),(18.6,633,20,8.3,554),(6.,633,18,7.2,552)):
            P.append(stueck([(px+4,s*y,r0),(px,s*(y+(3 if h>50 else 0)),r0-h*.5),(px+3,s*(y+(9 if h>50 else 1)),r0-h)],[rr,rr*1.04,rr*.93,rr*.66,.8] if h>50 else [rr,rr*1.06,rr*1.04,rr*.92,rr*.72,rr*.12],26,18,H_*(.95 if h>50 else .72),'tooth')); P[-1].col=P[-1].col*np.clip(.55+.75*np.clip((P[-1].v[:,2]-(ROW-r0))/h,0,1),0,1.25)[:,None]
        for y,h in((44,13),(27,11),(9,14)): P.append(stueck([(566+y*.2,s*y,598),(564+y*.2,s*y,598+h)],[6.6,6.8,6.3,5.,1.],18,14,H_*.55,'tooth','head'))
    return P
def augen():
    P=[]
    for s in(1,-1):
        c=q3(624,s*66,469); n=40; a=np.linspace(0,np.pi,n); b=np.linspace(0,2*np.pi,2*n,endpoint=False); aa,bb=np.meshgrid(a,b,indexing='ij'); D=np.stack([np.cos(aa),np.sin(aa)*np.cos(bb),np.sin(aa)*np.sin(bb)],-1).reshape(-1,3); q=aa.ravel(); w=np.radians(s*10); R=np.array([[np.cos(w),-np.sin(w),0],[np.sin(w),np.cos(w),0],[0,0,1]])
        p=Part((D@R.T)*17+c,grid_f(n,2*n,False,True),np.array([.20,.15,.09]),rough=.2,bone='head',name='eye').orient(); ir=hexc('#d88a12'); fas=1+.35*np.sin(bb.ravel()*23)+.2*np.sin(bb.ravel()*41+1); p.col=np.where((q<.54)[:,None],ir*(fas*(1.35-1.1*(q/.54)**3))[:,None],p.col); p.col[q<.20]=.003; p.col=np.where(((q>.50)&(q<.60))[:,None],ir*.12,p.col); P.append(p)
    return P
def haar(v,N,C,ok):
    """dense crest, cheeks, beard: the roots lie where the painting shows hair on the skin"""
    rg=np.random.default_rng(4); r=ROW-v[:,2]; px=PX-v[:,0]; y=v[:,1]; lu=C.mean(1); sat=(C.max(1)-C.min(1))/np.maximum(C.max(1),1e-3); P=[]
    half=np.where(px<840,np.interp(r,[255,300,350,400,425],[78,72,52,20,3]),np.interp(r,[250,330,450,600,680],[78,74,66,42,20])); kamm=(np.abs(y)<half)&(N[:,2]>-.35)&((px>800)|(r<422))&(px<1075)&((px<950)&(r<560)|(N[:,0]<-.2)&(px>=950)&(r<690))
    def setz(m,n): i=np.flatnonzero(m); return i[rg.integers(0,len(i),n)]
    import maehne as M; back=A(-1,0,0)
    def fuellen(m,ng,n,rad,fl,L,conv,streu,bone,name,seed,kern=0.,wv=(3,8)):
        """ng guides on the roots m, n locks in layers around them; fl(i) gives start and end direction"""
        w=np.flatnonzero(m); w=w[np.random.default_rng(seed).permutation(len(w))]; s_=v[w[:4000]]; g=[0]; d=np.linalg.norm(s_-s_[0],axis=1)
        for _ in range(ng-1): j=int(d.argmax()); g.append(j); d=np.minimum(d,np.linalg.norm(s_-s_[j],axis=1))
        gi=w[:4000][g]; rg=np.random.default_rng(seed); d0,d1=fl(gi,rg); G=M.fluss(v[gi]-N[gi]*3,nrm(d0),nrm(d1),L(gi)*rg.uniform(.74,1.16,ng),14,.8); G=M.welle(G,rg,rg.uniform(*wv,ng),rg.uniform(.6,1.1,ng),rg.uniform(0,6.28,ng)); tone=rg.uniform(.78,1.22,ng); T_=cKDTree(v[gi])
        if kern: q=M.kern(G,bone,kern,2.4,.42,name); q.v=q.v/K; P.append(q)
        for lay,(k_,r_) in enumerate(zip(n,rad)):
            i=w[rg.integers(0,len(w),k_)]; dd,jj=T_.query(v[i],3); j=jj[np.arange(k_),rg.choice(3,k_,p=[.7,.2,.1])]; C=M.bueschel(G,j,v[i]-N[i]*3-G[j,0],rg.uniform(.6,1.02,k_) if lay==0 else rg.uniform(.7,1.,k_),conv,rg,streu[lay]); q=M.strang(C,r_*rg.uniform(.75,1.25,k_),bone,seed+lay,tone[j]*rg.uniform(.85,1.18,k_),(10,7,4)[lay],(.5,.6,.8)[lay],(1,1,0)[lay],name); q.v=q.v/K; P.append(q)
    rg_=lambda i:1.
    def kamm_f(i,rg):
        T=back-N[i]*(N[i]@back)[:,None]; T/=np.maximum(np.linalg.norm(T,axis=1),.2)[:,None]; h=np.clip((px[i]-880)/140,0,1); f=np.clip((px[i]-600)/240,0,1); y_=y[i]/half[i]; n=len(i)
        d0=N[i]*[1,.5,1]*(1.25-.45*h)[:,None]+T*(.42+.25*f)[:,None]+np.stack([0*f,y_*.30+rg.normal(0,.08,n),.25*(1-h)],-1); d1=np.stack([-1.-0*f,y_*.34+rg.normal(0,.09,n),np.interp(px[i],[600,740,860,960,1060],[.75,.35,-.10,-.95,-1.8])+rg.normal(0,.05,n)],-1); return d0,d1
    fuellen(kamm,190,(1050,1150,480),(5.8,3.6,1.9),kamm_f,lambda i:np.interp(px[i],[590,650,760,860,980,1060],[150,185,198,190,160,120])*rg_(i)*(1-.30*(np.abs(y[i])/half[i])**2),.5,(8,13,22),'head','mane',90,9.)
    wange=((np.abs(y)>62)&(((px>742)&(px<868)&(r>452)&(r<650))|((px>655)&(px<800)&(r>np.interp(px,[655,700,745,800],[655,600,545,540]))&(r<690)))&(sat<.62)|((np.abs(y)>70)&(px>765)&(px<850)&(r>470)&(r<640))); bart=(px<725)&(r>668)&(r<712)&(N[:,2]<.25)|((px<640)&(r>662)&(r<700)&(np.abs(y)<78))
    def wange_f(i,rg): s=np.sign(y[i]); n=len(i); t=nrm(A(-.55,0,-.85)+0*N[i]-N[i]*((A(-.55,0,-.85)*N[i]).sum(1))[:,None]); return N[i]*.42+t,t+N[i]*.10+np.stack([0*s-.10,-.10*s,0*s-.25],-1)
    def bart_f(i,rg): n=len(i); s=y[i]/80; return N[i]*.35+np.stack([0*s-.10,.20*s,0*s-.9],-1),np.stack([0*s-.42,-.16*s,0*s-1.],-1)
    fuellen(wange,90,(900,1000,420),(4.2,2.8,1.5),wange_f,lambda i:np.interp(r[i],[450,520,640,700],[50,66,68,54]),.45,(6,9,13),'head','beard',120,0.,(1,4))
    fuellen(bart,44,(430,500,220),(4.3,2.8,1.5),bart_f,lambda i:60-18*np.clip(np.abs(y[i])/90,0,1),.45,(6,9,13),'jaw','beard',130,0.,(1,4))
    for q in P: q.col=q.col*np.array([1.06,.98,.90])*(1+.35*np.clip(noise(q.v,.03,9),-1,1))[:,None]
    print('roots',int(kamm.sum()),int(wange.sum()),int(bart.sum())); return P
def gewicht(P):
    r=ROW-(P[:,2]-AUGE[2])/KH; px=PX-(P[:,0]-AUGE[0])/KH; st=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); j=st(606,622,r)*(1-st(650,740,px)); h=1-st(800,930,px)*st(380,520,r+.25*(px-800)); h=np.clip(h,0,1); c=st(960,1060,px)*.8+.2*st(640,720,r)*(px>780); c=np.clip(c,0,1); n=np.clip(1-h,0,1)
    return {'jaw':j,'head':(1-j)*h,'neck':(1-j)*n*(1-c),'chest':(1-j)*n*c}
if __name__=='__main__':
    t=time.time(); g=kopf_sd(); p=g.mesh('head','head',SKIN,1,1,rough=.6); p.v=p.v/K; print('mesh',len(p.v),round(time.time()-t,1)); N=np.nan_to_num(p.normals()); C,h,ok=farbe(p.v,p.f,N); p.v=p.v+N*(np.clip(h,-.8,.6)*2.4)[:,None]; p.col=C; Z=zaehne()
    for q in Z:      # tusks and iron take the painting where it shows them, the rest keeps its own drawing
        if q.name in('tusk','band'):
            c,_,o=farbe(q.v,q.f,np.nan_to_num(q.normals()),'zahn'); L_=np.clip(c.mean(1)/max(np.median(c[o].mean(1)),1e-4),.35,2.6); q.col=np.where(o[:,None],c*1.05,q.col/q.col.mean(1)[:,None]*np.median(c[o].mean(1))*.9)
    g_=p.col.mean(1,keepdims=True); p.col=np.clip(g_+(p.col-g_)*1.18,0,1); Q=[p]+Z+augen()+haar(p.v,N,C,ok); w=np.clip((h+.1)*1.2,-.5,.5); p.rough=np.clip(.62-.10*w,.45,.75)
    for q in Q: q.v=welt(q.v); q.fertig=True; q.neu=True
    pickle.dump(Q,open('/root/w/kopf3/kopf.pkl','wb'),4); print('parts',len(Q),sum(len(q.v) for q in Q),round(time.time()-t,1))
