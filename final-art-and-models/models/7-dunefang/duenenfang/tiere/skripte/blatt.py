import sys; from PIL import Image
n=sys.argv[1]; o=Image.new('RGB',(2000,1700),(128,)*3)
for k,p in (('side',(0,0)),('front',(1300,0)),('game',(0,850)),('head',(1000,850))): a=Image.open(f'/root/w/t/{n}_{k}.png'); o.paste(a,p,a)
o.save(f'/root/w/t/{n}.jpg')
