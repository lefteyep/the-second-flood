cd ~/w; . sh/run.sh; export PYTHONPATH=/root/g:/root/w:$PYTHONPATH
python3 farbton.py outs Shezra gemalt_s.pkl & (. um/run.sh; python3 farbton.py outu Urmok gemalt_u.pkl) & wait
bash ~/w/sh/satz_s.sh 2>&1 | grep -E "KB$"; bash ~/w/um/satz_u.sh 2>&1 | grep -E "KB$"
