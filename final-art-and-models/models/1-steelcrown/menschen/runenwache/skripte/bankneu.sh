# bankneu.sh <Name> <bank> <out> : only new movements, textures and meshes stay
set -e; n=$1; b=$2; U=HU_$n; O=/root/w/$3; T=/root/w/k_$n; cd ~/w; export FW=/root/w/nm
for x in a:$U ak:${U}_ktx2; do i=${x%%:*}; o=${x##*:}; node bew2/skripte/write.mjs $T/$i.glb $T/$i-b.glb bank/$b.json; node pp/werkzeug/stufen-bauen.mjs $T/$i-b.glb $O/$o.glb; done >/dev/null
node bew2/skripte/write.mjs $T/v.glb $O/${U}_full.glb bank/$b.json; echo BANK OK
