# per figure: face, front, game angle (battle file)
cd /root/dune; r(){ H=$2 Z=$3 RES=600 python3 zglb.py glb/$1 /tmp/b_$6.jpg $4 0 $5 >/dev/null 2>&1; }; export -f r
printf '%s\n' "salz_voll.glb .7 1.95 idle:0.5 -65,5 00" "salz_voll.glb 2.9 1.2 idle:0.5 -82,5 10" "salz.glb 2.9 1.2 idle:0.5 -60,50 20" "hyk_voll.glb .7 1.5 idle:0.3 -65,5 01" "hyk_voll.glb 2.6 1.1 idle:0.3 -82,5 11" "hyk.glb 2.6 1.1 idle:0.3 90,50 21" "wolf_voll.glb .7 1.75 idle:0.5 -65,5 02" "wolf_voll.glb 2.6 1.1 idle:0.5 -82,5 12" "wolf.glb 2.6 1.1 attack:0.3 -60,50 22" "werf_voll.glb .7 1.7 ready:0.3 -65,5 03" "werf_voll.glb 2.7 1.2 idle:0.3 -82,5 13" "werf.glb 2.7 1.2 run:0.3 -60,50 23" "rufer_voll.glb .7 1.75 idle:0.5 -65,5 04" "rufer_voll.glb 2.9 1.4 idle:0.5 -82,5 14" "rufer.glb 2.9 1.4 attack:0.4 -60,50 24" | xargs -P3 -I{} bash -c 'r {}'
python3 -c "
from PIL import Image
o=Image.new('RGB',(3000,1800))
for i in range(3):
  for k in range(5): o.paste(Image.open(f'/tmp/b_{i}{k}.jpg'),(k*600,i*600))
o.resize((2000,1200)).save('blick.jpg',quality=92)"
