# fertig.sh source.glb gamename folder filename levels : lighter levels, game copy, shared folder
S=$(realpath $1); cd /root/spieltest; B=${ZIEL:-/mnt/project-files/footmen/modelle/bronzehorn}; T=/tmp/fertig_$2.glb
python3 /root/w/verdeckt.py $S /tmp/hid_$2.bin && HID=/tmp/hid_$2.bin node /root/w/stufen.mjs $S $T $5 3000 | tail -n 1 && cp $T $B/$3/spiel/$4.glb
node tools/voelker.mjs $T game/assets/units/$2.glb | tail -n 1; [ -f game/assets/units/$2.json ] || node tools/voelker-meta.mjs game/assets/units/$2.glb | tail -n 1
