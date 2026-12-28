"""Bausatz, Aufstellung und Beauty-Bild. scene.py <ansicht> [breite] [samples] [ausgabe]"""
import sys,os,time,math,bpy,numpy as np,cv2
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import geo
from geo import *; from nz import *
OUT='/root/w/out/'; pi=math.pi
FOG='#546673'; DEEP='#2b4a5a'
lin=lambda h:tuple(np.where(hexc(h)<=.04045,hexc(h)/12.92,((hexc(h)+.055)/1.055)**2.4))+(1,)
COL={}; BAKE=False; RAW={}
# ---------- Materialien ----------
class M:
    def __init__(s,name):
        s.m=bpy.data.materials.new(name); s.m.use_nodes=True; s.t=s.m.node_tree; s.t.nodes.clear()
    def n(s,typ,inp={},**kw):
        q=s.t.nodes.new('ShaderNode'+typ)
        for k,v in kw.items(): setattr(q,k,v)
        for k,v in inp.items():
            i=q.inputs[k]
            if isinstance(v,bpy.types.NodeSocket): s.t.links.new(v,i)
            else: i.default_value=v
        return q
    def math(s,op,a,b=0.,c=0.): return s.n('Math',{0:a,1:b,2:c},operation=op).outputs[0]
    def mix(s,a,b,f,mode='MIX'):
        q=s.n('MixRGB',{0:f,1:a,2:b},blend_type=mode); return q.outputs[0]
    def rng(s,x,a,b,c=0.,d=1.): return s.n('MapRange',{0:x,1:a,2:b,3:c,4:d},interpolation_type='SMOOTHSTEP').outputs[0]
    def noise(s,co,sc,det=4.,rough=.55): return s.n('TexNoise',{'Vector':co,'Scale':sc,'Detail':det,'Roughness':rough}).outputs[0]
    def tex(s,f,col=True,co=None):
        q=s.n('TexImage',{'Vector':co} if co else {}); q.image=bpy.data.images.load(OUT+f,check_existing=True); q.image.colorspace_settings.name='sRGB' if col else 'Non-Color'; return q
    def out(s,sh,fog=True):
        if fog:
            g=s.n('NewGeometry'); z=s.n('SeparateXYZ',{0:g.outputs['Position']}).outputs[2]; w=s.noise(g.outputs['Position'],.11,3.); f=s.rng(s.math('ADD',z,s.math('MULTIPLY',s.math('SUBTRACT',w,.5),8.)),-6.,-25.); c=s.mix(lin(FOG),lin(DEEP),s.rng(z,-10.,-26.)); c=s.mix(c,lin('#8ea3ad'),s.math('MULTIPLY',s.rng(w,.5,.8),.55))
            e=s.n('Emission',{0:c,1:1.}); lp=s.n('LightPath').outputs[0]; sh=s.n('MixShader',{0:s.math('MULTIPLY',f,lp),1:sh,2:e.outputs[0]}).outputs[0]
        s.t.links.new(sh,s.n('OutputMaterial').inputs[0]); return s.m
def stone_mat(name,cols,moss=.5,rock=False,dark=1.,bake=False):
    m=M(name); g=m.n('NewGeometry'); tc=m.n('TexCoord'); co=tc.outputs['Object']; oi=m.n('ObjectInfo').outputs['Random']; pos=g.outputs['Position'] if not BAKE else co
    v=m.n('VectorMath',{0:co,1:m.n('CombineXYZ',{0:m.math('MULTIPLY',oi,37.),1:m.math('MULTIPLY',oi,91.),2:0.}).outputs[0]}).outputs[0]
    s=.35 if rock else 1.
    a=m.noise(v,1.6*s,5.); b=m.noise(v,7.*s,5.,.65); r=m.n('ValToRGB',{0:m.math('ADD',m.math('MULTIPLY',a,1.1),m.math('MULTIPLY',m.math('SUBTRACT',oi,.5),.35 if not rock else .2))})
    e=r.color_ramp.elements; e[0].position=.28;e[1].position=.82; e[0].color=lin(cols[0]);e[1].color=lin(cols[-1])
    for i,c in enumerate(cols[1:-1]): q=e.new(.28+.54*(i+1)/(len(cols)-1)); q.color=lin(c)
    c=r.outputs[0]; c=m.mix(c,(.55,.55,.55,1),m.math('MULTIPLY',b,.9),'OVERLAY')
    c=m.mix(c,lin('#7d6248'),m.math('MULTIPLY',m.rng(m.noise(v,.9*s,3.),.52,.75),.35))
    pt=g.outputs['Pointiness']; c=m.mix(c,lin('#1c1a18'),m.math('MULTIPLY',m.rng(pt,.495,.42),.75)); 
    c=m.mix(c,lin('#c6b89e'),m.math('MULTIPLY',m.rng(pt,.515,.60 if not rock else .585),m.math('MULTIPLY',m.rng(b,.3,.6),.55 if not rock else .42)))
    ao=m.n('AmbientOcclusion',{'Distance':.35 if not rock else 1.6},samples=6).outputs[1]; c=m.mix(c,lin('#24211c'),m.math('MULTIPLY',m.rng(ao,.75,.2),.6))
    nz_=m.n('SeparateXYZ',{0:g.outputs['Normal']}).outputs[2]; mn=m.noise(pos,.55 if rock else 1.3,5.,.62); 
    up=m.rng(nz_,.25,.8) if rock else m.rng(nz_,.0,.9); mk=m.rng(m.math('ADD',mn,m.math('MULTIPLY',up,.30)),.92-moss*.32,1.02-moss*.32); 
    f=m.noise(pos,11.,3.); mc=m.n('ValToRGB',{0:m.math('ADD',m.math('MULTIPLY',f,.6),m.math('MULTIPLY',mn,.5))}); e=mc.color_ramp.elements; e[0].position=.35;e[1].position=.75;e[0].color=lin('#2e331b');e[1].color=lin('#74733a'); q=e.new(.55);q.color=lin('#4d5229')
    c=m.mix(c,mc.outputs[0],m.math('MULTIPLY',mk,.88)); c=m.mix(c,(dark,dark,dark,1),1.,'MULTIPLY')
    h=m.math('ADD',m.math('MULTIPLY',b,.6),m.math('MULTIPLY',m.math('MULTIPLY',f,mk),1.)); bp=m.n('Bump',{'Height':h,'Distance':.02 if not rock else .07,'Strength':.55})
    sh=m.n('BsdfPrincipled',{'Base Color':c,'Roughness':.85,'Specular IOR Level':.3,'Normal':bp.outputs[0]}).outputs[0]; COL[name]=(m,c,sh); return m.out(sh)
def metal_mat(name,cols,metal=.8):
    m=M(name); g=m.n('NewGeometry'); co=m.n('TexCoord').outputs['Object']; b=m.noise(co,5.,6.,.65); c=m.mix(lin(cols[0]),lin(cols[1]),m.rng(b,.35,.65)); pt=g.outputs['Pointiness']; c=m.mix(c,lin(cols[2]),m.math('MULTIPLY',m.rng(pt,.51,.58),.8)); c=m.mix(c,lin('#100d0a'),m.math('MULTIPLY',m.rng(pt,.49,.42),.8))
    sh=m.n('BsdfPrincipled',{'Base Color':c,'Metallic':metal,'Roughness':m.rng(b,.2,.8,.45,.75)}).outputs[0]; COL[name]=(m,c,sh); return m.out(sh)
def ground_mat(n,emis=False):
    m=M('Boden_'+n); C=m.tex(f'T_{DATEI(n)}_C.png').outputs[0]; N=m.tex(f'T_{DATEI(n)}_N.png',False).outputs[0]; O=m.n('SeparateColor',{0:m.tex(f'T_{DATEI(n)}_ORM.png',False).outputs[0]}); nm=m.n('NormalMap',{'Color':N,'Strength':.55})
    p={'Base Color':m.mix(C,(1,1,1,1),0.),'Roughness':m.math('MULTIPLY',O.outputs[1],.92),'Specular IOR Level':.35,'Normal':nm.outputs[0]}
    if emis: E=m.n('SeparateColor',{0:m.tex(f'T_{DATEI(n)}_E.png',False).outputs[0]}); p['Emission Color']=lin('#ffd9a0'); p['Emission Strength']=m.math('ADD',m.math('MULTIPLY',E.outputs[0],.0),m.math('MULTIPLY',E.outputs[1],.12))
    return m.out(m.n('BsdfPrincipled',p).outputs[0])
def leaf_mat():
    m=M('Laub'); t=m.tex('T_leaves.png'); c=m.mix(t.outputs[0],m.n('VertexColor',layer_name='Col').outputs[0],1.,'MULTIPLY'); c=m.n('HueSaturation',{'Hue':m.math('ADD',m.math('MULTIPLY',m.n('ObjectInfo').outputs['Random'],.03),.485),'Saturation':.80,'Value':1.55,'Color':c}).outputs[0]
    sh=m.n('MixShader',{0:.36,1:m.n('BsdfDiffuse',{0:c}).outputs[0],2:m.n('BsdfTranslucent',{0:c}).outputs[0]}).outputs[0]
    a=m.math('GREATER_THAN',t.outputs[1],.45); sh=m.n('MixShader',{0:a,1:m.n('BsdfTransparent').outputs[0],2:sh}).outputs[0]; return m.out(sh)
def cloth_mat():
    m=M('Banner'); t=m.tex('T_banner.png'); return m.out(m.n('BsdfPrincipled',{'Base Color':t.outputs[0],'Roughness':.9,'Specular IOR Level':.1}).outputs[0])
def glow_mat(name,col,s):
    m=M(name); return m.out(m.n('Emission',{0:lin(col),1:s}).outputs[0],False)
def flame_mat(name,c1,c2,s):
    m=M(name); t=m.tex('T_flame.png',False).outputs[0]; lp=m.n('LightPath').outputs[0]; h=m.n('SeparateXYZ',{0:m.n('TexCoord').outputs['UV']}).outputs[1]; k=m.math('MULTIPLY',t,m.rng(h,1.,.15)); e=m.n('Emission',{0:m.mix(lin(c1),lin(c2),m.rng(k,.25,.95)),1:m.math('ADD',m.math('MULTIPLY',k,s*.7),s*.2)}); return m.out(m.n('MixShader',{0:m.math('MULTIPLY',m.math('MULTIPLY',m.rng(t,.0,.75),m.rng(h,1.0,.45)),lp),1:m.n('BsdfTransparent').outputs[0],2:e.outputs[0]}).outputs[0],False)
def water_mat():
    m=M('Quellwasser'); g=m.n('NewGeometry').outputs['Position']; n1=m.noise(g,.8,5.); w=m.n('VectorMath',{0:g,1:m.n('CombineXYZ',{0:m.math('MULTIPLY',n1,2.6),1:m.math('MULTIPLY',m.noise(g,1.3,4.),2.6),2:0.}).outputs[0]}).outputs[0]
    v=m.n('TexVoronoi',{'Vector':w,'Scale':1.9},feature='DISTANCE_TO_EDGE').outputs[0]; ca=m.math('MULTIPLY',m.rng(v,.055,.0),m.rng(m.noise(g,.9,2.),.42,.62)); r=m.n('VectorMath',{0:m.n('VectorMath',{0:g,1:(1,1,0)},operation='MULTIPLY').outputs[0]},operation='LENGTH').outputs[1]
    c=m.mix(lin('#0b3a63'),lin('#1f86c4'),m.rng(m.math('ADD',r,m.math('MULTIPLY',n1,1.2)),3.3,1.0)); c=m.mix(c,lin('#8fe0ff'),m.math('MULTIPLY',ca,.55)); c=m.mix(c,lin('#9be6ff'),m.math('MULTIPLY',m.rng(m.math('ABSOLUTE',m.math('SUBTRACT',r,m.math('ADD',1.35,m.math('MULTIPLY',n1,.35)))),.13,.0),.55)); bp=m.n('Bump',{'Height':n1,'Distance':.10})
    return m.out(m.n('BsdfPrincipled',{'Base Color':lin('#0a2f55'),'Roughness':.12,'Emission Color':c,'Emission Strength':.8,'Normal':bp.outputs[0]}).outputs[0],False)
def crystal_mat():
    m=M('Kristall'); lw=m.n('LayerWeight',{0:.35}).outputs[1]; z=m.n('SeparateXYZ',{0:m.n('TexCoord').outputs['Object']}).outputs[2]; c=m.mix(lin('#0f55b8'),lin('#6fd0ff'),m.rng(z,.2,4.2)); c=m.mix(c,lin('#d8f8ff'),m.rng(lw,.45,.95)); return m.out(m.n('BsdfPrincipled',{'Base Color':lin('#3b9be0'),'Roughness':.1,'Emission Color':c,'Emission Strength':.55}).outputs[0],False)
def mist_mat(i):
    m=M('Dunst%d'%i); g=m.n('NewGeometry').outputs['Position']; n=m.noise(g,.075+.02*i,5.,.6); a=m.math('MULTIPLY',m.rng(n,.44,.74),.50); lp=m.n('LightPath').outputs[0]; e=m.n('Emission',{0:lin(['#93a8b2','#7d98a5','#5f8798'][i]),1:.95}); return m.out(m.n('MixShader',{0:m.math('MULTIPLY',a,lp),1:m.n('BsdfTransparent').outputs[0],2:e.outputs[0]}).outputs[0],False)
def nadelzeichen(b,c,s,wert=255):
    """Schiefe Nadel auf zwei Stufen. Kein Kreis, keine Strahlen (Paulo: keine Raeder)"""
    for q in([[-16,50],[16,50],[34,-112]],[[-34,58],[34,58],[34,68],[-34,68]],[[-56,76],[56,76],[56,88],[-56,88]]): cv2.fillPoly(b,[np.round(np.array(c)+np.array(q)*s).astype(np.int32)],wert,cv2.LINE_AA)
def banner_tex():
    """Neutrales Leinen mit Sonnenuhr-Zeichen. Alpha = Stoff, der in den Ecken die Teamfarbe bekommt"""
    w,h=256,640; im=np.zeros((h,w,3),np.float32); im[:]=hexc('a39a86')[::-1]*.92; n=fbm((h,w),(10,4),5,3); fa=np.abs(grid((h,w),(h/3,w/40),9))*.10+np.abs(grid((h,w),(h/60,w/3),10))*.08; im*=(1+n*.20-fa)[...,None]; g=hexc('5b4a33')[::-1]
    b=np.zeros((h*4,w*4),np.uint8); cv2.rectangle(b,(14*4,40),((w-14)*4,h*4+60),255,22); c=np.array([w/2,250.])
    nadelzeichen(b,c*4,3.6)
    b=cv2.resize(b,(w,h),interpolation=cv2.INTER_AREA)/255.; wear=sm(-.8,.1,n+.2); m=(b*wear)[...,None]*.85; im=im+(g*(1+n[...,None]*.3)-im)*m; dr=sm(.75,1.,np.linspace(0,1,h))[:,None]*sm(-.5,.6,n+.2); im*=(1-.35*dr)[...,None]; cv2.imwrite(OUT+'T_banner.png',np.clip(im*255,0,255).astype(np.uint8))
# ---------- Pflanzen ----------
def cards(C,U,V,tile,normals,col):
    """Karten: Mitte C, Halbachsen U,V"""
    n=len(C); P=np.stack([C-U-V,C+U-V,C+U+V,C-U+V],1).reshape(-1,3); F=np.arange(4*n).reshape(-1,4); t=np.asarray(tile); ox=(t%2)*.5; oy=.5-(t//2)*.5; e=.004
    uv=np.stack([np.stack([ox+e,oy+e],1),np.stack([ox+.5-e,oy+e],1),np.stack([ox+.5-e,oy+.5-e],1),np.stack([ox+e,oy+.5-e],1)],1).reshape(-1,2)
    return P.astype(np.float32),F,uv,np.repeat(normals,4,0),np.repeat(col,4,0)
def unit(v): return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
def leafmesh(name,cd,mat):
    P,F,uv,N,C=cd; me=mesh(name,P,F,uv,mat); me.normals_split_custom_set_from_vertices(unit(N).tolist()); a=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.concatenate([C,np.ones((len(C),1))],1).astype(np.float32).ravel()); return me
def branch(a,b,r0,r1,seed,seg=7,n=7):
    t=np.linspace(0,1,n)[:,None]; r=np.random.default_rng(seed); c=a+(b-a)*t+np.concatenate([[[0,0,0]],r.normal(0,.05,(n-2,3))*np.linalg.norm(b-a),[[0,0,0]]]); d=unit(b-a); u=unit(np.cross(d,[.3,.9,.1])); v=np.cross(d,u); th=np.arange(seg)/seg*2*pi
    P=(c[:,None]+((r0+(r1-r0)*t)[:,None]*(np.cos(th)[None,:,None]*u+np.sin(th)[None,:,None]*v))).reshape(-1,3); i=np.arange(n-1)[:,None]*seg+np.arange(seg); j=np.arange(n-1)[:,None]*seg+(np.arange(seg)+1)%seg; return P.astype(np.float32),np.stack([i,j,j+seg,i+seg],-1).reshape(-1,4)
def oak(seed,H=7.5,W=3.1,dens=1.):
    r=np.random.default_rng(seed); L=[];B=[branch(np.array([0,0,-.4]),np.array([.2,.1,H*.5]),.36,.2,seed)]
    for k in range(int(15)):
        a=k*2.4+r.normal(0,.3); q=r.random()**.6; z=H*(.42+.5*r.random()*(1-.35*q)); c=np.array([np.cos(a)*q*W*.8,np.sin(a)*q*W*.8,z]); L.append((c,r.uniform(.95,1.5))); B.append(branch(np.array([.1,.05,H*r.uniform(.22,.45)]),c,.12,.04,seed+k,5,5))
    L.append((np.array([0,0,H*.93]),1.3)); C=[];N=[];K=[];T=[]; ctr=np.array([0,0,H*.55])
    for c,R in L:
        n=int(62*R*R*dens); d=unit(r.normal(size=(n,3))); d[:,2]=np.abs(d[:,2])*.9-.25*(r.random(n)<.35); d=unit(d); p=c+d*R*r.uniform(.72,1.05,(n,1))*[1,1,.78]; C.append(p); N.append(d*.8+unit(p-ctr)*.6+[0,0,.35]); lit=.52+.5*sm(-.4,.9,d[:,2])*sm(H*.35,H*.9,p[:,2])+.18*sm(.5,1.,np.linalg.norm(p[:,:2],axis=1)/W); K.append(np.stack([lit*r.uniform(.9,1.15,n),lit*r.uniform(.95,1.08,n),lit*r.uniform(.8,1.,n)],1))
    C=np.concatenate(C);N=unit(np.concatenate(N));K=np.concatenate(K); n=len(C); f=unit(N+r.normal(0,.45,(n,3))); u=unit(np.cross(f,r.normal(size=(n,3)))); v=np.cross(f,u); s=r.uniform(.42,.66,(n,1)); return cards(C,u*s,v*s,np.zeros(n,int),N,K),join(B)
def pine(seed,H=9.,W=2.3):
    r=np.random.default_rng(seed); C=[];U=[];V=[];N=[];K=[]; lv=15
    for k in range(lv):
        t=k/(lv-1); z=H*(.13+.83*t); R=W*(1-t)**.85+.28; n=int(11-5*t)
        for i in range(n):
            a=i/n*2*pi+k*.7+r.normal(0,.12); d=np.array([np.cos(a),np.sin(a),0]); dr=r.uniform(.30,.5); o=unit(d+[0,0,-dr]); L=R*r.uniform(.85,1.12); c=np.array([0,0,z])+o*L*.52; w=np.cross(o,[0,0,1.]); w=unit(w)
            for tw in (.0,.0): 
                C.append(c); V.append(o*L*.56); U.append(w*L*.50); N.append(d*.55+[0,0,.85]); b=.62+.5*t+r.uniform(-.1,.1); K.append([b,b,b*.95])
                c=c+np.array([0,0,.16])+d*.05; L*=.8; o=unit(o+[0,0,.22])
    C,U,V,N,K=map(np.array,(C,U,V,N,K)); return cards(C,U,V,np.ones(len(C),int),N,K),branch(np.array([0,0,-.4]),np.array([0,0,H*.97]),.24,.03,seed)
def bush(seed,R=.8,tile=3,n=70,flat=.7):
    r=np.random.default_rng(seed); d=unit(r.normal(size=(n,3))); d[:,2]=np.abs(d[:,2]); p=d*R*r.uniform(.55,1.,(n,1))*[1,1,flat]; N=unit(d+[0,0,.5]); f=unit(N+r.normal(0,.4,(n,3))); u=unit(np.cross(f,r.normal(size=(n,3)))); v=np.cross(f,u); s=r.uniform(.3,.5,(n,1))*R**.5; b=.55+.55*d[:,2]*r.uniform(.8,1.15,n); return cards(p,u*s,v*s,np.full(n,tile),N,np.stack([b,b,b*.9],1))
def tuft(seed,h=.42,n=5):
    r=np.random.default_rng(seed); a=r.uniform(0,pi,n); u=np.stack([np.cos(a),np.sin(a),0*a],1)*h*.62; v=np.stack([r.normal(0,.16,n)*h,r.normal(0,.16,n)*h,np.full(n,h*.5)],1); c=np.stack([r.normal(0,.12,n),r.normal(0,.12,n),np.full(n,h*.44)],1); return cards(c,u,v,np.full(n,2),np.tile([0,0,1.],(n,1))+r.normal(0,.15,(n,3)),np.full((n,3),.95))
# ---------- Bausatz ----------
def kit():
    K={}; S=stone_mat('Werkstein',['#575049','#726960','#8b8073','#a2968a'],.42); RK=stone_mat('Fels',['#4a4943','#676559','#807d71','#9c988c'],.62,True); IR=metal_mat('Eisen',['#23272c','#3b4249','#8f9aa3']); BR=metal_mat('Messing',['#2b231b','#54473a','#a8916a']); LF=leaf_mat(); BK=stone_mat('Rinde',['#2a221b','#43372b','#5c4d3c'],.3)
    def add(n,pf,mat,uv=None): RAW[n]=(pf,mat.name.split('.')[0]); K[n]=mesh(n,pf[0],pf[1],uv,mat)
    for i in range(4): add(f'Stein{i}',block((1.42,.56,.44),i,26,.05,6),S)
    for i in range(3): add(f'Mauer{i}',block((1.36,.62,.50),20+i,24,.05,5,.016),S)
    for i in range(3): add(f'Gewoelbe{i}',block((.48,.8,.86),30+i,20,.05,4,.014),S)
    for i in range(3): add(f'Deck{i}',block((1.46,.66,.24),40+i,24,.05,6),S)
    add('Baluster',join([lathe([(0.001,0),(.17,0),(.17,.07),(.10,.11),(.085,.16),(.16,.27),(.175,.36),(.12,.50),(.085,.58),(.15,.63),(.16,.70),(0.001,.70)],20,.008)]),S)
    add('Pfeiler',join([xf(block((1.36,1.36,.36),51,30,.06,6),(0,0,.18)),xf(block((1.08,1.08,.62),52,30,.05,6),(0,0,.66)),xf(block((1.06,1.06,.56),53,30,.05,6),(0,0,1.24)),xf(block((1.44,1.44,.26),54,32,.07,7),(0,0,1.64)),xf(block((1.08,1.08,.16),55,24,.05,4),(0,0,1.84))]),S)
    add('GrossPfeiler',join([xf(block((2.0,2.0,.5),61,34,.08,7),(0,0,.25)),xf(block((1.6,1.6,.75),62,34,.07,7),(0,0,.87)),xf(block((1.58,1.58,.7),63,34,.07,7),(0,0,1.59)),xf(block((2.1,2.1,.36),64,36,.09,8),(0,0,2.1)),xf(block((1.6,1.6,.22),65,28,.06,5),(0,0,2.38))]),S)
    for i in range(6): add(f'Klippe{i}',rock((4.9,4.0,13.),70+i,64,15,True,.93),RK)
    for i in range(4): add(f'Brocken{i}',rock((2.4,1.9,1.7),90+i,40,14,False,.8),RK)
    add('Schale',lathe([(0.001,0),(.26,0),(.28,.06),(.14,.13),(.13,.22),(.34,.34),(.50,.52),(.56,.56),(.55,.62),(.46,.60),(.34,.46),(0.001,.44)],28,.006),IR)
    lan=[xf(block((.62,.62,.10),1,8,.02,0,.002),(0,0,.05)),xf(block((.52,.52,.08),2,8,.02,0,.002),(0,0,.66)),lathe([(.40,.70),(.44,.72),(.30,.90),(.12,1.16),(.03,1.34),(0.001,1.36)],4,0)]+[xf(block((.07,.07,.58),3,4,.01,0,0),(x*.23,y*.23,.38)) for x in(1,-1) for y in(1,-1)]; add('Laterne',join(lan),IR); add('LaternenLicht',xf(block((.34,.34,.46),5,4,.05,0,0),(0,0,.36)),glow_mat('LichtWarm','#ffb45c',5.)); add('LaternenBlau',xf(block((.34,.34,.46),5,4,.05,0,0),(0,0,.36)),glow_mat('LichtBlau','#58c4ff',4.))
    add('ZahnradG',gear(2.5,26,.42),IR); add('ZahnradM',gear(1.55,17,.36),BR); add('ZahnradK',gear(.95,11,.3),BR)
    n=24; u,v=np.meshgrid(np.linspace(0,1,9),np.linspace(0,1,n),indexing='ij'); P=np.stack([(u-.5)*.86,.03+.035*np.sin(u*9+v*3)*v+.02*np.sin(v*11),-v*1.5-.05*(1-np.abs(u*2-1))*v],-1).reshape(-1,3); i=np.arange(8)[:,None]*n+np.arange(n-1); F=np.stack([i,i+1,i+n+1,i+n],-1).reshape(-1,4); K['Banner']=mesh('Banner',P,F,np.stack([u.ravel(),1-v.ravel()],1)[F.ravel()],cloth_mat())
    for nme,c1,c2,s in(('FeuerWarm','#ff5a10','#ffd46a',5.),('FeuerBlau','#ff8a2a','#fff0cc',4.)):
        q=np.array([[-.5,0,0],[.5,0,0],[.5,0,1],[-.5,0,1]],np.float32); K[nme]=mesh(nme,q,np.array([[0,1,2,3]]),[[0,0],[1,0],[1,1],[0,1]],flame_mat(nme,c1,c2,s))
    for i in range(3): L,B=oak(200+i,[7.2,6.2,8.][i],[3.2,2.8,3.4][i]); K[f'Laubbaum{i}']=leafmesh(f'Laubbaum{i}',L,LF); add(f'Laubbaum{i}_Holz',B,BK)
    for i in range(2): L,B=pine(210+i,[9.2,7.6][i],[2.5,2.1][i]); K[f'Tanne{i}']=leafmesh(f'Tanne{i}',L,LF); add(f'Tanne{i}_Holz',B,BK)
    for i in range(2): K[f'Busch{i}']=leafmesh(f'Busch{i}',bush(220+i,[.85,.6][i]),LF)
    for i in range(3): K[f'Gras{i}']=leafmesh(f'Gras{i}',tuft(230+i,[.44,.34,.52][i]),LF)
    # Mitte: Bronzenadel, Fuss steht im Wasser, Neigung kommt aus der Aufstellung
    sg=16; hh=np.concatenate([np.linspace(-.6,.5,5),np.linspace(.8,5.62,26)]); th=np.arange(sg)/sg*2*pi; ec=1+.055*np.cos(th*4)+.02*np.cos(th*8)
    rr=np.interp(hh,[-.6,0,.35,1.2,3.0,4.6,5.62],[.40,.36,.32,.255,.155,.066,.006]); P=np.stack([rr[:,None]*ec*np.cos(th+.12*hh[:,None]),rr[:,None]*ec*np.sin(th+.12*hh[:,None])*.86,np.repeat(hh[:,None],sg,1)],-1).reshape(-1,3).astype(np.float32); P+=(fbm3(P*5.,3,8)*.012)[:,None]*np.array([1,1,0],np.float32)
    m_=len(hh); a_=np.arange(m_-1)[:,None]*sg+np.arange(sg)[None]; b_=np.arange(m_-1)[:,None]*sg+(np.arange(sg)[None]+1)%sg; F=np.stack([a_,b_,b_+sg,a_+sg],-1).reshape(-1,4)
    U0,V0=np.meshgrid(np.arange(sg)/sg,(hh+.6)/6.22); d_=1/sg; uv=np.stack([np.stack([U0[:-1],V0[:-1]],-1),np.stack([U0[:-1]+d_,V0[:-1]],-1),np.stack([U0[:-1]+d_,V0[1:]],-1),np.stack([U0[:-1],V0[1:]],-1)],2).reshape(-1,2); K['Nadel']=mesh('Nadel',P,F,uv,BR)
    a=np.linspace(0,2*pi,25)[:-1]; K['Muldenlicht']=mesh('Muldenlicht',np.concatenate([[[0,0,0]],np.stack([np.cos(a),np.sin(a),0*a],1)]),np.stack([np.zeros(24,int),1+np.arange(24),1+(np.arange(24)+1)%24],1),None,S)
    a=np.linspace(0,2*pi,49)[:-1]; P=np.concatenate([[[0,0,0]],np.stack([2.85*np.cos(a),2.85*np.sin(a),0*a],1)]); F=np.stack([np.zeros(48,int),1+np.arange(48),1+(np.arange(48)+1)%48],1); K['Wasser']=mesh('Wasser',P,F,None,water_mat())
    for i in range(3): add(f'Brunnenstein{i}',block((1.02,.62,.72),240+i,24,.07,6),S)
    return K
# ---------- Aufstellung ----------
ARMS=[pi/4+k*pi/2 for k in range(4)]
NADEL_GRAD=16.
NADEL_RICHTUNG=-pi/4  # Neigung der Nadel, zum Bildrand rechts hinten in der Startstellung
def layout():
    """Liste (Teil, x,y,z, rx,ry,rz, sx,sy,sz, gruppe)"""
    r=np.random.default_rng(7); L=[]; ad=lambda n,x,y,z,rz=0.,s=(1,1,1),rx=0.,ry=0.,g='dreh': L.append((n,x,y,z,rx,ry,rz,*(s if np.ndim(s) else (s,)*3),g)); j=lambda s:r.normal(0,s)
    def pol(n,R,a,z,rz=0.,**k): ad(n,R*np.cos(a),R*np.sin(a),z,a+rz,**k)
    # Brunnen
    for i in range(18): pol(f'Brunnenstein{i%3}',3.1,i/18*2*pi,.19+j(.006),pi/2+j(.012),s=(1.06,.9,.72))
    ad('Wasser',0,0,.27); ad('Nadel',0,0,.18,NADEL_RICHTUNG,rx=0.,ry=math.radians(NADEL_GRAD))
    def mulde(R,a):
        x,y=R*np.cos(a),R*np.sin(a)   # Sockel aus drei Lagen, flache Schale aus vierzehn Steinen, Platte als Grund
        for q in range(3):
            for i in range(8): b=(i+.5*(q%2))/8*2*pi; ad(f'Mauer{r.integers(3)}',x+.92*np.cos(b),y+.92*np.sin(b),.52-.5*q,b+pi/2+j(.02),s=(.66,1.05,1.0))
        for i in range(14): b=i/14*2*pi; ad(f'Brunnenstein{i%3}',x+1.12*np.cos(b),y+1.12*np.sin(b),.86+j(.006),b+pi/2+j(.015),s=(.52,.56,.34))
        ad('Muldenlicht',x,y,.80,a,s=(1.0,1.0,1.))
    # Bruestung der Scheibe
    ha=6.75/15.55
    for k in range(4):
        a0=ARMS[k]+ha; a1=ARMS[k]+pi/2-ha; n=9
        for i in range(n):
            a=a0+(i+.5)/n*(a1-a0); w=(a1-a0)*15.55/n/1.42
            if i==n//2: mulde(15.75,a); continue
            pol(f'Mauer{r.integers(3)}',15.55,a,.22+j(.01),pi/2+j(.02),s=(w*1.04,1,1)); pol(f'Stein{r.integers(4)}',15.55,a+.01,.66+j(.012),pi/2+j(.025),s=(w,1.12,.92),rx=j(.02))
        # Zahnraeder
        for s,a in((1,ARMS[k]+.60),(-1,ARMS[k]+pi/2-.60)): pol('ZahnradG',17.35,a,-1.35); pol('ZahnradM',17.35,a,-.98,.2); pol('ZahnradK',18.6,a+s*.17,-1.9)
        # Aussenring der Scheibe
        for q in range(2):
            m=22
            for i in range(m): pol(f'Mauer{r.integers(3)}',15.95-q*.18,ARMS[k]+(i+.5*(q%2))/m*pi/2,-.38-.52*q,pi/2+j(.015),s=(.84,1,1.02))
    # Arme
    PI=[16.6,24.0,31.4,38.8,44.6]
    for k in range(4):
        a=ARMS[k]; c,s=np.cos(a),np.sin(a)
        def arm(n,t,v,z,rz=0.,**kw): ad(n,t*c-v*s,t*s+v*c,z,a+rz,**kw)
        for sd in(1,-1):
            v=5.78*sd
            for i,t in enumerate(PI): 
                arm('Pfeiler',t,v,.02,j(.02)); 
                if i%2==0: arm('Laterne',t,v,1.92); arm('LaternenLicht',t,v,1.92)
                else: arm('Schale',t,v,1.92); arm('FeuerBlau',t,v,2.3,s=(1.25,1,1.15))
                arm('Banner',t,v-sd*.60,1.58,0 if sd<0 else pi)
                if i%2: arm('Banner',t,v+sd*.62,1.58,pi if sd<0 else 0)
            for i in range(4):
                a0,a1=PI[i]+.72,PI[i+1]-.72; n=max(3,round((a1-a0)/1.42)); w=(a1-a0)/n
                for q in range(n):
                    t=a0+(q+.5)*w; arm(f'Deck{r.integers(3)}',t,v,.12,j(.01),s=(w/1.46,1,1)); br=r.random()<.07; 
                    if not br: arm(f'Stein{r.integers(4)}',t,v,1.10+j(.012),j(.02),s=(w/1.42*.985,1.12,.72),rx=j(.015))
                nb=round((a1-a0)/.56)
                for q in range(nb): 
                    if r.random()<.96: arm('Baluster',a0+(q+.5)*(a1-a0)/nb,v,.23,s=(1,1,1.02))
            # Seitenwand mit Boegen
            vw=6.12*sd; piers=[16.4,25.6,34.8,44.2]
            def arch(t):
                for p0,p1 in zip(piers[:-1],piers[1:]):
                    if p0<=t<=p1: x=(t-(p0+p1)/2)/((p1-p0)/2-.95); return -5.4+4.0*math.sqrt(max(0,1-x*x)) if abs(x)<1 else -99
                return -99
            for q in range(11):
                z=-.30-.5*q; t=15.6+(q%2)*.65
                while t<45.2:
                    ho=max(arch(t-.55),arch(t),arch(t+.55)); pt=min(abs(t-p) for p in piers)
                    if (ho<-90 and pt<1.25) or (ho>-90 and z-.2>ho+.25): arm(f'Mauer{r.integers(3)}',t+.03,vw+(j(.02)),z,j(.012),s=(.955,1,1.0))
                    t+=1.3
            for i in range(len(piers)):
                for q in range(4): arm(f'Mauer{r.integers(3)}',piers[i],vw-sd*(.1+q*.12),-5.8-.5*q,0,s=(1.7-q*.36,1.1,1))
            for p0,p1 in zip(piers[:-1],piers[1:]):
                n=17; cx=(p0+p1)/2; rx=(p1-p0)/2-.95
                for i in range(n): th=pi*(i+.5)/n; arm(f'Gewoelbe{r.integers(3)}',cx+(rx+.2)*np.cos(th),vw+sd*.10,-5.4+4.2*np.sin(th),0,ry=pi/2-math.atan2(np.sin(th)*rx,np.cos(th)*4.),s=(1.05,1,1))
            for q in range(21): arm(f'Deck{r.integers(3)}',15.8+q*1.43,vw+sd*.1,-.04+j(.006),j(.008),s=(.97,1.05,.8))
    # Fels unter der Scheibe
    st='fest'; ga=[x%(2*pi) for k in range(4) for x in(ARMS[k]+.60,ARMS[k]+pi/2-.60)]
    for q,(R,n,zt) in enumerate(((14.4,20,-1.5),(17.5,23,-3.0),(20.3,23,-6.0),(23.0,20,-10.),(25.5,17,-15.))):
        for i in range(n):
            a=(i+r.random()*.45)/n*2*pi; near=min(abs((a-g+pi)%(2*pi)-pi) for g in ga)*17
            z=zt-abs(j(.9))-(1.6 if near<3.4 and q==1 else 0)+(1.6 if near>4.2 and q==1 and r.random()<.7 else 0); pol(f'Klippe{r.integers(6)}',R+j(.35),a,z-6.1,pi/2+j(.35),s=(r.uniform(.8,1.15),r.uniform(.85,1.1),1),rx=j(.05),ry=j(.05),g=st)
    # Klippe des Festlands (Sektor)
    st='land'; A0,A1=0.,pi/2; am=pi/4
    for q,(R,n,zt) in enumerate(((46.1,30,.42),(44.6,24,-1.6),(43.0,21,-4.2),(41.2,18,-7.6),(39.0,14,-12.))):
        for i in range(n):
            a=A0+(i+.5+j(.16))/n*(A1-A0); off=min(abs(a-am),a,pi/2-a)*R
            z=zt-abs(j([.22,1.3,1.6,2.,2.][q])); 
            if off<8 and q<2: z=min(z,-2.4-q*3)
            if off<9.5 and q<2: z=min(z,-3.4)
            pol(f'Klippe{r.integers(6)}',R+j(.4),a,z-6.15,pi/2+j(.3),s=(r.uniform(.85,1.2),r.uniform(.9,1.2),1),rx=j(.045),ry=j(.045),g=st)
            if q in(1,2) and r.random()<.6: pol(f'Brocken{r.integers(4)}',R-1.6+j(.4),a+j(.03),z+.1-abs(j(.8)),j(1.),s=r.uniform(.7,1.4),g=st)
            if q in(1,2) and r.random()<.5: pol(f'Busch{r.integers(2)}',R-.5+j(.5),a+j(.03),z+.35,j(2),s=r.uniform(.8,1.3),g=st)
    st='land'
    # Festland, Masse aus shared/map.js: Rand 80, Huegel 2,5 m, Hindernisse, Wege
    from ground import hoehe,wege,LANDL
    HO=lambda x,y:float(hoehe(np.float64(x),np.float64(y))); c=s=2**-.5; P=lambda t,v:(t*c-v*s,t*s+v*c)
    def la(nm,x,y,z=0.,rz=0.,**k): ad(nm,x,y,HO(x,y)+z,rz,g=st,**k)
    def ld(nm,t,v,z,rz=0.,**k): x,y=P(t,v); la(nm,x,y,z,am+rz,**k)
    for sd in(1,-1):
        ld('GrossPfeiler',46.9,7.4*sd,0); ld('Schale',46.9,7.4*sd,2.44,s=1.35); ld('FeuerWarm',46.9,7.4*sd,2.98,s=(2.0,1,1.8)); ld('Banner',45.85,7.4*sd,2.0,-pi/2,s=(1.25,1.25,1.15)); ld('Banner',46.9,7.4*sd-.84*sd,2.0,pi if sd>0 else 0,s=(1.25,1.25,1.15))
        for i in range(9):   # niedrige Mauer am Abgrund, lueckenhaft
            a=am+sd*(.225+i*.0305); 
            if r.random()<.80: pol(f'Mauer{r.integers(3)}',45.75+j(.05),a,.2,pi/2+j(.03),s=(1.0,1.05,1.05),g=st)
            if r.random()<.55: pol(f'Stein{r.integers(4)}',45.75,a+j(.002),.64,pi/2+j(.05),s=(.98,1.12,.9),rx=j(.03),g=st)
    for aa in(0.,-am):
        def dk(nm,t,v,z,rz=0.,**k): b=am+aa; ad(nm,t*np.cos(b)-v*np.sin(b),t*np.sin(b)+v*np.cos(b),z,b+rz,g=st,**k)
        for q in range(9):
            for i in range(17): dk(f'Mauer{r.integers(3)}',45.15+j(.03)+.06*q+max(0,abs(i-8)-5)*.25,(i-8+.5*(q%2))*1.3,-.62-.5*q,pi/2+j(.015),s=(.95,1.1,1.))
        for i in range(10): dk(f'Deck{r.integers(3)}',45.25,(i-4.5)*1.36,-.12,pi/2+j(.01),s=(.93,1.2,1.1))
        if aa:
            for sd in(1,-1):
                dk('Pfeiler',45.9,6.5*sd,0.); dk('Schale',45.9,6.5*sd,1.92); dk('FeuerBlau',45.9,6.5*sd,2.3,s=(1.25,1,1.15)); dk('Banner',45.3,6.5*sd,1.58,-pi/2)
                for i in range(6):
                    if r.random()<.8: pol(f'Mauer{r.integers(3)}',45.75,(.175+i*.0305) if sd>0 else pi/2-(.175+i*.0305),.2,pi/2+j(.03),s=(1.,1.05,1.05),g=st)
    # Hindernisse aus der Karte: [x, z, Halbmesser, Art 0 Baumgruppe 1 Fels]
    KARTE=[(12,-52,1.6,0),(17,-55,2.2,0),(23,-60,2.4,0),(30,-64,2.0,0),(15,-63,1.8,1),(24,-51,1.7,1),(33,-58,1.5,0),(-13,-53,2.0,1),(-19,-58,2.4,0),(-26,-54,1.8,0),(-31,-62,2.2,0),(-14,-64,1.7,0),(-23,-65,1.6,1),(-34,-56,1.4,0)]
    for i,(x,z,ra,art) in enumerate(KARTE):
        x,y=x,-z
        while not(x>0 and y>0): x,y=-y,x
        if art:
            la(f'Brocken{i%4}',x,y,.25*ra,j(2),s=ra/1.25)
            for k in range(3): b=k*2.1+j(.3); la(f'Brocken{(i+k)%4}',x+np.cos(b)*ra*.85,y+np.sin(b)*ra*.85,.05,j(2),s=r.uniform(.25,.42))
        else:
            nm=['Tanne0','Laubbaum0','Tanne1','Laubbaum1','Laubbaum2'][i%5]; rz=r.uniform(0,6.28); ss=(.72+.17*ra)*r.uniform(.96,1.04); la(nm,x,y,0,rz,s=ss); la(nm+'_Holz',x,y,0,rz,s=ss)
            if ra>2: b=r.uniform(0,6.28); la('Tanne1',x+1.5*np.cos(b),y+1.5*np.sin(b),0,rz,s=.68); la('Tanne1_Holz',x+1.5*np.cos(b),y+1.5*np.sin(b),0,rz,s=.68)
        for k in range(5): b=k*1.26+j(.3); la(f'Busch{r.integers(2)}',x+np.cos(b)*ra*.9,y+np.sin(b)*ra*.9,.05,j(2),s=r.uniform(.6,1.0))
    # Lose Steine und Buesche nur im Gras
    n=0
    while n<46:
        x,y=r.uniform(3,82,2); 
        if np.hypot(x,y)<48 or wege(np.float64(x),np.float64(y))>-2.2: continue
        n+=1; la(f'Brocken{r.integers(4)}',x,y,-.05,j(2),s=r.uniform(.14,.34)) if n%2 else la(f'Busch{r.integers(2)}',x,y,.0,j(2),s=r.uniform(.45,.8))
    # Aeusserer Rand: Felskante, die in den Dunst faellt, niedrig, damit sie nichts verdeckt
    for q,(D,m,zt) in enumerate(((83.4,26,.55),(85.6,22,-2.2),(88.4,19,-6.),(91.6,15,-11.))):
        for i in range(m):
            t=(i+.5+j(.18))/m*(LANDL+D-82.); 
            for sw in(0,1):
                x,y=(D+j(.4),t) if sw else (t,D+j(.4)); z=zt+HO(min(x,80),min(y,80))-abs(j([.35,1.,1.6,2.2][q])); ad(f'Klippe{r.integers(6)}',x,y,z-6.2,j(3),s=(r.uniform(.8,1.1),r.uniform(.85,1.1),1),rx=j(.05),ry=j(.05),g=st)
                if q==0 and r.random()<.5: ad(f'Busch{r.integers(2)}',x-1.7*sw,y-1.7*(1-sw),HO(min(x,80),min(y,80))+.05,j(2),s=r.uniform(.6,1.),g=st)
    for i in range(9):   # ferne Felstuerme im Dunst
        t=r.uniform(6,92); D=r.uniform(100,118); x,y=(D,t) if i%2 else (t,D); ad(f'Klippe{r.integers(6)}',x,y,-16-abs(j(3)),j(3),s=r.uniform(1.7,2.7),g=st)
    x=r.uniform(0,83,70000); y=r.uniform(0,83,70000); R=np.hypot(x,y); pd=wege(x,y); cl=noise3(np.stack([x*.35,y*.35,0*x],1),5)*.6+noise3(np.stack([x*1.3,y*1.3,0*x],1),6)*.4; ok=(R>46.2)&(pd<-.25)&(r.random(len(x))<np.clip(.20+cl*.9+.35*sm(-1.6,-.3,pd),.04,1))
    for a,b in zip(x[ok],y[ok]): la(f'Gras{r.integers(3)}',a,b,0,r.uniform(0,6.28),s=r.uniform(.55,1.05))
    # Gras in Fugen am Rand der Scheibe und der Arme
    for k in range(4):
        for _ in range(90): a=ARMS[k]+ha+r.random()*(pi/2-2*ha); pol(f'Gras{r.integers(3)}',15.0-abs(j(.35)),a,0,j(3),s=r.uniform(.35,.75))
        for _ in range(110): t=r.uniform(17,45); v=(5.35-abs(j(.12)))*r.choice([-1,1]); a=ARMS[k]; ad(f'Gras{r.integers(3)}',t*np.cos(a)-v*np.sin(a),t*np.sin(a)+v*np.cos(a),.05,j(3),s=r.uniform(.3,.6))
    return L
VOLK='menschen'
DATEI=lambda n:n if n!='land' else 'land_'+VOLK
def groundmesh(n,mat):
    H=np.load(OUT+f'T_{DATEI(n)}_H.npy'); st=H.shape[1]//1024; H=cv2.resize(H,(H.shape[1]//st,H.shape[0]//st),interpolation=cv2.INTER_AREA); h,w=H.shape
    if n=='disc': x=(np.arange(w)+.5)/w*33-16.5; y=16.5-(np.arange(h)+.5)/h*33
    if n=='arm': x=(np.arange(w)+.5)/w*31+15; y=(.5-(np.arange(h)+.5)/h)*31*h/w
    if n=='land': x=(np.arange(w)+.5)/w*84; y=84-(np.arange(h)+.5)/h*84
    X,Y=np.meshgrid(x,y); P=np.stack([X,Y,H],-1).reshape(-1,3); U=np.stack(np.meshgrid((np.arange(w)+.5)/w,1-(np.arange(h)+.5)/h),-1).reshape(-1,2)
    i=np.arange(h-1)[:,None]*w+np.arange(w-1); F=np.stack([i,i+w,i+w+1,i+1],-1).reshape(-1,4); R=np.hypot(P[:,0],P[:,1])
    k=np.ones(len(P),bool)
    if n=='disc': k=R<15.95
    if n=='arm': k=(P[:,0]>15.0)&(np.abs(P[:,1])<6.15)
    if n=='land': k=R>45.0+noise3(P*[.5,.5,0]+3,2)*.5; P[:,2]-=sm(46.6,45.2,R)*.25; from ground import hoehe; P[:,2]+=hoehe(P[:,0],P[:,1])
    F=F[k[F].all(1)]; ids=np.unique(F); mp=np.zeros(len(P),int); mp[ids]=np.arange(len(ids)); F2=mp[F]; return mesh('Boden_'+n,P[ids],F2,U[F.ravel()],mat)
WR=pi/2  # Sektor nach Nordwest (Team Blau) drehen
def build(bridge=0.,cull=None,skip=()):
    from mathutils import Matrix,Euler
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; banner_tex(); K=kit(); W=Matrix.Rotation(WR,4,'Z'); D=Matrix.Rotation(bridge,4,'Z')
    def ob(me,m): o=bpy.data.objects.new(me.name,me); o.matrix_world=m; sc.collection.objects.link(o); return o
    def put(n,m,a,b,c):
        if skip and n.startswith(skip): return
        p=m.translation
        if cull and (abs(p[0]-cull[0])>cull[2]*.72+7 or p[1]-cull[1]>cull[2]*.55+8 or p[1]-cull[1]<-cull[2]*.42-12): return
        if n.startswith('Feuer'): m=Matrix.LocRotScale(m.translation,Euler((-.5,0,0)),(a,b,c))
        ob(K[n],m)
        if n.startswith('Feuer'): li=bpy.data.lights.new('F','POINT'); li.color=(1,.45,.13) if n=='FeuerWarm' else (1.,.62,.28); li.energy=170 if n=='FeuerWarm' else 60; li.shadow_soft_size=.25; o=bpy.data.objects.new('F',li); o.location=m.translation+__import__('mathutils').Vector((0,-.2,.9)); sc.collection.objects.link(o)
    for n,x,y,z,rx,ry,rz,a,b,c,g in layout():
        m=Matrix.LocRotScale((x,y,z),Euler((rx,ry,rz)),(a,b,c)); m=(D if g=='dreh' else Matrix())@m
        for k4 in(range(4) if g=='land' else(0,)): put(n,Matrix.Rotation(k4*pi/2,4,'Z')@W@m,a,b,c)
    ob(groundmesh('disc',ground_mat('disc',True)),W@D); am=groundmesh('arm',ground_mat('arm'))
    for a in ARMS: ob(am,W@D@Matrix.Rotation(a,4,'Z')@Matrix.Translation((0,0,-.03)))
    ld=groundmesh('land',ground_mat('land',False))
    for k in range(4): ob(ld,Matrix.Rotation(k*pi/2,4,'Z')@W)
    q=np.array([[-90,-90,0],[90,-90,0],[90,90,0],[-90,90,0]],np.float32)
    for i,z in () if skip else enumerate((-6.5,-10.5,-15.)): ob(mesh('Dunst',q,np.array([[0,1,2,3]]),None,mist_mat(i)),Matrix.Translation((0,0,z)))
    b=M('Tiefe'); ob(mesh('Tiefe',q*2,np.array([[0,1,2,3]]),None,b.out(b.n('BsdfDiffuse',{0:lin(DEEP)}).outputs[0])),Matrix.Translation((0,0,-30)))
    li=bpy.data.lights.new('Quelle','POINT'); li.color=(1.,.86,.6); li.energy=60; li.shadow_soft_size=.8; o=bpy.data.objects.new('Q',li); o.location=(0,0,3.9); sc.collection.objects.link(o)
    su=bpy.data.lights.new('Sonne','SUN'); su.energy=5.6; su.color=(1.,.80,.57); su.angle=math.radians(2.2); o=bpy.data.objects.new('Sonne',su); d=np.array([-.66,.42,.62]); from mathutils import Vector; o.rotation_euler=Vector(d).to_track_quat('Z','Y').to_euler(); sc.collection.objects.link(o)
    w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.40,.54,.80,1); w.node_tree.nodes['Background'].inputs[1].default_value=.95
    return sc
VIEW={'haupt':(-23,22,42),'scheibe':(-2,1,30),'land':(-37,38,34),'nah':(-12,14,20),'boden':(4,-6,22),'weit':(-14,14,68)}
def camera(sc,x,y,d,w,h):
    a=math.radians(52); c=bpy.data.cameras.new('C'); c.sensor_fit='VERTICAL'; c.angle_y=math.radians(38); c.clip_end=400; o=bpy.data.objects.new('C',c); o.location=(x,y-math.cos(a)*d,math.sin(a)*d); o.rotation_euler=(pi/2-a,0,0); sc.collection.objects.link(o); sc.camera=o; sc.render.resolution_x=w; sc.render.resolution_y=h
def grade(p,q):
    """Nur Bildnachbearbeitung, die auch im Spiel laeuft: Leuchten, Tonwertkurve, Randabdunklung"""
    a=cv2.imread(p,cv2.IMREAD_UNCHANGED)[...,:3].astype(np.float32)/65535; h,w=a.shape[:2]; s=cv2.resize(a,(w//4,h//4),interpolation=cv2.INTER_AREA); b=np.maximum(s-.72,0)*2.2; b=sum(cv2.GaussianBlur(b,(0,0),k*w/1920) for k in(3,9,24))/3; a=a+cv2.resize(b,(w,h))*.95
    a=np.clip(a,0,1.5)*1.04; a=a*(1-.26*(1-np.minimum(a,1))); lu=a.mean(-1,keepdims=True); a=a*(1+(np.array([.055,.0,-.045],np.float32))*(1-np.clip(lu*2.2,0,1))); g=a.mean(-1,keepdims=True); a=g+(a-g)*1.04; y,x=np.mgrid[0:h,0:w]; v=1-.30*sm(.55,1.15,np.hypot((x/w-.5)*1.7,(y/h-.5)*1.6)); cv2.imwrite(q,(np.clip(a*v[...,None],0,1)*255).astype(np.uint8),[1,93])
if __name__=='__main__':
    v=sys.argv[1].split(','); cl=VIEW[v[0]] if len(v)==1 else None; w=int(sys.argv[2]); sp=int(sys.argv[3]); t=time.time(); sc=build(float(os.environ.get('DREH','0')),cl); print('Aufbau',round(time.time()-t,1),len(sc.objects))
    sc.render.engine='CYCLES'; cy=sc.cycles; cy.device='CPU'; cy.samples=sp; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.03; cy.use_denoising=True; cy.max_bounces=4; cy.diffuse_bounces=2; cy.glossy_bounces=2; cy.transparent_max_bounces=24; cy.sample_clamp_indirect=4; sc.render.use_persistent_data=True; sc.view_settings.view_transform='Standard'; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_depth='16'; sc.view_settings.exposure=float(os.environ.get('EXP','0'))
    for n in v:
        t=time.time(); camera(sc,*VIEW[n],w,w*9//16); sc.render.filepath=f'/root/w/r_{n}.png'; bpy.ops.render.render(write_still=True); grade(f'/root/w/r_{n}.png',f'/root/w/r_{n}.jpg'); print(n,round(time.time()-t,1))
