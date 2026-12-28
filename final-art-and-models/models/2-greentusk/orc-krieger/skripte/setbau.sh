# setbau.sh RAW.glb NAME : fine and light set with movements
for v in fein leicht; do mkdir -p /root/w/$2-$v; (cd /root/w/q5; [ $v = leicht ] && export OHNE0=1; node /root/w/o/stufen.mjs $1 /root/w/$2-$v/roh.glb 46000,20000,8000 3000) & done; wait
