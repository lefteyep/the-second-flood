# ship.sh <dir> <Name> <bank> <out> [full]: battle file with 7 levels (WebP and KTX2) and the full model; textures C O N of <dir> are ready
set -e; d=$1; n=$2; b=$3; U=HU_$n; O=/root/w/$4; T=/root/w/k_$n; mkdir -p $O $T; cd ~/w/p2; FIG_OUT=/root/w/$d WEB=web1 ../v/bin/python fig2glb.py $n 1 2048 | tail -1 & (cd ~/w/p2; FIG_OUT=/root/w/$d WEB=web0 ../v/bin/python fig2glb.py $n 0 4096 | tail -1) & wait
cd ~/w; v/bin/python - $d $n $T <<'P'
import sys; from PIL import Image; d,n,T=sys.argv[1:]
for k in 'OCN':
    im=Image.open(f'/root/w/{d}/T_{n}_{k}.png').convert('RGBA')
    if k=='C': im.save(f'/root/w/{d}/C4.webp',quality=92,alpha_quality=95,exact=True,method=3)
    im=Image.merge('RGBA',[c.resize((2048,2048),Image.BOX) for c in im.split()]); open(f'{T}/{k}.raw','wb').write(im.tobytes())
    if k=='C': im.save(f'/root/w/{d}/C.webp',quality=90,alpha_quality=95,exact=True,method=5)
P
cd ktx; for x in "C farbe" "N normal" "O orm"; do set -- $x; node ktx.mjs $T/$1.raw 2048 $2 $T/$1.ktx2 $T/$1.dec | grep "MB file"; done
export OHNELEUCHTEN=1 FIGUR=$U; cd ../nm; node spiel.mjs ../$d/web1/$n.glb ../$d/C.webp $T/a.glb; node spiel.mjs ../$d/web1/$n.glb x $T/ak.glb $T; node spiel.mjs ../$d/web0/$n.glb ../$d/C4.webp $T/v.glb; cd ..; export FW=/root/w/nm
for x in a:$U ak:${U}_ktx2; do i=${x%%:*}; o=${x##*:}; node bew2/skripte/write.mjs $T/$i.glb $T/$i-b.glb bank/$b.json; node pp/werkzeug/stufen-bauen.mjs $T/$i-b.glb $O/$o.glb; done
node bew2/skripte/write.mjs $T/v.glb $O/${U}_full.glb bank/$b.json; ls -la $O; echo SHIP OK
