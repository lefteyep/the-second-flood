cd ~/w/kr; [ "$1" = nur ] || /tmp/bv/bin/python klinge.py 2>&1 | grep -v WARN | tail -3
SPALTEN=40-450,540-740,820-1190 /tmp/bv/bin/python neb.py aus_kl Klinge /tmp/ab/bl/4-klingenlaeufer.png 254.5 630 1009 745 .0026 /tmp/ab/k1.jpg '3D MODEL'
/tmp/bv/bin/python schau.py /tmp/ab/k2.jpg aus_kl/netz.npz ~/w/kr/aus_kl/T_Klinge 'a@0,a@-60,a@-90,a@180' 5 1.62 .62 .75 850 2>&1 | grep Error
