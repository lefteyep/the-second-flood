. ~/w/sh/run.sh; cd ~/w/sh; (V=1.2 N=1 python3 shezra.py shawl && V=1.2 N=1 python3 shezra.py chains) && python3 malt_s.py >/tmp/p/m.log 2>&1 && python3 ~/w/projektion.py shezra ~/w/painted_s.pkl ~/w/gemalt_s.pkl >/tmp/p/ps.log 2>&1 || exit 1
echo painted; rm -f ~/w/outs/T_Shezra_C0.png ~/w/outs/T_Shezra_C1.png
[ -n "$HALT" ] && exit; cd ~/g; cp ~/w/sh/game_shezra.py .; export PYTHONPATH=/root/g:$PYTHONPATH; PKL=/root/w/gemalt_s.pkl TRIS=720000 python3 game_shezra.py > ~/w/sh/exp6.log 2>&1; echo exported
