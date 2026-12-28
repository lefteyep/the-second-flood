"""python3 kbild.py tam|orv q : head sheet above, own head at the same angle and size below"""
import sys,numpy as np,ek; from PIL import Image; import tv,kopfk
k,q=sys.argv[1],float(sys.argv[2]); ek.Q=q; P=getattr(kopfk,k)()
for p in P:
    if not hasattr(p,'mat'): p.mat='skin'
c=kopfk.C[k]; K=c['K']; tv.setup(P); tv.bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value=.42; I=Image.open(f'bl/{c["sheet"]}.png').convert('RGB'); w,h=560,700; T=[]; f=np.load(f'ges/{k}k_fit.npz')
nz=float(f['side']); H=kopfk.Head(k+'k',c['cx'],c['top'],195.,K); zz=H.pix(H.fit)[2]; mz=zz[(np.abs(H.fit[:,0])<1)&(H.fit[:,1]>-4)].max(); xs=nz-float(f['s'])*mz+c['nose']/K     # sheet column of f = 0
for v,yaw,cx in(('f',0,c['cx']),('s',90,xs),('b',180,c['cxB'])):
    sx=c['cx'] if v=='f' else 830 if v=='s' else c['cxB']; off=(sx-cx)*K; tv.V['B']=(yaw,0,off,195-(20+h/2-c['top'])*K,w*K,h*K); tv.shot('B',float(sys.argv[3])/K if len(sys.argv)>3 else 1./K,f'o_K{v}.png'); m=Image.open(f'o_K{v}.png').convert('RGBA'); b=Image.new('RGBA',m.size,(112,112,112,255)); b.alpha_composite(m); a=I.crop((int(sx-w/2),20,int(sx+w/2),20+h)).resize(m.size,3); T.append(np.vstack([np.asarray(a),np.asarray(b.convert('RGB'))]))
Image.fromarray(np.hstack(T)).save(f'kbild_{k}.png')
