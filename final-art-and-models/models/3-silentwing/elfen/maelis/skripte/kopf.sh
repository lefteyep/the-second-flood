cd ${Q:-/root/q29}; PX=3200 timeout 80 node tools/maelis-clips.mjs /root/s1 "idle:0:0:d,idle:.3:-.6:g,idle:.3:.5:e" 2>&1 | tail -3
python3 -c "
from PIL import Image
X=Image.new('RGB',(1600,1000))
for i,n in enumerate('ge'): a=Image.open(f'/root/s1/{n}.jpg'); X.paste(a.crop((1320,270,1720,770)).resize((800,1000),3),(i*800,0))
X.save('/tmp/v.jpg')"
