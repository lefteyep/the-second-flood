#!/bin/bash
# schlange.sh : full exports one after the other; names in schlange.txt
cd /root/dune
while read -r m < <(head -1 schlange.txt) && [ -n "$m" ]; do rm -f $m.done; python3 $m.py > $m.log 2>&1; touch $m.done; sed -i 1d schlange.txt; done
