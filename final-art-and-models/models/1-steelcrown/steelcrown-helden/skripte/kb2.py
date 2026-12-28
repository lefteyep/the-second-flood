"""python3 kb2.py tam|orv q s : head sheet above, own head below, in one soft light like the painting's"""
import sys,os,numpy as np,ek; from PIL import Image; import tv,kopfk
LI=((-1.9,2.6,2.7,62,2.4),(1.9,2.2,2.0,34,2.4),(.9,-2.0,3.0,14,1.6))
def welt(): tv.bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value=.62
def bilder(k,S,vs='fsb'):
    c=kopfk.C[k]; K=c['K']; w,h=560,700; f=np.load(f'ges/{k}k_fit.npz'); nz=float(f['side']); H=kopfk.Head(k+'k',c['cx'],c['top'],195.,K); zz=H.pix(H.fit)[2]; mz=zz[(np.abs(H.fit[:,0])<1)&(H.fit[:,1]>-4)].max(); xs=nz-float(f['s'])*mz+c['nose']/K; o={}
    import re,inspect
    for v,yaw,cx in(('f',0,c['cx']),('s',90,xs),('b',180,c['cxB'])):
        if v not in vs: continue
        sx=c['cx'] if v=='f' else 830 if v=='s' else c['cxB']; off=(sx-cx)*K; tv.V['B']=(yaw,0,off,195-(20+h/2-c['top'])*K,w*K,h*K); tv.LI=LI; tv.shot('B',S/K,f'o_K{k}{v}.png'); o[v]=(np.asarray(Image.open(f'o_K{k}{v}.png').convert('RGBA')),sx)
    return o
if __name__=='__main__':
    k,q,S=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]); ek.Q=q; P=getattr(kopfk,k)()
    for p in P:
        if not hasattr(p,'mat'): p.mat='skin'
    tv.setup(P); welt(); next(n for n in tv.bpy.data.materials['fig'].node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Specular IOR Level'].default_value=.14; I=Image.open(f'bl/{kopfk.C[k]["sheet"]}.png').convert('RGB'); T=[]
    for v,(m,sx) in bilder(k,S,sys.argv[4] if len(sys.argv)>4 else 'fsb').items():
        m=Image.fromarray(m); b=Image.new('RGBA',m.size,(112,112,112,255)); b.alpha_composite(m); a=I.crop((int(sx-280),20,int(sx+280),720)).resize(m.size,3); T.append(np.vstack([np.asarray(a),np.asarray(b.convert('RGB'))]))
    Image.fromarray(np.hstack(T)).save(f'kbild_{k}.png')
