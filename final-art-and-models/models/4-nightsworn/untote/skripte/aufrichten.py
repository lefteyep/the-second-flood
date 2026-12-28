"""python aufrichten.py <Figur> <Ordner alt> <Ordner neu> : richtet Oberkoerper und Kopf in den fertigen Bewegungen auf, ohne sie neu zu rechnen.
Je Bild wird die Neigung nach vorn gegen die Ruhehaltung gemessen und um einen festen Anteil verringert; Beine und Huefte bleiben. Im Tod und beim Weggespueltwerden laeuft der Anteil in 8 Bildern aus."""
import sys,json,shutil,numpy as np
n,A,B=sys.argv[1:4]
W=dict(GraveGuard=dict(rumpf=.45,schlag=.15,kopf=.80),GraveGhoul=dict(rumpf=.70,schlag=.35,kopf=.80),CryptColossus=dict(rumpf=.75,schlag=.20,kopf=.9,fest=10))[n]
j=json.load(open(f'{A}/{n}.json'));nm=j['names'];K=len(nm);T=sum(c['frames'] for c in j['clips']);M=np.fromfile(f'{A}/{n}.bin',np.float32).reshape(T,K,3,4).astype(np.float64)
f=json.load(open(f'{A}/fig_{n}.json'));ort={k:[h[1],h[2],h[0]] for k,h in zip(f['names'],f['heads'])}      # Datei: links, oben, vorn
unten=[k for k in nm if k in('spine','chest','neck','head','jaw','capeA','capeB','lamp') or k.startswith(('arm','fore','hand','item'))]
g=np.zeros(T);gs=np.zeros(T)
for c in j['clips']:
    s=slice(c['start'],c['start']+c['frames']);t=np.arange(c['frames']);tod=c['name'].startswith(('death','swept','lie','corpse'));w=np.clip(1-t/8,0,1) if tod else np.ones(len(t));g[s]=w;gs[s]=w*(W['schlag'] if c['name'].startswith(('attack','cast','ult')) else W['rumpf'])
def heben(ziele,mass,dreh,anteil,fest=0.):
    """dreht die Gelenke `ziele` um den Ort des Gelenks `dreh`, so dass die Neigung von `mass` um `anteil` sinkt"""
    d=M[:,nm.index(mass),:,2];d=d/np.linalg.norm(d,axis=1)[:,None];p=np.arcsin(np.clip(-d[:,1],-1,1));w=np.maximum(p,0)*anteil+np.radians(fest)      # fest: Grad, die er immer weiter zuruecklehnt
    a=np.cross(d,[0,1.,0]);l=np.linalg.norm(a,axis=1);w=w*np.clip((l-.1)/.3,0,1);a/=np.maximum(l,1e-6)[:,None]
    X=np.zeros((T,3,3));X[:,0,1],X[:,0,2],X[:,1,0],X[:,1,2],X[:,2,0],X[:,2,1]=-a[:,2],a[:,1],a[:,2],-a[:,0],-a[:,1],a[:,0];R=np.eye(3)+np.sin(w)[:,None,None]*X+(1-np.cos(w))[:,None,None]*(X@X)
    q=M[:,nm.index(dreh)];o=(q[:,:,:3]@np.array(ort[dreh]))+q[:,:,3]
    for k in ziele: i=nm.index(k);M[:,i,:,3]=np.einsum('tab,tb->ta',R,M[:,i,:,3]-o)+o;M[:,i,:,:3]=R@M[:,i,:,:3]
    return np.degrees(p),np.degrees(w)
def zeig(t,p,w):
    for c in j['clips'][:12]: s=slice(c['start'],c['start']+c['frames']);print(t,c['name'],'Neigung',p[s].mean().round(),'davon weg',w[s].mean().round())
zeig('Rumpf',*heben(unten,'chest','spine',gs,W.get('fest',0)*gs/W['rumpf']))
if 'neck' in ort: heben(['neck','head','jaw'],'neck','neck',g*W['kopf']*.6)
zeig('Kopf',*heben(['head','jaw'],'head','head',g*W['kopf']))
M.astype(np.float32).tofile(f'{B}/{n}.bin');shutil.copy(f'{A}/{n}.json',f'{B}/{n}.json')
