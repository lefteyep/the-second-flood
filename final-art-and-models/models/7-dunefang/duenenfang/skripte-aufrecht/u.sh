cd /root/dune; r(){ H=$2 Z=$3 RES=1000 python3 zglb.py glb/$1_voll.glb /tmp/u_$1.jpg $4 0 $5 >/dev/null 2>&1; }; export -f r
printf '%s\n' "salz 2.9 1.2 idle:0.5 -82,5" "hyk 2.6 1.1 idle:0.3 -82,3" "wolf 2.6 1.1 idle:0.5 -82,5" "werf 2.7 1.2 idle:0.3 -82,5" "rufer 2.9 1.4 idle:0.5 -82,5" | xargs -P3 -I{} bash -c 'r {}'
