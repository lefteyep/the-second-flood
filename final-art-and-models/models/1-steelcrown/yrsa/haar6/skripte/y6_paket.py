"""Yrsa 6: soften the resting face, paint hair roots, pack skin + eyes + lashes into one square, three sizes. Out: ~/w/kopf6/"""
import sys,os; from scene import *; from eyes import *; from scipy.spatial import cKDTree; from scipy.spatial.transform import Rotation as R_
OUT='kopf6'; os.makedirs(OUT,exist_ok=True); SEAT=np.array([0,1.698,.0075]); A_=2048
sst=lambda a,b_,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b_-a),0,1))
def soft():
    d=np.load('ict.npz'); c=np.load('corr.npz'); q=dict(np.load('y6f_fit.npz')); f=np.load('y6_form.npz'); v=q['v'].copy(); ex=[str(e) for e in d['ex']]
    for i,a in zip(f['use'],f['exs']):
        if ex[i].startswith('browDown'): v-=.75*a*d['EX'][i]
        if ex[i].startswith('mouthPress'): v-=.8*a*d['EX'][i]
    for e,a in(('browInnerUp',.10),('browOuterUp_L',.06),('browOuterUp_R',.06),('mouthSmile_L',.05),('mouthSmile_R',.05)):
        if e in ex: v+=a*d['EX'][ex.index(e)]
    M=d['M'];F=d['F']; i=np.unique(F[np.isin(M,[0,1])]); sk=np.zeros(len(v),bool); sk[i[i>=0]]=1; L=(v[c['idx']]*c['w'][...,None]).sum(1); m=L[14]
    m=(L[61]+L[291])/2; g=np.exp(-((v[:,0]-m[0])/2.0)**4-((v[:,1]-m[1])/.95)**4)*sst(m[2]-1.2,m[2]+.4,v[:,2])*sk; v[:,1]+=g*.10*(v[:,1]-m[1]); v[:,2]+=.09*g
    jw=sst(m[1]+3.6,m[1]-.8,v[:,1])*sst(-3.5,.5,v[:,2])*sk*sst(L[152][1]-3.5,L[152][1]-.5,v[:,1]); v[:,0]*=1-.05*jw; nk=sst(L[152][1]+.5,L[152][1]-2.,v[:,1])*sk; v[:,0]*=1-.09*nk
    ch=L[152]; k=sst(ch[1]+2.6,ch[1]+.4,v[:,1])*sst(ch[1]-3,ch[1]-.6,v[:,1])*sst(3,7,v[:,2])*sk; v[:,0]*=1-.05*k
    q['v']=v; np.savez('y6g_fit.npz',**q); np.save('y6g_lm.npy',np.load('y6_lm.npy')); return v,d,c
def roots(P):
    """signed distance (cm) behind the painted hairline and place along it, read in the side view of the sheet"""
    H=np.array([(560,183),(640,186),(668,200),(690,235),(712,275),(745,320),(785,360),(815,385),(850,372),(880,338),(915,345),(938,390),(925,450),(905,490),(925,545),(960,590),(985,640)],float); O=np.array([500,-150]); k=2
    t=np.r_[0,np.cumsum(np.hypot(*np.diff(H,axis=0).T))]; s=np.linspace(0,t[-1],1600); from scipy.interpolate import PchipInterpolator as Pc; h=np.c_[Pc(t,H[:,0])(s),Pc(t,H[:,1])(s)]
    q=np.load('y6f_s_fit.npz'); p=q['pose']; r=R_.from_euler('yxz',p[:3]); X=np.c_[np.abs(P[:,0]),P[:,2],-P[:,1]]; c=r.apply(X)+[p[3],p[4],0]; z=p[5]*10-c[:,2]; f=float(q['f']); u=np.c_[750+f*c[:,0]/z,750-f*c[:,1]/z]*440/1500+[545,185]
    im=np.zeros((1000*k,900*k),np.uint8); poly=np.r_[h,[(1390,640),(1390,-140),(510,-140)]]; cv2.fillPoly(im,[np.round((poly-O)*k).astype(np.int32)],1); D=cv2.distanceTransform(im,cv2.DIST_L2,5)-cv2.distanceTransform(1-im,cv2.DIST_L2,5); uu=((u-O)*k).astype(np.float32)
    dd=np.concatenate([cv2.remap(D,a[:,0].reshape(-1,1),a[:,1].reshape(-1,1),1,borderMode=cv2.BORDER_REPLICATE).ravel() for a in np.array_split(uu,len(uu)//30000+1)])/k*.0427
    j=cKDTree(h).query(u,workers=-1)[1]; return dd,s[j]*.0427
def hairpaint(C,P,ok,seed):
    p=P[ok].astype(float); d,s=roots(p); r=np.random.default_rng(5); n1=lambda fr,sd:np.interp(s*fr%997,np.arange(998),np.random.default_rng(sd).random(998)); a1,a2,a3=n1(13,1),n1(37,2),n1(83,3)
    a4=n1(190,4); d=np.maximum(d,.9*(1-np.abs(p[:,0])/1.6)*0+np.where((np.abs(p[:,0])<1.7)&(p[:,1]<0),(p[:,2]-9.0)*.9,-9)); e=d-.15+.5*(a1-.5)+.45*(a2-.5)+.5*(a3-.5)+.6*(a4-.5); a=sst(-.1,1.0,e)*sst(-.9,.1,d); a=np.maximum(a,sst(1.0,1.8,d)); col=np.array([.052,.019,.009])*(.55+.9*(.5*a2+.5*a3))[:,None]; o=C.copy(); c=C[ok]; o[ok]=c*(1-a[:,None]*.96)+col*a[:,None]*.96; A=np.zeros(ok.shape,np.float32); A[ok]=a; return o,A
lin=lambda a:np.where(a<.04045,a/12.92,((a+.055)/1.055)**2.4); srgb=lambda a:np.where(a<.0031308,a*12.92,1.055*np.clip(a,1e-6,1)**(1/2.4)-.055)
def leben(c,n,ok,P_,LL,K):
    """freckles, pores, warmer nose and cheeks, clearer scar (face square 2048)"""
    g=np.random.default_rng(8); H,W=ok.shape; q=P_[ok]; w=np.zeros(ok.shape,np.float32); gs=lambda m,r:np.exp(-(((q-m)/r)**2).sum(1))
    nose=LL[4]; ck=[LL[117],LL[346]]; fl=np.maximum.reduce([gs(LL[195],[2.6,4,1.6]),.95*gs(ck[0],[2.4,4,1.7]),.95*gs(ck[1],[2.4,4,1.7]),.38*gs((LL[151]+LL[9])/2,[4.5,4,2.2]),.25*gs(LL[152],[3.5,4,2])]); front=sst(.5,-2.5,q[:,1]); w[ok]=fl*front; w*=1-np.clip(K*1.1,0,1)
    wm=np.zeros_like(w); wm[ok]=np.maximum.reduce([gs(nose+[0,0,.3],[1.5,3,1.3]),.8*gs(ck[0]+[0,0,-.6],[2.0,4,1.5]),.8*gs(ck[1]+[0,0,-.6],[2.0,4,1.5]),.35*gs(LL[152],[1.4,3,1.0])])*front; wm=cv2.GaussianBlur(wm,(0,0),6)[...,None]; c=c*(1+wm*np.array([.05,-.17,-.20],np.float32))
    k_=np.zeros((H,W),np.float32); up_=(LL[[159,386]]+LL[[105,334]])/2-[0,0,.15]; k_[ok]=np.exp(-((np.minimum(*[(((q-m)/[1.7,3,.62])**2).sum(1) for m in up_]))**1.5)); k_=cv2.GaussianBlur(k_,(0,0),8)[...,None]; c=c*(1+k_*np.array([.30,.34,.36],np.float32))
    # creases beside the nostrils and at the corners of the mouth: painted lines softened
    for ids,rad,sg_,to in(((129,358,98,327),.55,13,.75),((61,291),.42,17,.85)):
        k_=np.zeros((H,W),np.float32); k_[ok]=np.exp(-(cKDTree(LL[list(ids)]).query(q,workers=-1)[0]/rad)**4); k_=cv2.GaussianBlur(k_,(0,0),5)[...,None]*to; hi=cv2.GaussianBlur(np.maximum(c,cv2.GaussianBlur(c,(0,0),sg_)),(0,0),sg_*.6); c=c*(1-k_)+hi*k_
    # freckles: many faint small ones, a few darker
    A=np.zeros((H,W),np.float32); cand=np.argwhere(g.random((H,W))<w*.0085); px=.0075
    for y,x in cand:
        r=g.gamma(3.,.0080)+.009; a=g.uniform(.12,.45) if g.random()<.85 else g.uniform(.45,.75); cv2.ellipse(A,(int(x*8),int(y*8)),(int(8*r/px),int(8*r/px*g.uniform(.65,1))),g.uniform(0,180),0,360,float(a),-1,cv2.LINE_AA,3)
    A=cv2.GaussianBlur(A,(0,0),1.5)[...,None]; print('freckles',len(cand)); c=c*(1-A*np.array([.28,.46,.53],np.float32))
    # pores and fine mottling
    nz=g.normal(size=(H,W)).astype(np.float32); f1=cv2.GaussianBlur(nz,(0,0),1.6); f1/=f1.std(); f2=cv2.GaussianBlur(nz,(0,0),7); f2/=f2.std(); po=np.clip(f1-1.1,0,2.2); sk_=(1-np.clip(K,0,1))*ok; c=c*(1-.10*(po*sk_)[...,None])*(1+.028*(f2*sk_)[...,None]*np.array([.6,1.1,1.1],np.float32)); h=-cv2.GaussianBlur(po,(0,0),.9)*sk_; n=n*2-1; n[...,0]-=np.gradient(h,axis=1)*.42; n[...,1]+=np.gradient(h,axis=0)*.42; n=n/np.linalg.norm(n,axis=-1,keepdims=True)*.5+.5
    fr=np.zeros((H,W),np.float32); fr[ok]=front; fr=cv2.GaussianBlur(fr,(0,0),5)[...,None]; bl=cv2.GaussianBlur(c,(0,0),22); c=np.clip(c*(1+fr*np.clip(.5*(c-bl).mean(-1,keepdims=True)/bl.mean(-1,keepdims=True),-.22,.16)),.004,1)
    # scar: same line, more contrast, a red edge
    m=np.zeros((H,W),np.float32); cv2.polylines(m,[np.array([(1128,150),(1150,235),(1178,320),(1200,372),(1236,425)],np.int32)],False,1.,46,cv2.LINE_AA); m=cv2.GaussianBlur(m,(0,0),9)[...,None]; bl=cv2.GaussianBlur(c,(0,0),16); d_=c-bl; dl=d_.mean(-1,keepdims=True); c=np.clip(c+m*(.95*d_),.01,1); red=np.clip(-dl/(bl.mean(-1,keepdims=True)*.12),0,1)*m; c=c*(1-red*np.array([.02,.13,.12],np.float32)); return c.astype(np.float32),n.astype(np.float32)
def pack():
    C=np.zeros((A_,A_,3),np.float32); N=np.zeros_like(C); N[:]=(.5,.5,1); O=np.zeros_like(C); O[:]=(1,.5,0)
    from skin_yrsa import dilate
    for tag,res,x,y,w,ti in(('Y6fFace',2048,0,0,1536,0),('Y6fBack',1024,1536,0,512,1)):
        c=lin(cv2.imread(f'T_{tag}_C.png')[...,::-1].astype(np.float32)/255); n=cv2.imread(f'T_{tag}_N.png')[...,::-1].astype(np.float32)/255; o=cv2.imread(f'T_{tag}_ORM.png').astype(np.float32)/255; m=np.load(f'y6f_map{ti}_{res}.npz'); ok=m['ok']
        # calmer, fresher skin: brown stains softened, a little rose instead
        l=(c@np.array([.3,.6,.1],np.float32))[...,None]; bl=cv2.GaussianBlur(l,(0,0),14)[...,None]; dk=np.clip((bl-l)/bl,0,.5); face=ti==0
        P_=m['P']; V_=np.load('y6f_fit.npz')['v']; cc=np.load('corr.npz'); LL=b((V_[cc['idx']]*cc['w'][...,None]).sum(1)); q_=P_[ok]
        if face:
            K=np.zeros(ok.shape,np.float32); near=lambda ids,r:np.exp(-(cKDTree(LL[[i for i in ids if np.abs(LL[i]).sum()>.1]]).query(q_,workers=-1)[0]/r)**4)
            kk=np.maximum.reduce([near([70,63,105,66,107,55,65,52,53,46,300,293,334,296,336,285,295,282,283,276],.55),near([33,160,158,133,153,144,263,387,385,362,380,373],.6),near([61,40,37,0,267,270,291,321,314,17,84,91],.55),near([129,2,358,98,327],.6)]); K[ok]=kk
            y_,x_=np.mgrid[0:res,0:res]; stain=dk[...,0]*(1-K); c=c*(1+.55*stain[...,None]*np.array([.9,1.05,1.1],np.float32))
            w0=np.load('y6f_w0.npy'); inn=np.zeros(ok.shape,np.float32); inn[ok]=sst(2.35,1.8,np.linalg.norm((q_-LL[14])/[1,1.6,.42],axis=1)); inn=cv2.GaussianBlur(inn*(w0<.25),(0,0),3)[...,None]; c=c*(1-inn*np.array([.72,.86,.88],np.float32))
        else:
            e=np.zeros(ok.shape,np.float32); e[ok]=sst(6.9,7.4,np.abs(q_[:,0]))*(np.abs(q_[:,2])<5.5); sm=cv2.GaussianBlur(c,(0,0),12); c=c*(1-.55*e[...,None])+sm*.55*e[...,None]
        if face: c,n=leben(c,n,ok,P_,LL,K)
        c0,al=hairpaint(c,m['P'],ok,ti); 
        if face:
            pass
        c=dilate(c0*ok[...,None],ok); rs=lambda a:cv2.resize(a,(w,w),interpolation=cv2.INTER_AREA)
        C[y:y+w,x:x+w]=rs(c); nn=rs(n)*2-1; ha=rs(al)[...,None]; nn[...,:2]*=1-ha*.8; nn/=np.linalg.norm(nn,axis=-1,keepdims=True); N[y:y+w,x:x+w]=nn*.5+.5; O[y:y+w,x:x+w]=np.stack([rs(o[...,2]),rs(o[...,1])*(1-.0*ha[...,0])+.15*ha[...,0],np.zeros((w,w))],-1).clip(0,1)
    e=cv2.imread('T_EyeY6.png')[...,::-1].astype(np.float32)/255; e=lin(cv2.resize(e,(512,512),interpolation=cv2.INTER_AREA)); yy,xx=np.mgrid[0:512,0:512]/511.-.5; rr=np.hypot(xx,yy); ir=sst(.166,.150,rr)[...,None]; pu=sst(.104,.094,rr)[...,None]; e=e*(1-ir*(1-np.array([.80,.60,.40],np.float32))); e=e*(1-(.55*sst(.115,.158,rr)*(rr<.175))[...,None]); e=e*(1-pu)+.0015*pu; e=e*(1-.55*sst(.02,-.17,yy+.055)[...,None])*np.array([.97,.94,.90],np.float32); C[512:1024,1536:]=e; O[512:1024,1536:]=(1,.08,0); C[1024:1088,1536:1600]=(.012,.006,.004); O[1024:1088,1536:1600]=(1,.6,0)
    w=lambda f,a:cv2.imwrite(f'{OUT}/{f}',(a.clip(0,1)*255+.5).astype(np.uint8)[...,::-1]); w('T_Yrsa6_C.png',srgb(C)); w('T_Yrsa6_N.png',N); w('T_Yrsa6_O.png',O)
KS=1.10
def place(p):
    """to the scale and place of the sheet as agreed (0.427 mm a pixel, eye line 2.42 cm, nose tip 12.6 cm); skull kept inside the hair's outline"""
    p=p*[1.035,KS,1.08]; p=p+[0,12.87*KS-12.6,2.42-3.30*1.08]; 
    fold=lambda t,a,end,lim:np.where(t>a,a+(t-a)*(lim-a)/(end-a),t)
    p=p.copy(); p[:,1]=fold(p[:,1],1.5,BK,9.0); p[:,2]=fold(p[:,2],7.,TP,14.2); a=np.abs(p[:,0]); p[:,0]=np.sign(p[:,0])*np.where(a>6.7,6.7+(a-6.7)*.66,a); return p
def lashes_(*a,**k): V,F=lashes(*a,**k); return place(V),F
def meshes(v,d):
    global BK,TP; h=b(v)[np.unique(d['F'][np.isin(d['M'],[0,1])])[1:]]; h=h[h[:,2]>-3]*[1.035,KS,1.08]+[0,12.87*KS-12.6,2.42-3.30*1.08]; BK,TP=h[:,1].max(),h[:,2].max(); print('skull back, top, half width',BK.round(1),TP.round(1),np.abs(h[h[:,2]>7][:,0]).max().round(1))
    M,F,T=d['M'],d['F'],d['T']; res={}; V=b(v); sock=np.zeros(len(M),bool); uvq=np.where(T[...,None]>=0,d['vt'][T],np.nan); cu=np.nanmean(uvq,1); sock=(M==1)&(cu[:,0]-1>.69)&(cu[:,1]>.78)
    sel=np.isin(M,[0,1])&~sock; f=F[sel]; uv=np.nan_to_num(uvq[sel]); m1=(M[sel]==1)[:,None]; U=np.empty_like(uv); U[...,0]=np.where(m1,.75+(uv[...,0]-1)*.25,uv[...,0]*.75); U[...,1]=np.where(m1,.75+uv[...,1]*.25,.25+uv[...,1]*.75)
    used=np.unique(f[f>=0]); mp=-np.ones(len(V),int); mp[used]=np.arange(len(used)); f=np.where(f>=0,mp[f],-1)
    def grab(o):
        e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles(); n=len(e.vertices); co=np.zeros(n*3); e.vertices.foreach_get('co',co); no=np.zeros(n*3); e.vertices.foreach_get('normal',no); t=np.zeros(len(e.loop_triangles)*3,int); e.loop_triangles.foreach_get('vertices',t); lt=np.zeros_like(t); e.loop_triangles.foreach_get('loops',lt); u=np.zeros(len(e.loops)*2); e.uv_layers[0].data.foreach_get('uv',u); return co.reshape(-1,3),no.reshape(-1,3),t.reshape(-1,3),u.reshape(-1,2)[lt].reshape(-1,3,2)
    full=None; m_=lambda p:np.c_[p[:,0],p[:,2],-p[:,1]]
    V=place(V)
    for lv,tg in((-1,None),(0,10000),(1,3000),(2,850)):
        reset(); o=mesh('h',V[used],f,U,mi=np.zeros(len(f),int),mats=[simple('a',(1,1,1))]); bpy.context.view_layer.objects.active=o
        if lv<0: s=o.modifiers.new('s','SUBSURF'); s.levels=1; s.uv_smooth='PRESERVE_BOUNDARIES'
        else:
            g=o.vertex_groups.new(name='g'); p=V[used]; w=np.where((p[:,1]<-3)&(np.abs(p[:,0])<6)&(p[:,2]>-7),1.,.25); ew=np.where((np.abs(np.abs(p[:,0])-3.2)<1.7)&(np.abs(p[:,2]-3.1)<1.1)&(p[:,1]<-4),1,w); [g.add([i],float(a),'REPLACE') for i,a in enumerate(w*.8+.0) if a>0]
            t=o.modifiers.new('t','TRIANGULATE'); s=o.modifiers.new('d','DECIMATE'); s.vertex_group='g'; s.invert_vertex_group=True; s.vertex_group_factor=1.; n0=2*(f>=0).all(1).sum()+(f<0).any(1).sum(); s.ratio=tg/n0
        P,N_,t,uu=grab(o)
        if full is None: full=(P,N_,cKDTree(P))
        else: N_=full[1][full[2].query(P)[1]]
        r=dict(P=m_(P)/100+SEAT,N=m_(N_),F=t,UV=uu); print('skin',lv,len(t))
        E=[(place(e_[0]),*e_[1:3],place(e_[3][None])[0],e_[4]*KS) for e_ in eyes('y6g')]; ps=[];ns=[];fs=[];us=[];k=0
        for vv,ff,u,c,rad in E:
            tr=np.concatenate([np.c_[ff[:,[0,1,2]]],ff[(ff[:,3]>=0)][:,[0,2,3]]]); tu=np.concatenate([u[:,[0,1,2]],u[ff[:,3]>=0][:,[0,2,3]]])
            if lv>=0:
                # a plain grid in place of the scan eye: front half only
                a,b1={0:(20,7),1:(12,4),2:(7,2)}[lv]; th=np.linspace(0,1.25,b1+1); ph=np.linspace(0,2*np.pi,a,endpoint=False); gz=(vv-c); fr=np.array([0,-1.,0]); X=[fr*rad]; q=[(.5,.5)]
                # cornea bulge as in the scan
                tt=cKDTree(gz/np.linalg.norm(gz,axis=1)[:,None])
                dirs=[fr]+[np.array([np.sin(h)*np.cos(x),-np.cos(h),np.sin(h)*np.sin(x)]) for h in th[1:] for x in ph]; dirs=np.array(dirs); dd,ii=tt.query(dirs,k=4); w=1/(dd+1e-4); rr=(np.linalg.norm(gz,axis=1)[ii]*w).sum(1)/w.sum(1); vtxuv=np.zeros((len(vv),2)); vtxuv[ff[ff>=0]]=u[ff>=0]; q=(vtxuv[ii]*w[...,None]).sum(1)/w.sum(1)[:,None]; q[0]=.5; vv=c+dirs*rr[:,None]; tr=[(0,1+j,1+(j+1)%a) for j in range(a)]
                for i in range(b1-1):
                    for j in range(a): A,B=1+i*a+j,1+i*a+(j+1)%a; tr+=[(A,A+a,B+a),(A,B+a,B)]
                tr=np.array(tr); tu=q[tr]; fn=np.cross(vv[tr[:,1]]-vv[tr[:,0]],vv[tr[:,2]]-vv[tr[:,0]])
                if (fn*(vv[tr].mean(1)-c)).sum()<0: tr=tr[:,::-1]; tu=tu[:,::-1]
            ps.append(vv); ns.append(unitn(vv-c)); fs.append(tr+k); us.append(np.stack([.75+tu[...,0]*.25,.5+tu[...,1]*.25],-1)); k+=len(vv)
        r.update(eP=m_(np.concatenate(ps))/100+SEAT,eN=m_(np.concatenate(ns)),eF=np.concatenate(fs),eUV=np.concatenate(us))
        if lv<=0:
            LV,LF=lashes_('y6g',None,scale=.85,per=1 if lv<0 else .4,width=.024 if lv<0 else .05); lt=np.concatenate([LF[:,[0,1,2]],LF[:,[0,2,3]]]); r.update(lP=m_(LV)/100+SEAT,lF=lt,lUV=np.tile([.765,.484],(len(lt),3,1)))
        np.savez_compressed(f'{OUT}/kopf6_{"voll" if lv<0 else lv}.npz',**r); print('eyes',len(r['eF']),'lashes',len(r.get('lF',[])))
if __name__=='__main__':
    v,d,c=soft(); 
    if 'form' not in sys.argv: pack()
    meshes(v,d)
