"""Farbe aus dem Blatt: Masken je Werkstoff und Ansichten fuer blau.project"""
import sys,numpy as np,os
import prist as Z; from ek import *
from scipy.ndimage import binary_dilation,binary_erosion
TEAM=A(.004,.09,.065)
def masks(raw,fg,bl,box):
    R,G_,B=raw[...,0],raw[...,1],raw[...,2]; gr=fg&(G_>R*1.22)&(G_>B*1.02)&(B>R*.9); mx,mn=raw.max(2),raw.min(2); sat=(mx-mn)/np.maximum(mx,1e-3)
    face=box(204,241,152,212)|box(526,549,150,222); face&=fg; hand=(box(62,102,300,350)|box(355,416,452,502)|box(495,562,452,502)|box(455,494,318,360)|box(733,792,455,500)|box(1044,1086,312,355))&fg&(R>.42)&(R>B*1.22)&~gr
    slab=(box(125,180,138,262)|box(184,246,66,142)|box(252,330,12,262)|box(585,700,12,330)|box(820,894,12,300)|box(900,966,66,150)|box(972,1022,138,296))&fg&~gr
    platte=box(188,266,266,366)&fg&~gr&(mx>.30)
    hair=(box(160,290,136,385)|box(536,665,136,395)|box(895,982,150,380))&fg&~gr&~face&~slab&(sat<.24)
    leder=fg&~gr&(box(158,290,368,440)|box(860,1012,290,430)|box(610,692,300,400))&(R<.42)&(sat>.12)
    schale=(box(24,136,34,142)|box(414,522,46,150)|box(1014,1122,36,146))&fg&(R>B*1.02)
    stiefel=fg&~gr&(box(130,192,846,914)|box(248,320,846,914)|box(500,614,846,914)|box(846,905,846,914)|box(955,1016,846,914))
    stab=(box(66,104,150,914)|box(462,492,150,914)|box(1042,1080,150,914))&fg&~gr
    return dict(gruen=gr,haut=face,hand=hand,fels=slab,platte=platte,haar=hair,leder=leder,schale=schale,stiefel=stiefel,stab=stab,alles=fg)
KL=dict(robe='gruen',rock='gruen',kragen='gruen',aermel='gruen',gesicht='haut',hand='hand',haut='hand',fels='fels',platte='platte',haar='haar',gurt='leder',auster='schale',stiefel='stiefel',stab='stab')
SKIP=('auge','iris','wasser','tang','seil','franse','seepocke','niete','schnalle','muschel','bein','band','schulter')
