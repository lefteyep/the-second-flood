"""second shape pass: lids opened to the painted eye, iris on the painted iris, skull smoothed onto the painted outline. python3 form2.py tam|orv ; reads *k_fit.npz.v1, writes *k_fit.npz"""
import sys,os,shutil; from sicht import *; import kfit; from scipy.interpolate import RBFInterpolator; from scipy.spatial import cKDTree
A=np.array; sst=kfit.sst
AUGE=dict(tam=[(([168,170,175,180,185,190,200,210,215,220,225,230,233],[333,330,325,320,317,315.5,314.5,316,319,322,326,330,331.5]),([168,175,180,190,200,210,220,230,233],[333,336.5,338,339.5,339,335.5,333.5,331.7,331.5]),(195.5,325.5,14.7)),
 (([328,330,335,340,345,350,357,365,375,382,390,397,401],[333,331,327.5,323,319.5,317,315,314.5,316,319,324.5,331,335.5]),([328,335,345,355,365,375,385,395,401],[333,334,336.5,339,340,340,338.5,336.5,335.5]),(369.3,326.,14.5))],
 orv=[(([166,168,172,176,180,190,200,207,212,218,225,232,234],[347,342,338.5,334.5,332,331,331,332.5,336,340,345,350,350.5]),([166,170,175,180,190,200,210,220,230,234],[347,351,354,356,357.5,357,354,351,350.6,350.5]),(193.3,341.5,14.9)),
 (([317,322,326,332,338,344,352,360,366,372,377,380],[350,346,342.5,338,333.5,331.5,331,331,333,338,343,346]),([317,322,330,340,350,360,367,373,380],[350,351.5,353,355.5,356.5,355.5,352,348.5,346]),(351.5,341.,14.6))])
def run(k):
    f=f'{k}k_fit.npz'
    if not os.path.exists(f+'.v1'): shutil.copy(f,f+'.v1')
    q=dict(np.load(f+'.v1')); v=q['v'].copy(); v0=d['v']; ex=list(d['ex']); s=float(q['s']); fo=[np.unique(F[np.isin(M,m)]) for m in([4,5],[6,7])]; fo=[i[i>=0] for i in fo]; skin=np.unique(FS); ey=np.zeros(len(v),bool); ey[np.concatenate(fo)]=1; nos=np.ones(len(v),bool); nos[skin]=0
    for e,(up,lo,ir) in enumerate(AUGE[k]):
        ball=[i for i in fo if np.sign(proj(q,v[i])[:,0].mean()-kfit.CFG[k]['cxF'])==(-1 if e==0 else 1)][0]; n='LR'[0 if v0[ball,0].mean()>0 else 1]; B=d['EX'][ex.index('eyeBlink_'+n)]; L=np.abs(d['v'][:,0]-v0[ball,0].mean())<3.2
        # eyeball: centre on the painted iris
        p=proj(q,v); z=np.linalg.lstsq(np.c_[2*p[ball],np.ones(len(ball))],(p[ball]**2).sum(1),rcond=None)[0]; o=z[:3]; r=np.sqrt(z[3]+o@o); p[ball,:2]+=A(ir[:2])-o[:2]; o[:2]=ir[:2]; v[ball]=unproj(q,p[ball]); box=(up[0][0]-12,int(min(up[1]))-14,up[0][-1]-up[0][0]+24,56); K=6
        def rand(v):
            m=auge(q,v,box,K); xs=np.flatnonzero(m.any(0)); return box[0]+(xs+.5)/K,box[1]+(m[:,xs].argmax(0))/K,box[1]+(m.shape[0]-m[::-1][:,xs].argmax(0))/K
        U=lambda x:np.interp(x,*up); D=lambda x:np.interp(x,*lo); best=[]
        for b in np.linspace(0,.9,10): x,a,c=rand(v-b*B); g=(x>up[0][0]+12)&(x<up[0][-1]-12); best.append((abs((a-U(x))[g].mean()),b))
        b=min(best)[1]; print(k,n,'blink -',b,[round(t[0],1) for t in best]); v=v-b*B; v[ball]=unproj(q,p[ball])
        # exact: lid edges along the painted curves
        for it in range(8):
            x,a,c=rand(v); g=np.arange(0,len(x),5); P=proj(q,v); X,Y=P[:,0],P[:,1]; w_=np.interp(x,[up[0][0]+1,up[0][0]+6,up[0][-1]-6,up[0][-1]-1],[0,1,1,0]); du=(U(x)-a)*w_; dl=(D(x)-c)*w_; du,dl=[cv2.GaussianBlur(t.astype(np.float32)[None],(0,0),4)[0] for t in(du,dl)]; print('   lids',np.abs(du).mean().round(2),np.abs(dl).mean().round(2),end='')
            ua,la=np.interp(X,x,a),np.interp(X,x,c); mid=(ua+la)/2; sid=sst(x[0]-6,x[0]+1,X)*sst(x[-1]+6,x[-1]-1,X); near=np.zeros(len(v)); near[skin]=1; near*=(np.abs(P[:,2]-(o[2]+r))<r*1.6)
            wu=np.where(Y<mid,sst(ua-17,ua-3,Y),0)*sid*near; wl=np.where(Y>=mid,sst(la+16,la+3,Y),0)*sid*near; P[:,1]+=.8*(np.interp(X,x,du)*wu+np.interp(X,x,dl)*wl)
            # lids stay in front of the ball
            rr=np.hypot(P[:,0]-o[0],P[:,1]-o[1]); zz=o[2]+np.sqrt(np.maximum(r*r-rr**2,0)); inn=(near>0)&(rr<r*.97)&(P[:,2]>o[2]); lack=np.where(inn,zz+1.2-P[:,2],0).clip(0,9); P[:,2]+=lack; v[near>0]=unproj(q,P[near>0])
        print()
    q['v']=v; q['iris']=A([a[2] for a in AUGE[k]]); np.savez(f,**q); kfit.view(k)
if __name__=='__main__': run(sys.argv[1])
