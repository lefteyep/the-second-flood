# spielbild2.sh Fig HE_Name "name:zm:yaw:Taste:t,..." "name=Beschriftung|..." : vier beschriftete Bilder aus dem echten Spiel -> aus/<Fig>-im-spiel.jpg
cd /root/w/q13; HELD=$2 PX=1920 timeout 110 node tools/held.mjs /tmp/sb_$1 "$3" > /tmp/held_$1.log 2>&1; grep -ci error /tmp/held_$1.log
python - "$1" "$4" <<'P'
import cv2,sys,numpy as np
from PIL import Image,ImageDraw,ImageFont
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',26); I=[]
for q in sys.argv[2].split('|'):
    n,t=q.split('='); b=cv2.imread(f'/tmp/sb_{sys.argv[1]}/{n}.jpg')[0:860,480:1440]; i=Image.fromarray(np.vstack([np.full((46,960,3),38,'u1'),b])); ImageDraw.Draw(i).text((14,8),t,fill=(255,255,255),font=f); I.append(np.asarray(i))
cv2.imwrite(f'/root/w/s/aus/{sys.argv[1]}-im-spiel.jpg',np.vstack([np.hstack(I[:2]),np.hstack(I[2:])]),[1,90])
P
