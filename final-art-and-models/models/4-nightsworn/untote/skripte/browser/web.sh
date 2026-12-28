# web.sh <Name> <Vorsilbe UN|HE>: .fig + Bilder -> .glb -> Spielfigur in s13, dann Bewegungen einbauen
set -e
cd ~/un; . v/bin/activate; n=$1; p=$2; mkdir -p spiel/web spiel/$n; ln -sf ../$n.txt ../T_${n}_{C,O,N}.png spiel/$n/
FIG_OUT=~/un/spiel WEB=web python skripte/fig2glb.py $n 0 1024; cd ~/s13; rm -rf /tmp/figs/undead/tex/T_${n}_*; python tools/blender/import_figs.py undead $n --src ~/un/spiel/web
A=game/assets/units/${p}_$n; F=/mnt/project-files/footmen/modelle/bewegungen/untote/fertig; mkdir -p /tmp/roh; cp $A.glb $A.json /tmp/roh/
b=$n; [ -f $F/${n}_26.json ] && b=${n}_26
[ -f $F/$b.json ] && BANK=$F/$b.json node /mnt/project-files/footmen/modelle/bewegungen/fusssoldat/skripte/einbau.mjs ~/s13 /tmp/roh/${p}_$n.glb ~/s13/$A.glb
# leichtere Stufen mit fehlerMm, immer zuletzt
if [ $p = HE ]; then L=90000,60000,36000,20000,11000; s=4000; else L=62000,40000,24000,14000,8000; s=3000; fi
mkdir -p /tmp/st; ${GEIST:+env GEIST=$GEIST GEISTTRI=1 GEISTSTUFE=0 FEUER=${FEUER:-}} node tools/stufen_geist.mjs $A.glb /tmp/st/${p}_$n.glb $L $s; cp /tmp/st/${p}_$n.glb $A.glb; python ~/stufen_json.py $A; ls -la $A.*
