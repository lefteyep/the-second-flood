set -e
cd ~/m; [ -n "$NUR" ] || python3 -W ignore ausgabe.py; rm -rf ~/t15m; cp -r ~/t15 ~/t15m; node spiel/einbauen.mjs ~/t15m; node spiel/einbauen.mjs ~/t15m
node test/alle.mjs ~/t15m test/aus "${1:-[[0,1,34,0],[0,2,34,0],[0,3,34,0],[0,\"ruin\",34,0]]}"
python3 -c "
import cv2,numpy as np
g=[cv2.imread(f'/root/m/test/aus/kas-0-{k}-34.jpg') for k in ('1','2','3','ruin')]
cv2.imwrite('/root/m/out/kas.jpg',np.concatenate([np.concatenate(g[:2],1),np.concatenate(g[2:],1)]))"
