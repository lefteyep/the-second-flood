# bash fertig.sh DIR : colours, full file, battle file with movements, pictures of the finished files
cd ~/w/iva; D=$1; grep "game tri" $D/log.txt; python3 farbe.py $D; FIG_OUT=$D WEB=glb SUF=_voll python3 ifig2glb.py Iva 0 4096 | tail -1; FIG_OUT=$D python3 ipaket.py $D $D/TS_Harpooner.glb 1,2,3 2048 | tail -1
cd ~/w/spiel && node /mnt/project-files/footmen/modelle/bewegungen/yrsa/skripte/write.mjs ~/w/iva/$D/TS_Harpooner.glb ~/w/iva/$D/TS_H_bew.glb /mnt/project-files/footmen/modelle/bewegungen/tideshell-heldin/iva.json && cp ~/w/iva/$D/TS_H_bew.glb game/assets/units/HE_Captain.glb && (PX=1600 L=${L:-a:5:.5,b:5:2.4,c:8:3.1,d:8:.6:Q} timeout 200 node tools/yrsa-im-spiel.mjs /tmp/sp 2>&1 | tail -1 | cut -c1-300)
cd ~/w/iva; for y in 28 160; do timeout 200 python3 iview.py /tmp/g$y.jpg $D/glb voll - yaw=$y el=6 z=1.66 w=.52 res=800x1000 2>&1 | grep -i error; done
python3 - <<'P'
from PIL import Image
X=Image.new('RGB',(4*560,560))
for i,k in enumerate('abcd'):
    im=Image.open(f'/tmp/sp/{k}.jpg'); w,h=im.size; r=int(h*(.38 if k in 'ab' else .30)); cy=int(h*.40); X.paste(im.crop((w//2-r,cy-r,w//2+r,cy+r)).resize((560,560),3),(i*560,0))
X.save('/tmp/sp.jpg',quality=93); a,b=Image.open('/tmp/g28.jpg'),Image.open('/tmp/g160.jpg'); Y=Image.new('RGB',(1600,1000)); Y.paste(a,(0,0)); Y.paste(b,(800,0)); Y.save('/tmp/gg.jpg',quality=93)
P
