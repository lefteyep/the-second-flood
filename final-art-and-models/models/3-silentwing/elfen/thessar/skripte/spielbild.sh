# spielbild.sh : vier beschriftete Bilder aus dem echten Spiel -> aus/Thessar-im-spiel.jpg
cd /root/w/q13; HELD=HE_Warden PX=1920 timeout 110 node tools/held.mjs /tmp/sp "steh:3.2:0.45:0:0,hieb:3.8:0.5:A:0.3,hieb2:3.8:0.5:A:0.9,kraft:3.8:0.3:R:0.7,hinten:4.2:3.5:0:0" > /tmp/held.log 2>&1; grep -ci error /tmp/held.log
python - <<'P'
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',26); I=[]
for n,t in(('steh','At ease'),('hinten','From behind'),('hieb2','Hammer blow'),('kraft','Great spell')):
    q=cv2.imread(f'/tmp/sp/{n}.jpg')[0:860,480:1440]; b=np.full((46,960,3),38,'u1'); i=Image.fromarray(np.vstack([b,q])); ImageDraw.Draw(i).text((14,8),t,fill=(255,255,255),font=f); I.append(np.asarray(i))
cv2.imwrite('/root/w/s/aus/Thessar-im-spiel.jpg',np.vstack([np.hstack(I[:2]),np.hstack(I[2:])]),[1,90])
P
