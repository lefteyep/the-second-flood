cd /root/dune; q(){ H=$3 Z=$4 RES=560 python3 zglb.py $1 /tmp/q_$2.jpg idle:.3 0 $5 >/dev/null 2>&1; }; export -f q
printf '%s\n' "glb/rufer.glb 1 1.0 1.85 -80,15" "glb/rufer.glb 2 1.0 1.85 -30,15" "glb_alt/werf.glb 3 1.7 1.3 90,10" "glb/werf.glb 4 1.7 1.3 90,10" "glb_alt/wolf.glb 5 1.9 1.3 -110,30" "glb/wolf.glb 6 1.9 1.3 -110,30" "glb/wolf.glb 7 .9 1.95 -80,10" "glb/werf.glb 8 1.7 1.3 130,15" | xargs -P3 -L1 bash -c 'q $0 $1 $2 $3 $4'
python3 -c "
from PIL import Image
o=Image.new('RGB',(2240,1120))
for i in range(8): o.paste(Image.open(f'/tmp/q_{i+1}.jpg'),(i%4*560,i//4*560))
o.save('/tmp/q.jpg')"
