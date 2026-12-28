# Kleine Karte von „The Wings of Falkenmark“, beide Oberflächen. Aufruf im Hauptordner des Spiels: python3 einbau_karte.py . Die kleinen Karten von Amboss, Hafen, Hirsch, Glocke und Kiefer müssen schon eingebaut sein.
def tu(p,paare):
    s=open(p).read()
    if 'karte-falke' in s: raise SystemExit('schon eingebaut')
    for a,b in paare:
        if s.count(a)!=1: raise SystemExit(f'{p}: Stelle {s.count(a)} mal gefunden, nichts geschrieben: {a}')
        s=s.replace(a,b)
    return p,s
neu=[tu('game/js/ui/minimap.js',[
 ("from './karte-kiefer.js';","from './karte-kiefer.js';\nimport { istFalke, falke } from './karte-falke.js';"),
 ("else if (istKiefer(sim)) wueste(g, S / 2, K);","else if (istKiefer(sim)) wueste(g, S / 2, K); else if (istFalke(sim)) falke(g, sim, S / 2, K);"),
]),tu('game/js/ui2/karte.js',[
 ("from '../ui/karte-kiefer.js';","from '../ui/karte-kiefer.js';\nimport { istFalke, falke } from '../ui/karte-falke.js';"),
 ("else if (istKiefer(sim)) wueste(g, C, K);","else if (istKiefer(sim)) wueste(g, C, K); else if (istFalke(sim)) falke(g, sim, C, K);"),
])]
for p,s in neu: open(p,'w').write(s)
print('eingebaut')
