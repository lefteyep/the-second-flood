import os,sys,json; os.environ['RIG']='pbau'; os.environ['OUTD']='/root/p/spiel_roh'
import pbau as bau,kit
bau.kit=kit; bau.GLOW=1; bau.LEUCHT='wasser'; import orcglb
orcglb.write('Priester','spiel/roh.glb',2048,[0]); C=kit.CLIPS; d=lambda c:round((C[c][1]-1)/30,4)
js=dict(walkSpeed=round(bau.S_/(bau.DU*d('walk')),4),maxRate=1.6,height=1.8,hitFrac=.46,speed={'panic':round(bau.SP*0+.98/(.46*d('panic')),2)},hit={'attack':.46,'attack2':.5,'cast':.5},deathLand={'death':.8},clips={c:d(c) for c in C})
json.dump(js,open('spiel/TS_TidePriestess.json','w'),indent=1); print(js)
