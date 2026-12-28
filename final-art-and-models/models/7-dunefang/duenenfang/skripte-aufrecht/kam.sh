# kam.sh out clip:t yaw : all five battle files from the game camera's height, and from the front
cd /root/dune; r(){ H=$2 Z=$3 RES=520 python3 zglb.py glb/$1.glb /tmp/k_$5_$1.jpg $4 0 $6 >/dev/null 2>&1; }; export -f r
for b in "salz 2.9 1.2" "hyk 2.6 1.1" "wolf 2.6 1.1" "werf 2.7 1.2" "rufer 2.9 1.4"; do echo "$b ${2} o ${3:--70},50"; echo "$b ${2} v ${3:--70},5"; done | xargs -P3 -I{} bash -c 'r {}'
python3 -c "
from PIL import Image
o=Image.new('RGB',(2600,1040))
for i,b in enumerate(('salz','hyk','wolf','werf','rufer')):
  for j,k in enumerate('ov'): o.paste(Image.open(f'/tmp/k_{k}_{b}.jpg'),(i*520,j*520))
o.save('$1')"
