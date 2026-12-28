# out/Krabbe.fig -> Spieldatei und volles Modell (Spielordner mit tools/ und node_modules in G)
G=${G:-/root/w/q29}; K=/root/k/spiel; cd /root/k && python3 paket.py && cd $G && cp $K/TS_HarpoonCrab.glb $K/r1.glb
node tools/stufen.mjs $K/r1.glb $K/roh.glb 90000,50000,28000,15000 5000 | tail -1
node tools/ruhig.mjs $K/roh.glb $K/r2.glb; node tools/kleiner.mjs $K/r2.glb | tail -1; cp $K/r2.glb $K/TS_HarpoonCrab.glb; node tools/blender/kit/pack.mjs $K/TS_HarpoonCrab.glb | tail -1
node tools/ruhig.mjs $K/TS_HarpoonCrab_voll.glb $K/v2.glb; node tools/kleiner.mjs $K/v2.glb | tail -1; node tools/blender/kit/pack.mjs $K/v2.glb | tail -1; cp $K/v2.glb $K/TS_HarpoonCrab_voll.glb
