"""Knight on horseback: the rider (rit.py, standing on his sheet) is seated on the war horse (ross.py), with the lance of the sheet. 57 joints."""
import numpy as np, ek, arm, rit, ross, foot, footbase as FB, game
from ek import *
from arm import YS,KS,cl,P3,sst
from ross import H,iH,HS,J,PAR
from scipy.spatial import cKDTree
from PIL import Image
F={k:np.array(v,float) for k,v in game.rig().head.items()}
T=A(-.035,0,.645); M=A(1,-1,1)
def frame(a,f): a=nrm(a); f=nrm(f-a*(f@a)); return np.stack([a,f,np.cross(a,f)],1)
def ik(a,b,l1,l2,want):
    d=b-a; L=np.linalg.norm(d); d=d/L; x=(l1*l1-l2*l2+L*L)/(2*L); h=np.sqrt(max(l1*l1-x*x,1e-6)); w=nrm(want-d*(want@d)); return a+d*x+w*h,w
def joints():
    N={k:v+T for k,v in F.items()}; N['root']=F['root'].copy(); R={k:np.eye(3) for k in F}
    # legs: ball of the foot on the tread of the stirrup
    tread=H(ross.STX,ross.STL,ross.STY)+A(0,0,.004); yaw=np.radians(8); Rz=np.array([[np.cos(yaw),-np.sin(yaw),0],[np.sin(yaw),np.cos(yaw),0],[0,0,1]]); foot_=tread+Rz@A(-.085,-.016,.097); hip=N['thighL']; l1=np.linalg.norm(F['shinL']-F['thighL']); l2=np.linalg.norm(F['footL']-F['shinL']); kn,w=ik(hip,foot_,l1,l2,A(.80,.62,0)); N['shinL'],N['footL']=kn,foot_
    R['thighL']=frame(kn-hip,w)@frame(F['shinL']-F['thighL'],A(1,.12,0)).T; R['shinL']=frame(foot_-kn,w)@frame(F['footL']-F['shinL'],A(1,.12,0)).T; R['footL']=Rz
    # left arm holds the reins
    sh=N['armL']; hd=A(.175,.135,1.80)+A(-.035,0,0); l1=np.linalg.norm(F['foreL']-F['armL']); l2=np.linalg.norm(F['handL']-F['foreL']); el,w=ik(sh,hd,l1,l2,A(-.55,.75,-.35)); N['foreL'],N['handL']=el,hd; w0=nrm(np.cross(np.cross(F['foreL']-F['armL'],F['handL']-F['foreL']),F['handL']-F['armL'])); w0=A(-1,.25,0)
    R['armL']=frame(el-sh,w)@frame(F['foreL']-F['armL'],w0).T; R['foreL']=frame(hd-el,w)@frame(F['handL']-F['foreL'],w0).T; R['handL']=R['foreL']; R['itemL']=R['foreL']; N['itemL']=hd+R['handL']@(F['itemL']-F['handL'])
    for k in('thigh','shin','foot'): N[k+'R']=N[k+'L']*M; R[k+'R']=np.diag(M)@R[k+'L']@np.diag(M)
    return N,R
N,ROT=joints()
LA=nrm(A(1.,-.015,.0)); LD=nrm(A(0,0,-1.)); LS=KS*1.2; LY=740.
def L_(y,x,z=0.): """lance: y,x on the sheet, z out of the sheet, all in sheet pixels"""; y,x,z=np.broadcast_arrays(*(np.asarray(q,float) for q in(y,x,z))); return N['itemR']+(LA*(LY-y)[...,None]+LD*(x-1326)[...,None]+np.cross(LA,LD)*z[...,None])*LS
def bones():
    B={}; gr=game.rig()
    for k in gr.names: B[k]=(gr.parent[k],V3(N[k]))
    full={k:v for k,v in J.items()}
    for k,v in J.items():
        if k[-1]=='L': full[k[:-1]+'R']=(v[0],-v[1],v[2])
    order='hHips hSpine hChest hHead hJaw pennant1 pennant2 clothL clothR hArmL hForeL hKneeL bladeL hThighL hShinL hHockL hArmR hForeR hKneeR bladeR hThighR hShinR hHockR neck1 neck2 hoofFL hoofFR hoofHL hoofHR tail1 tail2 earL earR'.split(); 
    for k in order:
        if k=='pennant1': B[k]=('itemR',V3(L_(158,1342))); continue
        if k=='pennant2': B[k]=('pennant1',V3(L_(178,1485))); continue
        q=PAR[k] if k in PAR else ross.sw(PAR[k[:-1]+'L']) if k[-1]=='R' else PAR[k]; B[k]=(q,V3(H(*full[k])))
    return B
def V3(v): from kit import V; return V(*np.asarray(v,float))
def rig(): return game.Rig(bones())
# ---------------------------------------------------------------- weights travel with the points
def sided(p): return 1 if p.bone[-1]=='L' else -1 if p.bone[-1]=='R' else 0
def keepw(p,W):
    """weights are known point by point before the figure is seated; the light mesh later asks the nearest point"""
    names=list(W); Q=np.stack([np.broadcast_to(np.asarray(W[k],float),(len(p.v),)) for k in names],1); s=max(1,len(p.v)//40000); t=cKDTree(p.v[::s]); Q=Q[::s]
    p.wfun=lambda P:(lambda d,i:{k:(Q[i][:,:,n]*(1/(d+1e-5))).sum(1)/(1/(d+1e-5)).sum(1) for n,k in enumerate(names)})(*t.query(P,k=4))
def lbs(v,W):
    s=sum(W.values()); o=np.zeros_like(v)
    for k,w in W.items():
        if np.ndim(w)==0: w=np.full(len(v),float(w))
        o+=((v-F[k])@ROT[k].T+N[k])*(w/s)[:,None]
    return o
def outof(p,o):
    """cloth and legs lie outside on the horse and its saddle, never inside"""
    B=ross.tables()['B']; x,l,y=iH(p.v); s=np.sign(l); i=np.clip(np.rint((x-480)/4),0,89).astype(int); a=np.abs(l); nl,ny=a.copy(),y.copy()
    for k in np.unique(i):
        m=np.flatnonzero((i==k)&(x>500)&(x<835)&(y>120))
        if not len(m): continue
        C=B[k]; d=np.gradient(C,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9; n=np.stack([d[:,1],-d[:,0]],1); Q=C+n*o; t=cKDTree(Q); dd,j=t.query(np.stack([a[m],y[m]],1)); e=((np.stack([a[m],y[m]],1)-Q[j])*n[j]).sum(1); bad=e<0; q=Q[j[bad]]+n[j[bad]]*(1.5*np.exp(e[bad]/12))[:,None]; nl[m[bad]],ny[m[bad]]=q[:,0],q[:,1]
    p.v=H(x,nl*np.where(s==0,1,s),ny)
def seat(P):
    for p in P:
        n,b=p.name,p.bone; v0=p.v.copy(); y=YS(v0); W=p.wfun(v0) if hasattr(p,'wfun') else {b:np.ones(len(v0))}
        if n=='sleeve': s=b[-1]; W=rit.arm.WA(v0*(1,1 if s=='L' else -1,1)); W={k[:-1]+s:w for k,w in W.items()}
        # sheet pose -> the Footman's joints
        old=p.bone
        if b[:4]=='hand' and n=='plate': p.bone='fore'+b[-1]
        if b[:5]=='thigh' and n!='trouser': p.bone='shin'+b[-1]
        arm.fit([p]); p.bone=old
        PW=W
        if n in('sash','mail') or (n in('plate','rivets') and b=='hips' and y.mean()>345):
            t=sst(345,455,y); l=np.clip(.5+v0[:,1]/(.05 if n=='mail' else .008),0,1); t=t*(.86 if b=='skirtB' else 1.); PW={'hips':1-t,'thighL':t*l,'thighR':t*(1-l)}
        p.v=lbs(p.v,PW)
        if n in('sash','mail','trouser') or (n in('plate','rivets') and b=='hips'): outof(p,{'trouser':12.,'mail':17.,'sash':22.}.get(n,24.))
        keepw(p,W)
    return P
# ---------------------------------------------------------------- lance and gauntlets
def lance():
    out=[]; raw=np.asarray(Image.open('/root/w/rt.png').convert('RGB')).astype(np.float32)/255; import gemalt; from scipy.ndimage import map_coordinates,distance_transform_edt,binary_erosion; im=gemalt.lin(raw); fg=np.abs(raw-np.median(raw[:10].reshape(-1,3),0)).max(2)>.05; bl=fg&(raw[...,2]>raw[...,0]*1.12); ax=np.cross(LA,LD)
    def paint(p,mask,k=1.,team=False):
        d,ix=distance_transform_edt(~binary_erosion(mask,iterations=1),return_indices=True); q=im[ix[0],ix[1]]; r=(p.v-N['itemR'])/LS; x,y=1326+r@LD,LY-r@LA; c=np.stack([map_coordinates(q[...,i],[y,x],order=1,mode='nearest') for i in range(3)],-1)
        if team: b=np.clip(((c[:,2]-c[:,0])/np.maximum(c[:,2],1e-3)-.02)/.2,0,1); import view; g=(c@A(.2126,.7152,.0722)/(view.TEAM@A(.2126,.7152,.0722)))[:,None]*1.15; p.col=c*(1-b)[:,None]+np.repeat(g,3,1)*b[:,None]; p.team=b
        else: p.col=c*k
        return p
    rod=lambda ys,rs,n,m,**k:tube(np.stack([L_(y,1326) for y in np.linspace(ys[0],ys[1],8)]),lambda t:np.interp(lerp(ys[0],ys[1],t),*rs)*LS,n,m,up=ax,bone='itemR',**k)
    box=np.zeros(fg.shape,bool); w=lambda y0,y1:(lambda b:(b.__setitem__((slice(y0,y1),slice(1310,1342)),True),b)[1])(box.copy())&fg&~bl
    s=rod((95,885),([95,900],[7.2,8.2]),900,26,name='schaft',disp=lambda t,a:(.35*np.sin(a*9+t*14)+.25*np.sin(a*17-t*30))*LS); s.mat='wood'; s.rough[:]=.68; paint(s,w(215,680)); out.append(s)
    g=rod((681,798),([681,684,795,798],[8.5,10.4,10.4,8.5]),420,40,name='strap',disp=lambda t,a:(1.1*np.abs(np.sin(t*np.pi*9+a))**.6-1.1*np.exp(-(np.sin(t*np.pi*9+a)/.18)**2))*LS); arm.lea(g,301,1.); paint(g,w(684,796)); out.append(g)
    for y0,y1,rs in((874,902,([874,877,899,902],[8.5,11.,11.4,9.])),(78,104,([78,82,86,96,100,104],[9.,11.5,9.5,9.8,11.8,9.])),(206,216,([206,208,214,216],[8.5,10.5,10.5,8.5]))): p=rod((y0,y1),rs,120,40,name='spitze'); foot.st(p,302+y0,1.1); paint(p,w(70,104) if y0<100 else w(874,900)); out.append(p)
    u,v=np.meshgrid(np.linspace(0,1,int(260*ek.Q)+8),np.linspace(0,2*np.pi,int(64*ek.Q)*2+8,endpoint=False),indexing='ij'); y=lerp(80,10,u); hw=np.interp(y,[10,14,40,66,80],[.15,1.8,6.5,10.5,7.]); th=np.interp(y,[10,14,40,66,80],[.15,1.,2.8,4.5,7.]); c,s_=np.cos(v),np.sin(v); r=1/(np.abs(c)**1.15+np.abs(s_)**1.15)**(1/1.15); p=Part(L_(y,1326+hw*c*r,th*s_*r).reshape(-1,3),grid_f(*u.shape,False,True),(.5,.5,.5),.4,1.,bone='itemR',name='spitze').orient(); foot.st(p,310,1.2); paint(p,w(8,80)); out.append(p)
    # pennant with two tails
    t_=FB.grid
    for k,(e0,e1) in enumerate(((([1333,1400,1480,1560,1628],[105,119,139,158,170]),([1333,1432,1470,1530,1628],[158,178,181,178,171])),(([1333,1432,1470,1530,1628],[158,178,195,217,248]),([1333,1400,1480,1560,1630],[208,217,231,241,249])))):
        u,v=t_(620,220); x=lerp(1331,1627,u); a=np.interp(x,*e0); b=np.interp(x,*e1); rg=1.3*np.sin(x*.55+k)*sst(1360,1450,x)+.8*np.sin(x*1.3+k*2); y=lerp(a+(rg if k==0 else rg*sst(1425,1440,x)),b+(rg if k==1 else rg*sst(1425,1440,x)),v); z=sst(0,.18,u)*(9*np.sin(u*9.5+.35*(y-160)*.03+k*.5)+4*np.sin(u*21+(y-160)*.02))*(.4+.8*u); P=L_(y,x,z); p=sheet(P,2.2*LS,bone='pennant1',name='fahne'); FB.cloth(p,arm.BLUE,320+k); fgb=np.zeros(fg.shape,bool); fgb[90:265,1334:1640]=fg[90:265,1334:1640]; paint(p,fgb,team=True); p.rough[:]=.88; p.mat='cloth'
        p.wfun=lambda P:(lambda x:(lambda i,j:{'itemR':i,'pennant1':(1-i)*(1-j),'pennant2':(1-i)*j})(sst(1352,1334,x),sst(1430,1530,x)))(1326+(P-N['itemR'])@LD/LS); out.append(p)
    q=rod((104,210),([104,107,207,210],[8.5,9.6,9.6,8.5]),260,32,name='fahne',disp=lambda t,a:.4*np.sin(t*60)*LS); FB.cloth(q,arm.BLUE,330); fgb=np.zeros(fg.shape,bool); fgb[110:204,1319:1333]=True; paint(q,fgb&bl,team=True); q.mat='cloth'; out.append(q)
    return out
def gauntlets():
    out=[]
    for s,b in((1,'handL'),(-1,'handR')):
        c=arm.FI*[1,s,1]; a=LA if s<0 else nrm(A(.85,-.45,.1)); w=(arm.WR-arm.FI)*[1,s,1]; p=FB.fist(c,a,w,(0,s,0),b,130+s,1.06); foot.st(p,140+s,.42); out.append(p)
        # finger plates: thin ridges across the back of the hand
        a_=nrm(A(*a)); w_=nrm(w-a_*(w@a_)); y=np.cross(a_,w_); y=y if y@A(0,s,0)>0 else -y; u,v=FB.grid(90,120,-1,1); P=c+(a_*(u*.041)[...,None]+w_*lerp(.070,-.014,v)[...,None]+y*(.037-.010*u*u-.006*(v-.4)**2*2)[...,None]); p=sheet(P,.0032,.0011*np.abs(np.sin(v*np.pi*3.5))**.5,c=c-y*.05,bone=b,name='plate'); out.append(foot.st(p,144+s,.5))
    return out
def voll(q=1.,weapon=True):
    arm.under=lambda p:None; P=rit.make(q); b=rit.cfg(); b.project(P); b.relief(P); G=gauntlets(); Lz=lance(); X=ross.make(q,hand=N['itemL']); rb=b
    arm.fertig(P+G)
    b=ross.cfg(); b.project(X); b.relief(X); arm.fertig(X+Lz); seat(P)
    for p in G: W={p.bone:np.ones(len(p.v))}; p.v=lbs(p.v,W)
    return P+G+Lz+X
make=lambda q,only=None,fitted=True:voll(q)
def tabelle():
    return {k:np.round(np.array(v[1]),4).tolist() for k,v in bones().items()}
