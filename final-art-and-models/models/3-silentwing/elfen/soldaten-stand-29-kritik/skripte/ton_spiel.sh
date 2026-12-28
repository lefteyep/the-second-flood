# ton_spiel.sh <Name>: Töne setzen, einlesen, Stufen, in den Teststand ~/w/q20
N=$1; cd ~/w/kr; /tmp/bv/bin/python toene.py $N || exit 1; FIG_OUT=$PWD/$N WEB=../web /tmp/bv/bin/python fig2glb.py $N 0 2048 2>&1 | grep -i error
rm -rf /tmp/elf/aus_$N; cd ~/w/eug; /tmp/bv/bin/python tools/blender/import_figs.py elf $N --src ~/w/kr/web --out /tmp/elf/aus_$N 2>&1 | grep -i "error\|KB"
node /tmp/st/stufen.mjs /tmp/elf/aus_$N/EL_$N.glb /tmp/elf/aus_$N/s.glb 46000,20000,8000 3000 > /tmp/st/$N.log 2>&1; tail -1 /tmp/st/$N.log
python3 - $N <<'P'
import json,os,shutil,sys
N=sys.argv[1]; z=json.loads([l for l in open(f'/tmp/st/{N}.log') if l.startswith('[[')][-1]); p=f'/tmp/elf/aus_{N}/EL_{N}.json'; j=json.load(open(p)); j['tris']=[q[0] for q in z]; j['verts']=[j['verts'][0]]+[q[2] for q in z[1:]]; json.dump(j,open(p,'w'),indent=1)
U=os.path.expanduser('~/w/q29/game/assets/units/'); alt=json.load(open(U+f'EL_{N}.json')); print(N,{k:(alt.get(k),j.get(k)) for k in set(alt)|set(j) if alt.get(k)!=j.get(k)}); shutil.copy(p,U); shutil.copy(f'/tmp/elf/aus_{N}/s.glb',U+f'EL_{N}.glb')
P
