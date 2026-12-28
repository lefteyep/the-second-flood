# fertig.sh Fig HE_Name Hoehe : rohe Spieldatei + Bewegungen -> HE_Name.glb/.json, Szenenmodell
cd ~/w/s; export FW=/root/w/spiel/q28 A=/root/w/s/aus; F=$1; N=$2; echo "{\"height\":$3,\"muzzle\":[-0.2,1.5,0.7],\"doppelseitig\":true}" > $A/$N-2.json
node m/schatten.mjs $A/$N-roh.glb $A/$N-2.glb 3200 && BANK=/root/w/bew/out/$F.json node m/einbau.mjs $FW $A/$N-2.glb $A/$N.glb 2>&1 | tail -2
SPIEL=$FW node /mnt/project-files/footmen/szenen/skripte/voll-bau.mjs $A/$N-voll.glb $A/$N.glb ~/w/szene/$N.glb --hoechstens 360000 | tail -2
