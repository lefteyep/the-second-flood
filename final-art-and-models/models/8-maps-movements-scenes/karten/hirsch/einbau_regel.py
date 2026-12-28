# Baut die Nachtregel der Hirschkarte in game/js ein. Aufruf im Hauptordner des Spiels: python3 einbau_regel.py . Amboss und Hafen müssen schon eingebaut sein.
S={}
def tu(p,paare):
    s=open(p).read()
    if 'nacht.js' in s or 'imDunkeln' in s: raise SystemExit('schon eingebaut')
    for a,b in paare:
        if s.count(a)!=1: raise SystemExit(f'{p}: Stelle {s.count(a)} mal gefunden, nichts geschrieben: {a}')
        s=s.replace(a,b)
    S[p]=s
SM='game/js/sim/sim.js'
s0=open(SM).read(); offen='BODEN.offen = this.hafen.R.an;'
if s0.count(offen)!=2: raise SystemExit('sim.js: Hafen fehlt, nichts geschrieben')
tu(SM,[
 ("import { createHafen,","import { createNacht, nachtTakt, imDunkeln } from './nacht.js';\nimport { createHafen,"),
 ("this.hafen = createHafen(this); "+offen,"this.hafen = createHafen(this); this.nacht = createNacht(this); BODEN.offen = this.hafen.R.an || this.nacht.R.an;"),
 ("    "+offen+" this.tickCount++;","    BODEN.offen = this.hafen.R.an || this.nacht.R.an; this.tickCount++;"),
 ("this.buildGrid(); const ruhe","this.buildGrid(); nachtTakt(this); const ruhe"),
 ("  hidden(u) { return !!(u.m.invis && !u.m.marked); }","  hidden(u, team) { return !!(u.m.invis && !u.m.marked) || (team !== undefined && imDunkeln(this.nacht, u, team)); } // mit team: auch die Nacht der Hirschkarte"),
 ("if (u.team !== team && !u.m.invul && !this.hidden(u)) { const d","if (u.team !== team && !u.m.invul && !this.hidden(u, team)) { const d"),
 ("u.team !== h.team && !u.m.invul && (!u.m.invis || u.m.marked)) {","u.team !== h.team && !u.m.invul && !this.hidden(u, h.team)) {"),
 ("  reach(u, t) { return (u.m.fog && !u.melee ? Math.min(u.range, 3) : u.range) +","  reach(u, t) { return (u.m.fog && !u.melee ? Math.min(u.range, 3) : !u.melee && t.licht && this.nacht.phase === 'nacht' ? u.range * this.nacht.R.hell : u.range) +"),
 ("o.team === team || o.m.invul || (o.m.invis && !o.m.marked)) continue;","o.team === team || o.m.invul || this.hidden(o, team)) continue;"),
 ("t.m?.invul || (t.m?.invis && !t.m.marked) ||","t.m?.invul || (t.m && this.hidden(t, u.team)) ||"),
 ("(q.m && this.hidden(q))","(q.m && this.hidden(q, u.team))"),
 ("if (a && !a.dead && !a.m.invul && a.team !== u.team &&","if (a && !a.dead && !a.m.invul && a.team !== u.team && !this.hidden(a, u.team) &&"),
 ("u.team !== b.team && !u.m.invul && !this.hidden(u))","u.team !== b.team && !u.m.invul && !this.hidden(u, b.team))"),
])
tu('game/js/sim/ai.js',[
 ("import { sin, cos } from './detmath.js';","import { sin, cos } from './detmath.js';\nimport { imDunkeln } from './nacht.js';"),
 ("  const home = t =>","  // Nacht der Hirschkarte: Was ein Team nicht sieht, weiß es nicht. Die Heere der anderen schätzt es wie zuletzt am Abend.\n  const nachts = () => sim.nacht.phase === 'nacht', dunkel = (u, t) => imDunkeln(sim.nacht, u, t), abend = { pw: null, heim: new Map() };\n  function merken() { abend.pw = [0, 0, 0, 0]; for (const u of sim.list) if (!u.dead && u.kind !== 'summon') abend.pw[u.team] += worth(u) * (1 + 0.1 * sim.players[u.slot].weapon); abend.heim.clear(); for (const b of sim.barracks) if (b.alive) abend.heim.set(b.id, homeStrength(b.team, b)); }\n  const home = t =>"),
 ("    S.power = pw[t]; const bs","    if (nachts() && abend.pw) for (let j = 0; j < 4; j++) if (j !== t) pw[j] = abend.pw[j];\n    S.power = pw[t]; const bs"),
 ("if (u.team !== t) w += worth(u); if (w > tw)","if (u.team !== t && !dunkel(u, t)) w += worth(u); if (w > tw)"),
 ("  function homeStrength(j, b) { let w = 0;","  function homeStrength(j, b) { if (nachts() && abend.heim.has(b.id)) return abend.heim.get(b.id); let w = 0;"),
 ("  function strength(t, x, z, r) { let w = 0; for (const u of sim.query(x, z, r)) if (u.team !== t) w","  function strength(t, x, z, r) { let w = 0; for (const u of sim.query(x, z, r)) if (u.team !== t && !dunkel(u, t)) w"),
 ("!u.m.invul && !sim.hidden(u)) { E.push(u);","!u.m.invul && !sim.hidden(u, p.team)) { E.push(u);"),
 ("    teams, push, focus, D,","    teams, push, focus, D, merken,"),
])
for p,s in S.items(): open(p,'w').write(s)
print('eingebaut')
