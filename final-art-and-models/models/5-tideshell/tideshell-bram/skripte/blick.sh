# blick.sh Fig : schnell bauen, dann vier Ansichten gleichzeitig
cd ~/w/s; bash los.sh $1; export PROBEN=5
bash sicht2.sh $1 schnell 200 560 855 856 .0029 br1 1.18 2.5 1.35 380 2>/dev/null & bash nah.sh $1 schnell br2 'a@0' 1.78 .95 .95 1000 2>/dev/null & wait
bash nah.sh $1 schnell br3 'a@0,a@-90' .35 .75 1.5 800 2>/dev/null & bash nah.sh $1 schnell br4 'a@25,a@-60' 1.6 1. 2 800 2>/dev/null & wait
cd ../t; python3 -c "
import cv2,numpy as np
a=cv2.imread('b37b.jpg');b=cv2.imread('br2.jpg');s=b.shape[0]/a.shape[0];cv2.imwrite('br2.jpg',np.hstack([cv2.resize(a,None,fx=s,fy=s),b]));c=cv2.imread('br4.jpg');d=cv2.imread('br3.jpg');cv2.imwrite('br34.jpg',np.vstack([c,cv2.resize(d,(c.shape[1],d.shape[0]*c.shape[1]//d.shape[1]))]))"
