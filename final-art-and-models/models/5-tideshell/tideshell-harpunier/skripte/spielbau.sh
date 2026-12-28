# sh spielbau.sh TEXTURE_AND_FIG_DIR WORKDIR GAME : grau.py output -> game file and full model (movements unchanged)
export OUTD=$1; M=$2; Q=$3; MO=/mnt/project-files/footmen/modelle; H=$(cd $(dirname $0); pwd); mkdir -p $M; cd $H
for a in "r1 2048" "voll 4096"; do set -- $a; python3 tideglb.py TI_Harpooner $M/$1.glb $2 0 2>&1 | tail -1 | cut -c1-200; done
cd $Q; OHNE0=1 node $MO/methode/stufen.mjs $M/r1.glb $M/roh.glb 96000,46000,20000,8000 3000 2>&1 | tail -1
cp $MO/tideshell-harpunier/skripte/bewegungen/harp.* $M/; rm -f $M/roh.json; BANK=$M/harp.json node $MO/bewegungen/fusssoldat/skripte/einbau.mjs $Q $M/roh.glb $M/TI_Harpooner.glb 2>&1 | tail -2
