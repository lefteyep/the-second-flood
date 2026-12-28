import sys; from y6_bild import *; from mathutils import Vector
# whole head from front, side, three quarter; clay or skin
s=szene(clay='clay' in sys.argv); A=[]
c=bpy.data.cameras.new('g'); o=bpy.data.objects.new('g',c); s.collection.objects.link(o); s.camera=o; c.type='ORTHO'; c.ortho_scale=33; c.clip_end=1e4; c.shift_x=c.shift_y=0; s.render.resolution_x=s.render.resolution_y=800; s.render.resolution_percentage=100
for d in ((0,-1,0),(1,0,0),(.7,-.7,.08)):
    d=Vector(d); o.location=d*300+Vector((0,1.5 if d.x>.9 else 0,-1)); o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); render('t.png',24); A.append(cv2.imread('t.png')[:,:,:3])
cv2.imwrite('g.jpg',np.hstack(A))

if 'nah' in sys.argv:
    c.ortho_scale=9; o.location=Vector((0,-300,3)); o.rotation_euler=Vector((0,-1,0)).to_track_quat('Z','Y').to_euler(); s.render.resolution_x=1400; s.render.resolution_y=560; render('t.png',48); cv2.imwrite('n.jpg',cv2.imread('t.png'))
