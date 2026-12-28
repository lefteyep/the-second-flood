cd ~/w/s; F=$1; python3 ${F,,}.py > /tmp/$F.txt 2>&1 || tail -5 /tmp/$F.txt; python3 vergl_tide.py $F /root/w/t
