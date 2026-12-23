import sys; from PIL import Image
ims=[Image.open(f'/root/fw/shots/vfx/{i}.jpg') for i in sys.argv[2:]]; w,h=ims[0].size
o=Image.new('RGB',(w,h*len(ims))); [o.paste(m,(0,k*h)) for k,m in enumerate(ims)]; o.save(f'/root/fw/shots/vfx/{sys.argv[1]}.jpg',quality=90)
