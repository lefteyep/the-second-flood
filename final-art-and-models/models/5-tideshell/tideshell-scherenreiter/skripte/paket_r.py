"""python paket.py [NAME GROESSE STUFEN] : out/Krabbe.fig + Texturen -> spiel/TS_HarpoonCrab.glb + .json (SKELETT.md, LOD0..)"""
import os,sys,json,rbau as bau,kit
os.environ['RIG']='rbau'; sys.modules['kit']=kit; bau.kit=kit
import orcglb
def tun(out,size,lv):
    orcglb.write('Reiter',out,size,lv); C=kit.CLIPS; d=lambda c:round((C[c][1]-1)/30,4); K=bau.KR
    js=dict(walkSpeed=round(bau.S_*K/(bau.DU*d('walk')),4),maxRate=1.6,height=round(float(open('out/Reiter.txt').read().split(',')[2]),2),hitFrac=.42,speed={'panic':round(1.15*K/(.52*d('panic')/3),2)},hit={'attack':.42,'attack2':.5},deathLand={'death':.55},clips={c:d(c) for c in C}); json.dump(js,open(out[:-3]+'json','w'),indent=1); print(js)
if __name__=='__main__': os.makedirs('spiel',exist_ok=True); tun('spiel/TS_CrabRider.glb',2048,[1]); tun('spiel/TS_CrabRider_voll.glb',int(os.environ.get('VOLL','4096')),[0])
