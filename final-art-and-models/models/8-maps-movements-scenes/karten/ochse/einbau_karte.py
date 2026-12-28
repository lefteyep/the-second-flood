# Kleine Karte von „The Walking Mountain“, beide Oberflächen. Aufruf im Hauptordner des Spiels: python3 einbau_karte.py . Die kleine Karte des Hafens muss schon eingebaut sein, andere Karten sind egal.
import re
def tu(p,imp,von):
    s=open(p).read()
    if 'karte-ochse' in s: raise SystemExit('schon eingebaut')
    for muster,neu in ((r"(import \{[^}]*istHafen[^}]*\} from '[^']*karte-hafen\.js';)",r"\1\nimport { istOchse, ochse } from '"+imp+"';"),(r"if \(istHafen\(sim\)\) hafen\(g, sim, (S / 2|C), K\);",r"if (istOchse(sim)) ochse(g, sim, \1, K); \g<0>".replace("; \\g<0>","; else \\g<0>")))+(((r"ct >= 0 && !istHafen\(sim\)",r"ct >= 0 && !istOchse(sim) && !istHafen(sim)"),) if von else ()):
        s,n=re.subn(muster,neu,s)
        if n!=1: raise SystemExit(f'{p}: Stelle {n} mal gefunden, nichts geschrieben: {muster}')
    return p,s
neu=[tu('game/js/ui/minimap.js','./karte-ochse.js',False),tu('game/js/ui2/karte.js','../ui/karte-ochse.js',True)]
for p,s in neu: open(p,'w').write(s)
print('eingebaut')
