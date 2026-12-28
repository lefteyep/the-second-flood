"""reshape skin and eyes to the sheet: landmark warp in front view + jaw/neck widths. python haut.py N  (N rounds)"""
import sys; sys.path.insert(0,'/home/claude/y/k5'); from basis import *; from scipy.interpolate import RBFInterpolator
T=np.load('/home/claude/y/k5/lm0.npz')['sheet'][:468,:2]
UVX=lambda u:(u-65)*K; VY=lambda v:(910-15-v)*K-HY
OVAL=[10,338,297,332,284,251,389,356,454,323,361,288,397,365,379,378,400,377,152,148,176,149,150,136,172,58,132,93,234,127,162,21,54,103,67,109]
INN=[i for i in range(468) if i not in OVAL or i in(152,148,377)]
UP=[246,161,160,159,158,157,173,466,388,387,386,385,384,398]; LO=[7,163,144,145,153,154,155,249,390,373,374,380,381,382]
CX=63.85      # middle of the painted face
from scipy.spatial import cKDTree
def widths(P,F,ys):
    """half widths left and right of the front outline without ears, at heights ys"""
    out=[]
    tri=P[F]; e=np.concatenate([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]])
    for y in ys:
        a,b=e[:,0],e[:,1]; k=(a[:,1]-y)*(b[:,1]-y)<0; t=(y-a[k,1])/(b[k,1]-a[k,1]); p=a[k]+(b[k]-a[k])*t[:,None]; v=910-15-(y+HY)/K if 0 else (910-15-(y+HY)/K); p=p[p[:,2]>(.024 if v<97 else -.022 if v<109 else .012)] ; out.append((p[:,0].min(),p[:,0].max()))
    return np.array(out)
# jaw outline of the sheet, traced at five times size (x left, x right, y), panel coordinates
JAW=np.array([[150,474,400],[154,472,440],[160,468,480],[168,461,510],[179,450,540],[192,436,562],[212,417,582],[236,394,598]])/5.
def fit(P,F,Pe,Fe,rounds=3):
    P=P.copy(); Pe=Pe.copy(); ax=np.abs(P[:,0]); er=ax>.0745; ce=P[er&(P[:,1]>-.05)&(P[:,2]<.03)].mean(0); print('ear',ce.round(3)); we=sst(.040,.070,ax)*np.exp(-((P[:,1]-.005)/.055)**4)*sst(.055,.018,P[:,2])*sst(-.075,-.045,P[:,2]); P[:,2]-=.0165*we
    d=dict(np.load('h0.npz',allow_pickle=True)); 
    for r in range(rounds):
        d['skin_P'],d['eyes_P']=P,Pe; d['skin_N']=vnorm(P,F); d['eyes_N']=vnorm(Pe,Fe); np.savez('h1.npz',**d); os.system('SM=8 /home/claude/v/bin/python schau.py s1.jpg h1.npz 0 >/dev/null 2>&1'); L=lm('s1.jpg0.png')[:468,:2]
        t=T.copy(); t[:,0]=t[:,0]-CX+65; t[UP,1]+=.95; t[LO,1]-=.25; t[[1,4,5,45,275,44,274],1]+=.4; D=(t-L)[INN]; print(r,'mean miss px',np.abs(D).mean(0).round(2),'chin',D[INN.index(152)].round(1))
        a=np.c_[UVX(L[INN,0]),VY(L[INN,1])]; dv=np.c_[D[:,0]*K,-D[:,1]*K]
        # anchors: hairline and outside stay
        an=np.array([[x,y] for x,y in ((-.085,.03),(.085,.03),(-.085,-.02),(.085,-.02),(-.08,.08),(.08,.08),(-.05,.12),(.05,.12),(0,.125),(0,-.16),(-.05,-.16),(.05,-.16))]); f=RBFInterpolator(np.r_[a,an],np.r_[dv,0*an],kernel='thin_plate_spline',smoothing=2e-5 if r else 2e-4)
        for c in(-1,1):
            q=np.sign(Pe[:,0])==c; m=Pe[q]; ce=m.mean(0); Pe[q]=m+np.r_[np.clip(f(ce[None,:2])[0],-.012,.012),0]*.9
        for Q in(P,):
            w=sst(.005,.055,Q[:,2])*sst(-.15,-.112,Q[:,1])*sst(.115,.09,Q[:,1]); g=np.clip(f(Q[:,:2]),-.012,.012); Q[:,:2]+=g*w[:,None]*.9
        ys=np.linspace(VY(80),VY(120),41); W0=widths(P,F,ys); v=(910-15-(ys+HY)/K); J0=(np.interp(v,JAW[:,2],JAW[:,0])-CX)*K; J1=(np.interp(v,JAW[:,2],JAW[:,1])-CX)*K; print('   outline',np.c_[v,(W0[:,0]-J0)/K,(J1-W0[:,1])/K].round(1)[::6].tolist())
        s0=np.clip(J0/W0[:,0],.72,1.06); s1=np.clip(J1/W0[:,1],.72,1.06); from scipy.ndimage import gaussian_filter1d as gs; s0,s1=gs(s0,3.2,mode='nearest'),gs(s1,3.2,mode='nearest'); o=np.argsort(ys); y=P[:,1]; fade=sst(VY(128),VY(119),y)*sst(VY(76),VY(84),y); s=np.where(P[:,0]<0,np.interp(y,ys[o],s0[o]),np.interp(y,ys[o],s1[o])); w=np.where(P[:,0]<0,-np.interp(y,ys[o],W0[o,0]),np.interp(y,ys[o],W0[o,1])); near=sst(.42,1.,np.abs(P[:,0])/w)*sst(-.06,.0,P[:,2]); ohr=sst(.066,.072,np.abs(P[:,0]))*sst(.026,.016,P[:,2])*sst(-.062,-.05,y); near=near*(1-ohr); 
        P[:,0]*=1+(s-1)*fade*near*.85
    tip=P[P[:,2].argmax()]; w=sst(tip[2]-.030,tip[2]-.004,P[:,2])*np.exp(-((P[:,1]-tip[1])/.014)**2)*np.exp(-(P[:,0]/.016)**2); P[:,1]-=.0016*w; P[:,2]-=.0004*w
    d['skin_P'],d['eyes_P']=P,Pe; d['skin_N']=vnorm(P,F); d['eyes_N']=vnorm(Pe,Fe); np.savez('h1.npz',**d); return P,Pe
if __name__=='__main__':
    o=old(0); P,Pe=fit(o['skin'][0].astype(float),o['skin'][5],o['eyes'][0].astype(float),o['eyes'][5],int(sys.argv[1])); np.savez('warp.npz',P0=np.r_[o['skin'][0],o['eyes'][0]],P1=np.r_[P,Pe])
