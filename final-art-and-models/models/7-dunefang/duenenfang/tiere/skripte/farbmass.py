"""python farbmass.py NAME : mean fur colour, painting against model, same classes"""
import sys, cv2, numpy as np; import blattfarbe as b
n=sys.argv[1]; im,f,t=b.sheet(n); a=cv2.imread(f'{n}_side.png',-1); m=a[...,:3][...,::-1].astype(np.float32)/255; al=a[...,3]>250; h=cv2.cvtColor((m*255).astype(np.uint8),cv2.COLOR_RGB2HSV).astype(float); s=h[...,1]/255
if n=='wolf': g=al&(s<.72)&(s>.25)&(m.mean(-1)>.12)
else: g=al&(s<.66)&(s>.12)&(m.mean(-1)>.05)
for nm,x,k in (('Blatt',im,f),('Modell',m,g)): p=x[k]; print(nm,(np.median(p,0)*255).round(),(np.percentile(p.mean(1),[10,50,90])*255).round())
