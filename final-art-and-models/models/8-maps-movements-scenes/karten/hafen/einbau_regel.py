# Baut die Hafenregel in game/js ein. Aufruf im Hauptordner des Spiels: python3 einbau.py . Geht mit und ohne Amboss, vor oder nach flut.patch.
S={}
def tu(p,paare):
    s=S[p]=S.get(p) or open(p).read()
    if 'BODEN' in s or 'hafen.js' in s: raise SystemExit('schon eingebaut')
    for a,b in paare:
        if s.count(a)!=1: raise SystemExit(f'{p}: Stelle {s.count(a)} mal gefunden, nichts geschrieben: {a}')
        s=s.replace(a,b)
    S[p]=s
tu('game/js/shared/map.js',[
 ("// Team 0 Blau NW,","// Offener Boden ohne Schlucht, Säule und Hindernisse (Karte „Hafen“). Jede Simulation stellt ihn zu Beginn jedes Takts selbst ein.\nexport const BODEN = { offen: false };\n// Team 0 Blau NW,"),
 ("  const r2 = x * x + z * z, f = MAP.fountainRadius + margin;","  if (BODEN.offen) return true; const r2 = x * x + z * z, f = MAP.fountainRadius + margin;"),
 ("  const r2 = x * x + z * z;\n  return r2 <= MAP.discRadius","  if (BODEN.offen) return false; const r2 = x * x + z * z;\n  return r2 <= MAP.discRadius"),
])
tu('game/js/sim/nav.js',[
 ("import { MAP, OBSTACLES, walkable, onArm","import { MAP, OBSTACLES, BODEN, walkable, onArm"),
 ("export const inCanyon = (x, z) => {","export const inCanyon = (x, z) => { if (BODEN.offen) return false;"),
 ("    if (r2 < f * f) { const r = Math.sqrt(r2) || 1;","    if (BODEN.offen) { if (r2 > 1600) for (const o of this.buildings) { const dx = x - o.x, dz = z - o.z, R = MAP.barracksRadius + m * 0.6, q = dx * dx + dz * dz; if (q < R * R) { const l = Math.sqrt(q) || 1; x = o.x + (q ? dx / l : 1) * R; z = o.z + dz / l * R; } } }\n    else if (r2 < f * f) { const r = Math.sqrt(r2) || 1;"),
])
tu('game/js/sim/sim.js',[
 ("import { MAP, CORNERS,","import { MAP, BODEN, CORNERS,"),
 ("import { Nav, REST, inCanyon } from './nav.js';","import { Nav, REST, inCanyon } from './nav.js';\nimport { createHafen, hafenTakt, hafenEinheit, hafenSperre } from './hafen.js';"),
 ("this.nav = new Nav(this.barracks);","this.hafen = createHafen(this); BODEN.offen = this.hafen.R.an; this.nav = new Nav(this.barracks);"),
 ("    this.tickCount++; this.time = this.tickCount / 20;","    BODEN.offen = this.hafen.R.an; this.tickCount++; this.time = this.tickCount / 20;"),
 ("this.updateBridge(); ","this.updateBridge(); hafenTakt(this); "),
 ("this.think(u); if (this.over) return; ","if (hafenEinheit(this, u)) continue; this.think(u); if (this.over) return; if (this.hafen.R.an) hafenSperre(this, u); "),
])
# neuer ab quellstand-9: Schutz um das Becken, auf offenem Boden aus
S['game/js/sim/nav.js']=S['game/js/sim/nav.js'].replace('if (r2 > 121 && r2 < inn * inn + 1e-6) ausBecken(','if (!BODEN.offen && r2 > 121 && r2 < inn * inn + 1e-6) ausBecken(')
for p,s in S.items(): open(p,'w').write(s)
print('eingebaut')
