# whole chain for the harpoon shooter, about 5 min: paint sheets -> folds -> slim body, harpoons -> texture pass -> movements for the slim body -> game file
cd /root/w/t; P=/root/w/painted_h.pkl; O=/root/w/outh
[ -f $O/blatt.npz ] || python3 blatt.py; python3 falten.py TI_Harpooner $O $P; python3 feinschliff.py TI_Harpooner $O $P; python3 schlank.py $O $P
[ "$1" = kurz ] || { python3 /root/w/mvh/mkrig_schlank.py; (cd /root/w/mvh/x; python3 xbow.py); }
bash bau.sh TI_Harpooner /root/w/m2 $O /root/w/mvh/x/out/harp.json OR_AxeThrower '[0,1.53,0.84]'
