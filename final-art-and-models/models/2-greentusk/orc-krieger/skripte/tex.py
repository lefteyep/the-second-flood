"""tex.py IN OUT skingain iron_metal iron_rough iron_gain : tune finished textures in the game's light"""
import sys,shutil,os,numpy as np; from PIL import Image
I,O,sg,im,ir,ig=sys.argv[1],sys.argv[2],*map(float,sys.argv[3:7]); os.makedirs(O,exist_ok=True)
for f in('OrcWarrior.fig','OrcWarrior.txt','T_OrcWarrior_N.png'):
    if not os.path.exists(f'{O}/{f}'): os.link(f'{I}/{f}',f'{O}/{f}')
c=Image.open(f'{I}/T_OrcWarrior_C.png'); o=Image.open(f'{I}/T_OrcWarrior_O.png'); print(c.mode,o.mode); a=np.asarray(c).copy(); q=np.asarray(o).copy()
s=a[...,:3].astype('f4')/255; l=np.where(s<=.04045,s/12.92,((s+.055)/1.055)**2.4); mx=s.max(-1); sat=(mx-s.min(-1))/np.maximum(mx,.01); iron=q[...,2]>60; team=(a[...,3]/255. if a.shape[2]==4 else 0*mx)
skin=np.clip((sat-.22)/.15,0,1)*np.clip((s[...,1]-s[...,0]*.90)/.02+.5,0,1)*(~iron)*(1-team); print('skin',skin.mean(),'iron',iron.mean(),'team',np.mean(team),'AO',q[...,0].mean(),'metal',np.unique(q[...,2])[:5],q[...,2].max(), 'skin lin',np.median(l[skin>.8],0),'iron',np.median(l[iron],0))
g=np.array([1.06,.97,1.0])*sg; y=l.mean(-1,keepdims=True); l=l*(1-.12*skin[...,None])+y*.12*skin[...,None]; l=l*(1+(g-1)*skin[...,None]); m=np.median(l[iron]); y=l[iron].mean(-1,keepdims=True); l[iron]=(l[iron]*.6+y*.4)*(y/m+1e-3)**-.38*np.array([.86,.98,1.16])*ig; l=np.clip(l,0,1); s=np.where(l<=.0031308,l*12.92,1.055*l**(1/2.4)-.055); a[...,:3]=np.round(s*255); q[...,2][iron]=int(im*255); q[...,1][iron]=np.clip(q[...,1][iron].astype('f4')*ir,0,255).astype('u1')
Image.fromarray(a,c.mode).save(f'{O}/T_OrcWarrior_C.png'); Image.fromarray(q,o.mode).save(f'{O}/T_OrcWarrior_O.png')
