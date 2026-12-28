# nach.sh : from the export to the files the current game loads (needs an unpacked game source in SPIEL)
SPIEL=${SPIEL:-/root/w/q29}; W=/root/w/ein; T=$SPIEL/tools; cd $SPIEL
cp $W/DU_Rauk.glb $W/HE_Rauk.glb
node $T/flicken.mjs $W/HE_Rauk.glb | tail -3; node $T/kleiner.mjs $W/HE_Rauk.glb | tail -2; node $T/fehlermm.mjs $W/HE_Rauk.glb | tail -5
python3 $T/farbe-nach.py $W/HE_Rauk.glb metall .6; python3 $T/farbe-nach.py $W/HE_Rauk.glb metallrau .9
SPIEL=$SPIEL node /mnt/project-files/footmen/szenen/skripte/voll-bau.mjs $W/DU_Rauk_voll_4096.glb $W/HE_Rauk.glb $W/HE_Rauk_voll.glb --hoechstens 360000 | tail -8
