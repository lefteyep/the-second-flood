# mach.sh : battle file, entrance file and test game in one go (about 60 s)
cd /root/w; G=/root/st29/game/assets/units
python3 spiel.py batur_spiel glb /tmp/b.glb 2048 2>&1 | grep "level 0"; python3 spiel.py batur_spiel szene /tmp/bs.glb 1024 2>&1 | grep "level 0"
python3 verdeckt.py /tmp/b.glb /tmp/hid.bin; cd /root/spieltest; HID=/tmp/hid.bin node /root/w/stufen.mjs /tmp/b.glb /tmp/fertig_HE_Batur.glb 64000,32000,14000,7000 3000 | tail -n 1
node tools/voelker.mjs /tmp/fertig_HE_Batur.glb $G/HE_Batur.glb | tail -n 1
STRAEHNE=.8 SPIEL=/root/spieltest node /root/w/voll-bau-s.mjs /tmp/bs.glb /tmp/fertig_HE_Batur.glb $G/voll/HE_Batur.glb --hoechstens ${1:-155000} | tail -n 4
