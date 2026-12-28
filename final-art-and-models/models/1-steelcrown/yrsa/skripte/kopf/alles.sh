cd /home/claude/y/k5; [ "$1" = haut ] && /home/claude/v/bin/python haut.py 6 >haut.log 2>&1
/home/claude/v/bin/python ${BAU:-bau6}.py > bau.log 2>&1 || tail -5 bau.log | cut -c1-500
/home/claude/v/bin/python schau.py s5.jpg ${NPZ:-kopf6_0.npz} ${2:-0,1,2} 2>&1 | grep -i "error\|trace\|line "
