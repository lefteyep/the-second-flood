# bau.sh tam|orv : game file from ex_<k>/ with its movements into the test game
cd /root/w; K=$1; [ $K = tam ] && N=HE_WarPriest B=tamrin J='{"height":2.0,"muzzle":[0.0,1.4,0.5],"doppelseitig":true}' || { N=HE_StormMage; B=orvell; J='{"height":2.0,"muzzle":[-0.4,2.0,0.4]}'; }
export FW=/root/q; python3 spaket.py $K /root/w/ex_$K /root/w/ex_$K/roh.glb 2048 || exit 1; echo $J > /root/w/ex_$K/roh2.json
node schatten.mjs /root/w/ex_$K/roh.glb /root/w/ex_$K/roh2.glb 3500 && BANK=/mnt/project-files/footmen/modelle/bewegungen/$B/$B.json node einbau.mjs /root/q /root/w/ex_$K/roh2.glb /root/w/ex_$K/$N.glb 2>&1 | tail -2
cp /root/w/ex_$K/$N.glb /root/w/ex_$K/$N.json /root/q22/game/assets/units/; ls -la /root/w/ex_$K/$N.glb
