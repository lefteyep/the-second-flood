// Deterministische Simulation, 20 Ticks je Sekunde. Beschreibung: README.md, Vertrag: docs/CONTRACT.md
import { MAP, BODEN, CORNERS, barracksPos, onArm, onTurntable, walkable } from '../shared/map.js';
import { sin, cos, PI, TAU, clamp, makeRng } from './detmath.js';
import { upgradeCost } from './data.js';
import { Nav, REST, inCanyon } from './nav.js';
import { createSchwinge, schwingeBoden, schwingeTakt, schwingeNetz, schwingeEinheit, schwingeSperre } from './schwinge.js';
import { createKiefer, kieferTakt, kieferEinheit, kieferWeg, kieferWand, kieferBeute, getrennt, ZAEHNE } from './kiefer.js';
import { createGlocke, glockeTakt, glockeTod, glockeDreht } from './glocke.js';
import { createNacht, nachtTakt, imDunkeln } from './nacht.js';
import { createOchse, ochseTakt, ochseRutscht } from './ochse.js';
import { createHafen, hafenTakt, hafenEinheit, hafenSperre } from './hafen.js';
import { createHammer, hammerTakt, hammerEinheit, hammerSperre } from './hammer.js';
import { abilitySpec, racialSpec, PROJECTILES, HERO_DTYPE } from './abilities.js';
import { FX, TASKS, dashHit, mods } from './effects.js';
import { createBrain } from './ai.js';
import { createSonder, SONDER_VOLK } from './sonder.js';
import { createFlut, flutTakt, flutEinheit } from './flut.js';

export const TICK = 1 / 20;
const KEYS = ['Q', 'W', 'E', 'R'], CELL = 2.5, GN = 66, GH = 82.5, GROSS = 1.25; // GROSS: ab diesem Radius reicht die Suche in den Nachbarzellen nicht, diese Einheiten stehen zusätzlich in this.big
const BAD = { stun: 1, slow: 1, root: 1, weaken: 1, poison: 1, silence: 1, taunt: 1, mark: 1, swarm: 1, sleep: 1, leash: 1, lure: 1, graverot: 1, fog: 1, blind: 1 };
const DEFAULTS = {
  heroAutoBuy: true, buybackBase: 150, buybackPerLevel: 30, openingUnits: 3, firstWave: 0.5, damagePerLevel: 0.08, heroArmor: 0, heroArmorPerLevel: 0, upgradeWeapon: 0.10, upgradeArmor: 0.08, weaponCurve: 0, itemAura: 0, itemSetBonus: { 1: 0, 2: 0, 3: 0 }, armorCurve: 0, heroItem: 0.14,
  xpShare: 0.45, xpRadius: 25, heroXp: 60, heroXpPerLevel: 10, assistGold: 0.3, streakGold: 45, streakGoldMax: 8, underdog: 0, heroRegen: 4, heroRegenBase: 0.05, manaRegen: 2, manaRegenPct: 0.012, manaRegenBase: 0.05, homeRadiusHero: 16, barracksArmor: 5, pushStart: -15,
  aggro: 9.5, splash: 2.6, splashShare: 0.5, siegeMelee: 3, idleReturn: 6, towerHero: 1, barracksRevenge: 0, attackBase: 1.12, leaderHate: 0, homeRadius: 32, pinned: 0.35, gegnerAbstand: 1.2, standfest: 0.25, assaultAggro: 4.5, marchAggro: 7.5, abort: 0.8,
  hero2: true, hero2At: 300, hero2Cost: 2500, hero2Level: 0.6, // zweiter Held: ab wann, Preis, Startstufe als Anteil der Stufe des ersten
  windupShare: 0.4, windupMin: 0, windupMax: 9, flightMin: 0.1, flightMax: 9, // Ausholzeit und Flugzeit in s (Belagerer ausgenommen)
};
const WHY = { gold: 'gold', max: 'max', dead: 'dead', cd: 'cooldown', mana: 'mana', level: 'level', inv: 'invulnerable', stun: 'stunned', target: 'target', passive: 'passive', alive: 'alive', early: 'early' };

export function createSim({ data, seed = 1, teamSize = 3, bridge = true, players, flut }) { return new Sim(data, seed, teamSize, bridge, players, flut); }

class Sim {
  constructor(data, seed, teamSize, bridge, defs, flut) {
    this.data = data; this.teamSize = teamSize; const pc = (n, re, d) => { const m = re.exec(data.upgrades[n]?.EffectPerLevel || ''); return m ? +m[1].replace(',', '.') / 100 : d; }; // Prozentwerte stehen als Text in upgrades.csv
    this.T = { ...DEFAULTS, upgradeWeapon: pc('Weapon', /([\d.,]+)\s*%/, 0.1), upgradeArmor: pc('Armor', /([\d.,]+)\s*%/, 0.08), heroItem: pc('HeroItem', /([\d.,]+)\s*%\s*Heldenkraft/, 0.14), itemAura: pc('HeroItem', /([\d.,]+)\s*%\s*Schaden/, 0), ...data.tuning.sim }; this.M = data.match; this.rng = makeRng((seed * 2654435761) >>> 0);
    this.tickCount = 0; this.time = 0; this.over = false; this.winner = -1; this.nextId = 1; this.events = [];
    this.players = []; this.barracks = []; this.units = new Map(); this.list = []; this.projectiles = new Map(); this.zones = []; this.tasks = []; this.returns = []; this.corpses = [];
    this.angle45 = 1; this.bridge = { angle: PI / 4, c: REST[0][0], s: REST[0][1], state: 'idle', nextAt: this.M.bridge.interval, warnAt: this.M.bridge.interval - this.M.bridge.warning, enabled: bridge && this.M.bridge.enabled, index: 1 };
    this.center = { team: -1, share: [0, 0, 0, 0] }; this.finalPhase = false; this.burning = false; this.siegeAt = this.M.siegeInterval; this.waveAt = this.T.firstWave; this.first = false; this.teamOut = [true, true, true, true];
    this.head = new Int32Array(GN * GN); this.next = new Int32Array(1024); this.tmp = { x: 0, z: 0 };
    this.xpA = +(/([\d.]+)\*L\*\(L\+1\)/.exec(data.match.xpForLevel)?.[1] ?? 60); const r = /([\d.]+)\s*\+\s*([\d.]+)/.exec(data.match.heroRespawn); this.respawn = data.tuning.sim?.respawn ?? [+(r?.[1] ?? 8), +(r?.[2] ?? 1.6)];
    this.cap = this.M.unitCapPerPlayer[teamSize] ?? 24;
    for (const d of defs) this.addPlayer(d);
    this.ochse = createOchse(this); this.hafen = createHafen(this); this.nacht = createNacht(this); this.kiefer = createKiefer(this); this.schwinge = createSchwinge(this); schwingeBoden(this.schwinge); BODEN.steine = this.kiefer.R.an ? ZAEHNE : null; BODEN.offen = this.ochse.R.an || this.hafen.R.an || this.nacht.R.an || this.kiefer.R.an; this.nav = new Nav(this.barracks); this.sonder = createSonder(this); this.brain = createBrain(this); this.glocke = createGlocke(this); this.hammer = createHammer(this); this.flut = createFlut(this, seed, flut);
  }

  // ---------- Aufbau ----------
  karteVolk(race, ai) { const K = this.data.tuning.raceByMap || {}; const A = this.data.tuning.raceByAi || {}; let f = (A[ai + this.teamSize] || A[ai])?.[race] ?? 1; for (const k in K) if (this.M[k]?.an) f *= K[k][race] ?? 1; return f; } // Ausgleich je Heimatkarte: k ist der Schalter der Karte in match (hafen, nacht, hammer, glocke). raceByAi: Ausgleich je Schwierigkeit, nur für Computergegner; ein Eintrag mit Spielerzahl je Ecke (hard2, hard3) geht vor
  addPlayer(d) {
    const team = Math.floor(d.slot / 3), index = d.slot % 3, race = this.data.race[d.race] ? d.race : this.data.races[0], hero = d.hero === null ? null : this.data.heroes[d.hero]?.Race === race ? d.hero : this.data.race[race].heroes[0], M = this.M;
    const hpf = M.barracksHealthBySize?.[this.teamSize] ?? 1; this.baseHp = M.barracksHealthByTier.map(v => Math.round(v * hpf)); const pos = barracksPos(team, index), b = { id: this.nextId++, kind: 'barracks', slot: d.slot, team, race, x: pos.x, z: pos.z, hp: this.baseHp[0], maxHp: this.baseHp[0], tier: 0, alive: true, dead: false, invulnerable: true, radius: MAP.barracksRadius, towerAt: 0, att: 0, lastHit: -99 };
    this.barracks.push(b); this.teamOut[team] = false;
    this.players[d.slot] = { slot: d.slot, team, index, race, hero, name: d.name ?? '', ai: d.ai ?? null, persona: d.persona ?? null, plan: d.plan ?? null, sonder: d.sonder !== undefined ? d.sonder : SONDER_VOLK[race] ?? null, opening: d.opening ?? null, gold: hero ? M.startGold : Math.max(0, M.startGold - M.heroCost), tier: 0, weapon: 0, armor: 0, racial: 0, items: 0, kills: 0, deaths: 0, heroKills: 0, goldEarned: 0, streak: 0, lost: 0, spent: { Tier: 0, Weapon: 0, Armor: 0, Racial: 0, HeroItem: 0 },
      unitCount: 0, unitCap: this.cap, heroId: 0, heroAlive: false, heroRespawnAt: 0, heroBought: false, heroLevel: 1, heroXp: 0, heroIds: [], h2: null, barracksId: b.id, alive: true, costs: {}, nextTierUnit: null, rally: null, spec: racialSpec(this.data, race), scale: Math.sqrt((this.data.tuning.raceBySize?.[this.teamSize]?.[race] ?? 1) * this.karteVolk(race, d.ai)),
      stats: { damage: 0, hero: 0, heroDamage: 0, barracksDamage: 0, heal: 0 } };
    this.refreshCosts(this.players[d.slot]);
  }
  refreshCosts(p) {
    const U = this.data.upgrades, R = this.data.race[p.race], b = this.barracks.find(b => b.id === p.barracksId);
    p.costs = { Tier: p.tier < 5 && b.alive ? upgradeCost(U['Tier' + (p.tier + 1)], 0) : null, Weapon: upgradeCost(U.Weapon, p.weapon), Armor: upgradeCost(U.Armor, p.armor), Racial: upgradeCost(R.racial, p.racial), HeroItem: p.hero ? upgradeCost(U.HeroItem, p.items) : null,
      Hero: !p.hero || !p.alive || p.heroAlive ? null : p.heroBought ? this.T.buybackBase + this.T.buybackPerLevel * p.heroLevel : this.M.heroCost,
      Hero2: !this.T.hero2 || !p.hero || !p.alive || !p.heroBought || p.h2?.heroAlive ? null : p.h2 ? this.T.buybackBase + this.T.buybackPerLevel * p.h2.heroLevel : this.T.hero2Cost };
    p.nextTierUnit = p.tier < 5 ? R.units[p.tier + 1] ?? null : null;
  }
  base(kind, type, p, x, z, def) {
    const [sx, sz] = CORNERS[p.team], l = Math.sqrt(0.5);
    return { id: this.nextId++, kind, type, race: p.race, slot: p.slot, team: p.team, x, z, px: x, pz: z, vx: 0, vz: 0, dx: -sx * l, dz: -sz * l, radius: def.Radius ?? 0.5, hp: 1, maxHp: 1, mana: 0, maxMana: 0, state: 'idle', attackSeq: 0, attackInterval: 1.5, attackHit: 0.6, castKey: null, castSeq: 0, order: null, buffs: [], def,
      dead: false, target: 0, slotDir: -1, pause: 0, att: 0, attPrev: 0, occ: 0, occPrev: 0, acd: 0.2, swing: -1, swingT: 0, lane: this.rng.next() * 2 - 1, wpx: x, wpz: z, wpT: 0, side: 0, sideT: 0, stuck: 0, idleT: 99, moving: false, ax: x, az: z, hitBy: 0, hitT: -99, fightT: -99, dirty: true, m: { spd: 1, dmg: 1, as: 1, take: 1, arm: 0, regen: 0, ls: 0, evade: 0, crit: 0, undying: 0, mreg: 1, dot: 0 }, f: 0, melee: def.Range < 4.5, siege: def.DamageType === 'Siege', spawnT: this.time,
      // alle Felder von Anfang an, damit die Engine eine einzige Objektform sieht
      wx: 0, wz: 1, want: false, near: 0, direct: false, wgx: 1e9, wgz: 1e9, sideK: 0, gate: false, hurry: 0, losT: 0, los: true, slotOf: 0, rides: false, rest: false, group: 0, level: 0, xp: 0, xpNext: null, cd: null, cdMax: null, manaCost: null, abilityLevel: null, dmgBase: 0, range: 0, speed: 0, armor: 0, armorType: 'Medium', dtype: 'Normal', interval: 1, rage: 0, guard: 0,
      until: 0, owner: 0, clone: false, raised: false, fixed: false, splash: 0, casting: null, queue: null, back: null, dash: null, sharp: false, passive: null, passiveLv: -1, usedUndying: false, returned: false, charge: 0, killer: 0, killerSlot: -1, ai: false, brainMove: false };
  }
  windup(u, i) { const T = this.T; return u.siege ? i * 0.4 : Math.min(i * 0.8, Math.max(T.windupMin, Math.min(T.windupMax, i * T.windupShare))); }
  put(u) { this.resolveUnit(u); u.px = u.x; u.pz = u.z; this.units.set(u.id, u); this.list.push(u); this.ev({ type: 'spawn', id: u.id }); return u; }
  soldierHp(p, def) { return Math.round(def.Health * p.scale * (1 + this.T.upgradeArmor * p.armor + this.T.armorCurve * p.armor * p.armor) * (1 + (p.spec.trait.hp || 0) + (p.spec.per.hp || 0) * p.racial)); }
  addSoldier(p, type, x, z) {
    const def = this.data.units[type], u = this.base('soldier', type, p, x, z, def), S = p.spec, r = (k) => (S.trait[k] || 0) + (S.per[k] || 0) * p.racial;
    u.maxHp = u.hp = this.soldierHp(p, def); u.dmgBase = def.Damage * p.scale; u.range = def.Range + r('range') * (u.melee ? 0 : 1); u.speed = def.MoveSpeed * (1 + r('spd')); u.armor = def.Armor + r('arm'); u.armorType = def.ArmorType; u.dtype = def.DamageType; u.splash = +def.Splash || 0; u.interval = def.AttackInterval; u.attackInterval = u.interval; u.attackHit = this.windup(u, u.interval);
    if (p.rally) u.order = { k: 'amove', x: p.rally.x, z: p.rally.z, sx: p.rally.x, sz: p.rally.z };
    return this.put(u);
  }
  wavePos(p, i) { const q = this.sonder?.spawn(p, i); if (p.sonder && i < 3) { const s = this.sonder.st[p.slot]; s.waves++; if (q) s.campWaves++; } return q ?? this.spawnPos(p, i); }
  spawnPos(p, i) { const b = barracksPos(p.team, p.index), l = Math.sqrt(b.x * b.x + b.z * b.z), nx = -b.x / l, nz = -b.z / l, s = (i % 4 - 1.5) * 1.5, f = 7.2 + Math.floor(i / 4) * 1.4; return { x: b.x + nx * f - nz * s, z: b.z + nz * f + nx * s }; }
  // Ein Spieler hat bis zu zwei Helden. R ist der Datensatz eines Helden: der Spieler selbst (erster Held) oder p.h2 (zweiter), beide mit hero, heroId, heroAlive, heroLevel, heroXp, heroCd, heroRespawnAt
  heroRec(u) { const p = this.players[u.slot]; return p.h2 && p.h2.heroId === u.id ? p.h2 : p; }
  *heroes(team = -1) { for (const p of this.players) if (p && (team < 0 || p.team === team)) { if (p.heroAlive) { const h = this.units.get(p.heroId); if (h) yield h; } if (p.h2?.heroAlive) { const h = this.units.get(p.h2.heroId); if (h) yield h; } } }
  spawnHero(p, R = p) {
    const def = this.data.heroes[R.hero], q = this.spawnPos(p, R === p ? 6 : 5), u = this.base('hero', R.hero, p, q.x, q.z, { ...def, Radius: def.Radius ?? 0.6 });
    u.speed = def.MoveSpeed; u.range = def.Range; u.armorType = 'Hero'; u.dtype = HERO_DTYPE[R.hero] ?? 'Normal'; u.interval = def.AttackInterval; u.attackInterval = u.interval; u.attackHit = this.windup(u, u.interval);
    u.level = R.heroLevel; u.xp = R.heroXp; u.cd = R.heroCd ?? { Q: 0, W: 0, E: 0, R: 0 }; u.cdMax = { Q: 0, W: 0, E: 0, R: 0 }; for (const k of KEYS) u.cdMax[k] = +this.data.abilities[R.hero]?.[k]?.Cooldown || 0; u.manaCost = {}; for (const k of KEYS) u.manaCost[k] = +this.data.abilities[R.hero]?.[k]?.Mana || 0;
    u.abilityLevel = { Q: 0, W: 0, E: 0, R: 0 }; this.heroStats(u, p); u.hp = u.maxHp; u.mana = u.maxMana; this.put(u); R.heroId = u.id; R.heroAlive = true; R.heroBought = true; R.heroRespawnAt = 0; p.heroIds = p.h2 ? [p.heroId, p.h2.heroId] : [p.heroId]; this.refreshCosts(p); return u;
  }
  heroStats(u, p) {
    const T = this.T, d = u.def, L = u.level, f = u.maxHp > 1 ? u.hp / u.maxHp : 1, it = this.itemPower(p) * Math.sqrt(this.heldGroesse(u.type)), om = u.maxMana;
    u.maxHp = Math.round((d.Health + d.HealthPerLevel * (L - 1)) * it); u.hp = u.maxHp * f; u.maxMana = Math.round(d.Mana + d.ManaPerLevel * (L - 1)); if (om) u.mana = Math.min(u.maxMana, u.mana + Math.max(0, u.maxMana - om));
    u.dmgBase = d.Damage * (1 + T.damagePerLevel * (L - 1)) * it; u.armor = T.heroArmor + T.heroArmorPerLevel * (L - 1); u.xpNext = L >= this.M.heroMaxLevel ? null : this.xpFor(L + 1);
    // Fähigkeiten lernen: 1 Q, 2 W, 3 E, R auf 6/12/18, sonst reihum (Q, W, E bis Stufe 5)
    const a = { Q: 0, W: 0, E: 0, R: 0 }, seq = ['Q', 'W', 'E']; let i = 0;
    for (let l = 1; l <= L; l++) { if (l === 6 || l === 12 || l === 18) { a.R++; continue; } let g = 0; while (g < 3 && a[seq[i % 3]] >= 5) { i++; g++; } if (g < 3) { a[seq[i % 3]]++; i++; } }
    u.abilityLevel = a; u.dirty = true;
  }
  xpFor(L) { return this.xpA * (L - 1) * L; } // Gesamterfahrung, ab der Stufe L gilt
  itemPower(p) { return 1 + this.T.heroItem * p.items + (p.items >= this.data.upgrades.HeroItem.MaxLevel ? this.T.itemSetBonus[this.teamSize] : 0); }
  heldGroesse(type) { return this.T.heldBySize?.[type]?.[this.teamSize] ?? 1; } // Stärke eines Helden bei 2 oder 3 Spielern je Ecke (browser_tuning.json, sim.heldBySize)
  power(h) { const p = this.players[h.slot]; return this.itemPower(p) * this.heldGroesse(h.type) * (this.data.heroes[h.type]?.Power ?? 1) * (h.clone ? 0.3 : 1); }
  addSummon(h, o) {
    const p = this.players[h.slot], u = this.base('summon', o.type, p, o.x, o.z, { Name: o.type, Radius: o.radius, Range: o.range, Bounty: 15, XP: 10, DamageType: o.dtype || 'Normal' });
    u.maxHp = u.hp = Math.round(o.hp); u.dmgBase = o.dmg; u.range = o.range; u.speed = o.speed; u.armor = 2; u.armorType = o.armorType; u.dtype = o.dtype || 'Normal'; u.interval = o.interval; u.attackInterval = u.interval; u.attackHit = this.windup(u, u.interval); u.fixed = !!o.fixed; u.splash = o.splash || 0; u.until = this.time + o.dur; u.owner = h.id; u.clone = !!o.clone; u.dx = h.dx; u.dz = h.dz; if (o.fixed) u.melee = false; if (o.take) { u.passive = { take: o.take }; } if (o.clone) { u.level = h.level; u.mana = h.mana; u.maxMana = h.maxMana; }
    return this.put(u);
  }
  addRaised(h, type, x, z, dur, frac) { const p = this.players[h.slot], u = this.addSoldier(p, type, x, z); u.kind = 'summon'; u.raised = true; u.order = null; u.maxHp = u.hp = Math.round(u.maxHp * frac); u.until = this.time + dur; u.owner = h.id; this.addBuff(u, 'raised', dur, {}, h); return u; }

  // ---------- Hilfen ----------
  ev(e) { this.events.push(e); }
  deny(slot, why) { this.ev({ type: 'denied', slot, reason: WHY[why] || why }); }
  gleich() { return this.bridge.state === 'turn' || this.bridge.state === 'warn' && this.bridge.nextAt - this.time <= 10; } // erst die letzten 10 s zählen für Soldaten, sonst warten sie bei langer Warnung zu lange am Rand
  cfg() { return this.gleich() ? (this.angle45 + 1) % 2 ? 0 : 1 : this.angle45 % 2 ? 0 : 1; } // Ziel-Stellung, wenn sie gleich dreht
  // Weg neuer Soldaten von der Kaserne zum Sammelpunkt (ohne Sammelpunkt: zur Mitte) als Punkteliste für die Minikarte. next = nach der nächsten Drehung. Ändert den Spielstand nicht.
  route(slot, next = false) {
    const p = this.players[slot], b = p && barracksPos(p.team, p.index), g = p?.rally ?? { x: CORNERS[p.team][0] * 5, z: CORNERS[p.team][1] * 5 }; if (!p) return [];
    const cfg = next ? 1 - this.curCfg() : this.curCfg(), q = this.spawnPos(p, 1), L = [{ x: b.x, z: b.z }, { x: q.x, z: q.z }], o = { x: 0, z: 0 }; let x = q.x, z = q.z;
    for (let i = 0; i < 40 && !this.nav.los(cfg, x, z, g.x, g.z); i++) { if (!this.nav.waypoint(cfg, x, z, g.x, g.z, o) || (o.x - x) * (o.x - x) + (o.z - z) * (o.z - z) < 0.5) break; x = o.x; z = o.z; L.push({ x, z }); }
    L.push({ x: g.x, z: g.z }); return L;
  }
  curCfg() { return this.angle45 % 2 ? 0 : 1; }
  resolveUnit(u) { if (this.sonder?.hasP && this.nav) this.sonder.collide(u); this.nav?.resolve(u, u.fixed ? 0.3 : u.radius > GROSS ? Math.min(u.radius, 1.6) + 0.1 : Math.min(u.radius, 0.7) + 0.1, this.bridge.c, this.bridge.s, u.fixed ? 0.3 : Math.min(u.radius, u.radius > GROSS ? 0.9 : 0.7) + 0.1); }
  face(u, x, z) { const a = x - u.x, b = z - u.z, l = Math.sqrt(a * a + b * b); if (l > 1e-4) { u.dx = a / l; u.dz = b / l; } }
  turnTo(u, dx, dz, rate) { const l = Math.sqrt(dx * dx + dz * dz); if (l < 1e-4) return; dx /= l; dz /= l; let x = u.dx + (dx - u.dx) * rate, z = u.dz + (dz - u.dz) * rate, q = Math.sqrt(x * x + z * z); if (q < 0.15) { x = u.dx * 0.7 - u.dz * 0.7; z = u.dz * 0.7 + u.dx * 0.7; q = Math.sqrt(x * x + z * z); } u.dx = x / q; u.dz = z / q; }
  shove(u, x, z) { if (u.fixed || u.dash || u.m.invul) return; const n = Math.ceil(Math.sqrt(x * x + z * z) / 0.8); for (let i = 0; i < n; i++) { u.x += x / n; u.z += z / n; this.resolveUnit(u); } }
  teleport(u, x, z) { u.x = x; u.z = z; this.resolveUnit(u); u.order = null; u.swing = -1; }
  buildGrid() {
    this.head.fill(-1); const L = this.list; this.big = L.filter(u => !u.dead && u.radius > GROSS && u.kind !== 'barracks'); if (this.next.length < L.length) this.next = new Int32Array(L.length * 2);
    for (let i = 0; i < L.length; i++) { const u = L[i]; if (u.dead) continue; const k = Math.floor((u.z + GH) / CELL) * GN + Math.floor((u.x + GH) / CELL); this.next[i] = this.head[k]; this.head[k] = i; }
  }
  query(x, z, r, out = []) { // lebende Einheiten im Umkreis (Rand zählt)
    const R = r + 2.2, a0 = clamp(Math.floor((x - R + GH) / CELL), 0, GN - 1), a1 = clamp(Math.floor((x + R + GH) / CELL), 0, GN - 1), b0 = clamp(Math.floor((z - R + GH) / CELL), 0, GN - 1), b1 = clamp(Math.floor((z + R + GH) / CELL), 0, GN - 1);
    for (let b = b0; b <= b1; b++) for (let a = a0; a <= a1; a++) for (let i = this.head[b * GN + a]; i >= 0; i = this.next[i]) { const u = this.list[i]; if (u.dead) continue; const dx = u.x - x, dz = u.z - z, q = r + u.radius; if (dx * dx + dz * dz <= q * q) out.push(u); }
    return out;
  }
  nearestEnemy(team, x, z, r) { let b = null, bd = 1e9; for (const u of this.query(x, z, r)) if (u.team !== team && !u.m.invul && !this.hidden(u, team)) { const d = (u.x - x) * (u.x - x) + (u.z - z) * (u.z - z); if (d < bd) { bd = d; b = u; } } return b; }
  get(id) { return this.units.get(id) ?? this.bById?.get(id); }
  hasLos(a, b) {
    if (this.bridge.state === 'turn' && (inCanyon(a.x, a.z) || inCanyon(b.x, b.z))) { const dx = b.x - a.x, dz = b.z - a.z, n = Math.floor(Math.sqrt(dx * dx + dz * dz)) + 1; for (let i = 1; i < n; i++) if (!walkable(a.x + dx * i / n, a.z + dz * i / n, this.bridge.c, this.bridge.s, 0.2)) return false; return true; }
    return this.nav.los(this.curCfg(), a.x, a.z, b.x, b.z);
  }

  // ---------- Buffs ----------
  addBuff(u, id, dur, m, src, aura = false) {
    if (u.dead) return; if (m.stun && (u.m.nostun || u.m.invul)) return; if (BAD[id] && u.m.invul) return; 
    const until = this.time + dur, one = SINGLE[id], o = u.buffs.find(b => b.id === id && (one || same(b.m, m) && (!m.dot || b.src === (src?.id ?? 0)))), bad = !!(BAD[id] || (src && src.team !== u.team));
    if (o) { o.until = Math.max(o.until, until); if (m.shield) m.shield = Math.max(m.shield, o.m.shield || 0); if (!same(o.m, m)) { o.m = m; u.dirty = true; } }
    else { u.buffs.push({ id, until, m, bad, aura, src: src?.id ?? 0 }); u.dirty = true; }
    if (!aura) this.ev({ type: 'buff', target: u.id, buff: id, until });
  }
  recalc(u) {
    const m = u.m = { spd: 1, dmg: 1, as: 1, take: 1, arm: 0, regen: 0, ls: 0, evade: 0, crit: 0, undying: 0, mreg: 1, dot: 0 }, p = this.players[u.slot]; u.dirty = false;
    const add = o => { for (const k in o) { const v = o[k]; if (k === 'spd' || k === 'dmg' || k === 'as' || k === 'take' || k === 'mreg') m[k] *= v; else m[k] = (m[k] || 0) + v; } };
    mergeBuffs(u.buffs, add); if (u.passive) add(u.passive); if (m.spd < 0.4) m.spd = 0.4;
    if (u.kind === 'soldier' || u.raised) { const S = p.spec, r = k => (S.trait[k] || 0) + (S.per[k] || 0) * p.racial; m.dmg *= (1 + this.T.upgradeWeapon * p.weapon + this.T.weaponCurve * p.weapon * p.weapon) * (1 + r('dmg')); m.as *= 1 + r('as'); m.ls += r('ls'); m.evade += r('evade') + (u.def.Tier === 0 ? r('evade0') : 0); m.regen += r('regen'); u.rage = r('rageAs'); u.guard = u.def.Tier === 0 ? S.trait.rangedTake || 1 : 1; }
  }
  updateBuffs(u) {
    let k = 0; const B = u.buffs; for (let i = 0; i < B.length; i++) { const b = B[i]; if (b.until > this.time) B[k++] = b; else { u.dirty = true; if (b.id === 'undying') { B.length = 0; this.kill(u, null, true); return false; } } }
    B.length = k; if (u.dirty) this.recalc(u); return true;
  }

  // ---------- Schaden, Tod, Gold ----------
  hurt(u, amt, dtype, src, o = {}) {
    if (u.dead || this.over) return 0; if (u.kind === 'barracks') return this.hurtBarracks(u, amt, dtype, src);
    if (u.dirty) this.recalc(u); const m = u.m; if (m.invul) return 0; let crit = false;
    if (!o.spell && dtype !== 'Siege') { if (src?.m?.miss && this.rng.next() < src.m.miss) { this.ev({ type: 'dodge', target: u.id, id: src.id, miss: true }); return 0; } if (m.evade && this.rng.next() < m.evade) { this.ev({ type: 'dodge', target: u.id, id: src?.id ?? 0, miss: false }); return 0; } }
    if (m.sleep && !o.wake) { for (const b of u.buffs) if (b.id === 'sleep') { b.until = 0; const w = b.m.sleep; b.m = {}; u.dirty = true; this.recalc(u); this.hurt(u, w, 'Magic', this.units.get(b.src) ?? null, { spell: true, wake: true }); } if (u.dead) return 0; }
    if (src?.m?.hunt && u.kind === 'hero' && u.hp < u.maxHp * 0.5) amt *= 1 + src.m.hunt;
    if (src && src.m) { amt *= o.spell ? 1 : src.m.dmg; if (!o.spell && src.m.crit && this.rng.next() < src.m.crit) { amt *= 2; crit = true; } }
    if (this.sonder && src?.slot >= 0) amt = this.sonder.amount(u, src, amt, o.spell); if (o.ranged && u.guard) amt *= u.guard; if (o.fern && m.fern) amt *= 1 - Math.min(0.5, m.fern); if (src?.m?.flutkraft && !o.thorn) amt *= 1 + src.m.flutkraft; const raw = amt;
    const row = this.data.damage[dtype]; amt *= (row ? +row[u.armorType] || 1 : 1) * m.take / (1 + 0.06 * (u.armor + m.arm)); if (amt <= 0) return 0;
    const sh = m.shield ? u.buffs.find(b => b.m.shield > 0) : null; let real = amt; if (sh) { const a = Math.min(sh.m.shield, real); sh.m.shield -= a; real -= a; if (sh.m.shield <= 0) { sh.until = 0; u.dirty = true; } }
    if (src) { const p = this.players[src.slot]; p.stats.damage += amt; if (src.kind === 'hero') p.stats.hero += amt; if (u.kind === 'hero') p.stats.heroDamage += amt; if (src.team !== u.team) { u.hitBy = src.id; u.hitT = this.time; u.fightT = this.time; src.fightT = this.time; } if (!o.spell && src.m?.ls) this.heal(src, real * src.m.ls, null, true); }
    if (src?.m?.rot && src.team !== u.team) this.addBuff(u, 'graverot', 3, { healcut: src.m.rot }, src, true);
    u.hp -= real; this.ev({ type: 'hit', id: src?.id ?? o.from ?? 0, target: u.id, x: u.x, z: u.z, dmg: amt, dtype, crit, spell: !!o.spell });
    if (u.hp <= 0) {
      if (m.undying && u.kind === 'soldier' && !u.usedUndying && this.rng.next() < m.undying) { u.usedUndying = true; u.hp = u.maxHp * 0.35; this.addBuff(u, 'undying', 5, {}, u); return amt; }
      this.kill(u, src, false, o.slot);
    }
    if (this.sonder && src && !o.spell && !u.dead) this.sonder.flow(u, src);
    if (m.thorns && src?.melee && !o.spell && !src.dead && src.id !== u.id) this.hurt(src, raw * m.thorns, src.dtype, u, { spell: true, thorn: true });
    return amt;
  }
  hurtBarracks(b, amt, dtype, src) {
    if (!b.alive || b.invulnerable) return 0; const M = this.M, f = this.finalPhase ? 1 + M.finalPhaseGrowth * (this.time - M.finalPhaseStart) / 60 : 1; amt *= (+this.data.damage[dtype].Fortified || 1) * (src?.m?.dmg ?? 1) * f / (1 + 0.06 * this.T.barracksArmor); if (src?.kind === 'hero') amt *= this.T.heroVsBarracks ?? 1;
    b.hp -= amt; b.lastHit = this.time; const p = src && this.players[src.slot]; if (p) p.stats.barracksDamage += amt; this.ev({ type: 'barracksHit', id: b.id, x: src?.x ?? b.x, z: src?.z ?? b.z, dmg: amt }); if (src) src.fightT = this.time;
    if (b.hp <= 0) this.downBarracks(b, src); return amt;
  }
  downBarracks(b, src) {
    b.alive = false; b.dead = true; b.hp = 0; const p = this.players[b.slot], by = src?.slot ?? -1; this.ev({ type: 'barracksDown', id: b.id, slot: b.slot, team: b.team, x: b.x, z: b.z, by }); p.costs.Tier = null;
    if (by >= 0) { const t = this.players[by].team, mates = this.players.filter(q => q && q.team === t && q.alive), g = this.M.barracksKillGoldTeam / Math.max(1, mates.length); for (const q of mates) this.gold(q, g, b.x, b.z, 'barracks'); }
    if (!this.barracks.some(q => q.team === b.team && q.alive)) {
      this.teamOut[b.team] = true; this.ev({ type: 'teamOut', team: b.team }); for (const q of this.players) if (q && q.team === b.team) { q.alive = false; q.heroRespawnAt = 0; if (q.h2) q.h2.heroRespawnAt = 0; q.costs = { Tier: null, Weapon: null, Armor: null, Racial: null, HeroItem: null, Hero: null, Hero2: null }; }
      for (const u of this.list) if (!u.dead && u.team === b.team) this.kill(u, null, true);
      const left = [0, 1, 2, 3].filter(t => !this.teamOut[t]); if (left.length <= 1) { this.over = true; this.winner = left[0] ?? this.players[by]?.team ?? 0; this.ev({ type: 'over', winner: this.winner }); }
    } else this.refreshCosts(p);
  }
  gold(p, n, x, z, reason) { p.gold += n; p.goldEarned += n; this.ev({ type: 'gold', slot: p.slot, amount: Math.round(n), x, z, reason }); }
  kill(u, src, silent, slot) {
    if (u.dead) return; u.dead = true; u.hp = 0; this.units.delete(u.id); const p = this.players[u.slot], ks = src ? src.slot : slot ?? -1, k = ks >= 0 && this.players[ks].team !== u.team ? this.players[ks] : null;
    this.ev({ type: 'death', id: u.id, utype: u.type, race: u.race, team: u.team, slot: u.slot, kind: u.kind, x: u.x, z: u.z, dx: u.dx, dz: u.dz, killer: src?.id ?? 0, clone: !!u.clone, flut: this.flut.ruhe });
    if (this.sonder && !silent) this.sonder.dead(u, k);
    for (const b of u.buffs) if (b.id === 'swarm' && b.until - this.time > 0.4) { const h = this.units.get(b.src), R = +this.data.abilities.HE_MothSeer?.Q?.Radius || 7; if (h) { let t = null, bd = 1e9; for (const v of this.query(u.x, u.z, R)) if (v.team === u.team && !v.fixed && !v.m.invul) { const d = (v.x - u.x) * (v.x - u.x) + (v.z - u.z) * (v.z - u.z) - (v.kind === 'hero' ? 9 : 0); if (d < bd) { bd = d; t = v; } } if (t) this.addBuff(t, 'swarm', b.until - this.time, b.m, h); } } else if (b.id === 'mark' && b.until > this.time) { const h = this.units.get(b.src); if (h) h.cd.R *= 0.5; }
    if (u.kind === 'soldier' && !u.returned) for (const h of this.heroes(u.team)) { if (h.m.toll) { const R = +this.data.abilities[h.type].E.Radius || 9; if ((h.x - u.x) * (h.x - u.x) + (h.z - u.z) * (h.z - u.z) < R * R) this.heal(h, h.m.toll, h, true); } }
    if (u.kind === 'soldier' && !u.returned && !silent && p.spec.trait.return && this.bById.get(p.barracksId).alive && (u.def.Tier === 0 || p.racial) && this.rng.next() < (u.def.Tier === 0 ? p.spec.trait.return : 0) + (p.spec.per.return || 0) * p.racial) this.returns.push({ at: this.time + (this.M.undeadReturnDelay ?? 2), slot: u.slot, type: u.type, x: u.x, z: u.z, dx: u.dx, dz: u.dz, group: u.group, order: u.order });
    if (u.kind === 'soldier') { p.lost++; if (!u.siege) { this.corpses.push({ type: u.type, x: u.x, z: u.z, t: this.time }); if (this.corpses.length > 40) this.corpses.shift(); if (!silent) glockeTod(this, u); } }
    if (u.kind === 'hero') { const R = this.heroRec(u); R.heroAlive = false; R.heroCd = u.cd; R.heroLevel = u.level; R.heroXp = u.xp; p.deaths++; if (p.alive) R.heroRespawnAt = this.time + this.respawn[0] + this.respawn[1] * u.level; this.refreshCosts(p); }
    if (!k || u.returned) { if (u.kind === 'hero') p.streak = 0; if (k) k.kills++; return; }
    const T = this.T, ud = this.underdog(k);
    if (u.kind === 'hero') {
      const g = this.M.heroKillGold + T.streakGold * Math.min(p.streak, T.streakGoldMax); this.gold(k, g * ud * kieferBeute(this, u, k), u.x, u.z, p.streak >= 3 ? 'shutdown' : 'heroKill'); k.heroKills++; k.kills++; p.streak = 0; k.streak++;
      if (!this.first) { this.first = true; this.ev({ type: 'firstBlood', slot: k.slot, victim: u.slot }); } if (k.streak >= 3) this.ev({ type: 'streak', slot: k.slot, count: k.streak });
      for (const q of this.players) if (q && q !== k && q.team === k.team) { let h = null; for (const e of [q.heroAlive && q.heroId, q.h2?.heroAlive && q.h2.heroId]) { const v = e && this.units.get(e); if (v && (!h || (v.x - u.x) * (v.x - u.x) + (v.z - u.z) * (v.z - u.z) < (h.x - u.x) * (h.x - u.x) + (h.z - u.z) * (h.z - u.z))) h = v; } if (h && (h.x - u.x) * (h.x - u.x) + (h.z - u.z) * (h.z - u.z) < 400) this.gold(q, this.M.heroKillGold * T.assistGold, u.x, u.z, 'assist'); }
    } else { k.kills++; if (u.def.Bounty) this.gold(k, u.def.Bounty * (T.bounty ?? 1) * ud * kieferBeute(this, u, k) * (src?.kind === 'hero' ? T.heroLastHit ?? 1 : 1), u.x, u.z, 'kill'); }
    // Erfahrung wird nie geteilt: Soldat voll für jeden lebenden Helden im Umkreis, Held voll für das ganze Team, auch für gefallene Helden
    if (u.kind === 'hero') { const xp = (T.heroXp + T.heroXpPerLevel * u.level) * ud; for (const q of this.players) if (q && q.team === k.team) for (const R of [q, q.h2]) if (R?.heroBought) { const h = R.heroAlive && this.units.get(R.heroId); if (h) this.addXp(h, xp); else this.bankXp(q, xp, R); } }
    else if (u.def.XP) for (const h of this.heroes(k.team)) { if ((h.x - u.x) * (h.x - u.x) + (h.z - u.z) * (h.z - u.z) < T.xpRadius * T.xpRadius) this.addXp(h, u.def.XP * T.xpShare * ud); }
  }
  underdog(p) { const k = this.T.underdog; if (!k || this.time < 240) return 1; const w = this.worth ??= [1, 1, 1, 1]; let s = 0, n = 0; for (let t = 0; t < 4; t++) if (!this.teamOut[t]) { s += w[t]; n++; } return clamp(1 + k * (1 - w[p.team] * n / Math.max(1, s)), 1 - k * 0.3, 1 + k * 0.5); }
  addXp(h, n) { const p = this.players[h.slot]; h.xp += n; let up = false; while (h.level < this.M.heroMaxLevel && h.xp >= this.xpFor(h.level + 1)) { h.level++; up = true; } if (up) { this.heroStats(h, p); this.heroPassive(h); h.hp = Math.min(h.maxHp, h.hp + h.maxHp * 0.15); this.ev({ type: 'levelup', id: h.id, level: h.level }); } const R = this.heroRec(h); R.heroLevel = h.level; R.heroXp = h.xp; }
  bankXp(p, n, R = p) { R.heroXp += n; while (R.heroLevel < this.M.heroMaxLevel && R.heroXp >= this.xpFor(R.heroLevel + 1)) R.heroLevel++; this.refreshCosts(p); } // Held liegt gerade am Boden
  heal(u, n, src, quiet) { if (u.dead || n <= 0 || u.hp >= u.maxHp) return; if (u.m.healcut) n *= Math.max(0.2, 1 - u.m.healcut); const a = Math.min(n, u.maxHp - u.hp); u.hp += a; if (src) this.players[src.slot].stats.heal += a; if (!quiet && a >= 1) this.ev({ type: 'heal', target: u.id, amount: a }); }

  // ---------- Fähigkeiten ----------
  amount(h, key) { const r = this.data.abilities[h.type]?.[key], l = h.abilityLevel[key]; if (!r || !l) return 0; const a = (+r.Amount1 || 0) + (+r.AmountPerLevel || 0) * (l - 1); const s = abilitySpec(this.data, h.type, key); const f = s.ai === 'heal' || s.aura && !s.aura.global && s.aura.who !== 'enemies' ? this.T.supportBySize?.[this.teamSize] ?? 1 : 1; return a * f * (s.aim === 'passive' || s.raw ? 1 : this.power(h) * (this.T.spell ?? 1)); } // Heilung und Auren wirken in vollen Teams auf dreimal so viele Soldaten, daher schwächer
  heroPassive(h) { h.passive = null; for (const k of KEYS) { const s = h.abilityLevel?.[k] ? abilitySpec(this.data, h.type, k) : null; if (s?.aim === 'passive' && s.self) h.passive = { ...h.passive, ...mods(s.self, this.amount(h, k)) }; } h.dirty = true; }
  auras(h) {
    const ip = this.players[h.slot].items; if (ip && this.T.itemAura) { const R = this.M.heroItemAuraRadius || 12, m = { dmg: 1 + this.T.itemAura * ip }; for (const u of this.query(h.x, h.z, R)) if (u.slot === h.slot && u.kind === 'soldier') this.addBuff(u, 'command', 0.8, m, h, true); }
    for (const k of KEYS) { const s = h.abilityLevel[k] ? abilitySpec(this.data, h.type, k) : null; if (s?.aim !== 'passive' || !s.aura) continue; const A = s.aura, m = mods(A.m, this.amount(h, k)), R = +this.data.abilities[h.type][k].Radius || 10, w = A.who || 'allies';
      for (const u of A.global ? this.list : this.query(h.x, h.z, R)) { if (u.dead) continue; const own = u.team === h.team; if (u.fixed || (w === 'enemies' && u.kind === 'summon' && u.fixed)) continue; if (w === 'enemies' ? own : !own) continue; if (w === 'soldiers' && u.kind === 'hero') continue; if (w === 'heroes' && u.kind !== 'hero') continue; this.addBuff(u, A.id, 0.8, m, h, true); } }
  }
  canCast(h, key) { const r = this.data.abilities[h.type]?.[key]; if (!r) return 'level'; const s = abilitySpec(this.data, h.type, key); if (s.aim === 'passive') return 'passive'; if (!h.abilityLevel[key]) return 'level'; if (h.cd[key] > 0) return 'cd'; if (h.mana < r.Mana && !(h.passive?.fourth && h.charge === 3)) return 'mana'; if (h.m.stun || h.m.silence) return 'stun'; return null; }
  tryCast(h, key, x, z, tid) { // sofort, Anlaufen oder Ablehnung
    const why = this.canCast(h, key); if (why) { this.deny(h.slot, why); return false; } const r = this.data.abilities[h.type][key], s = abilitySpec(this.data, h.type, key);
    if (s.aim !== 'self' && s.fx.some(f => f.k === 'dash' || f.k === 'blink' || f.k === 'step') && h.m.leash) { this.deny(h.slot, 'stun'); this.leashHurt(h, h.buffs.find(b => b.id === 'leash')); return false; }
    if (h.casting) { h.queue = { k: 'cast', key, x, z, target: tid }; return true; }
    let t = tid ? this.units.get(tid) : null;
    if (s.aim === 'ally') { if (!t || t.team !== h.team || t.fixed) { t = null; let b = 16; for (const u of this.query(x ?? h.x, z ?? h.z, 4)) if (u.team === h.team && !u.fixed) { const d = (u.x - (x ?? h.x)) * (u.x - (x ?? h.x)) + (u.z - (z ?? h.z)) * (u.z - (z ?? h.z)) - (u.kind === 'hero' ? 6 : 0); if (d < b) { b = d; t = u; } } t ??= h; } }
    else if (t && t.team === h.team && s.ai !== 'heal') t = null;
    if (s.heroOnly) { if (t?.kind !== 'hero' || t.clone || t.m.invul) { t = null; let b = 1e9; for (const u of this.query(x ?? h.x, z ?? h.z, 5)) if (u.kind === 'hero' && u.team !== h.team && !u.m.invul && !this.hidden(u, h.team)) { const d = (u.x - (x ?? h.x)) * (u.x - (x ?? h.x)) + (u.z - (z ?? h.z)) * (u.z - (z ?? h.z)); if (d < b) { b = d; t = u; } } } if (!t) { this.deny(h.slot, 'target'); return false; } } if (s.aim === 'unit' && !t) t = this.nearestEnemy(h.team, x ?? h.x, z ?? h.z, 5); if (t) { x = t.x; z = t.z; } if (x == null || Number.isNaN(x)) { x = h.x + h.dx * 3; z = h.z + h.dz * 3; }
    if (s.aim === 'point' || s.aim === 'unit' || s.aim === 'ally') { const dx = x - h.x, dz = z - h.z, d = Math.sqrt(dx * dx + dz * dz); if (d > r.Range + (t ? t.radius : 0) + 0.05) { h.order = { k: 'cast', key, x, z, target: t?.id ?? 0 }; return true; } }
    this.beginCast(h, key, x, z, t, r, s); return true;
  }
  beginCast(h, key, x, z, t, r, s) {
    if (s.aim === 'self') { x = h.x; z = h.z; } else this.face(h, x, z); const L = s.fx.some(f => f.k === 'dash' || f.k === 'line' || f.k === 'cone' || f.k === 'first' || f.k === 'wave') ? r.Range : 0; let dist = null;
    if (s.aim === 'dir') { const d = Math.sqrt((x - h.x) * (x - h.x) + (z - h.z) * (z - h.z)); if (s.fx.some(f => f.k === 'dash')) dist = clamp(d, 6, r.Range); x = h.x + h.dx * (dist ?? r.Range); z = h.z + h.dz * (dist ?? r.Range); }
    let boost = 1; if (h.passive?.fourth && ++h.charge >= 4) { h.charge = 0; boost = 1 + h.passive.fourth; } else h.mana -= r.Mana; h.mana = Math.max(0, h.mana); this.reveal(h); h.cd[key] = r.Cooldown; h.castKey = key; h.castSeq++; h.swing = -1; if (h.order?.k === 'cast') h.order = h.back ?? null; h.back = null;
    h.casting = { key, hero: h.type, tx: x, tz: z, dx: h.dx, dz: h.dz, amount: this.amount(h, key) * boost, radius: +r.Radius, range: +r.Range, dist, target: t, until: this.time + r.Telegraph, spec: s, length: L }; h.state = 'cast'; h.fightT = this.time;
    this.ev({ type: 'cast', id: h.id, hero: h.type, key, x: h.x, z: h.z, tx: x, tz: z, dx: h.dx, dz: h.dz, radius: +r.Radius, length: dist ?? L, telegraph: r.Telegraph });
  }
  reveal(u) { if (!u.m.invis) return; for (const b of u.buffs) if (b.m.invis) b.until = 0; u.dirty = true; u.m.invis = 0; }
  hidden(u, team) { return !!(u.m.invis && !u.m.marked) || (team !== undefined && imDunkeln(this.nacht, u, team)); } // mit team: auch die Nacht der Hirschkarte
  landCast(h) {
    const c = h.casting; h.casting = null; if (c.target && !c.target.dead && (c.spec.aim === 'unit' || c.spec.aim === 'ally')) { c.tx = c.target.x; c.tz = c.target.z; } let ids = [];
    if (c.spec.aim === 'self') { c.tx = h.x; c.tz = h.z; } for (const p of c.spec.fx) { const r = FX[p.k](this, h, p, c); for (const i of r) if (!ids.includes(i)) ids.push(i); }
    this.effect(h, c, ids, c.tx, c.tz, c.radius); if (h.queue) { const q = h.queue; h.queue = null; if (q.k === 'cast') this.tryCast(h, q.key, q.x, q.z, q.target); else h.order = q; }
  }
  effect(h, c, targets, tx, tz, radius) { this.ev({ type: 'effect', id: h.id, hero: h.type, key: c.key, x: h.x, z: h.z, tx, tz, dx: c.dx, dz: c.dz, radius, length: c.dist ?? c.length, targets, points: c.points || [] }); }
  addZone(o) { this.zones.push({ id: this.nextId++, kind: o.kind, x: o.x, z: o.z, radius: o.radius, team: o.team, start: this.time, until: this.time + o.dur, dx: o.dx, dz: o.dz, length: o.length, at: this.time, every: o.every, src: o.src, p: o.p, amount: o.amount, vx: o.vx || 0, vz: o.vz || 0, once: o.once || null }); }
  addTask(t) { t.at = this.time + (t.delay || 0); t.n = 0; this.tasks.push(t); }
  updateZones() {
    const Z = this.zones; let k = 0;
    for (const z of Z) {
      if (z.until <= this.time) continue; Z[k++] = z; if (z.vx || z.vz) { z.x += z.vx * TICK; z.z += z.vz * TICK; } if (z.at > this.time) continue; z.at += z.every; const p = z.p, h = z.src;
      for (const u of this.query(z.x, z.z, p.square ? z.radius * 1.42 : z.radius)) { if (p.square) { const a = u.x - z.x, b = u.z - z.z; if (Math.abs(a * z.dx + b * z.dz) > z.radius + u.radius || Math.abs(-a * z.dz + b * z.dx) > z.radius + u.radius) continue; } const own = u.team === z.team; if (z.once) { if (z.once.includes(u.id)) continue; z.once.push(u.id); if (own) { this.heal(u, z.amount * (p.heal || 0), h); continue; } }
        if (!own) { if (p.dps || p.dtype) this.hurt(u, z.amount * (p.dps ? z.every : 1), p.dtype || 'Magic', h, { spell: true }); if (p.slow) this.addBuff(u, 'slow', z.every + 0.2, { spd: p.slow }, h); if (p.root) this.addBuff(u, 'root', p.root, { root: 1 }, h); if (z.once && !u.dead) { if (p.stun) this.addBuff(u, 'stun', p.stun, { stun: 1 }, h); if (p.knock && u.radius < 1.3) this.shove(u, z.dx * p.knock, z.dz * p.knock); } }
        else if (p.heal) this.heal(u, z.amount * p.heal * z.every, h); if (p.buff && (p.buff.who === 'enemies') !== own && (p.buff.who !== 'soldiers' || u.kind === 'soldier' || u.raised)) { const n = u.buffs.length; this.addBuff(u, p.buff.id, p.buff.dur, mods(p.buff.m, z.amount), h, true); if (u.buffs.length > n) this.ev({ type: 'buff', target: u.id, buff: p.buff.id, until: z.until }); } }
    }
    Z.length = k; const T = this.tasks; k = 0; for (const t of T) { while (t.left > 0 && t.at <= this.time) { TASKS[t.fn](this, t); t.at += t.every; t.left--; t.n++; } if (t.left > 0) T[k++] = t; } T.length = k;
  }

  // ---------- Befehle ----------
  command(c, internal) {
    const p = this.players[c.p]; if (!p) return; if (c.t === 'ai') { p.ai = ['easy', 'normal', 'hard'].includes(c.level) ? c.level : null; return; } if (!p.alive || (p.ai && !internal)) return; if (this.flut.ruhe && c.t !== 'buy' && c.t !== 'rally') return; // {t:'ai'}: Platz an den Computer geben / zurücknehmen
    if (c.t === 'buy') return this.buy(p, c.item, c.hero); if (c.t === 'rally') { p.rally = Number.isFinite(c.x) && Number.isFinite(c.z) ? { x: clamp(c.x, -78, 78), z: clamp(c.z, -78, 78) } : null; return; }
    if (c.t === 'camp' || c.t === 'shatter' || c.t === 'tide' || c.t === 'prey' || c.t === 'stampede' || c.t === 'wall') return this.sonder?.command(p, c);
    if (c.t === 'cast') { const h = this.units.get(p.h2 && c.id === p.h2.heroId ? c.id : p.heroId); if (!h || h.dead) return this.deny(p.slot, 'dead'); if (!KEYS.includes(c.key)) return; if (Number.isFinite(c.x) && Number.isFinite(c.z)) { const o = h.order; if (this.tryCast(h, c.key, clamp(c.x, -80, 80), clamp(c.z, -80, 80), c.target)) { if (h.order?.k === 'cast') h.back = o?.k === 'cast' ? null : o; } } else this.tryCast(h, c.key, undefined, undefined, c.target); return; }
    let us; if (c.ids === 'all') us = this.list.filter(u => !u.dead && u.slot === p.slot && !u.fixed); else if (c.ids === 'army') us = this.list.filter(u => !u.dead && u.slot === p.slot && u.kind !== 'hero' && !u.fixed); else if (Array.isArray(c.ids)) { us = []; for (const i of c.ids) { const u = this.units.get(i); if (u && u.slot === p.slot && !u.fixed && !us.includes(u)) us.push(u); } } else return;
    if (!us.length) return;
    const give = (u, o) => { u.idleT = 0; u.stuck = 0; if (u.casting) { u.queue = o; return; } u.order = o; u.back = null; u.wpT = 0; if (o.k !== 'amove') { u.target = 0; } if (u.swing >= 0 && this.time - u.swingT < u.attackHit) { u.swing = -1; u.acd = Math.min(u.acd, 0.25); } };
    if (c.t === 'move' || c.t === 'amove') { if (!Number.isFinite(c.x) || !Number.isFinite(c.z)) return; const x = clamp(c.x, -78, 78), z = clamp(c.z, -78, 78); if (us.length === 1) { const q = { x, z }; this.nav.resolve(q, 0.7, this.bridge.c, this.bridge.s); give(us[0], { k: c.t, x: q.x, z: q.z, sx: q.x, sz: q.z }); if (us[0].kind === 'hero' && !us[0].casting) this.face(us[0], q.x, q.z); } else this.formation(us, x, z, c.t, give); }
    else if (c.t === 'attack') { const t = this.get(c.target); if (!t || t.dead || t.team === p.team) return; if (t.invulnerable) this.deny(p.slot, 'inv'); for (const u of us) { give(u, { k: 'attack', target: t.id, x: t.x, z: t.z }); if (!u.casting) { u.target = t.id; u.slotDir = -1; if (u.kind === 'hero') this.face(u, t.x, t.z); } } }
    else if (c.t === 'stop' || c.t === 'hold') for (const u of us) { give(u, { k: c.t, x: u.x, z: u.z }); if (!u.casting) { u.vx = u.vz = 0; if (c.t === 'stop') u.order = null; } u.target = 0; }
  }
  formation(us, x, z, k, give) { // Reihen quer zur Marschrichtung: Nahkampf vorn, Fernkampf hinten
    let cx = 0, cz = 0; for (const u of us) { cx += u.x; cz += u.z; } cx /= us.length; cz /= us.length; let dx = x - cx, dz = z - cz, l = Math.sqrt(dx * dx + dz * dz); if (l < 0.5) { dx = us[0].dx; dz = us[0].dz; l = 1; } dx /= l; dz /= l;
    const rank = u => (u.siege && !u.melee ? 3 : !u.melee ? 2 : u.radius > 0.7 ? 0 : 1), row = Math.max(3, Math.ceil(Math.sqrt(us.length * 2.2))), s = [...us].sort((a, b) => rank(a) - rank(b) || a.id - b.id), n = Math.ceil(us.length / row); let f = (n - 1) / 2 * 1.5;
    for (let i = 0; i < s.length; i += row) {
      const r = s.slice(i, i + row).sort((a, b) => (-(a.x * dz) + a.z * dx) - (-(b.x * dz) + b.z * dx) || a.id - b.id), w = Math.max(...r.map(u => u.radius)) * 2 + 0.45;
      r.forEach((u, j) => { const o = (j - (r.length - 1) / 2) * w, q = { x: x + dx * f - dz * o, z: z + dz * f + dx * o }; this.nav.resolve(q, 0.8, this.bridge.c, this.bridge.s); give(u, { k, x, z, sx: q.x, sz: q.z }); }); f -= w * 1.1;
    }
  }
  buy(p, item, hero) {
    if (item === 'Hero2' && p.costs.Hero2 != null && !p.h2) { if (this.time < this.T.hero2At) return this.deny(p.slot, 'early'); if (hero === p.hero || this.data.heroes[hero]?.Race !== p.race) return this.deny(p.slot, 'target'); }
    const c = p.costs[item]; if (c === undefined) return; if (this.flut.ruhe && (item === 'Hero' || item === 'Hero2')) return this.deny(p.slot, 'flut'); if (c === null) return this.deny(p.slot, item === 'Hero' || item === 'Hero2' ? 'alive' : 'max'); if (p.gold < c) return this.deny(p.slot, 'gold'); p.gold -= c; if (p.spent[item] != null) p.spent[item] += c;
    const all = f => { for (const u of this.list) if (!u.dead && u.slot === p.slot) f(u); }, h = this.units.get(p.heroId); let lv = 1;
    if (item === 'Tier') { lv = ++p.tier; const b = this.barracks.find(b => b.id === p.barracksId), f = b.hp / b.maxHp; b.tier = p.tier; b.maxHp = this.baseHp[p.tier]; b.hp = b.maxHp * f; } else if (item === 'Weapon') { lv = ++p.weapon; all(u => { u.dirty = true; }); } else if (item === 'Armor') lv = ++p.armor; else if (item === 'Racial') { lv = ++p.racial; all(u => { u.dirty = true; }); }
    else if (item === 'HeroItem') { lv = ++p.items; for (const e of [h, p.h2 && this.units.get(p.h2.heroId)]) if (e) this.heroStats(e, p); }
    else if (item === 'Hero2') { const nw = !p.h2; if (nw) { const L = Math.max(1, Math.floor(p.heroLevel * this.T.hero2Level)); p.h2 = { hero, heroId: 0, heroAlive: false, heroRespawnAt: 0, heroBought: true, heroLevel: L, heroXp: L > 1 ? this.xpFor(L) : 0, heroCd: undefined, brain: { think: 0, retreat: false } }; } const u = this.spawnHero(p, p.h2); this.heroPassive(u); if (!nw) this.ev({ type: 'respawn', id: u.id }); }
    else if (item === 'Hero') { const nw = !p.heroBought; const u = this.spawnHero(p); this.heroPassive(u); if (!nw) this.ev({ type: 'respawn', id: u.id }); }
    this.refreshCosts(p); this.ev({ type: 'upgrade', slot: p.slot, what: item, level: lv });
  }

  // ---------- Bewegung ----------
  go(u, gx, gz, stop) { // setzt die Wunschgeschwindigkeit; true = angekommen
    const dx = gx - u.x, dz = gz - u.z, d2 = dx * dx + dz * dz; if (d2 < stop * stop) { u.want = false; return true; }
    const b = this.bridge, hero = u.kind === 'hero', can = inCanyon(u.x, u.z); let tx, tz;
    if (can && b.state !== 'idle') { // auf einem Arm, der gleich dreht oder sich dreht: geradeaus herunter
      if (b.state === 'turn' || (!hero && this.gleich())) { const r = Math.sqrt(u.x * u.x + u.z * u.z), gr = Math.sqrt(gx * gx + gz * gz), out = (gr > 30 && (gx * u.x + gz * u.z) > 0.3 * gr * r); const uu = u.x * b.c + u.z * b.s, v = -u.x * b.s + u.z * b.c, k = (out ? 1 : -1) * 6; let U, V; if (Math.abs(uu) > Math.abs(v)) { U = uu + (uu > 0 ? k : -k); V = v * 0.9; } else { V = v + (v > 0 ? k : -k); U = uu * 0.9; } tx = U * b.c - V * b.s; tz = U * b.s + V * b.c; if (out && gr < 45) { tx = gx; tz = gz; } }
    }
    if (tx === undefined) {
      const mvd = (u.wgx - gx) * (u.wgx - gx) + (u.wgz - gz) * (u.wgz - gz); if (u.direct && mvd < 9) { u.wpx = gx; u.wpz = gz; }
      if (u.wpT <= this.tickCount || !(mvd < 1.5)) {
        const cfg = (hero && b.state === 'warn' ? this.curCfg() : can ? this.curCfg() : this.cfg()) + (this.schwinge.R.an ? schwingeNetz(this, u) : 0); u.wgx = gx; u.wgz = gz; u.wpT = this.tickCount + 5 + (u.id & 3);
        if (this.nav.los(cfg, u.x, u.z, gx, gz)) { u.wpx = gx; u.wpz = gz; u.direct = true; } else { u.direct = false; if (this.nav.waypoint(cfg, u.x, u.z, gx, gz, this.tmp)) { u.wpx = this.tmp.x; u.wpz = this.tmp.z; } if (!hero) { const ex = u.wpx - u.x, ez = u.wpz - u.z, l = Math.sqrt(ex * ex + ez * ez) || 1, o = u.lane * Math.min(3.2, l * 0.35), qx = u.wpx - ez / l * o, qz = u.wpz + ex / l * o; if (this.nav.free(cfg, qx, qz) && this.nav.los(cfg, u.x, u.z, qx, qz)) { u.wpx = qx; u.wpz = qz; } } }
      }
      tx = u.wpx; tz = u.wpz;
    }
    let ex = tx - u.x, ez = tz - u.z, l = Math.sqrt(ex * ex + ez * ez); if (l < 0.25) { u.wpT = 0; ex = dx; ez = dz; l = Math.sqrt(d2); } u.wx = ex / l; u.wz = ez / l; u.want = true; u.near = d2; return false;
  }
  steer(u) { // weicht stehenden und entgegenkommenden Nachbarn seitlich aus
    let wx = u.wx, wz = u.wz; if (u.sideT > this.time) { const a = 0.85 * u.side; const x = wx * 0.5 - wz * a, z = wz * 0.5 + wx * a, l = Math.sqrt(x * x + z * z); wx = x / l; wz = z / l; }
    const look = 1.5 + u.radius; let push = 0, block = 0; const a0 = Math.floor((u.x - look + GH) / CELL), a1 = Math.floor((u.x + look + GH) / CELL), b0 = Math.floor((u.z - look + GH) / CELL), b1 = Math.floor((u.z + look + GH) / CELL);
    const seen = o => {
      if (o === u || o.dead || o.id === u.target) return; const x = o.x - u.x, z = o.z - u.z, f = x * wx + z * wz; if (f <= 0 || f > look + o.radius) return; const s = -x * wz + z * wx, w = u.radius + o.radius + 0.12; if (s > w || s < -w) return; if (o.want && o.wx * wx + o.wz * wz > 0.3) return; // läuft mit
      const k = (1 - (s < 0 ? -s : s) / w * 0.6) * (1 - f / (look + o.radius) * 0.6); block = Math.max(block, k); push += s > 0.02 ? -k : s < -0.02 ? k : (u.id & 1 ? k : -k);
    };
    for (let b = Math.max(0, b0); b <= b1 && b < GN; b++) for (let a = Math.max(0, a0); a <= a1 && a < GN; a++) for (let i = this.head[b * GN + a]; i >= 0; i = this.next[i]) { const o = this.list[i]; if (o.radius <= GROSS) seen(o); }
    for (const o of this.big) { const x = o.x - u.x, z = o.z - u.z, q = look + o.radius + 0.7; if (x * x + z * z < q * q) seen(o); }
    if (this.sonder?.hasP) for (const q of this.sonder.pillars) { if (q.gone) continue; const x = q.x - u.x, z = q.z - u.z, f = x * wx + z * wz; if (f <= 0 || f > look + 0.5) continue; const s = -x * wz + z * wx, w = u.radius + 0.62; if (s > w || s < -w) continue; const k = (1 - (s < 0 ? -s : s) / w * 0.6) * (1 - f / (look + 0.5) * 0.6); block = Math.max(block, k); push += s > 0.02 ? -k : s < -0.02 ? k : (u.id & 1 ? k : -k); }
    if (block > 0.05) { const m = push > 0 ? 1 : push < 0 ? -1 : u.id & 1 ? 1 : -1; if (!u.side || u.sideK < this.tickCount) { u.side = m; } u.sideK = this.tickCount + 8; const a = Math.min(1.3, 0.4 + block * 1.1) * u.side, x = wx - wz * a, z = wz + wx * a, l = Math.sqrt(x * x + z * z); wx = x / l; wz = z / l; }
    this.stx = wx; this.stz = wz;
  }
  moveUnit(u) {
    const m = u.m, b = this.bridge;
    if (u.dash) { const d = u.dash, n = 2; for (let i = 0; i < n; i++) { u.x += d.vx * TICK / n; u.z += d.vz * TICK / n; if (d.fly) { u.x = clamp(u.x, -78, 78); u.z = clamp(u.z, -78, 78); } else this.resolveUnit(u); if (d.p) dashHit(this, u); if (this.over) return; } d.left -= TICK; if (d.c) { u.dx = d.c.dx; u.dz = d.c.dz; } if (d.left <= 0) u.dash = null; return; }
    if (!u.want || m.root || m.stun || u.fixed || u.pause > this.time) { u.vx *= 0.4; u.vz *= 0.4; if (u.vx * u.vx + u.vz * u.vz < 0.01) u.vx = u.vz = 0; u.want = false; if (!u.vx && !u.vz) return; }
    else {
      const sp = u.speed * m.spd * (u.hurry || 1); this.steer(u); let wx = this.stx, wz = this.stz; const lim = u.near < 1 && u.direct ? 0.35 + 0.65 * u.near : 1;
      // Absperrung: Soldaten betreten Arme nicht, während die Brücke warnt oder dreht
      if (b.state !== 'idle' && (u.kind !== 'hero' || b.state === 'turn') && !inCanyon(u.x, u.z)) { const x = u.x + wx * 0.9, z = u.z + wz * 0.9; if (inCanyon(x, z)) { const r = Math.sqrt(u.x * u.x + u.z * u.z) || 1, nx = u.x / r, nz = u.z / r, k = wx * nx + wz * nz; wx -= nx * k; wz -= nz * k; const t = Math.sqrt(wx * wx + wz * wz); if (t < 0.5 || !u.wide) { u.vx = u.vz = 0; u.want = false; u.gate = true; if (u.state === 'move') u.state = 'idle'; this.turnTo(u, u.wx, u.wz, 0.3); return; } } }
      const k = u.kind === 'hero' ? 0.8 : 0.35; u.vx += (wx * sp * lim - u.vx) * k; u.vz += (wz * sp * lim - u.vz) * k; this.turnTo(u, u.vx, u.vz, u.kind === 'hero' ? 0.85 : 0.3);
    }
    u.x += u.vx * TICK; u.z += u.vz * TICK;
  }
  hold(u) { // Fessel: Umkreis um den Kettenpunkt
    const b = u.buffs.find(b => b.id === 'leash'); if (!b) return; const dx = u.x - b.ax, dz = u.z - b.az, d = Math.sqrt(dx * dx + dz * dz); if (d <= b.r) return; u.x = b.ax + dx / d * b.r; u.z = b.az + dz / d * b.r; this.leashHurt(u, b);
  }
  leashHurt(u, b) { if (b && this.time >= b.next) { b.next = this.time + 1; this.hurt(u, b.dmg, 'Magic', this.units.get(b.src) ?? null, { spell: true }); } }
  separate() { // weiche Überlappungsauflösung; Kämpfende stehen fest, Helden schieben eigene Soldaten zur Seite
    const L = this.list;
    const pair = (u, o) => {
      const dx = o.x - u.x, dz = o.z - u.z, R = (u.radius + o.radius) * (u.team === o.team ? 0.98 : this.T.gegnerAbstand), q = dx * dx + dz * dz; if (q >= R * R) return;
      let d = Math.sqrt(q), nx, nz; if (d < 0.01) { nx = u.id & 1 ? 1 : 0; nz = 1 - nx; d = 0.01; } else { nx = dx / d; nz = dz / d; }
      let wa = this.weight(u, o), wb = this.weight(o, u); const s = wa + wb; if (s <= 0) return; const k = (R - d) * 0.55 / s; u.x -= nx * k * wa; u.z -= nz * k * wa; o.x += nx * k * wb; o.z += nz * k * wb;
    };
    for (let i = 0; i < L.length; i++) {
      const u = L[i]; if (u.dead || u.dash || u.radius > GROSS) continue; const a0 = Math.floor((u.x - CELL + GH) / CELL), b0 = Math.floor((u.z - CELL + GH) / CELL);
      for (let b = b0 < 0 ? 0 : b0; b <= b0 + 2 && b < GN; b++) for (let a = a0 < 0 ? 0 : a0; a <= a0 + 2 && a < GN; a++) for (let j = this.head[b * GN + a]; j >= 0; j = this.next[j]) { if (j <= i) continue; const o = L[j]; if (!o.dead && !o.dash && o.radius <= GROSS) pair(u, o); }
    }
    for (const u of this.big) if (!u.dead && !u.dash) for (const o of L) if (o !== u && !o.dead && !o.dash && (o.radius <= GROSS || o.id > u.id)) pair(u, o);
  }
  weight(u, o) { if (u.fixed) return 0; let w = u.want ? 1 : u.state === 'attack' ? 0.22 : u.order?.k === 'hold' ? 0.1 : 0.7; if (u.kind === 'hero' && o.team === u.team) w *= 0.12; else if (!u.want && u.state === 'attack' && o.want && o.team === u.team) w *= this.T.standfest; return w * 0.25 / (u.radius * u.radius); }

  // ---------- Kämpfen ----------
  reach(u, t) { return (u.m.fog && !u.melee ? Math.min(u.range, 3) : !u.melee && t.licht && this.nacht.phase === 'nacht' ? u.range * this.nacht.R.hell : u.range) + t.radius + (t.kind === 'barracks' && u.melee ? 0.4 : 0); }
  acquire(u) {
    const ord = u.order?.k, hero = u.kind === 'hero', R = ord === 'hold' || u.fixed ? u.range + 0.6 : hero ? Math.max(u.range + 2, 7) : Math.max(ord ? this.T.aggro : this.brain.focus(u), u.range + 1), team = u.team; let best = null, bs = 1e9; const x = u.x, z = u.z, cur = u.target;
    if (u.siege) for (const b of this.barracks) if (b.alive && !b.invulnerable && b.team !== team) { const d = Math.sqrt((b.x - x) * (b.x - x) + (b.z - z) * (b.z - z)); if (d < u.range + 12) return b; }
    let wall = null; if (!hero && u.id % 5 < 3) for (const b of this.barracks) if (b.alive && !b.invulnerable && b.team !== team) { const r = this.reach(u, b) + 1.5; if ((b.x - x) * (b.x - x) + (b.z - z) * (b.z - z) < r * r) { if (this.time - u.hitT > 1.5 || u.id % 5 === 0) return b; wall = b; } } // drei von fünf bleiben am Tor, solange sie niemand schlägt
    const a0 = Math.max(0, Math.floor((x - R + GH) / CELL)), a1 = Math.min(GN - 1, Math.floor((x + R + GH) / CELL)), b0 = Math.max(0, Math.floor((z - R + GH) / CELL)), b1 = Math.min(GN - 1, Math.floor((z + R + GH) / CELL));
    for (let b = b0; b <= b1; b++) for (let a = a0; a <= a1; a++) for (let i = this.head[b * GN + a]; i >= 0; i = this.next[i]) {
      const o = this.list[i]; if (o.dead || o.team === team || o.m.invul || this.hidden(o, team) || getrennt(this.kiefer, u, o)) continue; const dx = o.x - x, dz = o.z - z, d = Math.sqrt(dx * dx + dz * dz) - o.radius; if (d > R) continue;
      let s = d; if (u.melee && !u.siege) { s += Math.max(0, o.attPrev - (o.id === cur ? 1 : 0) - 1 - o.radius * 2) * 1.5; } if (o.kind === 'hero') s += 0.4; if (o.fixed) s += 0.5; if (o.id === cur) s -= 1.2; if (this.sonder && !hero && o.id === this.sonder.preyOf(team)) s -= this.sonder.P.beute.pull; if (o.id === u.hitBy && this.time - u.hitT < 2) s -= 1; s += o.hp / o.maxHp * 0.8;
      if (s < bs) { bs = s; best = o; }
    }
    if (best && bs > 1.5 && !u.fixed) { const d = Math.sqrt((best.x - x) * (best.x - x) + (best.z - z) * (best.z - z)); if (d > this.reach(u, best) && !this.hasLos(u, best)) best = null; else if (d > this.reach(u, best) && this.bridge.state !== 'idle' && inCanyon(best.x, best.z) !== inCanyon(x, z)) best = null; }
    if (wall && (!best || bs > 2.5)) return wall;
    if (!best || bs > 7) for (const b of this.barracks) if (b.alive && !b.invulnerable && b.team !== team) { const dx = b.x - x, dz = b.z - z, d = Math.sqrt(dx * dx + dz * dz); if (d < this.reach(u, b) + (ord === 'hold' ? 0 : hero ? 2 : 9)) { best = b; break; } }
    return best;
  }
  approach(u, t) { // Nahkämpfer verteilen sich im Ring ums Ziel, jeder so breit wie sein Körper
    if (!u.melee || t.kind === 'barracks') { if (t.kind === 'barracks') { let ax = u.x - t.x, az = u.z - t.z; const l = Math.sqrt(ax * ax + az * az) || 1, s = u.lane * 0.5; ax /= l; az /= l; const R = t.radius + Math.max(0.6, u.range * 0.8); this.go(u, t.x + (ax - az * s) * R, t.z + (az + ax * s) * R, 0.2); } else this.go(u, t.x, t.z, 0.2); return; }
    const R = t.radius + Math.max(u.radius * 1.2 + 0.05, u.range * 0.8);
    if (u.slotOf !== t.id || (this.tickCount + u.id) % 8 === 0) {
      const own = u.slotOf === t.id ? u.slotDir : -1, voll = (t.occPrev | t.occ) & (own >= 0 ? ~bogen(own, u.radius, R) : -1); let b = -1, bs = 1e9;
      for (let i = 0; i < PLATZ.length; i++) { if (voll & bogen(i, u.radius, R)) continue; const c = PLATZ[i], x = t.x + c[0] * R - u.x, z = t.z + c[1] * R - u.z; let q = Math.sqrt(x * x + z * z); if (i === own) q -= 0.7; if (q < bs) { bs = q; b = i; } }
      u.slotDir = b; u.slotOf = t.id;
    }
    if (u.slotDir < 0) { // Ring voll: Soldaten warten mit Abstand dahinter, Helden drängen sich durch
      if (u.kind === 'hero') { this.go(u, t.x, t.z, 0.05); return; }
      const x = u.x - t.x, z = u.z - t.z, l = Math.sqrt(x * x + z * z) || 1, W = R + u.radius * 2 + 0.3; if (l <= W + 0.4) { u.want = false; u.state = 'idle'; this.turnTo(u, -x, -z, 0.3); } else this.go(u, t.x + x / l * W, t.z + z / l * W, 0.3); return;
    }
    t.occ |= bogen(u.slotDir, u.radius, R); const c = PLATZ[u.slotDir]; this.go(u, t.x + c[0] * R, t.z + c[1] * R, 0.05); if (!u.want) this.go(u, t.x, t.z, 0.05);
  }
  strike(u, t) {
    const p = u.melee ? null : PROJECTILES[u.type] ?? PROJECTILES['*' + u.dtype] ?? PROJECTILES['*Normal'];
    if (p) return this.shoot(u, t, p, u.dmgBase);
    this.hurt(t, u.dmgBase, u.dtype, u); if (u.siege || u.splash) this.splash(u, t, u.dmgBase);
  }
  splash(u, t, dmg) { const r = u.splash || this.T.splash; for (const o of this.query(t.x, t.z, r)) if (o !== t && o.team !== u.team) this.hurt(o, dmg * (t.kind === 'barracks' ? 0.6 : this.T.splashShare), u.dtype, u, { ranged: !u.melee, fern: !u.melee }); }
  shoot(u, t, p, dmg, from) { const d = Math.sqrt((t.x - u.x) * (t.x - u.x) + (t.z - u.z) * (t.z - u.z)), id = this.nextId++; this.projectiles.set(id, { id, kind: p[0], x: u.x, z: u.z, px: u.x, pz: u.z, h: 0, ph: 0, arc: p[2] * Math.min(1, d / 8), tx: t.x, tz: t.z, team: u.team, type: u.type ?? 'tower', src: u, target: t, dur: Math.max(this.T.flightMin, u.siege ? d / p[1] : Math.min(this.T.flightMax, d / p[1])), t: 0, sx: u.x, sz: u.z, dmg, tower: !!from }); this.ev({ type: 'shoot', proj: id, id: u.id }); }
  updateProjectiles() {
    for (const q of this.projectiles.values()) {
      q.px = q.x; q.pz = q.z; q.ph = q.h; if (q.done) { this.projectiles.delete(q.id); continue; } q.t += TICK; const t = q.target; if (!t.dead) { q.tx = t.x; q.tz = t.z; } q.h = Math.min(1, q.t / q.dur); q.x = q.sx + (q.tx - q.sx) * q.h; q.z = q.sz + (q.tz - q.sz) * q.h;
      if (q.h >= 1) { q.done = true; const u = q.src; this.ev({ type: 'impact', proj: q.id, kind: q.kind, x: q.tx, z: q.tz, target: t.id });
        if (q.tower) { if (!t.dead) this.hurt(t, q.dmg, 'Pierce', null, { slot: q.src.slot, from: q.src.id, fern: true }); }
        else { if (!t.dead) this.hurt(t, q.dmg, u.dtype, u, { ranged: u.kind !== 'hero', fern: true }); if (u.siege || u.splash) this.splash(u, t.dead ? { x: q.tx, z: q.tz } : t, q.dmg); } }
    }
  }
  fight(u, t) { // true = beschäftigt
    const dx = t.x - u.x, dz = t.z - u.z, d = Math.sqrt(dx * dx + dz * dz), R = this.reach(u, t);
    if (u.swing >= 0) { u.want = false; u.state = 'attack'; this.turnTo(u, dx, dz, u.kind === 'hero' ? 0.8 : 0.4); return true; }
    if (d <= R) { u.want = false; u.state = 'attack'; this.turnTo(u, dx, dz, u.kind === 'hero' ? 0.9 : 0.35); if (u.melee && t.kind !== 'barracks') { let k = 0, bd = -1e9; for (let i = 0; i < PLATZ.length; i++) { const q = -dx * PLATZ[i][0] - dz * PLATZ[i][1]; if (q > bd) { bd = q; k = i; } } u.slotDir = k; u.slotOf = t.id; t.occ |= bogen(k, u.radius, d); }
      if (u.acd <= 0 && (u.dx * dx + u.dz * dz) > d * 0.5) { const as = u.m.as * (u.rage && u.hp < u.maxHp * 0.5 ? 1 + u.rage : 1); u.attackInterval = u.interval / as; u.attackHit = this.windup(u, u.attackInterval); u.acd = u.attackInterval; u.swing = t.id; u.swingT = this.time; u.attackSeq++; u.fightT = this.time; if (u.m.invis) this.reveal(u); this.ev({ type: 'swing', id: u.id, target: t.id }); }
      return true; }
    return false;
  }
  think(u) {
    if (u.camp) { this.sonder.walk(u); return; }
    const m = u.m, now = this.time, hero = u.kind === 'hero'; u.want = false; u.gate = false; if (u.acd > 0) u.acd -= TICK; u.hurry = 0;
    if (u.until && u.until <= now) { this.kill(u, null, true); return; }
    const o0 = u.order; if (m.stun) { u.state = 'stun'; u.swing = -1; if (u.casting) { u.mana += u.manaCost[u.casting.key]; u.cd[u.casting.key] = 2; u.casting = null; u.queue = null; } return; }
    if (u.dash) { u.state = 'cast'; return; }
    if (u.casting) { u.state = 'cast'; if (now >= u.casting.until - 1e-6) this.landCast(u); return; }
    if (u.swing >= 0) { const t = this.get(u.swing); if (!t || t.dead) { u.swing = -1; u.acd = Math.min(u.acd, u.attackInterval * 0.35); } else if (now - u.swingT >= u.attackHit - 1e-6) { u.swing = -1; const d = Math.sqrt((t.x - u.x) * (t.x - u.x) + (t.z - u.z) * (t.z - u.z)); if (d <= this.reach(u, t) + 1.3) this.strike(u, t); if (u.dead || this.over) return; } }
    if (m.lure || m.taunt) { const b = u.buffs.find(b => b.m.lure || b.m.taunt), h = this.units.get(b.src); if (h && !h.dead) { u.idleT = Math.max(u.idleT, 0); if (m.lure) { u.swing = -1; u.state = 'move'; if (this.go(u, h.x, h.z, 1.2)) u.state = 'idle'; return; } u.target = h.id; if (!this.fight(u, h)) { u.state = 'move'; this.approach(u, h); } return; } }
    const o = o0, k = o?.k;
    if (k === 'move') { u.idleT = 0; u.state = 'move'; const done = this.go(u, o.sx, o.sz, hero ? 0.15 : 0.35); if (done || this.settled(u, o)) { u.order = null; u.state = 'idle'; u.target = 0; } return; }
    if (k === 'cast') { const t = o.target ? this.units.get(o.target) : null; if (t && !t.dead) { o.x = t.x; o.z = t.z; } else if (o.target) { u.order = u.back ?? null; return; } const r = this.data.abilities[u.type][o.key], d2 = (o.x - u.x) * (o.x - u.x) + (o.z - u.z) * (o.z - u.z), R = +r.Range + (t ? t.radius : 0); if (d2 <= R * R) { const b = u.back; if (this.canCast(u, o.key)) { u.order = b ?? null; this.deny(u.slot, this.canCast(u, o.key)); } else { this.tryCast(u, o.key, o.x, o.z, o.target); } return; } u.state = 'move'; this.go(u, o.x, o.z, 0.2); return; }
    let t = u.target ? this.get(u.target) : null; if (t && (t.dead || t.m?.invul || (t.m && this.hidden(t, u.team)) || getrennt(this.kiefer, u, t) || t.team === u.team || t.invulnerable)) { t = null; }
    if (k === 'attack') { const q = this.get(o.target); if (!q || q.dead || o.until < now || (q.m && this.hidden(q, u.team))) { u.order = null; u.idleT = o.until ? 99 : 0; t = null; } else { t = q; if (!this.fight(u, t)) { u.state = 'move'; if (t.kind !== 'barracks' && this.hasLosCached(u, t)) this.approach(u, t); else if (t.kind === 'barracks') this.approach(u, t); else this.go(u, t.x, t.z, 0.3); } return; } }
    const scan = (this.tickCount + u.id) % (t ? 7 : hero ? 2 : 4) === 0;
    if (scan || (!t && u.target)) { // neues Ziel nur, wenn das alte nicht gerade geschlagen wird
      const inR = t && this.inReach(u, t); if (!inR || (u.siege && t.kind !== 'barracks')) { const n = u.brainMove || hero && u.m.invis && !k ? (t = null) : this.acquire(u); if (n && !t) { u.ax = u.x; u.az = u.z; } if (n && (!t || n !== t)) { t = n; u.slotDir = -1; } else if (!n) t = null; }
      if (!t && u.hitBy && !u.m.invis && now - u.hitT < 1.2 && k !== 'hold' && !u.fixed && !u.brainMove) { const a = this.units.get(u.hitBy); if (a && !a.dead && !a.m.invul && a.team !== u.team && !this.hidden(a, u.team) && !getrennt(this.kiefer, u, a) && Math.abs(a.x - u.x) + Math.abs(a.z - u.z) < 20 && this.hasLos(u, a)) { t = a; u.ax = u.x; u.az = u.z; } }
    }
    if (t && !u.fixed && !this.inReach(u, t)) { const ax = u.x - u.ax, az = u.z - u.az, L = k === 'amove' || (!hero && !k) ? 18 : hero && u.ai ? 14 : 9; if (ax * ax + az * az > L * L) { t = null; u.ax = u.x; u.az = u.z; } }
    u.target = t ? t.id : 0;
    if (t) { if (u.idleT < this.T.idleReturn) u.idleT = 0; if (this.fight(u, t)) return; if (k === 'hold' || u.fixed) { u.state = 'idle'; return; } u.state = 'move'; this.approach(u, t); return; }
    if (u.fixed || k === 'hold') { u.state = 'idle'; return; }
    if (k === 'amove') { u.idleT = 0; u.state = 'move'; if (this.go(u, o.sx, o.sz, hero ? 0.3 : 0.5) || this.settled(u, o)) { u.order = null; u.state = 'idle'; } return; }
    if (hero) { u.state = 'idle'; return; }
    u.idleT += TICK; if (u.idleT < this.T.idleReturn) { u.state = 'idle'; return; }
    this.brain.push(u); // automatischer Vormarsch
  }
  inReach(u, t) { const dx = t.x - u.x, dz = t.z - u.z, R = this.reach(u, t); return dx * dx + dz * dz <= R * R; }
  hasLosCached(u, t) { if (!(u.losT > this.tickCount)) { u.losT = this.tickCount + 6; u.los = this.hasLos(u, t); } return u.los; }
  settled(u, o) { const dx = o.sx - u.x, dz = o.sz - u.z, d = dx * dx + dz * dz; return u.stuck > 0.4 && d < 9 || u.stuck > 2.5 && d < 40; }
  progress(u) { // Stau erkennen und kurz seitlich ausweichen
    if (!u.want || u.state === 'attack') { u.stuck = Math.max(0, u.stuck - TICK); return; } const dx = u.x - u.px, dz = u.z - u.pz, f = dx * u.wx + dz * u.wz; if (f < u.speed * u.m.spd * TICK * 0.2) { u.stuck += TICK; if (u.stuck > 0.7 && u.sideT < this.time) { u.sideT = this.time + 0.5; u.side = this.rng.next() < 0.5 ? 1 : -1; u.wpT = 0; } } else u.stuck = Math.max(0, u.stuck - TICK * 2);
    if (u.stuck > 1.3 && u.kind !== 'hero' && !u.order && this.bridge.state === 'idle') { u.pause = this.time + 0.6 + (u.id & 7) * 0.1; u.stuck = 0.4; u.idleT = Math.max(u.idleT, 0); } // kein Durchkommen: kurz warten statt in die Vorderleute zu drücken
    if (u.stuck > 0.35 && u.state === 'move') u.state = 'idle'; // steht in der zweiten Reihe: nicht auf der Stelle laufen
  }

  // ---------- Brücke ----------
  updateBridge() {
    const b = this.bridge, B = this.M.bridge; if (!b.enabled || this.flut.laeuft) return; const t = this.time;
    if (b.state === 'idle' && t < b.warnAt && t > b.warnAt - 4) this.nav.vorbauen(this.curCfg());
    if (b.state === 'idle' && t >= b.warnAt) { b.state = 'warn'; this.ev({ type: 'bridge', state: 'warn' }); for (const u of this.list) u.wpT = 0; }
    if (b.state === 'warn' && t >= b.nextAt) { b.state = 'turn'; b.turnAt = b.nextAt; this.ev({ type: 'bridge', state: 'turn' }); }
    if (b.state === 'turn') {
      let f = (t - b.turnAt) / B.turnDuration; const end = f >= 1 - 1e-9; f = end ? 1 : f; const e = f * f * (3 - 2 * f), a = (this.angle45 + e) * PI / 4, oc = b.c, os = b.s; let c, s;
      if (end) { const i = (this.angle45 + 1) % 8, q = REST[1][0], w = REST[0][0]; c = [q, w, 0, -w, -q, -w, 0, w][i]; s = [0, w, q, w, 0, -w, -q, -w][i]; } else { c = cos(a); s = sin(a); }
      const dc = c * oc + s * os, ds = s * oc - c * os; const rot = o => { const x = o.x * dc - o.z * ds; o.z = o.x * ds + o.z * dc; o.x = x; }, dir = o => { const x = o.dx * dc - o.dz * ds; o.dz = o.dx * ds + o.dz * dc; o.dx = x; };
      for (const u of this.list) if (!u.dead && !u.dash && onTurntable(u.x, u.z, oc, os)) { rot(u); dir(u); const x = u.vx * dc - u.vz * ds; u.vz = u.vx * ds + u.vz * dc; u.vx = x; u.rides = true; } for (const z of this.zones) if (onTurntable(z.x, z.z, oc, os)) { rot(z); dir(z); const x = z.vx * dc - z.vz * ds; z.vz = z.vx * ds + z.vz * dc; z.vx = x; }
      this.sonder?.rotate(rot, dir, q => onTurntable(q.x, q.z, oc, os)); for (const q of this.corpses) if (onTurntable(q.x, q.z, oc, os)) rot(q); glockeDreht(this, rot, (x, z) => onTurntable(x, z, oc, os)); for (const q of this.returns) if (onTurntable(q.x, q.z, oc, os)) { rot(q); dir(q); }
      for (const u of this.list) for (const l of u.buffs) if (l.ax !== undefined) { const q = { x: l.ax, z: l.az }; if (onTurntable(q.x, q.z, oc, os)) { rot(q); l.ax = q.x; l.az = q.z; } }
      b.c = c; b.s = s; b.angle = a; if (end) { this.angle45++; b.index = this.angle45; b.angle = this.angle45 * PI / 4; b.state = 'idle'; b.nextAt = b.turnAt + B.interval; b.warnAt = b.nextAt - B.warning; this.ev({ type: 'bridge', state: 'idle' }); for (const u of this.list) u.wpT = 0; }
    }
  }

  // ---------- Takt ----------
  tick(cmds) {
    this.events = []; if (this.over) { for (const u of this.list) { u.px = u.x; u.pz = u.z; } return; }
    BODEN.steine = this.kiefer.R.an ? ZAEHNE : null; BODEN.offen = this.ochse.R.an || this.hafen.R.an || this.nacht.R.an || this.kiefer.R.an; schwingeBoden(this.schwinge); this.tickCount++; this.time = this.tickCount / 20; const now = this.time, M = this.M, T = this.T, L = this.list;
    if (this.tickCount === 1) { this.bById = new Map(this.barracks.map(b => [b.id, b])); for (const p of this.players) if (p) { if (T.heroAutoBuy && p.hero && p.gold >= M.heroCost) this.buy(p, 'Hero'); for (let i = 0; i < T.openingUnits; i++) { const q = this.spawnPos(p, i); this.addSoldier(p, this.data.race[p.race].units[0], q.x, q.z); } } }
    for (const u of L) { u.px = u.x; u.pz = u.z; u.attPrev = u.att; u.att = 0; u.occPrev = u.occ; u.occ = 0; }
    flutTakt(this); this.updateBridge(); if (this.schwinge.R.an) { schwingeTakt(this); schwingeBoden(this.schwinge); } kieferTakt(this); glockeTakt(this); hafenTakt(this); ochseTakt(this); hammerTakt(this); if (this.over) return; this.economy(); if (this.over) return; this.buildGrid(); nachtTakt(this); const ruhe = this.flut.ruhe;
    if (this.sonder && !ruhe) { this.sonder.update(); if (this.over) return; }
    if (cmds) for (const c of cmds) if (c) this.command(c, false);
    if (!ruhe) this.brain.update();
    const n = L.length; for (let i = 0; i < n; i++) { const u = L[i]; if (u.dead) continue; if (u.buffs.length || u.dirty) if (!this.updateBuffs(u)) continue; if (ruhe) { flutEinheit(this, u); continue; } this.vitals(u, i); if (u.dead) continue; if (hammerEinheit(this, u)) continue; if (hafenEinheit(this, u)) continue; if (kieferEinheit(this, u) || schwingeEinheit(this, u)) continue; this.think(u); if (this.over) return; if (this.kiefer.R.an) kieferWeg(this, u); if (this.schwinge.R.an) schwingeSperre(this, u); if (this.hafen.R.an) hafenSperre(this, u); if (this.hammer.R.an) hammerSperre(this, u); if (u.melee && u.target && !u.dead) { const t = this.units.get(u.target); if (t) t.att++; } }
    for (let i = 0; i < n; i++) if (!L[i].dead) this.moveUnit(L[i]); if (this.over) return; ochseRutscht(this);
    this.separate(); for (let i = 0; i < n; i++) { const u = L[i]; if (!u.dead) { if (u.m.leash) { this.hold(u); if (u.dead) continue; } if (!u.dash?.fly) this.resolveUnit(u); if (this.kiefer.R.an) kieferWand(this, u); this.progress(u); } }
    this.updateProjectiles(); if (this.over) return; this.updateZones(); if (this.over) return; if (!ruhe) this.towers();
    let k = 0; for (let i = 0; i < L.length; i++) if (!L[i].dead) L[k++] = L[i]; L.length = k; this.buildGrid(); // damit query() auch zwischen zwei Takten stimmt
  }
  vitals(u, i) {
    const m = u.m, T = this.T; if (m.dot && this.tickCount % 10 === 0) { for (const b of [...u.buffs]) if (b.m.dot) { this.hurt(u, b.m.dot * 0.5, 'Magic', this.units.get(b.src) ?? null, { spell: true }); if (u.dead) return; } } if (m.regen && u.hp < u.maxHp) u.hp = Math.min(u.maxHp, u.hp + m.regen * TICK); const inC = u.x * u.x + u.z * u.z < MAP.centerRadius * MAP.centerRadius; if (inC && this.M.centerHealPct && !u.fixed && u.hp < u.maxHp) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * this.M.centerHealPct * TICK);
    if (u.kind !== 'hero') return; for (const k of KEYS) if (u.cd[k] > 0) u.cd[k] = Math.max(0, u.cd[k] - TICK * (inC ? this.M.centerCooldownRate ?? 1 : 1)); if (u.passiveLv !== u.level) { u.passiveLv = u.level; this.heroPassive(u); this.recalc(u); }
    const p = this.players[u.slot], b = this.bById.get(p.barracksId), home = b.alive && (u.x - b.x) * (u.x - b.x) + (u.z - b.z) * (u.z - b.z) < T.homeRadiusHero * T.homeRadiusHero, r2 = u.x * u.x + u.z * u.z;
    u.hp = Math.min(u.maxHp, u.hp + TICK * (T.heroRegen + (home ? u.maxHp * T.heroRegenBase : 0))); u.mana = Math.min(u.maxMana, u.mana + TICK * ((T.manaRegen + u.maxMana * T.manaRegenPct) * m.mreg * (r2 < MAP.centerRadius * MAP.centerRadius ? 1 + this.M.centerManaBonus : 1) + (home ? u.maxMana * T.manaRegenBase : 0)));
    if (u.passive?.resin && this.time - u.hitT > 6 && !u.buffs.some(b => b.id === 'resin')) this.addBuff(u, 'resin', 9999, { shield: u.passive.resin }, u);
    if (u.passive?.witterung && (this.tickCount + u.id) % 5 === 0 && this.wittert(u)) this.addBuff(u, 'witterung', 0.4, { spd: 1 + u.passive.witterung }, u, true);
    if ((this.tickCount + u.id) % 8 === 0) this.auras(u);
  }
  wittert(h) { // läuft sie gerade auf einen Helden unter halbem Leben zu?
    if (h.vx * h.vx + h.vz * h.vz < 1) return false; for (const u of this.query(h.x, h.z, +this.data.abilities[h.type].E.Radius || 18)) { if (u.kind !== 'hero' || u.clone || u.team === h.team || u.hp > u.maxHp * 0.5 || u.m.invul || this.hidden(u, h.team)) continue; const x = u.x - h.x, z = u.z - h.z, a = x * h.vx + z * h.vz; if (a > 0 && a * a > 0.5 * (x * x + z * z) * (h.vx * h.vx + h.vz * h.vz)) return true; } return false; }
  rise() { // Wiederkehr der Untoten
    const R = this.returns; if (!R.length) return; let k = 0; for (const r of R) { if (r.at > this.time) { R[k++] = r; continue; } const p = this.players[r.slot]; if (!this.bById.get(p.barracksId).alive) continue; const u = this.addSoldier(p, r.type, r.x, r.z); u.returned = true; u.dx = r.dx; u.dz = r.dz; u.group = r.group; u.order = r.order; u.hp = Math.round(u.maxHp * (p.spec.trait.returnHp || 0.3)); this.ev({ type: 'rise', id: u.id }); } R.length = k;
  }
  economy() {
    this.rise();
    const now = this.time, M = this.M, T = this.T; if (!this.finalPhase && now >= M.finalPhaseStart) { this.finalPhase = true; this.ev({ type: 'finalPhase' }); }
    for (const b of this.barracks) { b.invulnerable = now < M.barracksInvulnerableUntil || this.flut.ruhe; if (b.alive && !this.finalPhase && b.hp < b.maxHp) b.hp = Math.min(b.maxHp, b.hp + M.barracksRegenPerSecond * TICK); }
    this.burn(); if (this.over) return;
    for (const p of this.players) if (p && p.alive) { const g = (M.baseGoldPerSecond + (this.center.team === p.team ? M.centerHoldBonusGoldPerSecond : 0)) * TICK; p.gold += g; p.goldEarned += g; for (const R of [p, p.h2]) if (R && !R.heroAlive && R.heroBought && R.heroRespawnAt && now >= R.heroRespawnAt && !this.flut.ruhe) { const u = this.spawnHero(p, R); this.heroPassive(u); this.ev({ type: 'respawn', id: u.id }); } }
    if (this.tickCount % 10 === 0) this.census();
    if (now >= this.waveAt) { this.waveAt += M.spawnInterval; this.census(); for (const p of this.players) if (p && p.alive && this.bById.get(p.barracksId).alive) { const R = this.data.race[p.race].units; let q = this.wavePos(p, 0); if (p.unitCount < p.unitCap) { this.addSoldier(p, R[0], q.x, q.z); p.unitCount++; } q = this.wavePos(p, 2); const t = R[Math.min(p.tier, 4)], nb = M.spawnPerWaveBySize?.[this.teamSize] ?? M.spawnPerWave, n = nb + (M.bigWaveEvery && Math.round((now - T.firstWave) / M.spawnInterval) % Math.round(M.bigWaveEvery / M.spawnInterval) === 0 && now > 4 ? M.bigWaveExtra : 0); for (let i = 1; i < n; i++) if (p.unitCount < p.unitCap) { const w = i % 2 || i >= nb ? t : R[0]; this.addSoldier(p, w, q.x + (i - 1) * 0.9, q.z - (i - 1) * 0.9 * Math.sign(q.x * q.z)); p.unitCount += this.data.units[w].CapCost; } } }
    if (now >= this.siegeAt) { this.siegeAt += M.siegeInterval; for (const p of this.players) if (p && p.alive && p.tier >= 5 && this.bById.get(p.barracksId).alive && p.unitCount < p.unitCap) { const q = this.wavePos(p, 5), u = this.addSoldier(p, this.data.race[p.race].units[5], q.x, q.z); this.ev({ type: 'siege', slot: p.slot, id: u.id }); } }
  }
  burn() { // Schlussphase: Kasernen zerfallen (match.json). browser_tuning kann Beginn und Tempo ändern und das Team schonen, das die Mitte hält.
    const M = this.M, now = this.time, st = M.burnStart ?? (M.finalPhaseDecayPerSecondPerMinute ? M.finalPhaseStart : 0); if (!st || now < st) return; if (!this.burning) { this.burning = true; this.ev({ type: 'burn' }); }
    const r = ((M.burnPerSecond ?? 0) + (M.burnGrowthPerMinute ?? M.finalPhaseDecayPerSecondPerMinute) * (now - st) / 60) * TICK; let l = null; for (const b of this.barracks) if (b.alive && !(M.burnSparesCenter && this.center.team === b.team)) { b.hp -= r; if (b.hp <= 0) (l ??= []).push(b); }
    if (!l) return; const K = [0, 0, 0, 0], G = [0, 0, 0, 0]; for (const p of this.players) if (p) { K[p.team] += p.kills; G[p.team] += p.goldEarned; } l.sort((x, y) => K[x.team] - K[y.team] || G[x.team] - G[y.team] || x.id - y.id); for (const b of l) { this.downBarracks(b, null); if (this.over) return; } // gleichzeitig: mehr Kills gewinnt; keine Belohnung
  }
  census() {
    const n = [0, 0, 0, 0], C = MAP.centerRadius * MAP.centerRadius; for (const p of this.players) if (p) p.unitCount = 0; for (const r of this.returns) this.players[r.slot].unitCount++; for (const u of this.list) if (!u.dead) { if (u.kind === 'soldier') this.players[u.slot].unitCount += u.def.CapCost; if (!u.fixed && u.x * u.x + u.z * u.z <= C) n[u.team]++; }
    const s = n[0] + n[1] + n[2] + n[3]; let t = -1; for (let i = 0; i < 4; i++) { this.center.share[i] = s ? n[i] / s : 0; if (n[i] >= this.M.centerHoldMinUnits && n[i] >= s * this.M.centerHoldShare) t = i; } if (t !== this.center.team) { this.center.team = t; this.ev({ type: 'center', team: t }); }
    if (this.tickCount % 100 === 0) { const w = [0, 0, 0, 0]; for (const p of this.players) if (p) w[p.team] += p.goldEarned + 500; this.worth = w; }
  }
  towers() {
    const M = this.M; for (const b of this.barracks) if (b.alive && this.time >= b.towerAt) { const l = this.query(b.x, b.z, M.barracksTowerRange).filter(u => u.team !== b.team && !u.m.invul && !this.hidden(u, b.team)); if (!l.length) { b.towerAt = this.time + 0.2; continue; } b.towerAt = this.time + M.barracksTowerInterval; const key = u => (u.kind === 'hero' ? 4 : u.siege ? -6 : 0) + Math.sqrt((u.x - b.x) * (u.x - b.x) + (u.z - b.z) * (u.z - b.z)); l.sort((x, y) => key(x) - key(y) || x.id - y.id); for (const t of l.slice(0, typeof M.barracksTowerTargets === 'object' ? M.barracksTowerTargets[this.teamSize] : M.barracksTowerTargets)) this.shoot(b, t, PROJECTILES.tower, M.barracksTowerDamage * (1 + b.tier * (this.T.towerPerTier ?? 0.1)), true); }
  }
  hash() {
    const F = HB, I = HI; let h = 2166136261; const n = v => { F[0] = v; h = Math.imul(h ^ I[0], 16777619); h = Math.imul(h ^ I[1], 16777619); };
    n(this.tickCount); n(this.rng.s); n(this.nextId); n(this.bridge.c); n(this.bridge.s); for (const p of this.players) if (p) { n(p.gold); n(p.tier); n(p.weapon); n(p.armor); n(p.items); n(p.kills); n(p.heroXp); n(p.racial); n(p.heroLevel); n(p.heroRespawnAt); if (p.h2) { n(p.h2.heroXp); n(p.h2.heroLevel); n(p.h2.heroRespawnAt); } n(p.ai ? p.ai.length : 0); } n(this.center.team); if (this.flut.t0 >= 0) { n(this.flut.t0); n(this.flut.schritt); } for (const b of this.barracks) n(b.hp);
    for (const u of this.list) { n(u.id); n(u.x); n(u.z); n(u.dx); n(u.hp); n(u.mana); n(u.target); n(u.acd); } for (const q of this.projectiles.values()) { n(q.id); n(q.h); } for (const z of this.zones) n(z.x); if (this.sonder) for (const q of this.sonder.pillars) n(q.x); return h >>> 0;
  }
}
const SINGLE = { shield: 1, resin: 1, leash: 1, undying: 1, raised: 1, cocoon: 1, buried: 1 }; // hier gibt es immer nur einen Eintrag
const MUL = { spd: 1, dmg: 1, as: 1, take: 1, mreg: 1 };
// Verstärkungen und Schwächungen derselben Art (gleiche id) addieren sich nie: je Feld zählt der stärkste Wert. Schwächere, die länger laufen, bleiben im Hintergrund liegen.
// Sammelruf (haste) und Kriegsschrei (warcry) teilen sich einen Schadensbonus. Dauerschaden (dot) wirkt dagegen immer voll und wird in vitals() einzeln abgerechnet.
function mergeBuffs(B, add) {
  if (B.length < 2) { if (B.length) add(B[0].m); return; }
  const G = {}; for (const b of B) for (const k in b.m) { const v = b.m[k]; if (typeof v !== 'number') continue; const g = (k === 'dmg' && b.id === 'haste' ? 'warcry' : b.id) + ':' + k, o = G[g]; if (!o) G[g] = { k, v }; else if (k === 'dot') o.v += v; else if (MUL[k] ? Math.abs(v - 1) > Math.abs(o.v - 1) : v > o.v) o.v = v; }
  for (const g in G) add({ [G[g].k]: G[g].v });
}
const same = (a, b) => { for (const k in b) if (a[k] !== b[k]) return false; return true; };
// 24 Richtungen um ein Ziel (je 15 Grad); bogen = die Richtungen, die ein Körper mit Radius r im Abstand R belegt, als Bits
const C15 = (Math.sqrt(6) + Math.sqrt(2)) / 4, S15 = (Math.sqrt(6) - Math.sqrt(2)) / 4, PLATZ = [[1, 0]]; for (let i = 1; i < 24; i++) { const [x, z] = PLATZ[i - 1]; PLATZ.push(i % 6 ? [x * C15 - z * S15, z * C15 + x * S15] : [[0, 1], [-1, 0], [0, -1]][i / 6 - 1]); }
const bogen = (i, r, R) => { const n = Math.max(1, Math.min(12, Math.round(r * 7.66 / R))); let m = 0; for (let k = 0; k < n; k++) m |= 1 << (i - (n >> 1) + k + 24) % 24; return m; };
const HB = new Float64Array(1), HI = new Int32Array(HB.buffer);
