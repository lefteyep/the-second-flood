cd /root/dune; (H=2.6 Z=1.1 RES=700 python3 zglb.py glb/hyk.glb k1.jpg idle:0.3 0 -70,50 & H=2.6 Z=1.1 RES=700 python3 zglb.py glb/hyk.glb k2.jpg idle:0.3 0 90,50 & H=1.3 Z=1.6 RES=700 python3 zglb.py glb/hyk_voll.glb k3.jpg idle:0.3 0 -60,8 & wait;  H=2.6 Z=1.1 RES=700 python3 zglb.py glb/hyk_voll.glb k4.jpg idle:0.3 0 0,8) >/dev/null 2>&1
python3 -c "
from PIL import Image
o=Image.new('RGB',(2800,700));[o.paste(Image.open('k%d.jpg'%(i+1)),(i*700,0)) for i in range(4)];o.save('k.jpg')"
