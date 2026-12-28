import cv2,sys,os,numpy as np
W='/root/w/site/a/'
def dunkler(n,c):
    # Boden dunkler als die Figuren; Mitte und Bruecke kuehler, Messing bleibt (BGR)
    a=n in('disc','arm'); f=c.astype(np.float32)
    if n=='land_elfen': return np.clip(f*np.array([1.05,1.0,1.06],np.float32)*.91,0,255).astype(np.uint8)
    if not a: return np.clip(f*np.array([.85,.84,.84],np.float32),0,255).astype(np.uint8)
    mx=f.max(-1); sat=(mx-f.min(-1))/(mx+1); k=np.clip((cv2.GaussianBlur(sat,(0,0),3)-.36)/.12,0,1)[...,None]
    return np.clip(f*(np.array([1.03,.86,.755],np.float32)*(1-k)+k),0,255).astype(np.uint8)
for n in sys.argv[1:]:
    O=f'/root/w/out/T_{n}_'; g=3072 if n.startswith('land') else None; c=cv2.imread(O+'C.png'); N=cv2.imread(O+'N.png'); h=(g,g) if g else cv2.imread(W+n+'_n.webp').shape[1::-1]; c=dunkler(n,c); cv2.imwrite(W+n+'_c.webp',c,[64,86]); cv2.imwrite(W+n+'_n.webp',cv2.resize(N,h,interpolation=3),[64,82]); print(n,round(c.mean()/255,3))
    if os.path.exists(O+'M.png'): os.makedirs('/root/w/vorrat',exist_ok=True); cv2.imwrite('/root/w/vorrat/'+n+'_masken.webp',cv2.imread(O+'M.png'),[64,90])
    if n=='land_orcs': cv2.imwrite(W+'land_orcs_e.webp',cv2.resize(cv2.imread('/root/w/out/T_land_orcs_GL.png'),(2048,2048),interpolation=3),[64,84])
