# Spielfassung Widder ganz: bauen, einlesen, Stufen, ins Testspiel
timeout 200 bash ~/w/kr/spiel.sh widder RootRam nein | grep -i "Dreiecke\|error"; cd ~/w/eug
node /tmp/st/stufen.mjs game/assets/units/EL_RootRam.glb /tmp/elf/aus_RootRam/s.glb 46000,20000,8000 3000 > /tmp/st/wi.log 2>&1; tail -4 /tmp/st/wi.log
python3 - <<'P'
import json,os,shutil
z=json.loads([l for l in open('/tmp/st/wi.log') if l.startswith('[[')][-1]); p='/tmp/elf/aus_RootRam/EL_RootRam.json'; j=json.load(open(p)); j['tris']=[q[0] for q in z]; j['verts']=[j['verts'][0]]+[q[2] for q in z[1:]]; json.dump(j,open(p,'w'),indent=1)
U=os.path.expanduser('~/w/q16/game/assets/units/'); shutil.copy(p,U); shutil.copy('/tmp/elf/aus_RootRam/s.glb',U+'EL_RootRam.glb'); print(j['clips'],j['tris'])
P
