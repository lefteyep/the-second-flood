"""face close-up beside the sheet: python3 y_gesicht.py level out"""
import sys; src=open('y_haarbild.py').read(); i=src.index("c=bpy.data.cameras.new"); exec(src[:i]); c=bpy.data.cameras.new('g'); o=bpy.data.objects.new('g',c); s.collection.objects.link(o); s.camera=o; c.lens_unit='FOV'; c.angle=np.radians(8); c.clip_end=1e4; s.render.resolution_x=850; s.render.resolution_y=850; s.render.resolution_percentage=100

A=[]
for d,t_,w in (((-.0,-1,0),(-7.5,0,0),9),((1,-.2,0),(7,1,0),11),((.5,-1,.5),(1,0,7),24)):
    d=Vector(d).normalized(); t_=Vector(t_); o.location=t_+d*(w/2/np.tan(np.radians(4))); o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); render('t.png',12); A.append(cv2.imread('t.png')[:,:,:3])
cv2.imwrite(sys.argv[2],np.hstack(A))
