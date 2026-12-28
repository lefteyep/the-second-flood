"""python hcmp.py fig q : head beside the painting"""
import sys,subprocess
from PIL import Image
n,q=sys.argv[1:3]; pic,cx,top=dict(tam=('n_tamrin',266,97),orv=('n_orvell',281,95))[n]; on=dict(tam='head,hood,collar',orv='head,collars,wings,belts')[n]
o=subprocess.run(['python3','tv.py',n,q,'hf,hq,hs','only='+on],capture_output=True,text=True,env={**__import__('os').environ,'S':'20','SPP':'12'}); print([l for l in (o.stdout+o.stderr).splitlines() if 'made' in l or 'Error' in l])
k=20*.1223; W,H=42*20,46*20; I=Image.open(pic+'.png').convert('RGB'); x0=cx-W/2/k; y0=top-(178+23-195)/.1223; L=[I.crop((round(x0),round(y0),round(x0+W/k),round(y0+H/k))).resize((W,H),3)]
for v in('hf','hq','hs'): c=Image.open(f'o_{v}.png').convert('RGBA'); g=Image.new('RGBA',c.size,(118,118,118,255)); g.alpha_composite(c); L.append(g.convert('RGB'))
m=Image.new('RGB',(sum(i.width for i in L),H)); x=0
for i in L: m.paste(i,(x,0)); x+=i.width
m.save('v.png')
