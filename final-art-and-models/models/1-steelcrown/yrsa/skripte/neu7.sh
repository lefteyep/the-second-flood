cd /home/claude/y; P=/home/claude/v/bin/python; export BAU=bau7; bash k5/alles.sh x 0,1,2,3; tail -1 k5/bau.log | cut -c1-300
bash bau.sh f8 | grep -i "error\|^LOD"; $P blattpose.py b8.jpg f8/HE_Captain-roh.glb 2>&1 | grep -i "error"; $P tonbild.py ton8.jpg f8/HE_Captain-roh.glb 2>&1 | grep -i error; bash zeig9.sh z8;  $P verglbild.py
$P -c "
from PIL import Image
a=Image.open('z8/c.jpg'); a.crop((1290,240,1650,540)).resize((1080,900),3).save('z8/kopf.png')"
