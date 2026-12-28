# lauf.sh <halb|rune> [clips]
export OMP_NUM_THREADS=1 FIG=$1; P=/root/w/v/bin/python; cd /root/w/bu/m; $P $1.py > log_$1 2>&1 || tail -3 log_$1; $P /mnt/project-files/footmen/modelle/bewegungen/werkzeug/untwist.py out/$1.json fig_$1.json out/$1u.json > logu_$1; grep -E " (idle|idle2|ready|ready2|ready3|walk|walk2|run|run2):" log_$1
