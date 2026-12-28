import sys,pickle; import flat; from flat import *; import werfer as W
P=W.load([k for k in W.GROUPS if k!='axe']); s,c=scene(P); z=829-460
v=[shot(s,c,(1,0,0),(0,0,z),470,800),shot(s,c,(0,1,0),(690-645,0,z),420,800),shot(s,c,(-1,0,0),(0,0,z),470,800),shot(s,c,(1,-.8,.45),(0,0,z),470,800)]
sh=Image.open('/mnt/project-files/footmen/bilder/v3/orcs-axtwerfer-v4-modellblatt.png').convert('RGB').resize((1672,941)); ref=[sh.crop((10,60,480,860)),sh.crop((435,60,855,860)),sh.crop((850,60,1320,860))]
im=Image.new('RGB',(1830,1600),(118,)*3); x=0
for i,a in enumerate(v): im.paste(a,(x,0),a); i<3 and im.paste(ref[i],(x,800)); x+=a.width
im.save(sys.argv[1])
