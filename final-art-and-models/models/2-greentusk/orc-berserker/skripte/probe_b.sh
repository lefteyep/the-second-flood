# probe_b.sh FIGDIR : textures finished, level 0, all levels, packed
cd /root/w/o; python3 haarton_b.py /root/w/$1; GLOW=1 OUTD=/root/w/$1 RIG=game_bers python3 orcglb_b.py OrcBerserker /root/w/m1/r0_$1.glb 2048 0 | tail -1 | cut -c1-200
for v in fein leicht; do mkdir -p /root/w/$1-$v; (cd /root/w/q5; [ $v = leicht ] && L=46000,20000,8000 || L=92000,46000,20000,8000; OHNE0=1 node /mnt/project-files/footmen/modelle/methode/stufen.mjs /root/w/m1/r0_$1.glb /root/w/$1-$v/roh.glb $L 3000) & done; wait; ls -la /root/w/$1-*/
