import numpy as np
from PIL import Image, ImageFilter
for n,out in(('Human','human'),('Orc','orc')):
    a=np.asarray(Image.open(f'/tmp/karte-{n}.png').convert('RGB')).astype(np.float32); S=1024; y,x=np.mgrid[0:S,0:S]-512.; r=np.hypot(x,y)
    m=((r<292)&(a.max(2)-0<150)&(a[...,2]>=a[...,0]-2)&(r>0)).astype(np.float32)
    # Stege und Scheibe ausnehmen
    d=np.minimum(abs(x-y),abs(x+y))/2**.5; m[(d<40)|(r<103)]=0
    w=np.array([26,74,92],np.float32)+a*np.array([.55,.75,.8],np.float32); k=np.clip((292-r)/40,0,1)[...,None]; w*=.55+.45*k
    m=np.asarray(Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32)[...,None]/255
    a=a*(1-m)+w*m
    if n=='Orc': l=a.mean(2,keepdims=True); a=np.where(m>.5,a,(l+(a-l)*.72)*.86)
    else: a=np.where(m>.5,a,a*.84)
    Image.fromarray(np.clip(a,0,255).astype(np.uint8)).save(f'/root/fw-61/game/assets/ui/karte-{out}.webp',quality=88,method=6)
