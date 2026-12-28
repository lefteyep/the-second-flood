# Baut die Kieferregel in game/js/sim ein. Aufruf im Hauptordner des Spiels: python3 einbau_regel.py . Reihenfolge: regelpaket-14.patch, Amboss, Hafen, Hirsch, Glocke, dann diese Karte.
p='game/js/sim/sim.js';s=open(p).read()
if 'kiefer.js' in s: raise SystemExit('schon eingebaut')
def r(a,b,n=1):
    global s
    if s.count(a)!=n: raise SystemExit(f'Stelle {s.count(a)} statt {n} mal gefunden, nichts geschrieben: {a}')
    s=s.replace(a,b)
r("import { Nav, REST, inCanyon } from './nav.js';","import { Nav, REST, inCanyon } from './nav.js';\nimport { createKiefer, kieferTakt, kieferEinheit, kieferWeg, kieferWand, kieferBeute, getrennt } from './kiefer.js';")
r("BODEN.offen = this.hafen.R.an || this.nacht.R.an","BODEN.offen = this.hafen.R.an || this.nacht.R.an || this.kiefer.R.an",2)
r("this.nacht = createNacht(this); ","this.nacht = createNacht(this); this.kiefer = createKiefer(this); ")
r("this.updateBridge(); ","this.updateBridge(); kieferTakt(this); ")
r("this.think(u); if (this.over) return; ","if (kieferEinheit(this, u)) continue; this.think(u); if (this.over) return; if (this.kiefer.R.an) kieferWeg(this, u); ")
r("if (!u.dash?.fly) this.resolveUnit(u); this.progress(u);","if (!u.dash?.fly) this.resolveUnit(u); if (this.kiefer.R.an) kieferWand(this, u); this.progress(u);")
r("o.m.invul || this.hidden(o, team)) continue;","o.m.invul || this.hidden(o, team) || getrennt(this.kiefer, u, o)) continue;")
r("(t.m && this.hidden(t, u.team)) || t.team","(t.m && this.hidden(t, u.team)) || getrennt(this.kiefer, u, t) || t.team")
r("!this.hidden(a, u.team) && Math.abs(a.x","!this.hidden(a, u.team) && !getrennt(this.kiefer, u, a) && Math.abs(a.x")
r("this.gold(k, g * ud, u.x","this.gold(k, g * ud * kieferBeute(this, u, k), u.x")
r("(T.bounty ?? 1) * ud *","(T.bounty ?? 1) * ud * kieferBeute(this, u, k) *")
r("BODEN.offen = this.hafen.R.an || this.nacht.R.an || this.kiefer.R.an","BODEN.steine = this.kiefer.R.an ? ZAEHNE : null; BODEN.offen = this.hafen.R.an || this.nacht.R.an || this.kiefer.R.an",2)
r("kieferBeute, getrennt }","kieferBeute, getrennt, ZAEHNE }")
sim=s
s=open('game/js/shared/map.js').read()
r("export const BODEN = { offen: false };","export const BODEN = { offen: false, steine: null }; // steine: Hindernisse {x, z, r} auf offenem Boden (Karte „Kiefer“)")
r("if (BODEN.offen) return true; const r2 = x * x + z * z, f","if (BODEN.offen) { if (BODEN.steine) for (const o of BODEN.steine) { const dx = x - o.x, dz = z - o.z, rr = o.r + margin; if (dx * dx + dz * dz < rr * rr) return false; } return true; } const r2 = x * x + z * z, f")
karte=s
s=open('game/js/sim/nav.js').read()
r("    if (BODEN.offen) { if (r2 > 1600)","    if (BODEN.offen) { if (BODEN.steine && r2 > 900) for (const o of BODEN.steine) { const dx = x - o.x, dz = z - o.z, R = o.r + mo, q = dx * dx + dz * dz; if (q < R * R) { const l = Math.sqrt(q) || 1; x = o.x + (q ? dx / l : 1) * R; z = o.z + dz / l * R; } } if (r2 > 1600)")
for q,t in ((p,sim),('game/js/shared/map.js',karte),('game/js/sim/nav.js',s)): open(q,'w').write(t)
print('eingebaut')
