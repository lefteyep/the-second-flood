# selka_web.sh [Spielordner, Standard ~/s15] : Selka nach spiel_kopf.py: Farben, Kopf, 27 Gelenke, Browserdatei mit Bewegungen und Stufen
set -eo pipefail
G=${1:-~/s15}; M=/mnt/project-files/footmen/modelle; cd ~/un; . v/bin/activate; mkdir -p ~/un27/web ~/un27/Mourner /tmp/roh
if [ -z "$NURNETZ" ]; then python skripte/blattfarbe_Mourner.py | tail -2; fi
python skripte/kopf_einbau.py; python skripte/tuchrand_Mourner.py; python skripte/glut_Mourner.py
python $M/bewegungen/untote/skripte/sleeves.py spiel/mitkopf/Mourner.fig ~/un27/Mourner.fig; cp spiel/Mourner.txt spiel/mitkopf/T_Mourner_*.png ~/un27/; ln -sf ../Mourner.txt ../T_Mourner_{C,O,N}.png ~/un27/Mourner/
FIG_OUT=~/un27 WEB=web python skripte/fig2glb.py Mourner 0 1024 | tail -1; cd $G; rm -rf /tmp/figs/undead/tex/T_Mourner_*; cp $M/untote/skripte/browser/import_figs.py tools/blender/; python tools/blender/import_figs.py undead Mourner --src ~/un27/web --out /tmp/roh | tail -1
BANK=${BANK:-$M/bewegungen/untote/fertig/Mourner.json} node $M/bewegungen/fusssoldat/skripte/einbau.mjs $G /tmp/roh/HE_Mourner.glb /tmp/roh/bewegt.glb
node $M/methode/stufen.mjs /tmp/roh/bewegt.glb $G/game/assets/units/HE_Mourner.glb 90000,60000,36000,20000,11000 4000; cp /tmp/roh/bewegt.json $G/game/assets/units/HE_Mourner.json; ls -la $G/game/assets/units/HE_Mourner.*
