"""python grade_arm.py <dir> : last colour step of the crossbowman on the finished textures: seams, lighter leather, team cloth as bright as the Footman's."""
import sys,os,shutil,numpy as np; from PIL import Image; import fig2glb
D=sys.argv[1]; n='Crossbow'; L_=np.array([.2126,.7152,.0722])
for k in 'CO':
    if not os.path.exists(f'{D}/roh_{k}.png'): shutil.copy(f'{D}/T_{n}_{k}.png',f'{D}/roh_{k}.png')
C=np.asarray(Image.open(f'{D}/roh_C.png')).astype(np.float32)/255; O=np.asarray(Image.open(f'{D}/roh_O.png').convert('RGBA')).astype(np.float32)/255; c=C[...,:3]**2.2; t=C[...,3]; F=np.asarray(Image.open('/root/w/o13/T_Footman_C.png').resize((1024,1024),Image.NEAREST)).astype(np.float32)/255; fl=(F[...,:3]**2.2)@L_; ft=np.median((F[...,:3]**2.2)[F[...,3]>.9],0)
l=c@L_; m=np.clip((O[...,2]-.15)/.2,0,1); leather=(t<.3)&(m<.3)&(l>.004); print('leather',np.median(l[leather]),'steel',np.median(l[m>.9]),'cloth',np.median(c[t>.9],0),'Footman cloth',ft,'Footman steel',np.median(fl[(F[...,3]<.1)]))
K=float(os.environ.get('LEDER','.95')); P=float(os.environ.get('HOCH','.74')); l2=K*np.maximum(l,1e-4)**P; g=(l2/np.maximum(l,1e-4)); s=float(os.environ.get('STAHL','1.12')); g=g*(1-m)+s*m; q=c*g[...,None]*(1+m[...,None]*np.array([.05,-.02,-.13]))
cl=np.median(l[t>.9]); q=q*(1-t[...,None])+(ft[None,None]*((l/cl)**.85)[...,None])*t[...,None]; ao=np.maximum(O[...,0],.5); q=q*(1-.55*(1-ao))[...,None]
Image.fromarray((np.dstack([q.clip(0,1)**(1/2.2),t])*255+.5).astype(np.uint8)).save(f'{D}/T_{n}_C.png'); o=O.copy(); o[...,0]=np.maximum(O[...,0],.62); Image.fromarray((o*255+.5).astype(np.uint8)).save(f'{D}/T_{n}_O.png')
