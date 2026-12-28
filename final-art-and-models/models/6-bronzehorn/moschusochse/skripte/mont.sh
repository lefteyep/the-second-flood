cd /root/w/out; python3 -c "
from PIL import Image; a=[Image.open(f'b_{n}.png').convert('RGB') for n in '$1']; o=Image.new('RGB',(860*2,800*((len(a)+1)//2))); [o.paste(x,(860*(i%2),800*(i//2))) for i,x in enumerate(a)]; o.save('b.jpg',quality=90)"
