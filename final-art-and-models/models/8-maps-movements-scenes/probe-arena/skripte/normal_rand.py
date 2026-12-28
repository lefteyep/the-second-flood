# Normalen, die in die Fläche hinein zeigen (Backfehler), durch ihre gültige Umgebung ersetzen
import cv2,numpy as np,sys
for f in sys.argv[1:]:
    p=f'/root/w/site/a/{f}.webp';i=cv2.imread(p)
    bad=(i[...,0]<140); m=cv2.dilate(bad.astype('uint8'),np.ones((3,3),'uint8'))
    n=i.astype('float32')/127.5-1; w=(1-m).astype('float32')
    num=cv2.GaussianBlur(n*w[...,None],(0,0),4);den=cv2.GaussianBlur(w,(0,0),4)[...,None]
    q=np.where(den>.02,num/np.maximum(den,1e-4),np.array([1,0,0],'float32'))
    q[...,0]=np.maximum(q[...,0],.2); q/=np.linalg.norm(q,axis=2,keepdims=True)
    o=np.where(m[...,None]>0,(q+1)*127.5,i).clip(0,255).astype('uint8')
    cv2.imwrite(p,o,[64,92]); j=cv2.imread(p); print(f,'%.2f%% -> %.2f%%'%(100*bad.mean(),100*(j[...,0]<128).mean()))
