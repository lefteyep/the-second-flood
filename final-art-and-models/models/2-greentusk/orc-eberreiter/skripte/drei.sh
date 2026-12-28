cd /root/w/o; N=$1; python3 neben.py $N side ${2:-5 10 700 860}; cp /tmp/n.jpg /tmp/n1.jpg;  python3 neben.py $N front ${3:-703 10 1120 860}; cp /tmp/n.jpg /tmp/n2.jpg; python3 neben.py $N back ${4:-1130 10 1530 860}; cp /tmp/n.jpg /tmp/n3.jpg
python3 -c "
import cv2,numpy as np
a=[cv2.imread(f'/tmp/n{i}.jpg') for i in (1,2,3)]
a=[cv2.resize(x,(int(x.shape[1]*1100/x.shape[0]),1100),interpolation=cv2.INTER_AREA) for x in a]
cv2.imwrite('/tmp/m.jpg',a[0]); cv2.imwrite('/tmp/m3.jpg',np.hstack(a[1:]))"
