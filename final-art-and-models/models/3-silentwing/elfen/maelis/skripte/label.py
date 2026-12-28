from PIL import Image, ImageDraw, ImageFont
a=Image.open('c.jpg').convert('RGB'); d=ImageDraw.Draw(a); f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',34)
h=a.height; top=915
d.text((24,16),'PAINTING',font=f,fill=(235,235,235)); d.text((24,h-52),'3D MODEL',font=f,fill=(235,235,235))
a.save('/mnt/project-files/footmen/modelle/elfen/maelis/bilder/stand-6-neben-blatt.jpg',quality=91); a.resize((a.width//3,a.height//3)).save('/tmp/l.jpg')
