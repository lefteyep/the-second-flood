"""python zeig.py out.jpg [views=f,s,b,q] [parts,..|-] [cx,cz,width in px] : model beside the sheet at the same scale"""
import sys,importlib,os,bpy,numpy as np
mod=importlib.import_module(dict(werf='werfer',rufer='rufer',wolf='wolf').get(os.environ.get('FIG','hyaene'),os.environ.get('FIG','hyaene'))); from sd import *; import flat; from PIL import Image
SH=dict(werf='27-speerwerfer-real.png',rufer='26-salz-rufer-real.png',wolf='25-wolf-klinge-real.png',hyaene='24-hyaene-krieger-b.png',rauk='20-rauk-real-b.png',salz='23-salz-held-real-2.png')[FIG]; sh=Image.open('/mnt/project-files/footmen/bilder/v4/dune/paulo/entwuerfe/'+SH).convert('RGB')
BACK=dict(werf=1080,rufer=1040,wolf=1070,hyaene=1152,rauk=1127,salz=975)[FIG]
if __name__=='__main__':
    vs=(sys.argv[2] if len(sys.argv)>2 else 'f,s,b').split(','); parts=None if len(sys.argv)<4 or sys.argv[3]=='-' else sys.argv[3].split(','); P=mod.load(parts)
    cx,cr,w,h=[float(x) for x in sys.argv[4].split(',')] if len(sys.argv)>4 else (0,420,560,720); sc=float(os.environ.get('SC','1')); s,c=flat.scene(P,team=(.60,.255,.02)); s.cycles.samples=int(os.environ.get('SPP','12'))
    D=dict(f=(1,0,0),s=(0,1,0),b=(-1,0,0),r=(0,-1,0),q=(.8,.6,.12),t=(.62,.35,.72),o=(.3,.1,1),bq=(-.8,.5,.3),l=(.6,-.75,.15)); ims=[]
    cy={'f':0,'b':0}
    for v in vs:
        # cx = x offset along the view's right axis in px
        d=nrm(A(*D[v])); rgt=nrm(np.cross(A(0,0,1.),d)); cen=A(0,0,ZB-cr)+rgt*(cx if v not in 's' else cx-20); a=flat.shot(s,c,d,cen,w,h,sc); im=Image.new('RGB',(a.width,a.height*(2 if v in 'fsb' and not os.environ.get('NOREF') else 1)),(118,)*3); im.paste(a,(0,0),a)
        if v in 'fsb' and not os.environ.get('NOREF'):
            m={'f':CF+cx,'s':X0+cx-20,'b':BACK+cx}[v]; r=sh.crop((int(m-w/2),int(cr-h/2),int(m+w/2),int(cr+h/2))).resize(a.size,3); im.paste(r,(0,a.height))
            if w>500: q=np.asarray(sh.crop((int(m-w/2),int(cr-h/2),int(m+w/2),int(cr+h/2)))).astype(int); print(v)
        ims.append(im)
    H=max(i.height for i in ims); o=Image.new('RGB',(sum(i.width for i in ims),H),(118,)*3); x=0
    for i in ims: o.paste(i,(x,0)); x+=i.width
    o.save(sys.argv[1],quality=90); print(o.size)
