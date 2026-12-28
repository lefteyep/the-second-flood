# Kleine Karte von „The First King“, beide Oberflächen. Aufruf im Hauptordner des Spiels: python3 einbau_karte.py . Die kleinen Karten von Amboss, Hafen und Hirsch müssen schon eingebaut sein.
def tu(p,paare):
    s=open(p).read()
    if 'karte-glocke' in s: raise SystemExit('schon eingebaut')
    for a,b in paare:
        if s.count(a)!=1: raise SystemExit(f'{p}: Stelle {s.count(a)} mal gefunden, nichts geschrieben: {a}')
        s=s.replace(a,b)
    return p,s
neu=[tu('game/js/ui/minimap.js',[
 ("from './karte-hirsch.js';","from './karte-hirsch.js';\nimport { istGlocke, grab, glocke } from './karte-glocke.js';"),
 ("if (eisen) schlacke(g, S / 2, K);","if (eisen) schlacke(g, S / 2, K); else if (istGlocke(sim)) grab(g, S / 2, K);"),
 ("else if (istHirsch(sim)) hirsch(g, sim, S / 2, K);","else if (istHirsch(sim)) hirsch(g, sim, S / 2, K); else if (istGlocke(sim)) glocke(g, sim, S / 2, K);"),
]),tu('game/js/ui2/karte.js',[
 ("from '../ui/karte-hirsch.js';","from '../ui/karte-hirsch.js';\nimport { istGlocke, grab, glocke } from '../ui/karte-glocke.js';"),
 ("if (eisen) schlacke(g, C, K);","if (eisen) schlacke(g, C, K); else if (istGlocke(sim)) grab(g, C, K);"),
 ("else if (istHirsch(sim)) hirsch(g, sim, C, K);","else if (istHirsch(sim)) hirsch(g, sim, C, K); else if (istGlocke(sim)) glocke(g, sim, C, K);"),
 ("&& !istHirsch(sim)) {","&& !istHirsch(sim) && !istGlocke(sim)) {"),
])]
for p,s in neu: open(p,'w').write(s)
print('eingebaut')
