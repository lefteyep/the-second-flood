. ./run.sh; export PKL=/root/w/painted_s.pkl
(python3 bild.py t.jpg 2>&1|grep Error) & (KOPF=1 python3 bild.py k.jpg 2>&1 | grep Error) & wait
python3 -c "
from PIL import Image
a=Image.open('t.jpg'); b=Image.open('k.jpg').resize((1680,584)); o=Image.new('RGB',(1680,1404)); o.paste(a,(0,0)); o.paste(b,(0,820)); o.save('tk.jpg')"
