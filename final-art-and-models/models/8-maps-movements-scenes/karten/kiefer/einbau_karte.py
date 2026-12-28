# Kleine Karte von „The Howling Jaw“, beide Oberflächen. Aufruf im Hauptordner des Spiels: python3 einbau_karte.py . Die kleinen Karten von Amboss, Hafen, Hirsch und Glocke müssen schon eingebaut sein.
def tu(p,paare):
    s=open(p).read()
    if 'karte-kiefer' in s: raise SystemExit('schon eingebaut')
    for a,b in paare:
        if s.count(a)!=1: raise SystemExit(f'{p}: Stelle {s.count(a)} mal gefunden, nichts geschrieben: {a}')
        s=s.replace(a,b)
    return p,s
neu=[tu('game/js/ui/minimap.js',[
 ("from './karte-glocke.js';","from './karte-glocke.js';\nimport { istKiefer, wueste, kiefer } from './karte-kiefer.js';"),
 ("else if (istGlocke(sim)) grab(g, S / 2, K);","else if (istGlocke(sim)) grab(g, S / 2, K); else if (istKiefer(sim)) wueste(g, S / 2, K);"),
 ("else if (istGlocke(sim)) glocke(g, sim, S / 2, K);","else if (istGlocke(sim)) glocke(g, sim, S / 2, K); else if (istKiefer(sim)) kiefer(g, sim, S / 2, K);"),
]),tu('game/js/ui2/karte.js',[
 ("from '../ui/karte-glocke.js';","from '../ui/karte-glocke.js';\nimport { istKiefer, wueste, kiefer } from '../ui/karte-kiefer.js';"),
 ("else if (istGlocke(sim)) grab(g, C, K);","else if (istGlocke(sim)) grab(g, C, K); else if (istKiefer(sim)) wueste(g, C, K);"),
 ("else if (istGlocke(sim)) glocke(g, sim, C, K);","else if (istGlocke(sim)) glocke(g, sim, C, K); else if (istKiefer(sim)) kiefer(g, sim, C, K);"),
 ("&& !istGlocke(sim)) {","&& !istGlocke(sim) && !istKiefer(sim)) {"),
])]
for p,s in neu: open(p,'w').write(s)
print('eingebaut')
