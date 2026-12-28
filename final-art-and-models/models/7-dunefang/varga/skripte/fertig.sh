# full model + movements -> finished game file, scene file and full file in ~/v/aus :  bash fertig.sh [voll]
# source: aus/voll.npz + _C/_O/_N.npy from bau.py;  all levels share one picture layout, so the scene model can use the battle file's pictures
cd /root/v/s; A=/root/v/aus; export FW=/root/v/q; python3 kurz.py $A/${QUELLE:-voll} $A/vollk && python3 spiel.py $A/vollk $A/HE_Varga-roh.glb || exit 1
(cd $FW; OHNE0=1 node /root/v/s/stufen-neu.mjs $A/HE_Varga-roh.glb $A/HE_Varga-lod.glb 150000,90000,50000,27000,15000 3200 | tail -1)
(cd /root/v/anim; python3 untwist.py un/out/alle.json un/fig_varga.json un/out/varga_u.json)
echo "{\"height\":${HOCH:-2.2},\"doppelseitig\":true,\"unit\":\"HE_Varga\",\"groesse\":0.96}" > $A/HE_Varga-lod.json
export BANK=/root/v/anim/un/out/varga_u.json; node einbau.mjs $FW $A/HE_Varga-lod.glb $A/HE_Varga.glb 2>&1 | tail -1; cp $A/HE_Varga.glb $A/HE_Varga.json /root/v/q29/game/assets/units/; ls -la $A/HE_Varga.glb
mkdir -p $A/szene; SPIEL=$FW node /mnt/project-files/footmen/szenen/skripte/voll-bau.mjs $A/HE_Varga-roh.glb $A/HE_Varga.glb $A/szene/HE_Varga.glb --hoechstens 380000
[ "$1" = voll ] && { python3 spiel.py $A/vollk $A/voll4-roh.glb 4096; cp $A/HE_Varga-lod.json $A/voll4-roh.json; node einbau.mjs $FW $A/voll4-roh.glb $A/HE_Varga_voll_4096.glb 2>&1 | tail -1; }
ls -la $A/*.glb $A/szene
