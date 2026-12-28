#!/bin/bash
# fertig.sh Name data.npz game_module out_base bank.json|- "levels" : baked figure -> painted fur, soft lock normals, light levels, movements
set -e; cd /root/dune; N=$1; for k in C O N; do [ out/$N.fig -nt out/T_${N}_${k}_roh.png ] && cp out/T_${N}_$k.png out/T_${N}_${k}_roh.png; done
if [ -n "$MAL" ]; then      # MAL=folder : keep the paint that uebermalen_zurueck.py laid on (<folder>/<base>/back), don't paint over it
  case $N in DunefangWarrior) python3 rippen.py;; TuskThrower|SaltCaller) python3 kopfform.py $N $3;; esac; cp $MAL/$4/back/T_${N}_C.png out/T_${N}_C.png; python3 tuchhell.py $N; python3 feinmal.py $N $3
else
python3 fellfarbe.py $N $2 $HELL
python3 alter.py $N $2
python3 gesicht.py $N $2 $3
case $N in DunefangWarrior|TuskThrower|SaltCaller) python3 kopfform.py $N $3;; esac
fi
python3 zotteln.py $N $2 $3
export GAME=$3; (python3 glb.py $N glb/$4_4k.glb 4096 0 | cut -c1-160) & (python3 glb.py $N glb/$4_2k.glb 2048 0 | cut -c1-160) & wait
export FW=/root/njs; cd /root/njs; W=/mnt/project-files/footmen/modelle/bewegungen/yrsa/skripte/write.mjs
OHNE0=1 node stufen.mjs /root/dune/glb/$4_2k.glb /root/dune/glb/$4_set.glb $6 3000; [ "$5" = - ] && exit 0
node $W /root/dune/glb/$4_set.glb /root/dune/glb/$4.glb $5 & node $W /root/dune/glb/$4_4k.glb /root/dune/glb/$4_voll.glb $5 & wait; ls -la /root/dune/glb/$4*
