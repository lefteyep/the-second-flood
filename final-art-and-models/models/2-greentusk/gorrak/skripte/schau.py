"""python schau.py blatt out.jpg | python schau.py nah out.jpg d/cen/w ... [G=groups]"""
import sys,os; from flat import *; import gorrak as G
P=__import__('pickle').load(open(os.environ['PKL'],'rb')) if 'PKL' in os.environ else G.load(os.environ['G'].split(',') if 'G' in os.environ else [k for k in G.GROUPS if True]); NM=os.environ.get('NUR'); P=[p for p in P if str(p.bone) in NM.split(',') or (p.name=='mane')] if NM else P; s,c=scene(P); z=850-440
if sys.argv[1]=='blatt':
    v=[shot(s,c,(1,0,0),(0,0,z),540,840),shot(s,c,(0,1,0),(790-735,0,z),470,840),shot(s,c,(-1,0,0),(0,0,z),540,840),shot(s,c,(1,-.8,.45),(0,0,z),540,840)]
    sh=Image.open('/mnt/project-files/footmen/bilder/v3/orcs-gorrak-v4-modellblatt.png').convert('RGB'); ref=[sh.crop((0,20,540,860)),sh.crop((500,20,970,860)),sh.crop((956,20,1496,860))]; im=Image.new('RGB',(2090,1680),(118,)*3); x=0
    for i,a in enumerate(v): im.paste(a,(x,0),a); i<3 and im.paste(ref[i],(x,840)); x+=a.width
else:
    f=lambda t:[float(x) for x in t.split(',')]; L=[]; n=900
    for q in sys.argv[3:]: d,cen,w=q.split('/'); w=float(w); L.append(shot(s,c,f(d),f(cen),w,w,n/w))
    im=Image.new('RGB',(n*len(L),n),(118,)*3); [im.paste(a,(n*i,0),a) for i,a in enumerate(L)]
im.save(sys.argv[2],quality=90)
