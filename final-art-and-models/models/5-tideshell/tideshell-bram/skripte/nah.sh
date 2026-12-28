# nah.sh Fig stufe Ziel Pose z-Mitte Hoehe Breite px [neigung]
cd ~/w/s; FREI=1 PROBEN=${PROBEN:-12} python3 schau.py /tmp/$3.png aus/$1_$2.npz ~/w/s/aus/T_$1 "$4" ${9:-0} $5 $7 $6 $8 2>&1 | grep -i error; python3 -c "
import cv2; a=cv2.imread('/tmp/$3.png',-1).astype('f4'); al=a[...,3:]/255; cv2.imwrite('/root/w/t/$3.jpg',a[...,:3]*al+110*(1-al))"
