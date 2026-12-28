cd /home/claude/y; D=$1; for l in "0 ${2:-2048} _voll" "1 2048 _nah" "2 1024 _mittel" "3 512 _fern"; do set -- $l; FIG_OUT=$D WEB=glb SUF=$3 PYTHONPATH=/mnt/project-files/footmen/modelle/methode /home/claude/v/bin/python yfig2glb.py Yrsa $1 $2 | tail -1; done
/home/claude/v/bin/python -c "
from PIL import Image; import sys
Image.open('$D/T_Yrsa_C.png').split()[3].resize((2048,2048)).save('$D/glb/maske.png')"
