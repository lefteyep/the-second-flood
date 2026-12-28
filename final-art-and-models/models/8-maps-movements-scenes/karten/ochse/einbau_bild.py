# Hängt die Karte „The Walking Mountain“ an Arena, Ansicht, main.js und Meldungen. Aufruf im Hauptordner des Spiels: python3 einbau_bild.py . Amboss, Hafen und Hirsch müssen schon eingebaut sein; Glocke und kiefer dürfen, müssen aber nicht.
import os,re
if 'ochse.js' in open('game/js/render/arena/index.js').read(): raise SystemExit('schon eingebaut')
SPRACHE=os.path.exists('game/js/texte/index.js'); S={}
def tu(p,paare):
    s=S.get(p) or open(p).read()
    for a,b in paare:
        if s.count(a)!=1: raise SystemExit(f'{p}: Stelle {s.count(a)} mal gefunden, nichts geschrieben: {a}')
        s=s.replace(a,b)
    S[p]=s
t=lambda x: f"T('{x}')" if SPRACHE else f"'{x}'"
MELD=("else if (k === 'strom') {",f"else if (k === 'ochse') {{ if (e.state === 'warn') announce({t('Der Berg strauchelt')}, e.ecke === myTeam ? {t('Gleich rutscht alles in eure Ecke')} : {t('Gleich rutschen alle in Pfeilrichtung')}, {{ bad: e.ecke === myTeam, prio: 4 }}); else if (e.state === 'kippt') announce({t('Der Boden kippt')}, {t('Bergauf kommt ihr nur langsam voran')}, {{ bad: e.ecke === myTeam, prio: 4 }}); }}\n      else if (k === 'strom') {{")
tu('game/js/ui/hud.js',[MELD]); tu('game/js/ui2/hud.js',[MELD])
tu('game/js/render/arena/index.js',[
 ("import { createHirschBild } from './hirsch.js';","import { createHirschBild } from './hirsch.js';\nimport { createOchseBild } from './ochse.js';"),
 ("  const added = scene.children.filter(c => !before.has(c));","  const ochse = karte === 'ochse' ? createOchseBild(a, { lite: quality === 'low' }) : null;\n  const added = scene.children.filter(c => !before.has(c));"),
 ("hafen, hirsch,","hafen, hirsch, ochse,"),
 ("hirsch?.update(sim, dt);","hirsch?.update(sim, dt); ochse?.update(sim, dt); if (ochse) { himmel.visible = false; }"),
 ("hirsch?.weg();","hirsch?.weg(); ochse?.weg();"),
])
p='game/js/render/view.js'; s=open(p).read()
for a,b in [ # so gefasst, dass weitere Karten in denselben Zeilen stehen dürfen
 (r"\['amboss', 'hafen', 'hirsch'",r"['ochse', 'amboss', 'hafen', 'hirsch'"),
 (r"\(?arena\?\.hirsch((?: \|\| arena\?\.\w+)*)\)?\?\.auftakt\?\.\(\)",r"(arena?.hirsch || arena?.ochse\1)?.auftakt?.()"),
 (r"    camera\.updateMatrixWorld\(\); camera\.updateMatrixWorld\(true\);",r"    arena?.ochse?.kippe(camera, x, up, z);\n\g<0>"),
 (r"function weit\(an\) \{ const f = an \?",r"function weit(an) { const f = an || arena?.ochse ?"), # die Steppe liegt tief unter dem Boden
 (r"else if \(e\.type === 'hammer' && e\.state === 'schlag'\)",r"else if (e.type === 'ochse' && e.state !== 'steht') cam.shake(e.state === 'kippt' ? .55 : .3); \g<0>"),
]:
    s,n=re.subn(a,b,s)
    if n!=1: raise SystemExit(f'{p}: Stelle {n} mal gefunden, nichts geschrieben: {a}')
if "arena[k]?.gruppe?.traverse(o => { o.matrixAutoUpdate = true; })" not in s: raise SystemExit('view.js: bewegte Gruppen nicht gefunden')
s=s.replace("arena[k]?.gruppe?.traverse(o => { o.matrixAutoUpdate = true; })","{ arena[k]?.gruppe?.traverse(o => { o.matrixAutoUpdate = true; }); arena[k]?.ferne?.traverse(o => { o.matrixAutoUpdate = true; }); }"); S[p]=s
tu('game/js/main.js',[
 ("app.data.match.nacht?.an ? 'hirsch' :","app.data.match.nacht?.an ? 'hirsch' : app.data.match.ochse?.an ? 'ochse' :"),
 ("app.data.races = app.data.races.filter(","if (new URLSearchParams(location.search).get('karte') === 'ochse') app.data.match.ochse = { ...app.data.match.ochse, an: true }; app.data.races = app.data.races.filter("),
])
p='game/js/render/vfx.js'; s=open(p).read(); a="!sim.hafen?.R.an"
if s.count(a)!=1: raise SystemExit('vfx.js: Stelle des Hafens nicht gefunden')
S[p]=s.replace(a,a+" && !sim.ochse?.R.an")
EN={'Der Berg strauchelt':'The mountain stumbles','Gleich rutscht alles in eure Ecke':'Everything is about to slide into your corner','Gleich rutschen alle in Pfeilrichtung':'Everyone is about to slide the way the arrows point','Der Boden kippt':'The ground tilts','Bergauf kommt ihr nur langsam voran':'Moving uphill is slow'}
p='game/js/texte/en.js'
if os.path.exists(p):
    s=open(p).read(); i=s.find('\n  "',s.find('{'))+1; S[p]=s[:i]+''.join(f'  "{k}": "{v}",\n' for k,v in EN.items() if f'"{k}"' not in s)+s[i:]
for p,s in S.items(): open(p,'w').write(s)
print('eingebaut')
