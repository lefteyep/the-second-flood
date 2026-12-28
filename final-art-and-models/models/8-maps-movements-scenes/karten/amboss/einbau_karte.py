# Kleine Karte der Ambosskarte, beide Oberflächen. Aufruf im Hauptordner des Spiels: python3 einbau_karte.py
def tu(p,paare):
    s=open(p).read()
    if 'karte-amboss' in s: raise SystemExit('schon eingebaut')
    for a,b in paare:
        if s.count(a)!=1: raise SystemExit(f'{p}: Stelle {s.count(a)} mal gefunden, nichts geschrieben: {a}')
        s=s.replace(a,b)
    return p,s
neu=[tu('game/js/ui/minimap.js',[
 ("import { hiddenFrom } from './sicht.js';","import { hiddenFrom } from './sicht.js';\nimport { istAmboss, schlacke, amboss } from './karte-amboss.js';"),
 ("const b = sim.bridge; g.save(); g.translate(S / 2, S / 2);","const eisen = istAmboss(sim); if (eisen) schlacke(g, S / 2, K);\n      const b = sim.bridge; g.save(); g.translate(S / 2, S / 2);"),
 ("const ct = sim.center?.team; g.fillStyle = '#857b6e';","const ct = sim.center?.team; if (eisen) amboss(g, sim, S / 2, K); else { g.fillStyle = '#857b6e';"),
 ("g.arc(S / 2, S / 2, 9, 0, 7); g.fill();","g.arc(S / 2, S / 2, 9, 0, 7); g.fill(); }"),
]),tu('game/js/ui2/karte.js',[
 ("import { hiddenFrom } from '../ui/sicht.js';","import { hiddenFrom } from '../ui/sicht.js';\nimport { istAmboss, schlacke, amboss } from '../ui/karte-amboss.js';"),
 ("g.globalAlpha = 1; g.drawImage(base, 0, 0);","g.globalAlpha = 1; g.drawImage(base, 0, 0); const eisen = istAmboss(sim); if (eisen) schlacke(g, C, K);"),
 ("if (art) g.drawImage(art, -C, -C, S, S); g.restore();","if (art && !eisen) g.drawImage(art, -C, -C, S, S); g.restore();"),
 ("const ct = sim.center?.team; if (ct >= 0) {","const ct = sim.center?.team; if (eisen) amboss(g, sim, C, K); else if (ct >= 0) {"),
])]
for p,s in neu: open(p,'w').write(s)
print('eingebaut')
