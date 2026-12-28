# Hängt die Karte „The Howling Jaw“ an Arena, Ansicht, main.js und Meldungen. Aufruf im Hauptordner des Spiels: python3 einbau_bild.py . Amboss, Hafen, Hirsch und Glocke müssen schon eingebaut sein.
import os
if 'kiefer.js' in open('game/js/render/arena/index.js').read(): raise SystemExit('schon eingebaut')
SPRACHE=os.path.exists('game/js/texte/index.js'); S={}
def tu(p,paare):
    s=S.get(p) or open(p).read()
    for a,b in paare:
        if s.count(a)!=1: raise SystemExit(f'{p}: Stelle {s.count(a)} mal gefunden, nichts geschrieben: {a}')
        s=s.replace(a,b)
    S[p]=s
t=lambda x: f"T('{x}')" if SPRACHE else f"'{x}'"
TEAM='T`Team ${TEAM_NAMES[e.team]} geht auf die Jagd`' if SPRACHE else '`Team ${TEAM_NAMES[e.team]} geht auf die Jagd`'
MELD=("else if (k === 'nacht') {",f"else if (k === 'kiefer') {{ if (e.state === 'heulen') announce({t('Der Schädel heult')}, {t('Gleich schließen die Zähne die Mitte ein. Beute im Maul zählt doppelt')}, {{ prio: 4 }}); else if (e.state === 'zu') announce({t('Das Maul ist zu')}, {t('Niemand kommt hinein oder heraus')}, {{ prio: 4 }}); else if (e.state === 'auf' && e.team >= 0) announce(e.team === myTeam ? {t('Eure Meute geht auf die Jagd')} : {TEAM}, {t('Mehr Schaden und Tempo für 25 Sekunden')}, {{ prio: 3 }}); }}\n      else if (k === 'nacht') {{")
tu('game/js/ui/hud.js',[MELD]); tu('game/js/ui2/hud.js',[MELD])
tu('game/js/render/arena/index.js',[
 ("import { createGlockeBild } from './glocke.js';","import { createGlockeBild } from './glocke.js';\nimport { createKieferBild } from './kiefer.js';"),
 ("  const added = scene.children.filter(c => !before.has(c));","  const kiefer = karte === 'kiefer' ? createKieferBild(a, { lite: quality === 'low' }) : null;\n  const added = scene.children.filter(c => !before.has(c));"),
 ("hirsch, glocke,","hirsch, glocke, kiefer,"),
 ("glocke?.update(sim, dt);","glocke?.update(sim, dt); kiefer?.update(sim, dt);"),
 ("glocke?.weg();","glocke?.weg(); kiefer?.weg();"),
])
tu('game/js/render/view.js',[
 ("'hirsch', 'glocke']","'hirsch', 'glocke', 'kiefer']"),
 ("(arena?.hirsch || arena?.glocke)?.auftakt","(arena?.hirsch || arena?.glocke || arena?.kiefer)?.auftakt"),
 ("else if (e.type === 'hammer' && e.state === 'schlag')","else if (e.type === 'kiefer' && e.state !== 'auf') cam.shake(e.state === 'zu' ? .35 + .6 * near(0, 0) : .2); else if (e.type === 'hammer' && e.state === 'schlag')"),
])
tu('game/js/main.js',[
 ("app.data.match.glocke?.an ? 'glocke' : '',","app.data.match.glocke?.an ? 'glocke' : app.data.match.kiefer?.an ? 'kiefer' : '',"),
 ("app.data.races = app.data.races.filter(","if (new URLSearchParams(location.search).get('karte') === 'kiefer') app.data.match.kiefer = { ...app.data.match.kiefer, an: true }; app.data.races = app.data.races.filter("),
])
EN={'Der Schädel heult':'The skull is howling','Gleich schließen die Zähne die Mitte ein. Beute im Maul zählt doppelt':'The fangs are about to close the middle. Kills inside pay double','Das Maul ist zu':'The jaw is shut','Niemand kommt hinein oder heraus':'No one gets in or out','Eure Meute geht auf die Jagd':'Your pack is on the hunt','Mehr Schaden und Tempo für 25 Sekunden':'More damage and speed for 25 seconds','Team {0} geht auf die Jagd':'Team {0} is on the hunt'}
p='game/js/texte/en.js'
if os.path.exists(p):
    s=open(p).read(); i=s.find('\n  "',s.find('{'))+1; S[p]=s[:i]+''.join(f'  "{k}": "{v}",\n' for k,v in EN.items() if f'"{k}"' not in s)+s[i:]
for p,s in S.items(): open(p,'w').write(s)
print('eingebaut')
