cd ~/w/kr
./pose_h.sh aus_hi Hirsch /tmp/ab/q1.jpg 'idle:0@-80,idle:.5@-30,walk:0@-85,walk:.25@-85,walk:.5@-85'; ./pose_h.sh aus_hi Hirsch /tmp/ab/q2.jpg 'attack:0@-80,attack:.2@-80,attack:.4@-80,attack:.4@20,attack:.75@-80'; ./pose_h.sh aus_hi Hirsch /tmp/ab/q3.jpg 'run:0@-85,run:.2@-85,run:.4@-85,run:.6@-85,run:.8@-85'; /tmp/bv/bin/python -c "
import cv2,numpy as np
cv2.imwrite('/tmp/ab/q.jpg',np.vstack([cv2.imread(f'/tmp/ab/q{i}.jpg') for i in (1,2,3)]))"
