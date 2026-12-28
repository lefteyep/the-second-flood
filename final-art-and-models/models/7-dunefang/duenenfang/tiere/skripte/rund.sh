cd /root/w/t; n=$1; shift; rm -f $n.done; python3 tier.py $n $@ > r_$n.log 2>&1; touch $n.done
