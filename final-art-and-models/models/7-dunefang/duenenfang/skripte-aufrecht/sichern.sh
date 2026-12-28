# sichern.sh ordner base Spielname FigName : copies a finished figure into the project folder
Z=/mnt/project-files/footmen/modelle/duenenfang/$1; mkdir -p $Z/spiel $Z/voll $Z/texturen-4096 $Z/bild; cd /root/dune
[ -f glb/$2.glb ] && S=glb/$2.glb || S=glb/$2_set.glb; [ -f glb/$2_voll.glb ] && [ glb/$2_voll.glb -nt glb/$2_set.glb ] && G=glb/$2_voll.glb || G=glb/$2_4k.glb
cd /root/njs; node /root/njs/packen.mjs /root/dune/$S $Z/spiel/DF_$3.glb | cut -c1-120; rm -f $Z/voll/DF_$3_voll*.glb; node /root/njs/packen.mjs /root/dune/$G $Z/voll/DF_$3_voll_4096.glb | cut -c1-60; cd /root/dune; for k in C O N; do cp out/T_$4_$k.png $Z/texturen-4096/; done
mkdir -p /mnt/project-files/footmen/modelle/duenenfang/skripte-aufrecht; cp *.py *.sh /root/njs/*.mjs /mnt/project-files/footmen/modelle/duenenfang/skripte-aufrecht/; ls -la $Z/spiel $Z/voll | grep glb
