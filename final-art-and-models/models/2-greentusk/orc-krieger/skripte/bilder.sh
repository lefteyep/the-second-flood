cd /root/w/q6; (node tools/orcs.mjs /root/w/$1-nah.png nah 1600 900 & node tools/orcs.mjs /root/w/$1-umriss.png umriss & wait); python3 - $1 <<'P'
import sys; from PIL import Image; import numpy as np
D='/root/w/'+sys.argv[1]; a=Image.open(D+'-paar.png').convert('RGB').crop((200,20,1340,740)); b=Image.open(D+'-spiel.png').convert('RGB').crop((320,280,1800,780)); u=np.asarray(Image.open(D+'-umriss.png').convert('L').crop((320,280,1800,780))); u=Image.fromarray(np.where(u<160,0,255).astype('u1')).convert('RGB')
n=Image.open(D+'-nah.png').convert('RGB').crop((80,220,1500,620)); W=1480; a=a.resize((W,int(W*a.height/a.width)),1); n=n.resize((W,int(W*n.height/n.width)),1)
im=Image.new('RGB',(W,a.height+n.height+b.height+u.height+36),(255,255,255)); y=0
for q in(a,n,b,u): im.paste(q,(0,y)); y+=q.height+12
im.save('/root/w/uebersicht.jpg',quality=93)
P
