# spiel.sh folder : packs the five figures into the test copy of the game and stages fight, colours
cd /root/njs; U=/root/spiel16/game/assets/units; for p in salz:HE_Hekka hyk:DF_HyenaWarrior wolf:DF_WolfBlade werf:DF_TuskThrower rufer:DF_SaltCaller; do node packen.mjs /root/dune/glb/${p%%:*}.glb $U/${p##*:}.glb >/dev/null; done
cd /root/spiel16; (timeout 280 node tools/dunekampf.mjs kampf$1 >/tmp/k1 2>&1) & (timeout 280 node tools/dunefarben.mjs farben$1 >/tmp/k2 2>&1) & wait; grep -h "ERR\|Error" /tmp/k1 /tmp/k2
python3 -c "
from PIL import Image
o=Image.new('RGB',(1600,1800))
o.paste(Image.open('shots/kampf$1/2.jpg'),(0,0)); o.paste(Image.open('shots/farben$1/0.jpg'),(0,900)); o.save('/tmp/f.jpg')"
