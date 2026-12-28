"""python grade.py <dir> : last colour step on the finished textures, so that the figure sits right in the game's light.
Dark seams multiplied into the colour, darker at the feet and brighter at the head, warm grey steel, scale skirt darker than the shoulders, duller team cloth."""
import sys,os,numpy as np; sys.path.insert(0,os.path.dirname(__file__)); from PIL import Image,ImageDraw
import fig2glb
D=sys.argv[1]; n='Footman'
import shutil
for k in 'CO':
    if not os.path.exists(f'{D}/roh_{k}.png'): shutil.copy(f'{D}/T_{n}_{k}.png',f'{D}/roh_{k}.png')
C=np.asarray(Image.open(f'{D}/roh_C.png')).astype(np.float32)/255; O=np.asarray(Image.open(f'{D}/roh_O.png').convert('RGBA')).astype(np.float32)/255; S=len(C)
L,_=fig2glb.read(f'{D}/{n}.fig',0); q=1024; U=L['U'].reshape(-1,3,2)*q; Z=L['P'][:,2][L['F'].reshape(-1,3)].mean(1)/100
def paint(v,bg): 
    im=Image.new('F',(q,q),bg); d=ImageDraw.Draw(im)
    for u,x in zip(U.reshape(-1,6).tolist(),v.tolist()): d.polygon(u,fill=x,outline=x)
    return np.asarray(im.resize((S,S),Image.BILINEAR))
z=paint(Z,-1.); print('z',z[z>=0].min(),z.max()); has=z>-.5
ss=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
c=C[...,:3]**2.2; t=C[...,3]; ao=np.maximum(O[...,0],.55); metal=ss(.15,.35,O[...,2])   # occlusion was measured in the rest pose: parts that move apart must not stay black

g=np.interp(z,[0,.45,1.0,1.45,1.9],[.90,.94,1.0,1.10,1.12]); f=(1-.72*(1-ao))*g
lum=(c*[.2126,.7152,.0722]).sum(-1)
# steel: warm grey, highlights compressed, the skirt of scales darker
STEEL=float(os.environ.get('STEEL','.60')); sk=1-.16*ss(1.12,1.02,z)*ss(.55,.62,z); md=np.median(lum[metal>.9]); l2=md*(np.maximum(lum,1e-4)/md)**1.40*STEEL*sk; l2=l2/(1+(l2/.70)**2)**.5; warm=np.array([1.0,1.0,.97]); st=(c/np.maximum(lum,1e-4)[...,None]*.6+.4)*l2[...,None]*warm
c=c*(1-metal[...,None])+st*metal[...,None]
TUCH=float(os.environ.get('TUCH','.82')); c=c*(1-t[...,None]*(1-TUCH*np.array([1.30,1.24,.76]))); c=np.clip(c*f[...,None],0,1)
# surfaces that only show in wide movements (fleeing, tumbling): black roots of the lower feathers and remains of the plate below them become grey steel, the smooth neck inside the collar becomes dark cloth
def verborgen():
    import scipy.sparse as sp, scipy.sparse.csgraph as cg
    P=L['P']; w=np.unique(np.round(P*50).astype(int),axis=0,return_inverse=True)[1].ravel(); F=L['F'].reshape(-1,3); f=w[F]; n=w.max()+1
    k,l=cg.connected_components(sp.coo_matrix((np.ones(len(f)*2),(np.r_[f[:,0],f[:,1]],np.r_[f[:,1],f[:,2]])),shape=(n,n)),False); lf=l[f[:,0]]; ce=P[F].mean(1)
    uv=(L['U'].reshape(-1,3,2).mean(1)*S).astype(int)%S; v=c[uv[:,1],uv[:,0]].max(1)**(1/2.2)*255; hell=np.zeros(len(f)); dunkel=np.zeros(len(f)); r=np.hypot(ce[:,0],ce[:,1])
    for i in range(k):
        m=lf==i; q=ce[m]
        if m.sum()>=40 and np.median(v[m])<75 and 133<q[:,2].mean()<172 and abs(q[:,1].mean())>14: hell[m]=1   # feathers and plate remains at the shoulder
        if m.sum()>2000 and 155<q[:,2].mean()<168 and abs(q[:,1].mean())<2 and np.ptp(q[:,1])<32: dunkel[m&(r<10.5)]=1
    print('hidden: lifted',int(hell.sum()),'darkened',int(dunkel.sum())); return paint(hell,0.).clip(0,1)[...,None],paint(dunkel,0.).clip(0,1)[...,None]
h,k=verborgen(); c=c*(1-h)+h*np.maximum(c,c*.6+.055); c=c*(1-.8*k)
Image.fromarray((np.dstack([c**(1/2.2),t])*255+.5).astype(np.uint8)).save(f'{D}/T_{n}_C.png')
o=O.copy(); o[...,0]=np.maximum(O[...,0],.66); o[...,1]=np.clip(O[...,1]-.12*metal,0,1); o[...,2]=O[...,2]*(1-k[...,0]); o[...,1]=np.maximum(o[...,1],.97*k[...,0]); Image.fromarray((o*255+.5).astype(np.uint8)).save(f'{D}/T_{n}_O.png')
