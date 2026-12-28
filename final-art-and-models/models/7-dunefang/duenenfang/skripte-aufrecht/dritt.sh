cd /root/dune; while [ ! -f g3.done ]; do sleep 3; done; (time python3 game_werf.py) > g4.log 2>&1; touch g4.done
