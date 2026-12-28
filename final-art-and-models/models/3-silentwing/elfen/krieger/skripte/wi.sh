cd ~/w/kr; /tmp/bv/bin/python widder.py 2>&1 | grep -v "WARN\|Griff\|rumpfpunkt\|^$" | tail -${1:-6}
