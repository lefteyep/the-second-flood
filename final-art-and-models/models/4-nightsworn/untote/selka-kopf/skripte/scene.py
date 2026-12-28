from hl import *; from eyes import *; from view import pose_cam
def img(nt,path,data=False): n=nt.nodes.new('ShaderNodeTexImage'); n.image=bpy.data.images.load(os.path.abspath(path)); n.image.colorspace_settings.name='Non-Color' if data else 'sRGB'; return n
def skinmat(name,tag,sss=.16,uvx=0,nstr=1.0,rad=(1,.32,.16)):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; p=nt.nodes['Principled BSDF']; c=img(nt,f'T_{tag}_C.png'); nt.links.new(c.outputs[0],p.inputs['Base Color']); r=img(nt,f'T_{tag}_ORM.png',True); s=nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(r.outputs[0],s.inputs[0]); nt.links.new(s.outputs[1],p.inputs['Roughness']); n=img(nt,f'T_{tag}_N.png',True); k=nt.nodes.new('ShaderNodeNormalMap'); k.inputs[0].default_value=nstr; nt.links.new(n.outputs[0],k.inputs[1]); nt.links.new(k.outputs[0],p.inputs['Normal'])
    p.inputs['Subsurface Weight'].default_value=1; p.inputs['Subsurface Radius'].default_value=rad; p.inputs['Subsurface Scale'].default_value=sss; p.inputs['Specular IOR Level'].default_value=.4; return m
def texmat(name,path,rough=.5,coat=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; p=nt.nodes['Principled BSDF']; c=img(nt,path); nt.links.new(c.outputs[0],p.inputs['Base Color']); p.inputs['Roughness'].default_value=rough; p.inputs['Coat Weight'].default_value=coat; p.inputs['Coat Roughness'].default_value=.03; return m
def bilinear(img_,uv): H,W_=img_.shape[:2]; return np.concatenate([cv2.remap(img_,(a[:,0]*W_-.5).astype(np.float32).reshape(-1,1),((1-a[:,1])*H-.5).astype(np.float32).reshape(-1,1),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)[:,0] for a in np.array_split(uv,len(uv)//30000+1)])
def displaced(name,tags,levels=2,zcut=None):
    s=np.load(f'{name}_sub{levels}.npz'); v=s['v'].copy(); add=np.zeros(len(v)); cnt=np.zeros(len(v))
    for t,tag in enumerate(tags):
        if tag is None: continue
        k=s['mi']==t; h=bilinear(np.load(f'{tag}_H.npz')['low'].astype(np.float32),s['uv'][k].reshape(-1,2)-[t,0]); np.add.at(add,s['F'][k].ravel(),h); np.add.at(cnt,s['F'][k].ravel(),1)
    v+=s['n']*(add/np.maximum(cnt,1))[:,None]; return dict(v=v,n=s['n'],F=s['F'],uv=s['uv'],mi=s['mi'])
def head(name,tags,gaze=(0,0),sss=.15,eye='T_EyeYrsa.png',browcol=(.045,.018,.010),levels=2,brow_kw={},lash_scale=1.,lash=True):
    S=displaced(name,tags,levels); uv=S['uv'].copy(); uv[S['mi']==1,:,0]-=1; mats=[skinmat('skin'+str(i),t or tags[0],sss) for i,t in enumerate(tags)]
    q=np.load(name+'_fit.npz'); c=np.load('corr.npz'); lm=b((q['v'][c['idx']]*c['w'][...,None]).sum(1)); o=mesh('skin',S['v'],S['F'],uv,mi=S['mi'],mats=mats); em=texmat('eye',eye,.35,1.)
    for i,(v,F,u,ce,r) in enumerate(eyes(name,gaze)): mesh('eye'+'LR'[i],v,F,u,em)
    hm=simple('browhair',browcol,.45)
    if lash: v,F=lashes(name,lm,scale=lash_scale); mesh('lash',v,F,mat=simple('lash',(.012,.006,.004),.5))
    brow_kw={k:(v(S) if k=='curves' else v) for k,v in brow_kw.items()}; v,F=brows(name,lm,S,**brow_kw); mesh('brow',v,F,mat=hm); return S,lm
