cd /root/ts; i=0; for p in "$@"; do i=$((i+1)); (set -- $p; SPP=${SPP:-10} python3 -W ignore rend.py $1 $2 out/m$i.png ${3:-spiel} 2>&1|grep "Wache\|Err\|Zeit\|netz\|feines") & done; wait
python3 -c "
import cv2,numpy as np,sys
b=[cv2.resize(cv2.imread(f'/root/ts/out/m{k+1}.png'),None,fx=.72,fy=.72,interpolation=3) for k in range($i)]
w=max(x.shape[1] for x in b)
cv2.imwrite('/root/ts/out/abc.jpg',np.concatenate([np.pad(x,((0,0),(0,w-x.shape[1]),(0,0)),constant_values=119) for x in b],0))"
