"""python schau.py blatt out.jpg | nah out.jpg d/cen/w ...  (G=groups, PKL=file)"""
import sys,os,pickle; from flat import *; import oger as G
P=pickle.load(open(os.environ['PKL'],'rb')) if 'PKL' in os.environ else G.load(os.environ['G'].split(',') if 'G' in os.environ else None)
if sys.argv[1]=='blatt': P=[p for p in P if not str(p.bone).startswith('item')]
s,c=scene(P); z=838-460
if sys.argv[1]=='blatt':
    v=[shot(s,c,(1,0,0),(0,0,z),580,780),shot(s,c,(0,1,0),(800-785,0,z),430,780),shot(s,c,(-1,0,0),(0,0,z),580,780),shot(s,c,(1,.8,.45),(0,0,z),580,780)]
    sh=G.SH; ref=[sh.crop((1,70,581,850)),sh.crop((570,70,1000,850)),sh.crop((992,70,1500,850))]; im=Image.new('RGB',(2170,1560),(118,)*3); x=0
    for i,a in enumerate(v): im.paste(a,(x,0),a); i<3 and im.paste(ref[i],(x,780)); x+=a.width
    from scipy.ndimage import binary_fill_holes,label
    D=[]
    for a,b in zip(v[:2],ref[:2]):
        m=np.asarray(a)[...,3]>127; q=np.asarray(b).astype(int); g=(np.abs(q-128).max(2)>16); l,n=label(g); cc=np.bincount(l.ravel()); cc[0]=0; g=binary_fill_holes(l==cc.argmax()); print('overlap',round((m&g).sum()/(m|g).sum(),3)); D.append(np.dstack([m*255,g*255,(m&g)*120]).astype(np.uint8))
    Image.fromarray(np.concatenate(D,1)).save('/root/o/sil.png')
else:
    f=lambda t:[float(x) for x in t.split(',')]; L=[]; n=int(os.environ.get('N_','900'))
    for q in sys.argv[3:]: d,cen,w=q.split('/'); w=float(w); L.append(shot(s,c,f(d),f(cen),w,w,n/w))
    im=Image.new('RGB',(n*len(L),n),(118,)*3); [im.paste(a,(n*i,0),a) for i,a in enumerate(L)]
im.save(sys.argv[2],quality=90)
