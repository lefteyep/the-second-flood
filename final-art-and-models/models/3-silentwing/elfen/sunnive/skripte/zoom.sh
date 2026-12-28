# zoom.sh ziel poses zm br hh px [el]
cd ~/w/s; python schau.py $1 /tmp/z.npz ~/w/s/aus/T_${F:-Sunnive} "$2" ${7:-0} $3 $4 $5 $6 2>&1 | grep -i error
