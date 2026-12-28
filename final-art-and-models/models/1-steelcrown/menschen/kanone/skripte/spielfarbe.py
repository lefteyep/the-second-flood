"""python spielfarbe.py <dir> <name> : colours for the running game (sheet-true colours wash out there: rim light and sky shine lift dark steel and cloth). Values by env: STAHL STAHLG METALL TUCH TUCHG LEDER MASKE. Reads vor_spiel_C/O (kept copies)."""
import sys,os,shutil,numpy as np; from PIL import Image
D,n=sys.argv[1:3]; G=lambda k,d:float(os.environ.get(k,d)); W=np.array([.2126,.7152,.0722],np.float32)
for k in 'CO':
    if not os.path.exists(f'{D}/vor_spiel_{k}.png'): shutil.copy(f'{D}/T_{n}_{k}.png',f'{D}/vor_spiel_{k}.png')
C=np.asarray(Image.open(f'{D}/vor_spiel_C.png').convert('RGBA')).astype(np.float32)/255; O=np.asarray(Image.open(f'{D}/vor_spiel_O.png').convert('RGBA')).astype(np.float32)/255
c=C[...,:3]**2.2; t=C[...,3]; l=np.maximum(c@W,1e-4); m=np.clip((O[...,2]-.12)/.15,0,1); w=np.clip((t-.45)/.3,0,1)*(1-m); haut=(c[...,0]>.13)&(c[...,0]>c[...,2]*1.9)&(t<.1)&(m<.2)&(O[...,1]>.4)&(O[...,1]<.72)&(n!='Footman'); r=(1-m)*(1-w)
med=lambda b:float(np.median(l[b])); ms,mt=med(m>.9),med(w>.9)
f=m*G('STAHL',.024)/ms*(l/ms)**(G('STAHLG',1.)-1)+w*G('TUCH',.045)/l*np.clip((l/mt),.15,G('TUCHMAX',9))**G('TUCHG',.8)+r*np.where(haut,1.,G('LEDER',1.)); q=c*f[...,None]
g=q@W; q=q*(1-m[...,None]*.25)+g[...,None]*np.array([1.02,1.,.97],np.float32)*(m[...,None]*.25); t=t*(1-w)+w*np.clip((t-.45)/G('MASKW',.55),0,1)*G('MASKE',1.); q=np.where((w>.5)[...,None]&(G('NEUTRAL',0)>0),q*.4+(q@W)[...,None]*.6,q); print(n,'steel %.3f cloth %.3f'%(ms,mt))
sw=G('SCHWARZ',0)
if sw: k_=np.clip(1-(q@W)/(sw*.5),0,1)[...,None]*(O[...,1]>.8)[...,None]*(t<.3)[...,None]; q=q*(1-k_)+k_*sw*np.array([1.15,.98,.86],np.float32); fu=G('FUTTER',0); t=t+k_[...,0]*fu*.9; q=np.where((k_>.2)&(fu>0),np.float32(sw*1.3),q)   # pitch black linings read as holes in the game
Image.fromarray((np.dstack([q.clip(0,1)**(1/2.2),t.clip(0,1)])*255+.5).astype(np.uint8)).save(f'{D}/T_{n}_C.png',compress_level=1); O[...,2]*=G('METALL',1.); O[...,0]=np.maximum(O[...,0],G('AOMIN',0.)); O[...,1]=np.where(m>.5,np.clip(O[...,1]+G('MATT',0.),0,1),O[...,1]); Image.fromarray((O*255+.5).astype(np.uint8)).save(f'{D}/T_{n}_O.png',compress_level=1)
