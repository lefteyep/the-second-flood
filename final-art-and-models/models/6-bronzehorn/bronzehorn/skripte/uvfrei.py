"""python3 uvfrei.py in.glb [out.glb x0 x1 y0 y1] : finds places of the body whose texture pieces lie on top of each other (folded cloth) and gives them their own room in a free part of the sheet; moved only, not turned, so relief stays right"""
import sys,numpy as np,glbsicht as g
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
def lage(G,l=0):
    P,N,U,F=G.mesh(l); H,W=G.img([x['name'] for x in G.j['images']].index('base')).shape[:2]; return P,N,U,F,W,H
def konflikt(P,U,F,W,H,S):
    """pairs of triangles that share texels but lie far apart on the body"""
    tu=U*[W,H]; a=[];b=[];c=[]
    for i in S:
        f=F[i]; v=tu[f]; lo=np.ceil(v.min(0)-.5).astype(int); hi=np.floor(v.max(0)-.5).astype(int)
        if (hi<lo).any(): continue
        gx,gy=np.meshgrid(np.arange(lo[0],hi[0]+1)+.5,np.arange(lo[1],hi[1]+1)+.5); D=(v[1,1]-v[2,1])*(v[0,0]-v[2,0])+(v[2,0]-v[1,0])*(v[0,1]-v[2,1])
        if abs(D)<1e-6: continue
        p=((v[1,1]-v[2,1])*(gx-v[2,0])+(v[2,0]-v[1,0])*(gy-v[2,1]))/D; q=((v[2,1]-v[0,1])*(gx-v[2,0])+(v[0,0]-v[2,0])*(gy-v[2,1]))/D; m=(p>1e-4)&(q>1e-4)&(1-p-q>1e-4)
        if m.any(): p,q=p[m],q[m]; a.append((gy[m].astype(int)*W+gx[m].astype(int))); b.append(np.full(len(p),i)); c.append(p[:,None]*P[f[0]]+q[:,None]*P[f[1]]+(1-p-q)[:,None]*P[f[2]])
    a,b,c=map(np.concatenate,(a,b,c)); o=np.lexsort((b,a)); a,b,c=a[o],b[o],c[o]; out=[]
    for k in range(1,6):
        s=np.flatnonzero((a[k:]==a[:-k])&(np.linalg.norm(c[k:]-c[:-k],axis=1)>.012)); out.append(np.c_[b[s],b[s+k]])
    e=np.concatenate(out); e.sort(1); e,n=np.unique(e,axis=0,return_counts=True); return e[n>=3],n[n>=3],len(a)
def loese(G,lockt):
    P,N,U,F,W,H=lage(G); tu=U[F]*[W,H]; S=np.flatnonzero(~lockt); e,n,tot=konflikt(P,U,F,W,H,S); fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); e1,e2=tu[:,1]-tu[:,0],tu[:,2]-tu[:,0]; sg=np.sign(e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0]); return P,N,U,F,W,H,e,n,tot,sg
def locks(U,F,W,H):
    tu=U[F]*[W,H]; e1,e2=tu[:,1]-tu[:,0],tu[:,2]-tu[:,0]; ar=np.abs(e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0])/2; ij=np.clip((tu.mean(1)/16).astype(int),0,[W//16-1,H//16-1]); d=np.zeros((H//16,W//16)); np.add.at(d,(ij[:,1],ij[:,0]),ar/256); return d[ij[:,1],ij[:,0]]>4
if __name__=='__main__':
    G=g.G(sys.argv[1]); P,N,U,F,W,H=lage(G); L=locks(U,F,W,H)|(U[F].mean(1)[:,1]>.8); P,N,U,F,W,H,e,n,tot,sg=loese(G,L); s2=np.sign(np.median(sg[~L])) ; print(sys.argv[1],'pairs',len(e),'double texels',n.sum(),'of',tot,'winding main',s2,'both same',int((sg[e[:,0]]==sg[e[:,1]]).sum()),'minority tris in conflict',len(np.unique(e[sg[e]!=s2])),'all in conflict',len(np.unique(e)))
    if len(sys.argv)>2:
        import json,struct,io; from PIL import Image
        out,x0,x1,y0,y1=sys.argv[2],*map(int,sys.argv[3:7]); w=dict(zip(map(tuple,e),n)); deg={}; nb={}
        for (a,b),k in w.items(): nb.setdefault(a,{})[b]=k; nb.setdefault(b,{})[a]=k
        mv=[]
        while True:
            q=[(sum(v.values()),k) for k,v in nb.items() if v]
            if not q: break
            k=max(q)[1]; mv.append(k)
            for b in nb.pop(k): nb[b].pop(k,None)
        tu=U*[W,H]; names=[x['name'] for x in G.j['images']]; I={k:G.img(names.index(k)).copy() for k in names}; X,Y,hh=x0+4,y0+4,0; nP=len(P); neu=[]; nu=[]; F2=F.copy(); R=[]
        for t in sorted(mv,key=lambda t:-np.ptp(tu[F[t]][:,1])):
            v=tu[F[t]]; lo=np.floor(v.min(0)).astype(int)-4; hi=np.ceil(v.max(0)).astype(int)+4; s=hi-lo
            if X+s[0]>x1-4: X=x0+4; Y+=hh; hh=0
            assert Y+s[1]<y1-4,'no room'
            R.append((lo,s,X,Y)); d=np.array([X,Y])-lo; nu.append(v+d); F2[t]=nP+len(neu)+np.arange(3); neu+=F[t].tolist(); X+=s[0]; hh=max(hh,s[1])
        for k in names:
            im=I[k]; f=im.shape[1]/W; o=im.copy()
            for lo,s,a,b in R:
                yy,xx=np.mgrid[0:max(1,round(s[1]*f)),0:max(1,round(s[0]*f))]; sy=np.clip((lo[1]*f+yy).astype(int),0,im.shape[0]-1); sx=np.clip((lo[0]*f+xx).astype(int),0,im.shape[1]-1); o[(b*f+yy).astype(int),(a*f+xx).astype(int)]=im[sy,sx]
            I[k]=o
        j=G.j; p=j['meshes'][0]['primitives'][0]; at=p['attributes']; new={}; ne=np.array(neu)
        for k,ai in at.items():
            a=g.acc(j,G.b,ai); z=a[ne]; z=(np.concatenate(nu)/[W,H]).astype(a.dtype) if k=='TEXCOORD_0' else z; c=np.r_[a,z]; new[j['accessors'][ai]['bufferView']]=c.tobytes(); j['accessors'][ai]['count']=len(c); assert not j['accessors'][ai].get('byteOffset') and not j['bufferViews'][j['accessors'][ai]['bufferView']].get('byteStride')
        a=g.acc(j,G.b,p['indices']); new[j['accessors'][p['indices']]['bufferView']]=F2.astype('<u4').tobytes(); assert j['accessors'][p['indices']]['componentType']==5125
        for i,x in enumerate(j['images']): B=io.BytesIO(); Image.fromarray(I[x['name']]).save(B,'WEBP',quality=92,method=4,exact=True); new[x['bufferView']]=B.getvalue()
        bb=bytearray()
        for i,v in enumerate(j['bufferViews']):
            raw=new.get(i) or bytes(G.b[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']])
            while len(bb)%4: bb.append(0)
            v['byteOffset']=len(bb); v['byteLength']=len(raw); bb.extend(raw)
        while len(bb)%4: bb.append(0)
        j['buffers']=[{'byteLength':len(bb)}]; J=json.dumps(j,separators=(',',':')).encode(); J+=b' '*(-len(J)%4); open(out,'wb').write(struct.pack('<III',0x46546C67,2,28+len(J)+len(bb))+struct.pack('<II',len(J),0x4E4F534A)+J+struct.pack('<II',len(bb),0x004E4942)+bytes(bb)); print('moved',len(mv),'triangles, used down to row',Y+hh)
