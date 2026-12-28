# b.sh name views : renders each view list in its own process
python3 -c "
import rauk,sicht,sys
P=rauk.load('${4}'.split(',') if '${4}' else None); print(sum(len(p.f)*(p.f.shape[1]-2) for p in P)); sicht.board(P,'$2'.split(','),'/root/w/$1.jpg',float('${3:-1.3}'))" 2>&1 | grep -E "^[0-9]|Err|line"
