import pickle,bpy,rend; from PIL import Image
bpy.ops.wm.read_factory_settings(use_empty=True); D=pickle.load(open('reiter_g.pkl','rb'))
for p in D['P']: del p.W
rend.build(D['P']+D['E']); rend.studio()
for i,(y,e) in enumerate(((0,5),(75,8),(-75,8),(180,20),(35,40))): rend.shot(f'out/r{i}.jpg',y,1.95,1.35,e,(700,700),tgt=(0,0))
S=Image.new('RGB',(2100,1400)); [S.paste(Image.open(f'out/r{i}.jpg'),(700*(i%3),700*(i//3))) for i in range(5)]; S.save('out/rnah.jpg')
