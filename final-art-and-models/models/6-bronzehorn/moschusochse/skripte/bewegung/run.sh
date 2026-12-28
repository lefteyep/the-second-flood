# run.sh : raw glb + movements -> private game copy
cd /root/w/g1; BANK=/root/w/mov/out/ox36.json node /root/w/mov/einbau.mjs /root/w/g1 /root/w/m/raw.glb /root/w/m/BH_Ox.glb 2>&1 | tail -2; cp /root/w/m/BH_Ox.glb /root/w/m/BH_Ox.json game/assets/units/; true
