"""python vgl_spiel.py nah.png out.jpg : painting | 3D model (two views from vergleich_g.jpg) above the picture from the game"""
import sys; from PIL import Image,ImageDraw,ImageFont
f=ImageFont.load_default(26); V=Image.open('/root/r/out/vergleich_g.jpg'); G=Image.open(sys.argv[1]).convert('RGB').resize((V.width,int(V.width*9/16))); S=Image.new('RGB',(V.width,V.height+G.height+44),(24,24,24)); S.paste(V,(0,0)); S.paste(G,(0,V.height+40)); ImageDraw.Draw(S).text((8,V.height+4),'3D model in the game (blue team)',font=f,fill='white'); S.save(sys.argv[2],quality=88)
