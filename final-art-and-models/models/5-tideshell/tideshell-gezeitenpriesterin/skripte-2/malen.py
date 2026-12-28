"""python malen.py : teile.pkl + blatt.png -> gemalt.pkl. Jeder Punkt nimmt die Farbe der Ansicht, der er zugewandt ist, nur aus Bildpunkten seines Werkstoffs; Tiefenbild gegen Verdecktes."""
import pickle,numpy as np,gemalt,masken
from ek import *
from PIL import Image
from scipy.ndimage import binary_opening,binary_erosion,distance_transform_edt,gaussian_filter,map_coordinates,minimum_filter
from prist import KS,GY,FX,SX,BX
P=pickle.load(open('teile.pkl','rb')); raw=np.asarray(Image.open('blatt.png').convert('RGB')).astype(np.float32)/255; im=gemalt.lin(raw).astype(np.float32); bg=np.median(raw[:10].reshape(-1,3),0); fg=binary_erosion(binary_opening(np.abs(raw-bg).max(2)>.05,iterations=1),iterations=1)
yy,xx=np.mgrid[:941,:1672]; box=lambda x0,x1,y0,y1:(xx>x0)&(xx<x1)&(yy>y0)&(yy<y1); M=masken.masks(raw,fg,None,box); I={}
for k_,m in M.items():
    m=binary_opening(m,iterations=1) if k_ not in('haar','stab') else m; d,ix=distance_transform_edt(~m,return_indices=True); q=im[ix[0],ix[1]]; I[k_]=(np.where((d>0)[...,None],np.stack([gaussian_filter(q[...,a],1.) for a in range(3)],-1),im),d.astype(np.float32)); print(k_,int(m.sum()),end=' ')
VIEWS=[('f',A(0,1,0),A(1,0,0),FX),('s',A(-1,0,0),A(0,1,0),SX),('b',A(0,-1,0),A(-1,0,0),BX)]; k=2; H,W=941,1672; L=A(.2126,.7152,.0722)
use=[p for p in P if p.name not in masken.SKIP and p.name!='gesicht']; acc={id(p):[np.zeros((len(p.v),3)),np.zeros(len(p.v))] for p in use}; nor={id(p):np.nan_to_num(p.normals()) for p in use}
samp=lambda J,x,y:np.stack([map_coordinates(J[...,a],[y,x],order=1,mode='nearest') for a in range(J.shape[2])],-1) if J.ndim==3 else map_coordinates(J,[y,x],order=1,mode='nearest')
for vn,r,d,X0 in VIEWS:
    zb=np.full((H*k,W*k),-1e9,np.float32); pos={}
    for p in P: x,y,z=(X0+(p.v@r)/KS)*k,(GY-p.v[:,2]/KS)*k,p.v@d; pos[id(p)]=(x,y,z); gemalt.splat(zb,p,x,y,z)
    for p in use:
        x,y,z=pos[id(p)]; iy,ix=np.clip(np.rint(y).astype(int),0,H*k-1),np.clip(np.rint(x).astype(int),0,W*k-1); hair=p.name=='haar'; vis=np.clip(1-(zb[iy,ix]-z-(.03 if hair else .006))/.008,0,1); face=np.clip((nor[id(p)]@d-.12)/.88,0,1)**2
        J,dd=I[masken.KL.get(p.name,'alles')]; x,y=x/k,y/k; c=samp(J,x,y); ds=samp(dd,x,y); w=vis*face*np.exp(-(ds/7.)**2); acc[id(p)][0]+=c*w[:,None]; acc[id(p)][1]+=w
from scipy.spatial import cKDTree
G={}
for p in use: G.setdefault(p.name,[]).append(p)
TL=(masken.TEAM@L)
for n,Q in G.items():
    V=np.concatenate([p.v for p in Q]); C=np.concatenate([acc[id(p)][0] for p in Q]); w=np.concatenate([acc[id(p)][1] for p in Q]); O=np.concatenate([p.col for p in Q]); T=np.concatenate([p.team for p in Q]); s=w>.06; C[s]/=w[s,None]
    if s.sum()<200: print(n,'kaum gesehen'); continue
    gi=np.flatnonzero(s)[::max(1,s.sum()//150000)]; i=np.flatnonzero(w<.25); med=np.median(C[s],0)
    # Ungesehenes: gespiegelt oder benachbart, sonst eigener Grundton mit der gemalten mittleren Farbe
    q=np.concatenate([V[gi],V[gi]*[1,-1,1]]); cc=np.concatenate([C[gi]]*2); dist,j=cKDTree(q).query(V[i],k=4,workers=-1); near=np.clip(1-dist[:,0]/.05,0,1)[:,None]; base=O[i]*(med@L)/max(np.median(O@L),1e-4); base=lerp(base,med*(base@L)[:,None]/(med@L),.6); fc=lerp(base,cc[j].mean(1),near*.8); ww=np.clip(w[i]/.25,0,1)[:,None]; C[i]=np.where(s[i][:,None],C[i],0)*ww+fc*(1-ww)
    if n in('robe','rock','kragen','aermel'):    # Tuch: Helligkeit als Grau, Farbe kommt vom Team
        g=(C@L)/TL; gr=np.clip((C[:,1]-C[:,0]*1.12)/np.maximum(C[:,1],1e-3)/.30,0,1); t=np.minimum(gr,np.where(T>0,1,0)); t=np.where(w<.06,T,np.minimum(t,T+.12) if n=='rock' else t); grey=np.repeat(np.clip(.27*(.45+.62*g),.02,.8)[:,None],3,1); o_=0; inn=np.zeros(len(T),bool)
        for p in Q: h_=len(p.v)//2; inn[o_+h_:o_+len(p.v)]=True; o_+=len(p.v)
        C=C*(1-t)[:,None]+grey*t[:,None]; C[inn]=A(.09,.09,.09); t[inn]=.95; T=t
    if n in('haar',): mix=.22*np.clip(w/.3,0,1)[:,None]; C=C*A(.93,1.,1.09); C=lerp(O*A(.96,1.,1.04)*(.125/np.median(O@L)),C*.9,mix)
    if n=='gurt': C=C*.9
    if n=='fels': C=lerp(C,O*((med@L)*1.32/np.median(O@L)),.55)
    if n=='fels': C=lerp(C,(med*1.12)*(C@L)[:,None]/(med@L),.45); lo=(C@L); C*=np.clip(np.maximum(lo,.45*med@L)/np.maximum(lo,1e-4),1,4)[:,None]
    if n=='platte': k_=np.maximum(np.clip(1-w/.35,0,1),sst(24,38,np.abs(V[:,1])/KS+.35*np.maximum(V[:,2]/KS*0,0)))[:,None]; C=lerp(C,med*((O@L)/np.median(O@L)*1.05)[:,None],k_*.9); lo=C@L; C*=np.clip(np.maximum(lo,.5*med@L)/np.maximum(lo,1e-4),1,4)[:,None]
    if n=='fels': g_=(C@L)[:,None]; t_=np.clip((g_/(med@L)-.55)/.5,0,1); C=lerp(C,g_*A(1.13,.98,.80)*1.34,.55*t_)
    o=0
    for p in Q: m=len(p.v); p.col=np.clip(C[o:o+m],.002,1); p.team=T[o:o+m]; p.w=np.clip(w[o:o+m]/.3,0,1); o+=m
    print(n,'gesehen %.0f%%'%(100*s.mean()),np.round(med,3))
# feines Relief aus der Malerei auf Stein und Platte
for p in P:
    a={'fels':1.5,'platte':1.5,'rock':1.1,'aermel':.9}.get(p.name)
    if a: import copy; l=np.log(np.maximum((p.col*(1-p.team[:,None])+p.team[:,None]*p.col)@L,.004)); q=copy.copy(p); q.v=np.stack([l,l,l],1); q.smooth(2); b=q.v[:,0].copy(); q.smooth(40); h=np.clip((b-q.v[:,0])/.6,-1,1); p.v=p.v+np.nan_to_num(p.normals())*(h*a*KS*p.w)[:,None]
# Gesicht
from scipy.spatial.transform import Rotation as Rr
p=next(q for q in P if q.name=='gesicht'); ft=np.load('g/prist_fit.npz'); x=ft['pose']; f=float(ft['f']); c=p.cm; q=Rr.from_euler('yxz',x[:3]).apply(c)+[x[3],x[4],0]; z=x[5]*10-q[:,2]; ux,uy=150+(600+f*q[:,0]/z)/8,125+(600-f*q[:,1]/z)/8; n=np.nan_to_num(p.normals()); nr=Rr.from_euler('yxz',x[:3]).apply(np.stack([n[:,1],n[:,2],n[:,0]],1)); sat=(raw.max(2)-raw.min(2))/np.maximum(raw.max(2),1e-3); hm=(sat<.20).astype(np.float32); hm[165:215,212:236]=0
sx,sy=SX-p.v[:,0]/KS,GY-p.v[:,2]/KS; fw=np.clip((nr[:,2]-.15)/.85,0,1)**1.5*(c[:,1]>-8.4)*(1-np.clip(samp(gaussian_filter(hm,.8),ux,uy)*1.6,0,1)); sw=np.clip((np.abs(n[:,1])-.35)/.65,0,1)**2*(c[:,1]>-8.6)*(1-np.clip(samp(gaussian_filter(hm,.8),sx,sy)*1.6,0,1))*(np.abs(c[:,0])>3.2)*(c[:,2]>1)*.8
cf,cs=samp(im,ux,uy),samp(im,sx,sy); med=np.median(cf[(fw>.5)],0); ws=fw+sw; gd=np.flatnonzero(ws>.35); dj,jj=cKDTree(c[gd]).query(c,k=24,workers=-1); cg=(cf*fw[:,None]+cs*sw[:,None])/np.maximum(ws,1e-3)[:,None]; fi=lerp(cg[gd][jj].mean(1),med,np.clip(dj[:,0]/6-.2,0,.8)[:,None]); kw=np.clip(ws/.35,0,1)[:,None]; col=cg*kw+fi*(1-kw); y_=GY-p.v[:,2]/KS; fo=p.falte; fl=.5+.5*fbm(p.cm,.55,4,3); col=col*(1-.42*fo)[:,None]*(.90+.20*fl)[:,None]; g_=(col@L)[:,None]; col=lerp(col,g_*A(1.12,.98,.86),.14); from prist import ansatz
X_=p.v/KS-A(10,0,GY-181); ph_=np.arccos(np.clip((X_[:,2]/43)/np.linalg.norm(X_/A(42,37,43),axis=1),-1,1)); th_=np.arctan2(X_[:,1]/37,X_[:,0]/42); kh=sst(.10,-.06,ph_-ansatz(th_)+.03*noise(p.v,300,2)); col=lerp(col,np.array([.050,.046,.044])*(.8+.5*noise(p.v,400,7))[:,None],(.85*kh)[:,None])
p.col=np.clip(col,.004,1); p.rough[:]=.52; print('Gesicht',np.round(med,3))
for p in P:
    if p.name=='haut': p.col=np.broadcast_to(med,p.col.shape)*(.95+.1*fbm(p.v,60,2,1))[:,None]
    if p.name=='hand': p.col=lerp(p.col,med*(p.col@L)[:,None]/np.median(p.col@L),.65)
    if p.name=='schulter': p.col=lerp(p.col,(p.col@L)[:,None]*A(1.12,.98,.84),.5)*1.12
    for a in('w','cm','falte'): p.__dict__.pop(a,None)
pickle.dump(P,open('gemalt.pkl','wb'))
