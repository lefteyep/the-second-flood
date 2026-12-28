# one round: bash runde.sh NAME [times]
cd /root/v/s; [ -n "$NUR" ] || V=.95 python3 fellweich.py ../aus/neu ../aus/neuw 2>&1 | tail -2; QUELLE=neuw bash fertig.sh 2>&1 | grep -i "error\|Fehler\|passt\|cut"; cp ../aus/szene/HE_Varga.glb ../q29/game/assets/units/voll/
cd ../q29; timeout 200 node tools/szenen-helden.mjs Dunefang ${2:-0.5,3.2} 1600 0 "" HE_Varga 2>&1 | tail -1 | cut -c1-200; for t in $(echo ${2:-0.5,3.2} | tr , ' '); do cp shots/szenen/helden/HE_Varga-$t.jpg ../v5/$1-$t.jpg; done
python3 -c "
import cv2,numpy as np
a=cv2.imread('/root/v/v5/$1-3.2.jpg'); cv2.imwrite('/root/v/v5/z-$1.jpg',cv2.resize(a[350:900,500:1240],None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC))"
