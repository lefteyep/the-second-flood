cd /root/w/ox; rm -f /root/w/m/raw.glb /root/w/m/tentraw.glb
(python3 glb.py /root/w/m/raw.glb 2048 game 2>&1 | grep -E "near|Error|line|MB"; BANK=/root/w/mov/out/ox36.json node /root/w/mov/einbau.mjs /root/w/g1 /root/w/m/raw.glb /root/w/m/BH_Ox.glb >/dev/null 2>&1; cd /root/w/g2; node tools/voelker.mjs /root/w/m/BH_Ox.glb game/assets/units/BH_Ox.glb 2>&1 | tail -2; cp /root/w/m/BH_Ox.json game/assets/units/) &
(cd /root/w; PKL=/root/w/tent.pkl PRE=/root/w/tn/ python3 ox/glb.py /root/w/m/tentraw.glb 2048 game 2>&1 | grep -E "near|Error|line|MB"; BANK=/root/w/mov/out/tentox36.json node /root/w/mov/einbau.mjs /root/w/g1 /root/w/m/tentraw.glb /root/w/m/BH_TentOx.glb > /dev/null 2>&1; cd /root/w/g2; node tools/voelker.mjs /root/w/m/BH_TentOx.glb game/assets/units/BH_TentOx.glb 2>&1 | tail -2; cp /root/w/m/BH_TentOx.json game/assets/units/) & wait
cd /root/w/g2; rm -f ../out/n-*.png
(timeout 170 node tools/ox.mjs /root/w/out/n links,oben,volkr 1200 800 2>&1 | tail -1) & (X=BH_TentOx timeout 170 node tools/ox.mjs /root/w/out/n tvorn,tlinks,tspiel 1200 800 2>&1| tail -1)& wait; cd ../out; python3 -c '
from PIL import Image
W=Image.new("RGB",(1800,1800))
for i,n in enumerate(("n-links","n-tvorn","n-oben","n-volkr","n-tlinks","n-tspiel")): W.paste(Image.open(n+".png").convert("RGB").resize((900,600)),(i%2*900,i//2*600))
W.save("nn.jpg",quality=88)'
