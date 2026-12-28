"""python bflat.py out.png [parts..] : berserker beside his sheet, front, side, back"""
import sys,bers; from flat import *
from scipy.ndimage import binary_fill_holes,binary_opening,label
def three(P,flat=False): s,c=scene(P,flat); return [shot(s,c,(1,0,0),(0,0,800-435),520,750),shot(s,c,(0,1,0),(800-742,0,800-435),485,750),shot(s,c,(-1,0,0),(0,0,800-435),520,750)]
REF=[(8,60,528,810),(500,60,985,810),(955,60,1475,810)]
def board(v,out):
    sh=Image.open('/mnt/project-files/footmen/bilder/v3/orcs-berserker-v4-modellblatt.png').convert('RGB'); im=Image.new('RGB',(1525,1500),(118,)*3); x=0
    for i,(a,b) in enumerate(zip(v,[sh.crop(r) for r in REF])):
        im.paste(a,(x,0),a); im.paste(b,(x,750)); x+=a.width; m=np.asarray(a)[...,3]>127; q=np.asarray(b).astype(int); g=binary_opening(np.abs(q-np.median(q[:8].reshape(-1,3),0)).max(2)>14); l,n=label(g); k=np.bincount(l.ravel()); k[0]=0; g=binary_fill_holes(l==k.argmax()); best=max(((np.roll(m,d,1)&g).sum()/(np.roll(m,d,1)|g).sum(),d) for d in range(-16,17,2)); print('overlap',best)
    im.save(out)
if __name__=='__main__': board(three(bers.load(sys.argv[2:] or [k for k in bers.GROUPS if k!='waffen'])),sys.argv[1])
