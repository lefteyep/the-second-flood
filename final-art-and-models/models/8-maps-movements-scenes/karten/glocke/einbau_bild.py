# Hängt die Karte „The First King“ an Arena, Ansicht, main.js und Meldungen. Aufruf im Hauptordner des Spiels: python3 einbau_bild.py . Amboss, Hafen und Hirsch müssen schon eingebaut sein.
import os
if 'glocke.js' in open('game/js/render/arena/index.js').read(): raise SystemExit('schon eingebaut')
SPRACHE=os.path.exists('game/js/texte/index.js'); S={}
def tu(p,paare):
    s=S.get(p) or open(p).read()
    for a,b in paare:
        if s.count(a)!=1: raise SystemExit(f'{p}: Stelle {s.count(a)} mal gefunden, nichts geschrieben: {a}')
        s=s.replace(a,b)
    S[p]=s
t=lambda x: f"T('{x}')" if SPRACHE else f"'{x}'"
team=f"T`Die Toten stehen für Team ${{TEAM_NAMES[e.team]}} auf`" if SPRACHE else "`Die Toten stehen für Team ${TEAM_NAMES[e.team]} auf`"
MELD=("else if (k === 'nacht') {",f"else if (k === 'glocke') {{ if (e.state === 'laeuten') announce({t('Die Mitternachtsglocke schlägt')}, {t('Wer beim zwölften Schlag die meisten in der Mitte hat, bekommt die Toten')}, {{ prio: 4 }}); else if (e.state === 'blick') announce(e.team === myTeam ? {t('Die Gefallenen kämpfen für euch')} : {team}, '', {{ bad: e.team !== myTeam, prio: 4 }}); else if (e.state === 'zu') announce({t('Der König schläft weiter')}, {t('Keiner war stärker in der Mitte')}, {{ prio: 3 }}); }}\n      else if (k === 'nacht') {{")
tu('game/js/ui/hud.js',[MELD]); tu('game/js/ui2/hud.js',[MELD])
tu('game/js/render/arena/index.js',[
 ("import { createHirschBild } from './hirsch.js';","import { createHirschBild } from './hirsch.js';\nimport { createGlockeBild } from './glocke.js';"),
 ("  const added = scene.children.filter(c => !before.has(c));","  const glocke = karte === 'glocke' ? createGlockeBild(a, { lite: quality === 'low' }) : null;\n  const added = scene.children.filter(c => !before.has(c));"),
 ("hafen, hirsch,","hafen, hirsch, glocke,"),
 ("hirsch?.update(sim, dt);","hirsch?.update(sim, dt); glocke?.update(sim, dt);"),
 ("hirsch?.weg();","hirsch?.weg(); glocke?.weg();"),
])
tu('game/js/render/view.js',[
 ("['amboss', 'hafen', 'hirsch']","['amboss', 'hafen', 'hirsch', 'glocke']"),
 ("arena?.hirsch?.auftakt?.()","(arena?.hirsch || arena?.glocke)?.auftakt?.()"),
 ("else if (e.type === 'hammer' && e.state === 'schlag')","else if (e.type === 'glocke' && e.state === 'blick') cam.shake(.25 + .3 * near(0, 0)); else if (e.type === 'hammer' && e.state === 'schlag')"),
])
tu('game/js/main.js',[
 ("app.data.match.nacht?.an ? 'hirsch' : '',","app.data.match.nacht?.an ? 'hirsch' : app.data.match.glocke?.an ? 'glocke' : '',"),
 ("app.data.races = app.data.races.filter(","if (new URLSearchParams(location.search).get('karte') === 'glocke') app.data.match.glocke = { ...app.data.match.glocke, an: true }; app.data.races = app.data.races.filter("),
])
EN={'Die Mitternachtsglocke schlägt':'The midnight bell is ringing','Wer beim zwölften Schlag die meisten in der Mitte hat, bekommt die Toten':'Have the most fighters in the middle at the twelfth stroke and the dead are yours','Die Gefallenen kämpfen für euch':'The fallen fight for you','Der König schläft weiter':'The king sleeps on','Keiner war stärker in der Mitte':'No team was stronger in the middle'}
p='game/js/texte/en.js'
if os.path.exists(p):
    s=open(p).read(); i=s.find('\n  "',s.find('{'))+1
    neu=''.join(f'  "{k}": "{v}",\n' for k,v in EN.items() if f'"{k}"' not in s)
    k='Die Toten stehen für Team {0} auf'
    if f'"{k}"' not in s: neu+=f'  "{k}": "The dead rise for team {{0}}",\n'
    S[p]=s[:i]+neu+s[i:]
for p,s in S.items(): open(p,'w').write(s)
print('eingebaut')
