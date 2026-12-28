# Hängt den Amboss an Arena und Ansicht. Aufruf im Hauptordner des Spiels: python3 einbau_bild.py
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
        if s.count(a)!=1: raise SystemExit(f'{p}: Stelle {s.count(a)} mal gefunden, Datei nicht geschrieben: {a}')
        s=s.replace(a,b)
    return p,s
if "amboss.js" in open('game/js/render/arena/index.js').read(): raise SystemExit('schon eingebaut')
neu=[tu('game/js/render/arena/index.js',[
 ("import { ladeArena } from './arena-modul.js';","import { ladeArena } from './arena-modul.js';\nimport { createAmboss } from './amboss.js';"),
 ("export const arenaKey = (corners, races = []) => corners.join() + '|' + [...new Set([...corners, ...races])].sort().join();","export const arenaKey = (corners, races = [], karte = '') => corners.join() + '|' + [...new Set([...corners, ...races])].sort().join() + (karte ? '|' + karte : '');"),
 ("races = [], teamColors, onProgress = () => {} }) {","races = [], karte = '', teamColors, onProgress = () => {} }) {"),
 ("  const added = scene.children.filter(c => !before.has(c));","  const amboss = karte === 'amboss' ? createAmboss(a, { lite: quality === 'low' }) : null;\n  const added = scene.children.filter(c => !before.has(c));"),
 ("raw: a, key: arenaKey(corners, races),","raw: a, amboss, key: arenaKey(corners, races, karte),"),
 ("      const b = sim?.bridge; turn(angle);","      amboss?.update(sim, dt); const b = sim?.bridge; turn(angle);"),
 ("dispose() { if (a.weg) return a.weg();","dispose() { amboss?.weg(); if (a.weg) return a.weg();"),
]),tu('game/js/render/view.js',[
 ("corners = null, warmlauf = true,","corners = null, karte = '', warmlauf = true,"),
 ("[...new Set([...want, ...(races || [])])].sort().join(); let boden","[...new Set([...want, ...(races || [])])].sort().join() + (karte ? '|' + karte : ''); let boden"),
 ("corners: want, races: races || [], teamColors","corners: want, races: races || [], karte, teamColors"),
 ("else if (e.type === 'barracksDown') cam.shake(.35 + .6 * near(e.x, e.z));","else if (e.type === 'barracksDown') cam.shake(.35 + .6 * near(e.x, e.z)); else if (e.type === 'hammer' && e.state === 'schlag') cam.shake(.3 + .7 * near(0, 0));"),
]),tu('game/js/main.js',[
 ("view.load({ races, heroes, corners,","view.load({ races, heroes, corners, karte: app.data.match.hammer?.an ? 'amboss' : '',"),
 ("app.data.races = app.data.races.filter(","if (new URLSearchParams(location.search).get('karte') === 'amboss') app.data.match.hammer = { ...app.data.match.hammer, an: true }; app.data.races = app.data.races.filter("), # passt auf quellstand-13 und -14
]),tu('game/js/ui/hud.js',meldung([("else if (k === 'bridge') {","else if (k === 'hammer') { if (e.state === 'warn') announce('Der Hammer fällt', 'Raus aus dem Schatten', { bad: true, prio: 4 }); else if (e.state === 'glut') announce('Das Sterneisen glüht', 'Haltet die Mitte und nehmt es euch', { prio: 3 }); else if (e.state === 'sterneisen') announce(e.team === myTeam ? 'Eure Waffen glühen' : `Team ${TEAM_NAMES[e.team]} holt das Sterneisen`, '', { bad: e.team !== myTeam, prio: 3 }); }\n      else if (k === 'bridge') {")])),tu('game/js/ui2/hud.js',meldung([("else if (k === 'bridge') {","else if (k === 'hammer') { if (e.state === 'warn') announce('Der Hammer fällt', 'Raus aus dem Schatten', { bad: true, prio: 4 }); else if (e.state === 'glut') announce('Das Sterneisen glüht', 'Haltet die Mitte und nehmt es euch', { prio: 3 }); else if (e.state === 'sterneisen') announce(e.team === myTeam ? 'Eure Waffen glühen' : `Team ${TEAM_NAMES[e.team]} holt das Sterneisen`, '', { bad: e.team !== myTeam, prio: 3 }); }\n      else if (k === 'bridge') {")]))]
for p,s in neu: open(p,'w').write(s)
print('eingebaut')
# Ab quellstand-11 stellt view.js nach dem Laden alle Arenateile still. Hammer, Schere und Hirsch bewegen sich: ihre Gruppen bleiben beweglich.
s=open('game/js/render/view.js').read(); a="if (arena) ruhen(arena.raw);"
if 'function ruhen(' in s:
    if s.count(a)!=1: raise SystemExit('view.js: Stelle für ruhen() nicht gefunden, bewegte Kartenteile stünden still')
    open('game/js/render/view.js','w').write(s.replace(a,"if (arena) { ruhen(arena.raw); for (const k of ['amboss', 'hafen', 'hirsch']) arena[k]?.gruppe?.traverse(o => { o.matrixAutoUpdate = true; }); }"))
