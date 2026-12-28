# Spielfassung bauen, einlesen, im Spiel fotografieren: spiel.sh <skript> <Name> <spec.json>
cd ~/w/kr; set -e; S=${1:-krieger} N=${2:-BarkGuard} J=${3:-hof.json}
/tmp/bv/bin/python $S.py grob 2>&1 | grep Drei
FIG_OUT=$PWD/$N WEB=../web /tmp/bv/bin/python fig2glb.py $N 0 2048 2>&1 | tail -2
rm -rf /tmp/elf/aus_$N; cd ~/w/eug; /tmp/bv/bin/python tools/blender/import_figs.py elf $N --src ~/w/kr/web --out /tmp/elf/aus_$N 2>&1 | tail -5
ls -la /tmp/elf/aus_$N; cp /tmp/elf/aus_$N/* game/assets/units/
[ "$J" = nein ] && exit; cd ~/w/t; mkdir -p /tmp/elf/r5; node reihe.mjs ~/w/eug /tmp/elf/r5 1600 900 $J 2>&1 | tail -8
