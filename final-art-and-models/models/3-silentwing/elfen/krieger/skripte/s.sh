cd ~/w/kr; [ "$1" = nur ] || /tmp/bv/bin/python schuetze.py 2>&1 | grep -v WARN | tail -4
/tmp/bv/bin/python neb.py aus_sch Schuetze /tmp/ab/bl/3-schuetze-korrektur.png 236 585 935.5 893 .00215 /tmp/ab/s1.jpg '3D MODEL'
/tmp/bv/bin/python schau.py /tmp/ab/s2.jpg aus_sch/netz.npz ~/w/kr/aus_sch/T_Schuetze 'a@0,a@-60,a@180' 5 1.62 .8 .9 800 2>&1 | grep Error
