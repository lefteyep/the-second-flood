"""python grade_arm2.py <dir> : last colour step of the crossbowman: colours stay as matched to the sheet, only the steel is lifted a little and the shade under the hood is kept light enough to read the face."""
import sys,os,shutil,numpy as np; from PIL import Image
D=sys.argv[1]; n='Crossbow'; L_=np.array([.2126,.7152,.0722]); G=lambda k,d:float(os.environ.get(k,d))
for k in 'CO':
    if not os.path.exists(f'{D}/roh_{k}.png'): shutil.copy(f'{D}/T_{n}_{k}.png',f'{D}/roh_{k}.png')
C=np.asarray(Image.open(f'{D}/roh_C.png').convert('RGBA')).astype(np.float32)/255; O=np.asarray(Image.open(f'{D}/roh_O.png').convert('RGBA')).astype(np.float32)/255; c=C[...,:3]**2.2; t=C[...,3]; l=c@L_
m=np.clip((O[...,2]-.15)/.2,0,1); w=np.clip((t-.5)/.3,0,1); haut=(c[...,0]>.13)&(c[...,0]>c[...,2]*1.9)&(t<.1)&(m<.2)&(O[...,1]>.4)&(O[...,1]<.72)
for a,b in (('leather',(t<.3)&(m<.3)&(l>.004)),('steel',m>.9),('cloth',t>.75),('skin',haut)): print(a,np.round(np.median(c[b],0),3),'rough %.2f'%np.median(O[...,1][b]),'share %.3f'%b.mean())
g=G('LEDER',1.)*(1-m)*(1-w)+G('STAHL',1.12)*m+G('TUCH',1.)*w*(1-m); ao=np.maximum(O[...,0],.5); q=c*(g*(1-.45*(1-ao)))[...,None]
Image.fromarray((np.dstack([q.clip(0,1)**(1/2.2),t])*255+.5).astype(np.uint8)).save(f'{D}/T_{n}_C.png'); o=O.copy(); o[...,0]=np.where(haut,np.maximum(O[...,0],.88),np.maximum(O[...,0],.62)); Image.fromarray((o*255+.5).astype(np.uint8)).save(f'{D}/T_{n}_O.png')
