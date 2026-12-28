cd /root/w/ox; python3 -c "
import pickle,ox,gear as ge
O=ox.build(1.); pickle.dump(O,open('/root/w/ox.pkl','wb'),4)" | tail -1
python3 glb.py /root/w/m/raw.glb 2048 game 2>&1 | grep -v Warn | tail -4; bash /root/w/run.sh
