cd ~/w/kr; a=${1:-aus_sch}; n=${2:-Schuetze}
/tmp/bv/bin/python schau.py /tmp/ab/p1.jpg $a/netz.npz ~/w/kr/$a/T_$n 'idle:0@-35,walk:0@-60,walk:.5@-60,ready:0@-35,ready:0@-90' 8 .98 1.5 2.3 260 2>&1 | grep Error
/tmp/bv/bin/python schau.py /tmp/ab/p2.jpg $a/netz.npz ~/w/kr/$a/T_$n 'attack:0@-60,attack:.21@-60,attack:.391@-60,attack:.391@30,attack:.48@-60' 8 1.0 1.6 2.3 260 2>&1 | grep Error
/tmp/bv/bin/python schau.py /tmp/ab/p3.jpg $a/netz.npz ~/w/kr/$a/T_$n 'attack:.6@120,attack:.74@-60,attack:.87@-60,cast:.5@-35,death:1@-60' 14 .98 1.9 2.4 230 2>&1 | grep Error
/tmp/bv/bin/python -c "
import cv2,numpy as np
a=[cv2.imread(f'/tmp/ab/p{i}.jpg') for i in (1,2,3)];w=min(x.shape[1] for x in a);cv2.imwrite('/tmp/ab/p.jpg',np.vstack([cv2.resize(x,(w,int(x.shape[0]*w/x.shape[1]))) for x in a]))"
