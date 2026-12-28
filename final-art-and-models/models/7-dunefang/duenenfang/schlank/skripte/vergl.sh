# vergl.sh out.jpg yaw,el fig.. : painting | before | now, side by side
cd /root/dune; O=$1; V=$2; shift 2
r(){ [ -f $2 ] && [ $2 -nt $1 ] || H=2.6 Z=1.15 RES=640 python3 zglb.py $1 $2 idle:.3 0 $3 >/dev/null 2>&1; }; export -f r
for f in $*; do echo "glb_alt/$f.glb /tmp/a_${f}_${V/,/_}.jpg $V"; echo "glb/$f.glb /tmp/n_${f}_${V/,/_}.jpg $V"; done | xargs -P3 -L1 bash -c 'r $0 $1 $2'
python3 - $O $V $* <<'P'
import sys; from PIL import Image
E='/mnt/project-files/footmen/bilder/v4/dune/paulo/entwuerfe/'; B=dict(hyk=('24-hyaene-krieger-b-real',.0,.21),wolf=('25-wolf-klinge-real',0,.255),rufer=('26-salz-rufer-real',0,.25),werf=('27-speerwerfer-real',0,.245))
O,V,*F=sys.argv[1:]; v=V.replace(',','_'); o=Image.new('RGB',(1000 if len(F)<3 else 2000,1280),(120,)*3)
o=Image.new('RGB',(480+1280,640*len(F)),(120,)*3)
for i,f in enumerate(F):
    p,a,b=B[f]; m=Image.open(E+p+'.png').convert('RGB'); m=m.crop((int(a*m.width),0,int(b*m.width),m.height)); m.thumbnail((480,640)); o.paste(m,(0,i*640)); o.paste(Image.open(f'/tmp/a_{f}_{v}.jpg'),(480,i*640)); o.paste(Image.open(f'/tmp/n_{f}_{v}.jpg'),(1120,i*640))
o.save(O,quality=88)
P
