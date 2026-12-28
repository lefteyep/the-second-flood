"""python3 spielangaben.py : writes the game's data file (.json) beside each finished figure and says which unit it is in the game"""
import json
Z='/mnt/project-files/footmen/modelle/'; B=Z+'bewegungen/duenenfang-aufrecht/fertig/'
for o,b,f,e,h in(('salzhyaene','salzhyaene','DF_SkullHyena','HE_Hekka',2.35),('hyaene-krieger','hyaene-krieger','DF_Hyena','DF_HyenaWarrior',2.0),('klingenwolf','klingenwolf','DF_BladeWolf','DF_WolfBlade',2.05),('stosszahnwerfer','stosszahnwerfer','DF_TuskThrower','DF_TuskThrower',2.05),('salzrufer','salzrufer','DF_SaltCaller','DF_SaltCaller',2.05)):
    d=json.load(open(B+b+'.json')); c={k['name']:k for k in d['clips']}; fps=d['fps']; sp={n:k['speed'] for n,k in c.items() if 'speed' in k}
    m=dict(unit=e,walkSpeed=sp.get('walk',1.5),maxRate=1.8,hitFrac=.41,speed=sp,hit={n:k['hit'] for n,k in c.items() if 'hit' in k},deathLand={n:round(k['land']/fps,4) if k['land']>10 else k['land'] for n,k in c.items() if 'land' in k},clips={n:round(k['frames']/fps,4) for n,k in c.items()},doppelseitig=True)
    json.dump(m,open(f'{Z}duenenfang/{o}/spiel/{f}.json','w')); print(e,m['walkSpeed'],m['hit'],m['deathLand'])
