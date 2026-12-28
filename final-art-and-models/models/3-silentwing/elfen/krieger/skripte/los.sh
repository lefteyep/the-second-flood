cd ~/w/kr; /tmp/bv/bin/python krieger.py 2>&1 | grep -v Warn | tail -n 12
rm -f /tmp/ab/a1.jpg /tmp/ab/a2.jpg /tmp/ab/v1.jpg
[ ${PIPESTATUS[0]} = 0 ] || exit 1; /tmp/bv/bin/python schau.py /tmp/ab/a1.jpg aus/netz.npz ~/w/kr/aus/T_Krieger 'a@0,a@-90,a@180' 0 1.08 1.35 2.3 400 2>&1 | grep Error
/tmp/bv/bin/python - <<'P'
import cv2,numpy as np
a=cv2.imread('/tmp/ab/a1.jpg');b=cv2.imread('/tmp/ab/bl/k1.png');s=.00286*400;h=a.shape[0];b=cv2.resize(b,None,fx=s,fy=s,interpolation=3);y0=int(752*s-(1.08*400+h/2));M=[]
for c in(245.5,592,965):
    x=int(c*s-270);q=np.full((h,540,3),110,'u1');src=b[max(0,y0):y0+h,max(0,x):x+540];q[max(0,-y0):max(0,-y0)+len(src),max(0,-x):max(0,-x)+src.shape[1]]=src;M.append(q)
cv2.imwrite('/tmp/ab/v1.jpg',np.vstack([a,np.hstack(M)]))
P
/tmp/bv/bin/python schau.py /tmp/ab/a2.jpg aus/netz.npz ~/w/kr/aus/T_Krieger 'a@0,a@-45,a@-90' 0 1.88 .5 .72 1200 2>&1 | grep Error
