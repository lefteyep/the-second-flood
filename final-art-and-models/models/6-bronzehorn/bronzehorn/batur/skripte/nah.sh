cd ~/w; SPP=${SPP:-16} python3 sichtb.py batur /tmp/$1.png "$2" $3 >/dev/null 2>&1; python3 -c "
from PIL import Image
Image.open('/tmp/$1.png').save('/tmp/$1.jpg')"
