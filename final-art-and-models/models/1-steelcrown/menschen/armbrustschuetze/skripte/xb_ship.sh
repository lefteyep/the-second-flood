# crossbowman: battle file with 7 levels (WebP and KTX2) and the full model
set -e; cd ~/w/p2; FIG_OUT=/root/w/ab1 WEB=web1 ../v/bin/python fig2glb.py Crossbow 1 2048 | tail -1; FIG_OUT=/root/w/ab1 WEB=web0 ../v/bin/python fig2glb.py Crossbow 0 4096 | tail -1
bash ../xb_web.sh | tail -1; cd ~/w/ktx; for x in "C farbe" "N normal" "O orm"; do set -- $x; node ktx.mjs ../ktxx/$1.raw 2048 $2 ../ktxx/$1.ktx2 ../ktxx/$1.dec | grep "MB file"; done
export OHNELEUCHTEN=1 FIGUR=HU_Crossbow; cd ../nm; node spiel.mjs ../ab1/web1/Crossbow.glb x ../xb/ak.glb ../ktxx; ../v/bin/python - <<'P'
from PIL import Image
Image.open('/root/w/ab1/T_Crossbow_C.png').convert('RGBA').save('/root/w/ab1/C4.webp',quality=92,alpha_quality=95,exact=True,method=4)
P
node spiel.mjs ../ab1/web0/Crossbow.glb ../ab1/C4.webp ../xb/v.glb; cd ..; export FW=/root/w/nm
for x in a:HU_Crossbow ak:HU_Crossbow_ktx2; do i=${x%%:*}; o=${x##*:}; node bew2/skripte/write.mjs xb/$i.glb xb/$i-b.glb bank/xbow2.json; node pp/werkzeug/stufen-bauen.mjs xb/$i-b.glb xb/$o.glb; done
node bew2/skripte/write.mjs xb/v.glb xb/HU_Crossbow_full.glb bank/xbow2.json; ls -la xb
