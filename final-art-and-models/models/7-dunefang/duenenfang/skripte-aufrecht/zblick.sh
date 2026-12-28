# zblick.sh : lays the painted sheets in /tmp/z/<base> back and renders them beside the painting
cd /root/dune; for p in "$@"; do set -- $p; echo "== $2"; python3 uebermalen_zurueck.py $2 /tmp/z/$1 || exit 1; done
