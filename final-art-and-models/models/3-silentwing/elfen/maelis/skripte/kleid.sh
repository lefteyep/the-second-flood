# kleid.sh "clip:frac:yaw,..." : a row of moments, cropped
cd ${Q:-/root/q29}; L=abceghijklm; V=idle:0:0:d; N=""; i=0; for x in ${1//,/ }; do c=${L:$i:1}; V="$V,$x:$c"; N=$N$c; i=$((i+1)); done
PX=2400 timeout 100 node tools/maelis-clips.mjs /root/s1 "$V" 2>&1 | tail -3
python3 - $N <<'P'
import sys; from PIL import Image
N=sys.argv[1]; X=Image.new('RGB',(500*len(N),632))
for i,n in enumerate(N): X.paste(Image.open(f'/root/s1/{n}.jpg').crop((850,250,1650,1262)).resize((500,632)),(i*500,0))
X.save('/tmp/v.jpg')
P
