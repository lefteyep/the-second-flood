# bau.sh <HE_Name> <bank.json> <height> <muzzle> : rohe Spieldatei -> fertige Spieldatei mit Bewegungen, ins Testspiel
cd ~/w/s; N=$1; export FW=/root/w/q13; echo "{\"height\":$3,\"muzzle\":$4}" > $PWD/aus/$N-2.json
node ../m/skripte/schatten.mjs $PWD/aus/$N-roh.glb $PWD/aus/$N-2.glb ${SCH:-3500} && BANK=$2 node ../m/skripte/einbau.mjs $FW $PWD/aus/$N-2.glb $PWD/aus/$N.glb 2>&1 | tail -3 && ls -la $PWD/aus/$N.glb && cp $PWD/aus/$N.glb $PWD/aus/$N.json $FW/game/assets/units/
