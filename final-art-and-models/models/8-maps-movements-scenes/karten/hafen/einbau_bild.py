# Hängt den Hafen an Arena, Ansicht und Meldungen. Aufruf im Hauptordner des Spiels: python3 einbau_bild.py . Der Amboss (karten/amboss/) muss schon eingebaut sein.
import os, re
def meldung(paare):
    """Mit Sprachliste (js/texte/, ab quellstand-9) laufen alle Meldungen durch T(), ohne sie bleibt der deutsche Satz."""
    if not os.path.exists('game/js/texte/index.js'): return paare
    neu=[]
    for a,b in paare:
        kopf,rest=(b.split(a,1)+[''])[:2] if a in b else (b,'')
        kopf=re.sub(r"announce\('([^']*)', '([^']+)'", r"announce(T('\1'), T('\2')", kopf)
        kopf=kopf.replace("'Eure Waffen glühen' : `Team","T('Eure Waffen glühen') : T`Team")
        neu.append((a,kopf+a+rest))
    return neu
def mit_T(p,s): return s if '/texte/index.js' in s or not os.path.exists('game/js/texte/index.js') else "import { T } from '../texte/index.js';\n"+s
def tu(p,paare):
    s=open(p).read(); s=mit_T(p,s) if p.endswith('hud.js') else s
    for a,b in paare:
        if s.count(a)!=1: raise SystemExit(f'{p}: Stelle {s.count(a)} mal gefunden, nichts geschrieben: {a}')
        s=s.replace(a,b)
    return p,s
if "hafen.js" in open('game/js/render/arena/index.js').read(): raise SystemExit('schon eingebaut')
MELD=("else if (k === 'hammer') {","else if (k === 'strom') { if (e.state === 'warn') announce('Der Krebs greift nach der Mauer', 'Runter von der leuchtenden Bahn', { bad: true, prio: 4 }); else if (e.state === 'bruch') announce('Die Mauer bricht', 'Der Strom teilt das Feld', { bad: true, prio: 4 }); }\n      else if (k === 'hammer') {")
SCHATTEN=(".03); }\n  function rings(r)",".03);\n    if (arena?.hafen && r.vis && !(r.weg >= .6)) ground.add(SHAPE.BLOB, r.x, r.z, Math.max(r.u.radius * 2.5, r.t.height * .6), BLACK, .46, 0, 0, .03); } // breiter weicher Schatten: Truppen stehen fest auf dem hellen Boden\n  function rings(r)")
neu=[tu('game/js/render/arena/index.js',[
 ("import { createAmboss } from './amboss.js';","import { createAmboss } from './amboss.js';\nimport { createHafenBild } from './hafen.js';"),
 ("  const added = scene.children.filter(c => !before.has(c));","  const hafen = karte === 'hafen' ? createHafenBild(a, { lite: quality === 'low' }) : null;\n  const added = scene.children.filter(c => !before.has(c));"),
 ("raw: a, amboss,","raw: a, amboss, hafen,"),
 ("amboss?.update(sim, dt);","amboss?.update(sim, dt); hafen?.update(sim, dt);"),
 ("dispose() { amboss?.weg();","dispose() { amboss?.weg(); hafen?.weg();"),
]),tu('game/js/render/view.js',[SCHATTEN,("setEnv(arena.env, .5);","setEnv(arena.env, arena.hafen ? .85 : .5);"),("else if (e.type === 'hammer' && e.state === 'schlag')","else if (e.type === 'strom' && e.state === 'bruch') cam.shake(.45); else if (e.type === 'hammer' && e.state === 'schlag')")]),
tu('game/js/render/vfx.js',[("if (br && br.c !== undefined)","if (br && br.c !== undefined && !sim.hafen?.R.an)")]),
tu('game/js/render/wucht/koerper.js',[("import { MAP, OBSTACLES,","import { MAP, BODEN, OBSTACLES,"),("const solid = (x, z, br) => {","const solid = (x, z, br) => { if (BODEN.offen) return true;"),("function blocked(x, z) {","function blocked(x, z) { if (BODEN.offen) return false;")]),
tu('game/js/main.js',[
 ("karte: app.data.match.hammer?.an ? 'amboss' : '',","karte: app.data.match.hammer?.an ? 'amboss' : app.data.match.hafen?.an ? 'hafen' : '',"),
 ("app.data.races = app.data.races.filter(","if (new URLSearchParams(location.search).get('karte') === 'hafen') app.data.match.hafen = { ...app.data.match.hafen, an: true }; app.data.races = app.data.races.filter("), # passt auf quellstand-13 und -14
]),tu('game/js/ui/hud.js',meldung([MELD])),tu('game/js/ui2/hud.js',meldung([MELD]))]
for p,s in neu: open(p,'w').write(s)
print('eingebaut')
