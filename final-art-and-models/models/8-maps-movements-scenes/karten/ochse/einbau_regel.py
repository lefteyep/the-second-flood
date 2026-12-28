# Baut die Kippregel der Ochsenkarte in game/js ein. Aufruf im Hauptordner des Spiels: python3 einbau_regel.py . Der Hafen muss schon eingebaut sein (offener Boden).
p='game/js/sim/sim.js'; s=open(p).read()
if 'ochse.js' in s: raise SystemExit('schon eingebaut')
for a,b,n in [
 ("import { createHafen,","import { createOchse, ochseTakt, ochseRutscht } from './ochse.js';\nimport { createHafen,",1),
 ("this.hafen = createHafen(this);","this.ochse = createOchse(this); this.hafen = createHafen(this);",1),
 ("BODEN.offen = this.hafen.R.an","BODEN.offen = this.ochse.R.an || this.hafen.R.an",2),
 (" hafenTakt(this);"," hafenTakt(this); ochseTakt(this);",1),
 ("if (!L[i].dead) this.moveUnit(L[i]); if (this.over) return;","if (!L[i].dead) this.moveUnit(L[i]); if (this.over) return; ochseRutscht(this);",1),
]:
    if s.count(a)!=n: raise SystemExit(f'{p}: Stelle {s.count(a)} mal gefunden, nichts geschrieben: {a}')
    s=s.replace(a,b)
open(p,'w').write(s); print('eingebaut')
