# bau.sh DIR "views" names : game file from DIR/Maelis.fig into the test game, photographed there
cd /root/m; D=$1; python3 mpaket.py $D $D/M-roh.glb 2048 || exit 1; echo '{"height":2.15,"doppelseitig":true,"muzzle":[-0.4,1.87,0.3],"stab":{"joint":20,"punkt":[-0.4052,0.982,0.667],"hand":{"joint":13,"clips":["attack3","cast","castw"]}}}' > $D/M-roh.json
node schatten.mjs $D/M-roh.glb $D/M-roh2.glb 3500 && mv $D/M-roh2.glb $D/M-roh.glb; BANK=/root/bew2/maelis.json node einbau.mjs ${Q:-/root/q29} $D/M-roh.glb $D/HE_MothSeer.glb 2>&1 | tail -1; cp $D/HE_MothSeer.glb $D/HE_MothSeer.json ${Q:-/root/q29}/game/assets/units/

