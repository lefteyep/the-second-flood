# bau.sh DIR : game file with movements from the finished levels in DIR, and into the local test game
cd /home/claude/y; D=$(realpath $1); S=/mnt/project-files/footmen/modelle/bewegungen/yrsa/skripte
/home/claude/v/bin/python paket.py $D $D/HE_Captain-roh.glb nah,nah,mittel,mittel,fern 0,1,1,2,2 2048 webp || exit 1; echo '{"height":1.85,"groesse":1.1,"muzzle":[0,1.35,0.5]}' > $D/HE_Captain-roh.json
node stufen_yrsa.mjs $D/HE_Captain-roh.glb $D/HE_Captain-roh.glb.tmp.glb && mv $D/HE_Captain-roh.glb.tmp.glb $D/HE_Captain-roh.glb
BANK=$S/out/yrsa.json node $S/einbau.mjs /home/claude/g7 $D/HE_Captain-roh.glb $D/HE_Captain.glb 2>&1 | tail -2; for g in g7 g9 g15; do cp $D/HE_Captain.glb $D/HE_Captain.json /home/claude/$g/game/assets/units/; done
