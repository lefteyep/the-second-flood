# Kleine Karte der Hirschkarte, beide Oberflächen. Aufruf im Hauptordner des Spiels: python3 einbau_karte.py . Die kleine Karte des Hafens muss schon eingebaut sein.
def tu(p,paare):
    s=open(p).read()
    if 'karte-hirsch' in s: raise SystemExit('schon eingebaut')
    for a,b in paare:
        if s.count(a)!=1: raise SystemExit(f'{p}: Stelle {s.count(a)} mal gefunden, nichts geschrieben: {a}')
        s=s.replace(a,b)
    return p,s
neu=[tu('game/js/ui/minimap.js',[
 ("from './karte-hafen.js';","from './karte-hafen.js';\nimport { istHirsch, hirsch } from './karte-hirsch.js';"),
 ("else if (istHafen(sim)) hafen(g, sim, S / 2, K);","else if (istHafen(sim)) hafen(g, sim, S / 2, K); else if (istHirsch(sim)) hirsch(g, sim, S / 2, K);"),
]),tu('game/js/ui2/karte.js',[
 ("from '../ui/karte-hafen.js';","from '../ui/karte-hafen.js';\nimport { istHirsch, hirsch } from '../ui/karte-hirsch.js';"),
 ("if (istHafen(sim)) hafen(g, sim, C, K);","if (istHafen(sim)) hafen(g, sim, C, K); else if (istHirsch(sim)) hirsch(g, sim, C, K);"),
 ("else if (ct >= 0 && !istHafen(sim)) {","else if (ct >= 0 && !istHafen(sim) && !istHirsch(sim)) {"),
])]
for p,s in neu: open(p,'w').write(s)
print('eingebaut')
