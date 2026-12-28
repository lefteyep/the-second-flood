# painted crab rider: export (rbau.py, out/Reiter.fig) -> full model + game file
cd /root/r; python3 - <<'P'
import os,sys,rbau,kit
os.environ['RIG']='rbau'
import paket_r as k
k.tun('spiel/r1.glb',2048,[0]); k.tun('spiel/TS_CrabRider_voll.glb',4096,[0])
P
cd /root/w/q28; OHNE0=1 node /mnt/project-files/footmen/modelle/methode/stufen.mjs /root/r/spiel/r1.glb /root/r/spiel/roh.glb 96000,49000,30000,21500 4100
cp /root/r/spiel/roh.glb /root/r/spiel/TS_CrabRider.glb; node tools/blender/kit/pack.mjs /root/r/spiel/TS_CrabRider.glb; cp /root/r/spiel/r1.json /root/r/spiel/TS_CrabRider.json; ls -la /root/r/spiel
