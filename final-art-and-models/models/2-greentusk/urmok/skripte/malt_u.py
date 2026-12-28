"""Colours of Urmok: tones per material from the menu painting, drawing and war paint of the face straight from the old sheet. Writes $OUT (default /root/w/painted_u.pkl)"""
import os,sys,pickle,numpy as np,malt_s as M,urmok as w
from malt_s import tone,cavity,occlusion,clean,look,XS,SKIN_,lin
from ek import hexc,lerp,sst; from sd import noise,K,fbm,A
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
from PIL import Image
RAW=np.asarray(Image.open(w.SH).convert('RGB')).astype(np.float32); BL=lin(RAW/255)
KIND=dict(head='haut',body='haut',arm='haut',robe='tuch',mantel='tuch',lage='tuch',kessel='eisen',chain='kette',ring='kette',rivet='eisen',band='eisen',mane='haar',maehne='haar',binde='binde',fetzen='binde')
def drawing(box,s):
    x0,y0,x1,y1=box; b=BL[y0:y1,x0:x1]; l=np.log(b.mean(2)+.004); m=np.abs(RAW[y0:y1,x0:x1]-126.3).max(2)>16; k=gaussian_filter(m.astype(float),s)+1e-3; return np.where(m,l-gaussian_filter(np.where(m,l,0),s)/k,0),(x0,y0)
FR,F0=drawing((170,250,345,480),13.); SI,S0=drawing((480,250,650,480),13.); LB,L0=drawing((690,560,870,870),12.); LF,G0=drawing((290,540,410,870),12.); HD,H0=drawing((580,660,700,870),9.); C8=np.stack([gaussian_filter(BL[...,i],1.6) for i in range(3)],-1)
ROW=lambda r:np.interp(r,[290,330,341,350,367,395,422,447],[290,325,336,345,366,394,420,447])
CX=256.
def paint(P):
    O=occlusion(P); fire=np.concatenate([p.v[p.glow>.5][::9] for p in P if p.name in('glut','kohle')])/K; FT=cKDTree(fire)
    for p,oc in zip(P,O):
        kd=KIND.get(p.name,p.name); q=p.v/K; n=np.nan_to_num(p.normals()); N=lambda f,s,k=(1,1,1):noise(q*np.array(k),f,s); up=n[:,2]*.5+.5
        if kd=='haut':
            a,b,c=cavity(p,(5,24,110)); dr=0*up; wm=0*up; x,y,z=q.T; r=865-z; px=770-x; ay=np.abs(y)
            if p.name=='head':
                rr=ROW(r); f=look(FR,CX+y-F0[0],rr-F0[1]); s=look(SI,px-S0[0],rr-S0[1]); wa=np.clip(n[:,0],0,1)**1.5*(ay<52); wb=np.clip(ay*np.sign(1)*0+np.abs(n[:,1]),0,1)**2; dr=(f*wa+s*wb)/(wa+wb+.10)
                edge=y-3+5*N(.10,71)+2.5*N(.3,72); wm=sst(2.5,-2.5,edge) if False else np.clip((2.-edge)/5,0,1); fade=np.clip((425-r+14*N(.06,73)+10*N(.2,74))/12,0,1)*np.clip((612-px)/10,0,1); streak=np.clip(.86+.75*N(.45,75,(1,1,.25))+.3*N(.12,76),.25,1.); wm=wm*fade*streak
                eye=np.exp(-(((px-541)/12)**2+((ay-28)/13)**2+((r-350)/8.5)**2))
            if p.name=='body':
                for s in(1,-1):
                    m=(y*s>0)&(z<300); sd=look(LB,px[m]-L0[0],r[m]-L0[1]); fr=look(LF,CX+ay[m]*.93-6-G0[0],r[m]-G0[1]); u=np.clip(np.abs(n[m,1]),0,1)**2; v=np.clip(n[m,0],0,1)**2; d_=(sd*u+fr*v)/(u+v+.2); dr[m]=np.clip(d_,-1.,1.)*np.clip((300-z[m])/20,0,1)
            if p.name=='arm': m=z<185; dr[m]=.7*np.clip(look(HD,px[m]-55-H0[0],r[m]-H0[1]),-1,1)*np.clip(np.abs(n[m,1]),0,1)
            big=.5*fbm(q,.018,3,5); t=.50+.05*a+.11*b+.13*c+.20*(up-.5)+.46*(oc-.70)+(.23 if p.name=='head' else .12)*np.clip(dr,-1.3,1.)+.10*big+.05*N(.6,3)
            if p.name=='head': t=t-.30*eye
            t=np.clip(t,0,1); col=tone(t,SKIN_,XS); yl=np.clip(N(.05,31)*1.5+.2,0,1)[:,None]; col=col*lerp(np.ones(3),np.array([1.05,1.,.86]),yl)*np.array([.84,.90,.92])
            if p.name=='head':
                W=np.interp(np.clip(t+.02,0,1),XS,[.02,.12,.33,.56,.76])[:,None]*np.array([1.,.97,.92]); col=lerp(col,W,(wm*.94)[:,None])
                # black strokes over the painted half: over the eye, on the brow, by the nose
                for pts,wd in(([(-26,300),(-18,305),(-12,300)],3.2),([(-9,316),(-14,326),(-19,336)],5.),([(-26,358),(-20,372),(-24,384)],4.),([(-40,352),(-47,366),(-44,380)],3.)):
                    c_=np.array(pts,float); d=np.full(len(q),99.)
                    for u,v in zip(c_[:-1],c_[1:]): e=v-u; k=np.clip(((y-u[0])*e[0]+(r-u[1])*e[1])/(e@e),0,1); d=np.minimum(d,np.hypot(y-u[0]-k*e[0],r-u[1]-k*e[1]))
                    k=np.clip((wd-d+1.4*N(.35,81))/1.6,0,1)*(n[:,0]>.0)*np.clip(.9+.6*N(.5,82),.3,1); col=lerp(col,np.array([.020,.018,.016]),(k*.85)[:,None])
                g=col.mean(1,keepdims=True); na=1.3*np.exp(-(((px-515)/13)**2+(y/19)**2+((r-366)/12)**2)); li=np.exp(-((r-424)/7)**2-(y/36)**4)*(px<545)*.6+np.exp(-((r-398)/6)**2-(y/28)**4)*(px<545)*.6; k=np.clip(np.maximum(na,li),0,.88); col=lerp(col,np.minimum(g,.16)*np.array([1.12,.98,.90])*.8,k[:,None])
                mo=(px>506)*(px<560)*(ay<34)*np.exp(-((r-410)/6.)**2)*np.clip(1.1-oc,0,1); col=col*(1-.8*np.clip(mo*2,0,1))[:,None]; ear=np.clip((ay-54)/8,0,1)*(n[:,0]>.2)*np.clip(-b+.2,0,1); col=lerp(col,g*np.array([1.4,1.0,.62]),(ear*.55)[:,None]); col=col+(eye*.10)[:,None]*np.array([1.,.55,.18])
            wa_=np.clip(b*1.2-.25,0,1)*(np.clip((186-z)/12,0,1) if p.name=='arm' else .55*(p.name=='head')+.5*(p.name=='body')*np.clip((60-z)/20,0,1)); col=col*lerp(np.ones(3),np.array([1.34,.98,.86]),wa_[:,None]*.8)      # callused knuckles, toes and brows are warmer
            po=np.clip(noise(q,1.1,91)*1.6-.55,0,1); col=col*(1-.35*po)[:,None]; fl_=np.clip(noise(q,.09,92)*2-.75,0,1)*(1-wm); col=lerp(col,col*np.array([.62,.52,.62]),fl_[:,None]*.8)      # pores and age spots
            p.col=col; p.rough=np.clip(.66-.10*a-.10*(up-.5)+.10*(1-oc)+.15*wm,.45,.9); p.metal=0*p.metal
        elif kd=='tuch':
            a,b,c=cavity(p,(4,20,90)); la=np.abs(noise(q*[1,1,.62]+3*np.stack([N(.05,1),N(.05,2),N(.05,3)],-1),.105,41))*2; lace=np.clip(.55-la*2.2,0,1)      # coarse crochet of the painting: dark meshes between bright ridges
            t=.57+.08*a+.17*b+.16*c+.42*(oc-.62)+.10*n[:,2]+.13*N(.02,3,(1,1,.4))+.09*N(.16,7)+.07*N(.45,5)+.06*N(1.1,6,(1,1,.3))-.26*lace; y=np.interp(t,[0,.25,.5,.75,1.],[.045,.14,.33,.52,.70]); z=q[:,2]
            an_=((np.arctan2(q[:,1],q[:,0]-6)+np.pi)/(2*np.pi)*48).astype(int)%48; mz=np.full(48,1e9); np.minimum.at(mz,an_,z); mz=np.convolve(np.r_[mz[-2:],mz,mz[:2]],np.ones(5)/5,'valid'); hh=z-mz[an_]; so_=np.exp(-np.maximum(hh+14*N(.05,61),0)/42.)      # hems soaked dark with mud
            lo=np.clip(np.maximum((200-z)/140,1.35*so_),0,1); fl=np.clip(noise(q*[1,1,.45],.035,51)*1.6-.15,0,1); d,_=FT.query(q,distance_upper_bound=30); so=np.exp(-(np.minimum(d,60)/14)**2)*(n[:,2]>-2); di=np.clip(lo*.6+.45*fl+.6*so,0,1)*.65; dirt=y[:,None]*np.array([.60,.38,.25])*(1-.4*so)[:,None]
            p.col=lerp(y[:,None]*np.array([1.,.96,.92]),dirt,di[:,None]); p.team=1-.5*di; p.rough=0*p.rough+.92; p.metal=0*p.metal
        elif kd=='binde':
            a,b,c=cavity(p,(3,9,30)) if len(p.v)>3000 else (0*up,)*3; t=(1+.55*a+.5*b+.25*c)*(.35+.85*oc)*(1+.35*N(.05,3)+.25*N(.5,4)+.3*np.sin(q[:,2]*2.2+3*N(.1,5))*.4); p.col=np.clip(.052*t,.006,.17)[:,None]*np.array([1.06,1.,.98]); p.team=0*p.team; p.rough=0*p.rough+.95; p.metal=0*p.metal
        elif kd in('eisen','kette'):
            big=len(p.v)>1500 and kd=='eisen'; a,b,c=cavity(p,(4,18,70)) if big else (0*up,)*3
            if kd=='kette': nn=N(.9,7); y=.056*(1+.55*nn+.5*N(.12,8))*(.35+.75*oc)*(1+.35*n[:,2]); ru=np.clip(N(.10,9)*1.6+.25,0,.7); ed=np.clip(n[:,2]*.6+.3*nn-.2,0,1)*.6
            else: y=.050*(1+.45*a+.38*b+.15*c)*(.55+.55*oc)*(1+.45*N(.3,8)+.35*N(.08,18)); ru=np.clip((fbm(q,.05,4,9)+.35*N(.4,8)-.02)*2.2-.3*np.clip(b,0,1),0,.8); ed=np.clip(b*.75+.35*a-.40,0,1)
            y=np.clip(y,.006,.30); col=y[:,None]*np.array([1.14,1.,.90])*(1-ru)[:,None]+np.array([.115,.046,.020])*(np.clip(y/.05,.35,1.8)*ru)[:,None]; col=lerp(col,np.array([.20,.165,.135]),(ed*.55)[:,None])
            if p.name=='kessel':      # heat along the cracks, soot at the mouth
                d,_=FT.query(q,distance_upper_bound=40); h=np.exp(-(np.minimum(d,99)/9.)**2); col=col*(1-.35*np.exp(-(np.minimum(d,99)/26.)**2))[:,None]+h[:,None]*np.array([.42,.085,.012]); p.glow=np.clip(p.glow+h*.35,0,1)
            p.col=col; p.metal=np.clip(.50-.4*ru,.1,.55); p.rough=np.clip(.82-.08*ed+.10*ru,.66,.95)
        elif kd=='haar':
            p.col=p.col*((.40+.75*oc)*(.95 if p.name=='mane' else .8))[:,None]*np.array([1.,.97,.94]); p.rough=0*p.rough+.70; p.metal=0*p.metal
            if p.name=='maehne': a,b,_=cavity(p,(4,16,40)); p.col=p.col*np.clip(1+.6*a+.4*b,.2,2.)[:,None]
        elif p.name in('tusk','tooth'): p.col=np.clip(p.col*np.array([.92,.86,.76])*np.clip(1+.40*N(.7,61,(1,1,.12))+.25*N(1.7,62,(1,1,.15)),.5,1.4)[:,None],0,1)*(.55+.45*oc)[:,None]
        elif p.name in('knochen','stein','glocke','schnur','claw'):
            a,b,_=cavity(p,(3,10,30)) if len(p.v)>800 else (0*up,)*3; k=np.clip((1+.45*a+.4*b)*(.5+.6*oc)*(1+.3*N(.25,4)+.25*N(.9,5)),.2,1.9); p.col=p.col*k[:,None]*{'knochen':np.array([.95,.86,.70]),'glocke':np.array([1.15,.92,.62])}.get(p.name,np.ones(3))
            if p.name=='glocke': g=np.clip(N(.2,9)*1.5-.1,0,.7)[:,None]; p.col=lerp(p.col,np.array([.055,.075,.050]),g); p.rough=0*p.rough+.62; p.metal=0*p.metal+.5
    return P
if __name__=='__main__':
    P=w.load(); [clean(p) for p in P]; P=paint(P); print({p.name:tuple(np.median(p.col,0).round(3)) for p in P}); pickle.dump(P,open(os.environ.get('OUT','/root/w/painted_u.pkl'),'wb'),4)
