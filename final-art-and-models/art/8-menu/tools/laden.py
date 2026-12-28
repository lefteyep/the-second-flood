# Ladebilder: /tmp/s2/laden-<Volk>.png (sr.py) auf 16:9, 2560x1440. laden.py <Zielordner>
import cv2,glob,os,sys
for p in sorted(glob.glob('/tmp/s2/laden-*.png')):
    b=cv2.imread(p);h,w=b.shape[:2];z=w*9//16;y=int((h-z)*.35);n=sys.argv[1]+'/laden_'+p.split('laden-')[1][:-4]+'.webp'
    cv2.imwrite(n,cv2.resize(b[y:y+z],(2560,1440),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,80]);print(n.split('/')[-1],os.path.getsize(n)//1000)
