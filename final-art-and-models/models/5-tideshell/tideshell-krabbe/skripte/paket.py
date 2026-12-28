"""python paket.py [NAME GROESSE STUFEN] : out/Krabbe.fig + Texturen -> spiel/TS_HarpoonCrab.glb + .json (SKELETT.md, LOD0..)"""
import os,sys,json,bau,kit
os.environ['RIG']='bau'; sys.modules['kit']=kit; bau.kit=kit
import orcglb
def tun(out,size,lv):
    n=orcglb.write('Krabbe',out,size,lv); C=kit.CLIPS; d=lambda c:round((C[c][1]-1)/30,4)
    js=dict(walkSpeed=round(1.25/(.6*d('walk')),4),maxRate=1.6,height=4.49,hitFrac=.33,speed={'panic':round(1.5/(.55*d('panic')/3),2)},hit={'attack':.33,'attack2':.47},deathLand={'death':.7},muzzle=[0,3.31,3.16],clips={c:d(c) for c in C}); json.dump(js,open(out[:-3]+'json','w'),indent=1)
if __name__=='__main__': os.makedirs('spiel',exist_ok=True); tun('spiel/TS_HarpoonCrab.glb',2048,[1]); tun('spiel/TS_HarpoonCrab_voll.glb',4096,[0])
