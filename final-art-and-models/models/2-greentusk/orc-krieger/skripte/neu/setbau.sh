# setbau.sh RAW_LEVEL0.glb NAME : fine and light set, every level built straight from the full model
for v in fein leicht; do mkdir -p /root/w/$2-$v; (cd /root/w/q5; [ $v = leicht ] && L=46000,20000,8000 || L=92000,46000,20000,8000; OHNE0=1 node /root/w/o/stufen.mjs $1 /root/w/$2-$v/roh.glb $L 3000) & done; wait
