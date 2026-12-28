import cv2,numpy as np,sys
# Masken der Hoefe aus der fertigen Hoehe (Flaeche 104 m? -> res aus Aufruf)
for v in sys.argv[2:]:
    H=np.load(f'/root/w/out/T_land_{v}_H.npy').astype(np.float32); res=float(sys.argv[1])/H.shape[0]; f=lambda m:cv2.GaussianBlur(H,(0,0),m/res)
    k1=(H-f(.022))/.0065; k2=(H-f(.10))/.014; w=cv2.resize(cv2.GaussianBlur(cv2.resize(H,None,fx=.25,fy=.25,interpolation=3),(0,0),1.5/res/4),H.shape[::-1])
    m=np.stack([np.clip((k1-.15)*.8,0,1)*np.clip(k2+.5,0,1),np.clip(-k2*.6-k1*.25,0,1),np.clip(.5+(H-w)/.16,0,1)],-1); m=cv2.resize(m,(2048,2048),interpolation=3)
    cv2.imwrite(f'/root/w/vorrat/land_{v}_masken.webp',(m[...,::-1]*255+.5).astype(np.uint8),[64,90])
