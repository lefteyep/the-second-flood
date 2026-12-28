import cv2,os
D='/tmp/g/game/assets/ui/art/'
def w(n,b,q):cv2.imwrite(D+n,b,[cv2.IMWRITE_WEBP_QUALITY,q]);print(n,b.shape,os.path.getsize(D+n)//1000)
b=cv2.imread('/tmp/s2/titel.png');h,W=b.shape[:2];w('titel.webp',cv2.resize(b,(3200,1800),interpolation=cv2.INTER_AREA),82)
for n,oben in(('sieg',.35),('niederlage',.35)):
    p=f'/tmp/s2/{n}.png'
    if not os.path.exists(p):continue
    b=cv2.imread(p);b=cv2.LUT(b,__import__('numpy').array([min(255,255*(i/255)**(.84 if n=='sieg' else .94)) for i in range(256)],'uint8'));h,W=b.shape[:2];z=round(W*9/16);y=round((h-z)*oben);w(n+'.webp',cv2.resize(b[y:y+z],(2560,1440),interpolation=cv2.INTER_AREA),82)
