import sys; from scene import *
def szene(tags=('Y6fFace','Y6fBack'),clay=False,name='y6f'):
    s=reset(); eye_tex('T_EyeY6.png',iris=((.040,.042,.026),(.27,.235,.125),(.34,.20,.07)),seed=2,vein=.25,scl=(.74,.67,.63))
    S,lm=head(name,list(tags),gaze=(0,0),eye='T_EyeY6.png',browcol=(.05,.020,.011),lash_scale=.85,sss=.12,brow_kw=dict(ln=.6,n=130,thick=.55,width=.009))
    if clay:
        for o in bpy.data.objects:
            if o.name.startswith('skin'): o.data.materials.clear(); o.data.materials.append(simple('c',(.55,.53,.5),.6))
    s.view_settings.view_transform='Standard'; world((.30,.31,.34),1.0); area((-60,-85,60),(0,0,0),50,82000,(1,.95,.90)); area((75,-50,25),(0,0,0),50,32000,(.88,.94,1)); area((20,90,70),(0,0,0),30,70000); return s
if __name__=='__main__':
    s=szene(clay='clay' in sys.argv); A=[]
    for p,r in(('y6f','y6_ref.png'),('y6f_s','y6_s_ref.png')):
        pose_cam(p); s.render.resolution_percentage=50; render('t.png',28); m=cv2.imread('t.png')[:,:,:3]; A.append(np.vstack([cv2.resize(cv2.imread(r),(750,750),interpolation=cv2.INTER_AREA),m]))
    cv2.imwrite('o.jpg',np.hstack(A))
