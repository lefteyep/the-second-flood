export NAME=TI_ClawFighter OUTD=/root/w/outk ORTHO=2.75 WX=860 CX=0 CZ=1.12; J=/root/w/mvk/out/blatt.json; POSE=$J:vorn:0 python3 pruef.py ../m3/voll.glb ../ck1.png 0 -90,0 90,0 2>&1 | grep -i error;  POSE=$J:seite:0 python3 pruef.py ../m3/voll.glb ../ck2.png 0 0,0 2>&1 | grep -i error
python3 -c "
from PIL import Image
a,b=[Image.open(f'/root/w/{x}.png') for x in('ck1','ck2')]; h=a.height; m=Image.new('RGB',(2580,h)); m.paste(a.crop((0,0,860,h)),(0,0)); m.paste(b,(860,0)); m.paste(a.crop((860,0,1720,h)),(1720,0)); m.crop((0,h//4,2580,int(h*.96))).save('/root/w/ck.png')"
