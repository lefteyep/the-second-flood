# runde.sh NAME views... : build and render, then /tmp/n.jpg
cd /root/w/o; rm -f $1.done; (python3 tier.py "$@" > $1.log 2>&1; touch $1.done) &
