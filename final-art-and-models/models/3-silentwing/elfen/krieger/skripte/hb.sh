#!/bin/bash
cd ~/w/kr; /tmp/bv/bin/python hirsch.py 2>&1 | grep -v WARN | tail -4; ./nebh.sh aus_hi Hirsch /tmp/ab/h1.jpg; ./nah.sh aus_hi Hirsch /tmp/ab/n1.jpg "a@-50,a@-140" 12 560
/tmp/bv/bin/python -c "
from PIL import Image
a=Image.open('/tmp/ab/n1.jpg'); W=a.width//2; h=a.height; a.crop((100,0,W-60,int(h*.62))).save('/tmp/ab/n1a.jpg'); a.crop((W+60,int(h*.08),2*W-60,int(h*.8))).save('/tmp/ab/n1c.jpg')"
