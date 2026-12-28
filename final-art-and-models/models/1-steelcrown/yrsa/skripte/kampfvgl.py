"""before/after picture from the game: k16alt (state 16 as it was) and k16 (new Yrsa and patch)"""
from PIL import Image,ImageDraw,ImageFont
import sys
B='/home/claude/y/'; f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',26); X=Image.new('RGB',(1930,1420),(35,35,38)); d=ImageDraw.Draw(X)
for i,(k,t) in enumerate((('k16alt','Before'),('k16','After'))):
    d.text((i*970+10,8),t,font=f,fill=(235,235,235))
    for j,n in enumerate(('kampf-a','kampf-b')): X.paste(Image.open(f'{B}{k}/{n}.png').convert('RGB').crop((560,280,1360,730)).resize((960,540),3),(i*970,45+j*550))
    X.paste(Image.open(f'{B}{k}/teams.png').convert('RGB').crop((490,400,1450,660)),(i*970,1145))
X.save(sys.argv[1],quality=92)
