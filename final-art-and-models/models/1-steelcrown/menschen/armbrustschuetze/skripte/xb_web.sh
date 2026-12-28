# crossbowman: web versions after grade_arm.py  (textures C,O,N 2048; battle = webp + ktx2)
set -e; cd ~/w; mkdir -p xb ktxx; v/bin/python - <<'P'
from PIL import Image
for k in 'OCN':
    im=Image.open(f'/root/w/ab1/T_Crossbow_{k}.png').convert('RGBA'); im=Image.merge('RGBA',[c.resize((2048,2048),Image.BOX) for c in im.split()]); open(f'/root/w/ktxx/{k}.raw','wb').write(im.tobytes())
    if k=='C': im.save('/root/w/ab1/C.webp',quality=90,alpha_quality=95,exact=True,method=5)
P
export OHNELEUCHTEN=1 FIGUR=HU_Crossbow; cd nm; node spiel.mjs ../ab1/web1/Crossbow.glb ../ab1/C.webp ../xb/a.glb; cd ..; B=/mnt/project-files/footmen/modelle/bewegungen/armbrustschuetze; FW=/root/w/nm node bew2/skripte/write.mjs xb/a.glb xb/a-b.glb bank/xbow2.json; ls -la xb
