import sys,pickle,bpy,rend; bpy.ops.wm.read_factory_settings(use_empty=True)
P=pickle.load(open('teile.pkl','rb')); rend.build(P,team=(.004,.135,.135)); rend.studio()
V={'vorn':(0,2.0,5.0,6,(1500,1000)),'seite':(90,2.0,5.0,6,(1500,1000)),'hinten':(180,2.0,5.0,6,(1500,1000)),'oben':(0,1.6,6.4,50,(1500,1200)),'schere':(-25,2.2,2.6,20,(1200,1000)),'held':(24,2.1,5.3,16,(1800,1200)),'nah':(28,2.6,3.0,28,(1300,1000))}
V.update({'v50':(0,1.4,8.2,50,(1200,1000)),'r50':(70,1.4,8.2,50,(1200,1000)),'s50':(80,2.2,4.2,48,(1000,800)),'h50':(200,2.2,4.2,48,(1000,800))})
for n in sys.argv[1:]: y,z,h,e,r=V[n]; rend.shot(f'out/{n}.jpg',y,z,h,e,r,tgt=(1.2,-1.4) if n=='schere' else (0,0))
