. ~/w/um/run.sh; cd ~/w/um; V=1.2 N=1 python3 urmok.py kettle chains && V=1.2 N=1 python3 urmok.py chains && python3 malt_u.py > /tmp/p/mu.log 2>&1 && python3 ~/w/projektion.py urmok ~/w/painted_u.pkl ~/w/gemalt_u.pkl > /tmp/p/pu.log 2>&1 || exit 1
echo painted; [ -n "$HALT" ] && exit; rm -f ~/w/outu/T_Urmok_C0.png ~/w/outu/T_Urmok_C1.png; while pgrep -f "game_shezra.py|bild.py|nah_s.py" >/dev/null; do sleep 3; done
cd ~/g; cp ~/w/um/game_u.py .; export PYTHONPATH=/root/g:$PYTHONPATH; PKL=/root/w/gemalt_u.pkl TRIS=760000 python3 game_u.py > ~/w/um/exp4.log 2>&1; echo exported
