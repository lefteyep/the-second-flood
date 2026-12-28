# python3 lodbau.py BASE.png MASK.png OUT.webp : team mask into the alpha of the colour texture (the game reads it there)
import sys,numpy as np
from PIL import Image
c=Image.open(sys.argv[1]).convert('RGB');m=Image.open(sys.argv[2]).convert('L').resize(c.size,Image.BICUBIC)
a=np.dstack([np.asarray(c),np.asarray(m)]);Image.fromarray(a,'RGBA').save(sys.argv[3],quality=92,alpha_quality=100,exact=True,method=4)
C=a[...,:3].reshape(-1,3);M=a[...,3].ravel();print('mask',(M>128).mean().round(3),'cloth',C[M>200].mean(0).round(),'rest',C[M<30].mean(0).round())
