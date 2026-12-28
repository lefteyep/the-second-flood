# Kleine Karte der Hafenkarte, beide Oberflächen. Aufruf im Hauptordner des Spiels: python3 einbau_karte.py . Die Karte des Ambosses muss schon eingebaut sein.
def tu(p,paare):
    s=open(p).read()
    if 'karte-hafen' in s: raise SystemExit('schon eingebaut')
    for a,b in paare:
        if s.count(a)!=1: raise SystemExit(f'{p}: Stelle {s.count(a)} mal gefunden, nichts geschrieben: {a}')
        s=s.replace(a,b)
    return p,s
neu=[tu('game/js/ui/minimap.js',[
 ("from './karte-amboss.js';","from './karte-amboss.js';\nimport { istHafen, hafen } from './karte-hafen.js';"),
 ("if (eisen) amboss(g, sim, S / 2, K); else {","if (eisen) amboss(g, sim, S / 2, K); else if (istHafen(sim)) hafen(g, sim, S / 2, K); else {"),
]),tu('game/js/ui2/karte.js',[
 ("from '../ui/karte-amboss.js';","from '../ui/karte-amboss.js';\nimport { istHafen, hafen } from '../ui/karte-hafen.js';"),
 ("      g.fillStyle = 'rgba(8,9,11,.34)'; g.fillRect(0, 0, S, S);","      if (istHafen(sim)) hafen(g, sim, C, K);\n      g.fillStyle = 'rgba(8,9,11,.34)'; g.fillRect(0, 0, S, S);"),
 ("else if (ct >= 0) {","else if (ct >= 0 && !istHafen(sim)) {"),
])]
for p,s in neu: open(p,'w').write(s)
print('eingebaut')
