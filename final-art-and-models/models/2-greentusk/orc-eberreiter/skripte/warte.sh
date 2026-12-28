cd /root/w/o; for i in $(seq 11); do [ -f $1.done ] && break; sleep 5; done; grep -a "triangles\|Error\|line\|rror:" $1.log | tail -5; ls $1.done 2>/dev/null
