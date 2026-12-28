# Baut die Hammerregel in game/js/sim ein. Aufruf im Hauptordner des Spiels: python3 einbau.py . Geht vor oder nach flut.patch.
import re
p='game/js/sim/sim.js';s=open(p).read()
if 'hammer.js' in s: raise SystemExit('schon eingebaut')
def r(a,b):
    global s
    if s.count(a)!=1: raise SystemExit(f'Stelle {s.count(a)} mal gefunden, nichts geschrieben: {a}')
    s=s.replace(a,b)
r("import { Nav, REST, inCanyon } from './nav.js';","import { Nav, REST, inCanyon } from './nav.js';\nimport { createHammer, hammerTakt, hammerEinheit, hammerSperre } from './hammer.js';")
r("this.brain = createBrain(this);","this.brain = createBrain(this); this.hammer = createHammer(this);")
r("this.updateBridge(); this.economy();","this.updateBridge(); hammerTakt(this); if (this.over) return; this.economy();")
r("this.think(u); if (this.over) return;","if (hammerEinheit(this, u)) continue; this.think(u); if (this.over) return; if (this.hammer.R.an) hammerSperre(this, u);")
open(p,'w').write(s); print('eingebaut')
