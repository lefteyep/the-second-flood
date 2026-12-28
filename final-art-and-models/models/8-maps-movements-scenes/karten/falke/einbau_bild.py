# Hängt die Karte „The Wings of Falkenmark“ an Arena, Ansicht, main.js und Meldungen. Aufruf im Hauptordner des Spiels: python3 einbau_bild.py . Amboss, Hafen, Hirsch, Glocke und Kiefer müssen schon eingebaut sein.
import os
if 'falke.js' in open('game/js/render/arena/index.js').read(): raise SystemExit('schon eingebaut')
SPRACHE=os.path.exists('game/js/texte/index.js'); S={}
def tu(p,paare):
    s=S.get(p) or open(p).read()
    for a,b in paare:
        if s.count(a)!=1: raise SystemExit(f'{p}: Stelle {s.count(a)} mal gefunden, nichts geschrieben: {a}')
        s=s.replace(a,b)
    S[p]=s
t=lambda x: f"T('{x}')" if SPRACHE else f"'{x}'"
MELD=("else if (k === 'nacht') {",f"else if (k === 'schwinge') {{ if (e.state === 'ruf') announce({t('Der Stahlfalke ruft')}, {t('Gleich breitet er die Schwingen über den Abgrund')}, {{ prio: 4 }}); else if (e.state === 'auf') announce({t('Die Schwingen sind offen')}, {t('Im Westen und Osten trägt euch der Wind hinüber')}, {{ prio: 4 }}); else if (e.state === 'rasseln') announce({t('Runter von den Federn!')}, {t('Wer stehen bleibt, wird abgeworfen')}, {{ bad: true, prio: 4 }}); }}\n      else if (k === 'nacht') {{")
tu('game/js/ui/hud.js',[MELD]); tu('game/js/ui2/hud.js',[MELD])
tu('game/js/render/arena/index.js',[
 ("import { createKieferBild } from './kiefer.js';","import { createKieferBild } from './kiefer.js';\nimport { createFalkeBild } from './falke.js';"),
 ("  const added = scene.children.filter(c => !before.has(c));","  const falke = karte === 'falke' ? createFalkeBild(a, { lite: quality === 'low' }) : null;\n  const added = scene.children.filter(c => !before.has(c));"),
 ("glocke, kiefer,","glocke, kiefer, falke,"),
 ("kiefer?.update(sim, dt);","kiefer?.update(sim, dt); falke?.update(sim, dt);"),
 ("kiefer?.weg();","kiefer?.weg(); falke?.weg();"),
])
tu('game/js/render/view.js',[
 ("'glocke', 'kiefer']","'glocke', 'kiefer', 'falke', 'falke-dreh']"),
 ("|| arena?.kiefer)?.auftakt","|| arena?.kiefer || arena?.falke)?.auftakt"),
 ("else if (e.type === 'hammer' && e.state === 'schlag')","else if (e.type === 'schwinge' && e.state !== 'rasseln') cam.shake(e.state === 'ruf' ? .18 : .3 + .35 * Math.max(near(28, 0), near(-28, 0))); else if (e.type === 'hammer' && e.state === 'schlag')"),
])
tu('game/js/main.js',[
 ("app.data.match.kiefer?.an ? 'kiefer' : '',","app.data.match.kiefer?.an ? 'kiefer' : app.data.match.schwinge?.an ? 'falke' : '',"),
 ("app.data.races = app.data.races.filter(","if (new URLSearchParams(location.search).get('karte') === 'falke') app.data.match.schwinge = { ...app.data.match.schwinge, an: true }; app.data.races = app.data.races.filter("),
])
EN={'Der Stahlfalke ruft':'The steel falcon is calling','Gleich breitet er die Schwingen über den Abgrund':'It is about to spread its wings over the chasm','Die Schwingen sind offen':'The wings are open','Im Westen und Osten trägt euch der Wind hinüber':'In the west and east the wind carries you across','Runter von den Federn!':'Get off the feathers!','Wer stehen bleibt, wird abgeworfen':'Whoever stays is thrown off'}
p='game/js/texte/en.js'
if os.path.exists(p):
    s=open(p).read(); i=s.find('\n  "',s.find('{'))+1; S[p]=s[:i]+''.join(f'  "{k}": "{v}",\n' for k,v in EN.items() if f'"{k}"' not in s)+s[i:]
for p,s in S.items(): open(p,'w').write(s)
print('eingebaut')
