# Hängt die Hirschkarte an Arena, letzten Bilddurchgang, Figuren, Eingabe und Meldungen. Aufruf im Hauptordner des Spiels: python3 einbau_bild.py . Amboss und Hafen müssen schon eingebaut sein.
import os, re
if 'hirsch.js' in open('game/js/render/arena/index.js').read(): raise SystemExit('schon eingebaut')
SPRACHE=os.path.exists('game/js/texte/index.js'); S={}
def tu(p,paare):
    s=S.get(p) or open(p).read()
    for a,b in paare:
        if b in s or 'crowd.verborgen?.(u)' in b and 'crowd.verborgen?.(u)' in s: continue # ab quellstand-14 sind die weichen Unsichtbaren schon im Spiel
        if s.count(a)!=1: raise SystemExit(f'{p}: Stelle {s.count(a)} mal gefunden, nichts geschrieben: {a}')
        s=s.replace(a,b)
    S[p]=s
t=lambda x: f"T('{x}')" if SPRACHE else f"'{x}'"
MELD=("else if (k === 'strom') {",f"else if (k === 'nacht') {{ if (e.state === 'warn') announce({t('Der Hirsch schließt die Augen')}, {t('Gleich wird es Nacht')}, {{ bad: true, prio: 4 }}); else if (e.state === 'nacht') announce({t('Es ist Nacht')}, {t('Ihr seht nur, was nah ist. Im Mondlicht sieht euch jeder')}, {{ bad: true, prio: 4 }}); }}\n      else if (k === 'strom') {{")
tu('game/js/ui/hud.js',[MELD]); tu('game/js/ui2/hud.js',[MELD])
tu('game/js/render/arena/index.js',[
 ("import { createHafenBild } from './hafen.js';","import { createHafenBild } from './hafen.js';\nimport { createHirschBild } from './hirsch.js';"),
 ("  const added = scene.children.filter(c => !before.has(c));","  const hirsch = karte === 'hirsch' ? createHirschBild(a, { lite: quality === 'low' }) : null;\n  const added = scene.children.filter(c => !before.has(c));"),
 ("raw: a, amboss, hafen,","raw: a, amboss, hafen, hirsch,"),
 ("hafen?.update(sim, dt);","hafen?.update(sim, dt); hirsch?.update(sim, dt);"),
 ("hafen?.weg();","hafen?.weg(); hirsch?.weg();"),
])
# Nacht im letzten Durchgang: ein Vergleich je Bildpunkt, solange uNa.x = 0 ist
tu('game/js/render/bild/bild.js',[
 ("uniform float uBe,uHi; ${ORT}","uniform float uBe,uHi; uniform vec4 uNa,uMo; uniform sampler2D tSi; ${ORT}"),
 ("      k=s(k); vec3 gl=","""      // Nacht der Hirschkarte: dunkel, wo das eigene Team nichts sieht, hell in den zwei Mondkreisen. uNa: Stärke, Radius, Mond an, Meter je Sichtkarte
      float nl=1.; if(uNa.x>0.){ vec4 P=vec4(punkt(v,z),1.); vec2 q=vec2(dot(wx,P),dot(wz,P)); q.y+=clamp(y,0.,9.)*.56; float si=texture2D(tSi,q/uNa.w+.5).r, L=uNa.z*smoothstep(uNa.y+2.4,uNa.y-2.6,min(distance(q,uMo.xy),distance(q,uMo.zw))), h=smoothstep(.95,1.9,max(k.r,max(k.g,k.b))), g=dot(k,vec3(.3,.59,.11));
        float fe=smoothstep(120.,185.,z); vec3 du=mix(vec3(g),k,.62*(1.-fe))*mix(vec3(1.),vec3(.60,.80,1.08),fe)*mix(vec3(.17,.215,.32),vec3(.42,.52,.72),si), mo=mix(vec3(g),k,.8)*vec3(.96,1.08,1.30); vec3 n=mix(du,mo,L); vec2 e=kontur(m,z); n+=vec3(.16,.21,.30)*e.y*smoothstep(75.,30.,z)*(.35+.65*si); k=mix(k,mix(n,k,h*.8),uNa.x); nl=mix(1.,mix(.35,1.,max(L,h)),uNa.x); }
      k=s(k); vec3 gl="""),
 ("k+=gl*.55*(1.-min(k,1.)*.5);","k+=gl*nl*.55*(1.-min(k,1.)*.5);"),
 ("uHi: U.himmel || w(0) });","uHi: U.himmel || w(0), uNa: w(new THREE.Vector4()), uMo: w(new THREE.Vector4()), tSi: w(null) });"),
])
# Figuren, die das eigene Team nicht sieht, verschwinden weich: nachts und auch Unsichtbare aus Zaubern (bisher blieben sie für Gegner im Bild)
tu('game/js/render/crowd.js',[
 ("this.hitT = 0; this.u = u;","this.hitT = 0; this.weg = 0; this.u = u;"),
 ("    spring(r, dt); advance(r, clipTime(r, dt));\n    write(r, r.y, 1);","    spring(r, dt); advance(r, clipTime(r, dt));\n    const fort = crowd.verborgen?.(u) ? 1 : 0; r.weg = r.age <= dt ? fort : fort > r.weg ? Math.min(1, r.weg + dt * 5) : Math.max(0, r.weg - dt * 7); if (r.weg >= 1) { r.vis = false; return; }\n    write(r, r.y, 1 - r.weg * .9);"),
])
DA='crowd.verborgen' in open('game/js/render/view.js').read()
tu('game/js/render/view.js',([
 ('u => hiddenFrom(u, sicht); // Zuschauer','u => hiddenFrom(u, sicht); if (arena?.hirsch) arena.hirsch.team = sicht; // Zuschauer'),
] if DA else [
 ("import { waerme, fertig } from './vorwaermen.js';","import { waerme, fertig } from './vorwaermen.js';\nimport { hiddenFrom } from '../ui/sicht.js';"),
 ("cam.focus(b.x * .88, b.z * .88 + 3, true);","cam.focus(b.x * .88, b.z * .88 + 3, true);\n      const sicht = pl && !pl.ai ? pl.team : -1; crowd.verborgen = sicht < 0 ? null : u => hiddenFrom(u, sicht); if (arena?.hirsch) arena.hirsch.team = sicht; // Zuschauer sehen alles"),
])+[
 ("kind === 'intro' ? introPath(at, end)","kind === 'intro' ? auftakt(introPath(at, end))"), # der Anflug beginnt auf dieser Karte mit dem Hirsch
 ("  function weit(an)","  function auftakt(weg) { const A = arena?.hirsch?.auftakt?.(); if (!A) return weg; weit(true); return [...A.weg, ...weg.slice(A.ab).map(q => ({ ...q, t: q.t + A.plus }))]; }\n  function weit(an)"),
 ("const f = r => { if (!r.u) return;","const f = r => { if (!r.u || r.weg >= 1) return;"),
 ("  function blob(r) { if (r.vis)","  function blob(r) { if (r.vis && r.weg < .6)"),
 ("  function rings(r) { if (!r.vis) return;","  function rings(r) { if (!r.vis || r.weg > .6) return;"),
 ("  function bar(r) { if (r.kind === 'hero' || !r.vis) return;","  function bar(r) { if (r.kind === 'hero' || !r.vis || r.weg > .4) return;"),
 ("if (!r.vis || h < 0) return;","if (!r.vis || r.weg > .4 || h < 0) return;"),
 ("else if (e.type === 'hit' && e.crit && r)","else if (e.type === 'hit' && e.crit && r && !(r.weg >= 1))"),
 ("r && r.kind === 'hero' && e.amount >= 15)","r && r.kind === 'hero' && !(r.weg >= 1) && e.amount >= 15)"),
])
if not DA: tu('game/js/render/vfx.js',[
 ("    const B = u.buffs, hero = u.kind === 'hero', totem","    if (!zuschauer(curSim) && hiddenFrom(u, team(curSim))) return;\n    const B = u.buffs, hero = u.kind === 'hero', totem"),
])
if not DA: s=S['game/js/render/vfx.js']; i=s.index('\nimport ')+1; S['game/js/render/vfx.js']=(s[:i]+"import { hiddenFrom } from '../ui/sicht.js';\n"+s[i:]).replace("  const team = sim => {","  const zuschauer = sim => !sim.players.some(P => P && !P.ai);\n  const team = sim => {",1)
tu('game/js/input.js',[("sim.hidden?.(u)) continue; const g = heightAt","sim.hidden?.(u, team)) continue; const g = heightAt")])
s=open('game/js/ui/sicht.js').read(); a="export const hiddenFrom = (u, team) => !!u && u.team !== team && !!u.buffs?.length && has(u, 'invis') && !has(u, 'mark');"
if s.count(a)!=1: raise SystemExit('sicht.js: Stelle nicht gefunden')
S['game/js/ui/sicht.js']=s.replace(a,"// u.gesehen: ein Bit je Team, nur auf der Hirschkarte gesetzt (js/sim/nacht.js)\nexport const hiddenFrom = (u, team) => !!u && u.team !== team && ((u.gesehen !== undefined && !(u.gesehen >> team & 1)) || (!!u.buffs?.length && has(u, 'invis') && !has(u, 'mark')));")
tu('game/js/main.js',[
 ("app.data.match.hafen?.an ? 'hafen' : '',","app.data.match.hafen?.an ? 'hafen' : app.data.match.nacht?.an ? 'hirsch' : '',"),
 ("app.data.races = app.data.races.filter(","if (new URLSearchParams(location.search).get('karte') === 'hirsch') app.data.match.nacht = { ...app.data.match.nacht, an: true }; app.data.races = app.data.races.filter("), # passt auf quellstand-13 und -14
])
# offener Boden: Brücke aus
v=S.get('game/js/render/vfx.js') or open('game/js/render/vfx.js').read(); alt="if (br && br.c !== undefined && !sim.hafen?.R.an)"
if v.count(alt)!=1: raise SystemExit('vfx.js: Stelle des Hafens nicht gefunden')
S['game/js/render/vfx.js']=v.replace(alt,"if (br && br.c !== undefined && !sim.hafen?.R.an && !sim.nacht?.R.an)")
for p,s in S.items(): open(p,'w').write(s)
print('eingebaut')
