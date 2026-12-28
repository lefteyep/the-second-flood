"""ton.py : calms bright wool, bronze and stake heads for the game sun; skin and team cloth stay. Always starts from the untouched bake (T_BH_Batur_C0.png)."""
import os,shutil,numpy as np
from PIL import Image
p='/root/w/out_batur/T_BH_Batur_C.png'; q=p.replace('_C.png','_C0.png')
if not os.path.exists(q): shutil.copy(p,q)
a=np.asarray(Image.open(q)).copy(); print(a.shape)
for i in range(0,len(a),512):
    b=a[i:i+512]; c=b[...,:3].astype('f4')/255; y=c@np.float32([.3,.59,.11]); team=b[...,3]/255. if b.shape[2]>3 else 0
    skin=np.clip((c[...,0]/(c[...,1]+.02)-1.42)/.18,0,1); s=np.clip((y-.36)/.30,0,1); s=s*s*(3-2*s); k=1-.27*s*(1-skin)*(1-team)
    m=y[...,None]; d=m+(c-m)*(1-.10*(s*(1-skin))[...,None]); b[...,:3]=np.clip(d*k[...,None]*255+.5,0,255).astype('u1')
Image.fromarray(a).save(p,compress_level=1)
