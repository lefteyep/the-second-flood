cd ~/w/kr; mkdir -p aus_wb_v; [ "$1" = nur ] || /tmp/bv/bin/python weberin.py 2>&1 | grep -v WARN | tail -12
/tmp/bv/bin/python - <<'P'
import numpy as np; Z=dict(np.load('aus_wb/netz.npz')); import json
import sys; sys.path[:0]=['/root/w/hof','/root/w/eu']; import hof; i=hof.rig().names.index('itemR'); w=Z['w'];J=Z['J'];P=Z['P']; k=(J[:,0]==i)&(w[:,0]>.99)
P=P.copy(); P[k,2]-=P[k,2].min(); Z['P']=P; np.savez('aus_wb_v/netz.npz',**Z)
P
ln -sf $PWD/aus_wb/T_* aus_wb_v/
SPALTEN=${2:-60-470,490-780,790-1205} /tmp/bv/bin/python neb.py aus_wb_v Weberin /tmp/ab/bl/5-wirkerin.png 248 620 1001 895 .00215 /tmp/ab/wb1.jpg '3D MODEL'
/tmp/bv/bin/python schau.py /tmp/ab/wb2.jpg aus_wb_v/netz.npz ~/w/kr/aus_wb/T_Weberin 'a@0,a@-60,a@-90,a@180' 5 1.60 .66 .75 850 2>&1 | grep Error
