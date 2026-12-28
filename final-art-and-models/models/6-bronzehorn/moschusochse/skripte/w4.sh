bash /root/w/bare.sh & bash /root/w/neu_bau.sh & wait
cd /root/w/g2; (X=BH_OxB timeout 400 node tools/ox.mjs ../out/b links,hinten2,film:walk,film:attack 1200 800 2>&1 | tail -1; timeout 400 node tools/ox.mjs ../out/w3 wolle,volkr 1200 800 2>&1 | tail -1)& (X=BH_TentOx timeout 400 node tools/ox.mjs ../out/t4 tlinks,tvorn,tspiel 1200 800 2>&1 | tail -1)& wait; cd ../out; python3 -c "
from PIL import Image
W=Image.new('RGB',(1800,1800))
for i,n in enumerate(('b-links','b-hinten2','w3-wolle','w3-volkr','t4-tlinks','t4-tvorn')): W.paste(Image.open(n+'.png').convert('RGB').resize((900,600)),(i%2*900,i//2*600))
W.save('zz.jpg',quality=88)"
