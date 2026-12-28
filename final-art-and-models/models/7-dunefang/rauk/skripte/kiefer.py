"""python kiefer.py IN.json OUT.json : jaw for the head sculpted from the painted sheet (schnauze.py). Its mouth stands as painted, a snarl with the
fangs just apart, and that is 0 degrees here. Calm clips move a few degrees around it, blows, howls and deaths tear it open further. The jaw is set
anew from the head: head matrix, then a turn about the new jaw joint (schnauze.JAW). Bank matrices are skin matrices (3 x 4, Y up, Z forward)."""
import os,sys,json,shutil,numpy as np
src,out=sys.argv[1:3]
b=json.load(open(src)); a=np.fromfile(src[:-4]+'bin',np.float32).reshape(-1,b['joints'],3,4).astype(float); h,j=(b['names'].index(k) for k in('head','jaw'))
import schnauze; g=schnauze.JAW*.0041; p=np.array([g[1],g[2],g[0]])
R=np.einsum('nji,njk->nik',a[:,h,:,:3],a[:,j,:,:3]); cur=np.degrees(np.arctan2(-R[:,1,2],R[:,2,2]))          # old opening, + is open
for c in b['clips']:
    s=slice(c['start'],c['start']+c['frames']); calm=c['name'].rstrip('23') in('idle','ready','walk','run','brace','awe'); o=cur[s]
    new=np.clip(.35*(o-o.mean())+4,0,11) if calm else np.clip(.75*(o-np.percentile(o,10))+4,-1,26)
    t=np.radians(new); C,S=np.cos(t),np.sin(t); Z,O=0*t,0*t+1; D=np.stack([O,Z,Z,Z,C,-S,Z,S,C],-1).reshape(-1,3,3); M=a[s,h].copy(); a[s,j,:,:3]=M[:,:,:3]@D; a[s,j,:,3]=M[:,:,3]+np.einsum('nij,nj->ni',M[:,:,:3],p-np.einsum('nij,j->ni',D,p))
    print(c['name'],o.min().round(),o.max().round(),'->',new.min().round(),new.max().round(),end=' | ')
# the head up: from the 50 degree camera a lowered head shows only brow and crown
g=json.load(open('/mnt/project-files/footmen/modelle/rauk/gelenke.json'))['gelenke']['head']; p=np.array([g[1],g[2],g[0]]); UP={'victory':-10,'victory2':-16,'awe':0,'cast':0,'castw':4}      # degrees up; the entrance and victory films look from below, there a raised head hides the ears and shortens the muzzle
def turn(deg): H=np.radians(-deg); C,S=np.cos(H),np.sin(H); D=np.array([[1,0,0],[0,C,-S],[0,S,C]]); M=np.eye(4); M[:3,:3]=D; M[:3,3]=p-D@p; return M
F=lambda m:np.concatenate([m,np.tile([[[0,0,0,1.]]],(len(m),1,1))],1)
for c in b['clips']:
    if c['name'].startswith(('death','swept')): continue
    D4=turn(UP.get(c['name'],13))
    s=slice(c['start'],c['start']+c['frames']); h0=F(a[s,h]); L=h0@D4@np.linalg.inv(h0)
    for k in('head','jaw','earL','earR'): i=b['names'].index(k); a[s,i]=(L@F(a[s,i]))[:,:3]
json.dump(b,open(out,'w')); a.astype(np.float32).tofile(out[:-4]+'bin')
