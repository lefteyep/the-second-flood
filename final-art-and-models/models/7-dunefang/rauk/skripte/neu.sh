# neu.sh : rebuild all groups in parallel, then the fur
for k in "$@"; do python3 rauk.py $k 2>&1 | grep -v Warn | tail -3 & done; wait; python3 rauk.py fur | tail -3
