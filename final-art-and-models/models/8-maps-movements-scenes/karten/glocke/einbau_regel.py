# Baut die Glockenregel in game/js/sim ein. Aufruf im Hauptordner des Spiels: python3 einbau_regel.py . Reihenfolge: regelpaket-14.patch, dann die Karten.
p='game/js/sim/sim.js';s=open(p).read()
if 'glocke.js' in s: raise SystemExit('schon eingebaut')
def r(a,b):
    global s
    if s.count(a)!=1: raise SystemExit(f'Stelle {s.count(a)} mal gefunden, nichts geschrieben: {a}')
    s=s.replace(a,b)
r("import { Nav, REST, inCanyon } from './nav.js';","import { Nav, REST, inCanyon } from './nav.js';\nimport { createGlocke, glockeTakt, glockeTod, glockeDreht } from './glocke.js';")
r("this.brain = createBrain(this);","this.brain = createBrain(this); this.glocke = createGlocke(this);")
r("this.updateBridge(); ","this.updateBridge(); glockeTakt(this); ")
r("if (this.corpses.length > 40) this.corpses.shift(); }","if (this.corpses.length > 40) this.corpses.shift(); if (!silent) glockeTod(this, u); }")
r("for (const q of this.corpses) if (onTurntable(q.x, q.z, oc, os)) rot(q);","for (const q of this.corpses) if (onTurntable(q.x, q.z, oc, os)) rot(q); glockeDreht(this, rot, (x, z) => onTurntable(x, z, oc, os));")
open(p,'w').write(s); print('eingebaut')
