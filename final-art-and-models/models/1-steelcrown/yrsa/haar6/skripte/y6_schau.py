"""look at the packed files exactly as they are: python3 y6_schau.py level[,level] [out]"""
import sys; from scene import *; from mathutils import Vector
OFF=np.array([0,1.698,.0075])
def lade(lv,dat='kopf6/kopf6'):
    r=np.load(f'{dat}_{lv}.npz'); s=reset(); m=bpy.data.materials.new('k'); m.use_nodes=True; nt=m.node_tree; bs=nt.nodes['Principled BSDF']; 
    def tx(f,cs): t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f'/root/w/kopf6/{f}'); t.image.colorspace_settings.name=cs; return t
    c=tx('T_Yrsa6_C.png','sRGB'); n=tx('T_Yrsa6_N.png','Non-Color'); o=tx('T_Yrsa6_O.png','Non-Color'); nt.links.new(c.outputs[0],bs.inputs['Base Color']); sp=nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(o.outputs[0],sp.inputs[0]); nt.links.new(sp.outputs[1],bs.inputs['Roughness']); nm=nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(n.outputs[0],nm.inputs[1]); nt.links.new(nm.outputs[0],bs.inputs['Normal'])
    bs.inputs['Subsurface Weight'].default_value=.12; bs.inputs['Subsurface Radius'].default_value=(1,.35,.2); bs.inputs['Subsurface Scale'].default_value=.4
    for a in('','e','l'):
        if a+'P' not in r: continue
        P=(r[a+'P']-OFF)*100; P=np.c_[P[:,0],-P[:,2],P[:,1]]; mesh('k'+a,P,np.c_[r[a+'F'],-np.ones(len(r[a+'F']),int)],np.concatenate([r[a+'UV'],np.zeros((len(r[a+'F']),1,2))],1),mats=[m])
    return s
if __name__=='__main__':
    sh=cv2.imread('/root/y/yrsa-koepfe-b.png'); R=[]
    for lv in sys.argv[1].split(','):
        s=lade(lv); s.view_settings.view_transform='Standard'; world((.36,.36,.37),1.0); area((-60,-85,60),(0,0,0),70,70000,(1,.95,.90)); area((75,-60,30),(0,0,0),70,45000,(.95,.96,1)); area((80,70,60),(0,0,0),60,30000)
        c=bpy.data.cameras.new('g'); o=bpy.data.objects.new('g',c); s.collection.objects.link(o); s.camera=o; c.lens_unit='FOV'; c.angle=np.radians(8); c.clip_end=1e4; s.render.resolution_x=s.render.resolution_y=900; s.render.resolution_percentage=100; A=[]
        for d,t in(((0,-1,.02),(0,0,0)),((1,0,0),(0,-1.5,0)),((.62,-.78,.06),(0,0,0))):
            d=Vector(d).normalized(); t=Vector(t)+Vector((0,0,-1.5)); o.location=t+d*(24/2/np.tan(np.radians(4))); o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); render('t.png',32); A.append(cv2.imread('t.png')[:,:,:3])
        R.append(np.hstack(A))
    k=900/(240/.427); q=lambda cx,cy:cv2.resize(sh[max(int(cy-281),0):int(cy+281),max(int(cx-281),0):int(cx+281)],(900,900),interpolation=cv2.INTER_CUBIC)
    top=np.hstack([q(305,460),q(795,460),np.full((900,900,3),110,np.uint8)]); cv2.imwrite(sys.argv[2] if len(sys.argv)>2 else 'p.jpg',np.vstack([top]+R))
