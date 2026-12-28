"""python neben.py NAME : painting above, 3D model below, same scale -> /tmp/n.jpg ; optional view box"""
import sys; from PIL import Image; n=sys.argv[1]; v=sys.argv[2] if len(sys.argv)>2 else 'all'
C=dict(eber=dict(f='orcs-eberreiter-v4-modellblatt.png',side=(370,(5,700)),front=(892,(704,1118)),back=(1342,(1122,1530)),v0=845,k=.0042,z=1.75,w=5.75),bestie=dict(f='orcs-kriegsbestie-v4-modellblatt.png',side=(370,(5,735)),front=(904,(736,1072)),back=(1268,(1098,1430)),v0=760,k=.006,z=1.70,w=5.6))[n]
im=Image.open('/mnt/project-files/footmen/bilder/v3/'+C['f']).convert('RGB'); q=2.6 if v!='all' else 1.5; T=int(5*q); H=int(im.height*q); o=[]
for k in ('side','front','back') if v=='all' else (v,):
    xc,(a,b)=C[k]; s=im.crop((a,0,b,im.height)).resize((int((b-a)*q),H),3); r=Image.open(f'{n}_{k}.png'); w=C['w'] if k=='side' else C['w']*850/1300; pix=(r.width if k=='side' else r.height)/w      # pixels per metre
    g=C['k']*pix/q; r2=r.resize((int(r.width/g),int(r.height/g)),3); bg=Image.new('RGB',s.size,(134,134,134)); cx=(xc-a)*q; cz=(C['v0']-C['z']/C['k'])*q; bg.paste(r2,(int(cx-r2.width/2),int(cz-r2.height/2)),r2); o.append((s,bg))
W=sum(s.width for s,_ in o)
if v=='all':
    t=Image.new('RGB',(W,2*H)); x=0
    for s,b in o: t.paste(s,(x,0)); t.paste(b,(x,H)); x+=s.width
else: s,b=o[0]; t=Image.new('RGB',(2*W,H)); t.paste(s,(0,0)); t.paste(b,(W,0))
if len(sys.argv)>3: x0,y0,x1,y1=map(float,sys.argv[3:7]); A=[z.crop((int((x0-C[v][1][0])*q),int(y0*q),int((x1-C[v][1][0])*q),int(y1*q))) for z in (s,b)]; t=Image.new('RGB',(2*A[0].width,A[0].height)); t.paste(A[0],(0,0)); t.paste(A[1],(A[0].width,0))
t.save('/tmp/n.jpg',quality=88); print(t.size)
