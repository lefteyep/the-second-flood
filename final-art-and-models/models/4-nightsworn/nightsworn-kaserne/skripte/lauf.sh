set -e
cd ~/ns; [ -n "$NUR" ] || python3 -W ignore ausgabe.py; rm -rf ~/t18n; cp -r ~/t17 ~/t18n; node spiel/einbauen.mjs ~/t18n; node spiel/einbauen.mjs ~/t18n
node test/alle.mjs ~/t18n test/aus "${1:-[[1,1,34,0],[1,2,34,0],[1,3,34,0],[1,\"ruin\",34,0],[1,3,20,0]]}" '{"0":"Human","3":"Undead","6":"Tideshell","9":"Bronzehorn"}'
python3 -c "
import cv2,numpy as np,os
g=[cv2.imread(f'/root/ns/test/aus/kas-1-{k}.jpg') for k in ('1-34','2-34','3-34','ruin-34','3-20','1-20') if os.path.exists(f'/root/ns/test/aus/kas-1-{k}.jpg')]
g+= [g[0]*0]*(len(g)%2); cv2.imwrite('/root/ns/out/kas.jpg',np.concatenate([np.concatenate(g[i:i+2],1) for i in range(0,len(g),2)]))"
