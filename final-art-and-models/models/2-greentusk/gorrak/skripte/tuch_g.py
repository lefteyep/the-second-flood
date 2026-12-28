"""tuch_g.py : cloth of the baked texture for the game's team mixing (mix(c, c*team*1.32, mask)): clean cloth needs a mask near 1, dirt is dark brown with less mask"""
import numpy as np; from PIL import Image; Image.MAX_IMAGE_PIXELS=None
a=np.asarray(Image.open('/root/w/T_C_roh.png').convert('RGBA')).copy(); m=a[...,3]/255.; lin=(np.arange(256)/255.)**2.2
k=(m>.15)&(m<.90); di=np.clip((.86-m[k])/.42,0,1); rgb=lin[a[...,:3][k]]; y=rgb[:,0]/(1-.58*di); y=np.clip(y*1.02,0,.6); med=np.median(y); y=med*(y/med)**1.25
new=y[:,None]*(np.array([1,.98,.95])*(1-di[:,None])+np.array([.40,.29,.20])*di[:,None]); t=np.clip((m[k]-.15)/.2,0,1); print('cloth',k.mean(),med,np.median(di))
new=rgb*(1-t[:,None])+new*t[:,None]; a[...,:3][k]=(np.clip(new,0,1)**(1/2.2)*255+.5).astype('u1'); a[...,3][k]=((m[k]*(1-t)+(1.-.32*di)*t)*255+.5).astype('u1')
Image.merge('RGBA',[Image.fromarray(a[...,i]) for i in range(4)]).save('/root/w/outf/T_Gorrak_C.png',compress_level=1)
