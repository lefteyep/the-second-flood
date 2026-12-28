"""python3 s_schau.py alt|voll|0.. out res spp views"""
import sys; sys.path[:0]=['/root/w','/root/s2']; import os; os.chdir('/root/w'); from scene import *; from mathutils import Vector; os.chdir('/root/s2'); import numpy as np
lv,out,RS,SP,what=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),sys.argv[5].split(','); s=reset()
def um(v): v=np.asarray(v,float); return np.c_[v[:,1]-.0,-v[:,0],v[:,2]-2.33]*100      # x her left, y back, z up in cm
D=np.load('kopfteile.npz'); COL=dict(hals=(.42,.33,.22),halskern=(.35,.27,.18),kamm=(.035,.032,.03),kammreif=(.035,.032,.03),schaedel=(.45,.36,.25),kiefer=(.45,.36,.25),haut=(.2,.12,.07),kieferhaut=(.2,.12,.07),rachen=(.01,.008,.007),wachstraenen=(.75,.66,.48),haarkappe=(.1,.1,.1),locken=(.25,.25,.25),haarfein=(.3,.3,.3))
for k in COL:
    if lv!='alt' and k not in('hals','halskern','kamm','kammreif'): continue
    if lv=='nackt' : pass
    f=D[k+'_f']; mesh(k,um(D[k+'_v']),np.c_[f,-np.ones(len(f),int)],None,mat=simple(k,COL[k],.6))
if lv!='alt':
    h=np.load(f'aus/kopf_{lv}.npz'); MT={}
    def mat(t,sss=0,rough=None):
        m=bpy.data.materials.new(t); m.use_nodes=True; nt=m.node_tree; b_=nt.nodes['Principled BSDF']
        def tx(f,cs): t_=nt.nodes.new('ShaderNodeTexImage'); t_.image=bpy.data.images.load('/root/s2/aus/'+f); t_.image.colorspace_settings.name=cs; return t_
        nt.links.new(tx(f'T_{t}_C.png','sRGB').outputs[0],b_.inputs['Base Color']); sp=nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(tx(f'T_{t}_O.png','Non-Color').outputs[0],sp.inputs[0]); nt.links.new(sp.outputs[1],b_.inputs['Roughness']); nm=nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(tx(f'T_{t}_N.png','Non-Color').outputs[0],nm.inputs[1]); nt.links.new(nm.outputs[0],b_.inputs['Normal']); b_.inputs['Specular IOR Level'].default_value=.35; return m
    vm={}
    def vmat(n):
        m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; b_=nt.nodes['Principled BSDF']; a=nt.nodes.new('ShaderNodeVertexColor'); a.layer_name='col'; nt.links.new(a.outputs[0],b_.inputs['Base Color']); b_.inputs['Roughness'].default_value=.3 if 'wachs' in n else .62; b_.inputs['Specular IOR Level'].default_value=.4; return m
    for k in sorted({a[:-2] for a in h.files if a.endswith('_v')}):
        P,F,N=h[k+'_v'],h[k+'_f'],h[k+'_n']; U=h[k+'_uv'] if k+'_uv' in h.files else None; t='SelkaHaar' if k.startswith('haar') else 'SelkaKopf'; vc=k+'_c' in h.files
        if not vc and t not in MT: MT[t]=mat(t)
        mesh(k,um(P),np.c_[F,-np.ones(len(F),int)],None if U is None else np.concatenate([U[F],np.zeros((len(F),1,2))],1),mats=[vmat(k) if vc else MT[t]]); o=bpy.data.objects[k]
        if vc: a=o.data.color_attributes.new('col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[h[k+'_c'],np.ones(len(P))].astype(np.float32).ravel())
        o.data.normals_split_custom_set_from_vertices(np.c_[N[:,1],-N[:,0],N[:,2]])
s.view_settings.view_transform='Standard'; world((.2,.2,.205),1.0); area((-60,-85,60),(0,0,0),70,70000,(1,.95,.90)); area((75,-60,30),(0,0,0),70,45000,(.95,.96,1)); area((80,90,70),(0,0,0),60,45000); area((-70,90,50),(0,0,0),60,30000)
c=bpy.data.cameras.new('g'); o=bpy.data.objects.new('g',c); s.collection.objects.link(o); s.camera=o; c.lens_unit='FOV'; c.clip_end=1e4; c.angle=np.radians(6); s.render.resolution_x=s.render.resolution_y=RS; s.render.resolution_percentage=100; A=[];B=[]; sh=cv2.imread('M.png'); PX=3.4; sh=cv2.copyMakeBorder(sh,300,300,300,300,cv2.BORDER_REPLICATE)
VW=dict(v=((0,-1,0),(0,0,0),50,228),s=((1,0,0),(0,6,0),50,None),l=((-1,0,0),(0,6,0),50,580),h=((0,1,0),(0,0,0),50,1029),d=((.5,-.86,.35),(0,0,0),50,None),D=((-.5,-.86,.35),(0,0,0),50,None),g=((0,-.64,.77),(0,0,-5),62,None),n=((0,-1,.55),(0,-8,2),26,None),m=((.3,-1,-.1),(0,-10,-2),24,None))
for k in what:
    d,t,w,cx=VW[k]; d=Vector(d).normalized(); t=Vector(t); o.location=t+d*(w/2/np.tan(np.radians(3))); o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); render('t.png',SP); A.append(cv2.imread('t.png')[:,:,:3]); cy=905-233*PX; e=int(w*PX/2)
    if k in 'sl': cx=580; 
    if cx:
        x0=cx+(6*PX if k in'sl' else 0); C=sh[int(cy)-e+300:int(cy)+e+300,int(x0)-e+300:int(x0)+e+300]; C=C[:,::-1] if k=='l' and 0 else C; B.append(cv2.resize(C,(RS,RS),interpolation=cv2.INTER_CUBIC))
    else: B.append(np.full((RS,RS,3),90,np.uint8))
cv2.imwrite(out,np.vstack([np.hstack(B),np.hstack(A)]) if any(k in 'vslh' for k in what) else np.hstack(A),[1,91])
