# zeig.sh OUT : baut, fotografiert im Spiel, legt neben das Blatt
cd /home/claude/${G:-g9}; PX=2880 L="${L:-b:8:3.14,c:8:4.7}" timeout 200 node tools/yrsa-im-spiel.mjs /home/claude/y/$1 2>&1 | grep -i error; cd /home/claude/y
/home/claude/v/bin/python - $1 <<'P'
import sys; from PIL import Image
o=sys.argv[1]; S=Image.open('/mnt/project-files/footmen/bilder/v3/menschen-yrsa-modellblatt.png').convert('RGB'); h=1100; f=lambda i:i.resize((int(i.width*h/i.height),h),3); g=lambda n,x,y,w=250:f(Image.open(f'{o}/{n}.jpg').crop(tuple(int(v*1.8) for v in (x,y,x+w,y+int(w*1.6)))))
t=[f(S.crop((20,10,490,925))),g('c',670,115),f(S.crop((1330,205,1665,900))),g('b',670,125)]; X=Image.new('RGB',(sum(i.width for i in t)+30,h)); x=0
for i in t: X.paste(i,(x,0)); x+=i.width+10
X.save(o+'/v.jpg',quality=93)
P
