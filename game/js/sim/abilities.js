// Tabelle aller Fähigkeiten. Zahlen (Amount, Radius, Range, Cooldown, Mana, Telegraph) stehen in abilities.csv, hier steht nur das VERHALTEN.
// Neuer Held = neuer Eintrag. Fehlt ein Eintrag, leitet genericSpec() aus Text und Zahlen der CSV etwas Spielbares ab.
//   aim: 'self' | 'dir' (Richtung, ohne Anlaufen) | 'point' | 'unit' (Gegner; heroOnly: nur Helden) | 'ally' | 'passive'; raw: Amount wächst nicht mit Gegenständen
//   ai : 'aoe' | 'nuke' | 'heal' | 'buff' | 'ult' | 'gap' | 'summon' | 'save' | 'guard' | 'snipe' | 'escape' | 'mark' | 'rescue'  (wann der Computer sie benutzt)
//   fx : Liste von Wirkungen { k:<Art>, ... }; Arten siehe effects.js. amt: Faktor auf Amount.
// Zahlen dürfen Funktionen (a = Amount der Stufe) sein.
export const ABILITIES = {
  HE_Captain: {
    Q: { aim: 'dir', ai: 'aoe', fx: [{ k: 'cone', cos: 0.5, stun: 0.8 }] },
    W: { aim: 'self', ai: 'buff', raw: true, fx: [{ k: 'buff', who: 'allies', id: 'haste', dur: 6, m: { spd: 1.2, dmg: a => 1 + (a || 10) / 100 } }] },
    E: { aim: 'passive', aura: { id: 'steadfast', m: { arm: a => a } } },
    R: { aim: 'dir', ai: 'ult', fx: [{ k: 'dash', speed: 26 }] },
  },
  HE_StormMage: {
    Q: { aim: 'point', ai: 'aoe', fx: [{ k: 'circle', dtype: 'Magic', slow: 0.7, slowDur: 3 }] },
    W: { aim: 'unit', ai: 'nuke', fx: [{ k: 'chain', jumps: 5, hop: 6, falloff: 1 }] },
    E: { aim: 'passive', aura: { id: 'manaflow', who: 'heroes', global: true, m: { mreg: a => 1 + a / 100 } } },
    R: { aim: 'point', ai: 'ult', fx: [{ k: 'multi', n: 5, every: 0.8, strike: 4, dtype: 'Magic' }] },
  },
  HE_WarPriest: {
    Q: { aim: 'point', ai: 'heal', fx: [{ k: 'heal' }] },
    W: { aim: 'point', ai: 'dispel', fx: [{ k: 'dispel' }] },
    E: { aim: 'passive', aura: { id: 'bless', who: 'soldiers', m: { regen: a => a } } },
    R: { aim: 'point', ai: 'save', raw: true, fx: [{ k: 'zone', dur: a => a || 4, every: 0.2, buff: { who: 'soldiers', id: 'sanctuary', dur: 0.3, m: { invul: 1 } } }] },
  },
  HE_Warlord: {
    Q: { aim: 'self', ai: 'aoe', fx: [{ k: 'circle', at: 'self' }] },
    W: { aim: 'self', ai: 'buff', raw: true, fx: [{ k: 'buff', who: 'allies', id: 'warcry', dur: 6, m: { dmg: a => 1 + (a || 15) / 100 } }, { k: 'buff', who: 'enemies', id: 'weaken', dur: 6, m: { dmg: a => 1 - ((a || 15) - 5) / 100 } }] },
    E: { aim: 'passive', self: { take: a => 1 - a / 100 } },
    R: { aim: 'dir', ai: 'ult', fx: [{ k: 'line', stun: 1.2 }] },
  },
  HE_BladeDancer: {
    Q: { aim: 'unit', ai: 'gap', fx: [{ k: 'blink' }, { k: 'circle', at: 'self' }] },
    W: { aim: 'self', ai: 'summon', raw: true, fx: [{ k: 'clones', n: 2, dur: 10, dmg: a => (a > 2 ? a : 30) / 100 }] },
    E: { aim: 'passive', self: { crit: a => a / 100 } },
    R: { aim: 'self', ai: 'ult', fx: [{ k: 'flurry', n: 8, every: 0.2, strike: 1.5 }] },
  },
  HE_Shaman: {
    Q: { aim: 'point', ai: 'summon', fx: [{ k: 'summon', type: 'SU_FireTotem', dur: 8, hpFix: 250, hpPerLevel: 20, armorType: 'Medium', interval: 0.8, dtype: 'Magic', fixed: true }] },
    W: { aim: 'point', ai: 'buff', fx: [{ k: 'buff', who: 'allies', id: 'bloodlust', dur: 8, m: { as: a => 1 + a / 100 } }] },
    E: { aim: 'passive', aura: { id: 'ancestor', who: 'soldiers', m: { undying: a => a / 100 } } },
    R: { aim: 'point', ai: 'ult', fx: [{ k: 'zone', dur: 6, every: 1, dtype: 'Magic', dps: true }] },
  },
  // Elfen
  HE_Warden: {
    Q: { aim: 'point', ai: 'aoe', fx: [{ k: 'circle', dtype: 'Magic', root: 1.5 }] },
    W: { aim: 'self', ai: 'guard', raw: true, fx: [{ k: 'buff', who: 'self', id: 'thorns', dur: 6, m: { thorns: a => a / 100 } }] },
    E: { aim: 'passive', self: { resin: a => a } },
    R: { aim: 'self', ai: 'ult', raw: true, fx: [{ k: 'buff', who: 'enemies', id: 'taunt', dur: 5, m: { taunt: 1 } }, { k: 'buff', who: 'self', id: 'heartwood', dur: 5, m: { take: a => 1 - Math.min(0.75, a / 100), root: 1 } }] },
  },
  HE_Huntress: {
    Q: { aim: 'dir', ai: 'snipe', fx: [{ k: 'first', heroes: true, farFrom: 10, far: 1.5 }] },
    W: { aim: 'dir', ai: 'escape', raw: true, fx: [{ k: 'step', dist: 6, speed: 22, id: 'invis' }] },
    E: { aim: 'passive', self: { hunt: a => a / 100 } },
    R: { aim: 'unit', heroOnly: true, ai: 'mark', raw: true, fx: [{ k: 'mark', id: 'mark', dur: 8, m: { take: a => 1 + a / 100, marked: 1 } }] },
  },
  HE_MothSeer: {
    Q: { aim: 'unit', ai: 'nuke', fx: [{ k: 'mark', id: 'swarm', dur: 6, m: { dot: a => a } }] },
    W: { aim: 'ally', ai: 'heal', fx: [{ k: 'mend', jumps: 5 }] },
    E: { aim: 'passive', aura: { id: 'blind', who: 'enemies', m: { miss: a => a / 100 } } },
    R: { aim: 'point', ai: 'ult', fx: [{ k: 'sleep', dur: 4, heroDur: 2 }] },
  },
  // Untote
  HE_GraveKing: {
    Q: { aim: 'point', ai: 'aoe', fx: [{ k: 'circle', knock: 3 }] },
    W: { aim: 'point', ai: 'summon', raw: true, fx: [{ k: 'muster', dur: 20 }] },
    E: { aim: 'passive', self: { toll: a => a } },
    R: { aim: 'dir', ai: 'ult', fx: [{ k: 'wave', speed: 11, dtype: 'Magic', heal: 0.5 }] },
  },
  HE_Gaoler: {
    Q: { aim: 'dir', ai: 'snipe', fx: [{ k: 'first', hook: true }] },
    W: { aim: 'unit', heroOnly: true, ai: 'mark', fx: [{ k: 'leash', dur: 4 }] },
    E: { aim: 'passive', self: { rot: a => a / 100 } },
    R: { aim: 'unit', heroOnly: true, ai: 'mark', fx: [{ k: 'bury', dur: 1.5, dist: 8, dtype: 'Magic' }] },
  },
  HE_Mourner: {
    Q: { aim: 'point', ai: 'aoe', fx: [{ k: 'circle', dtype: 'Magic', silence: 2 }] },
    W: { aim: 'point', ai: 'aoe', raw: true, fx: [{ k: 'zone', dur: 6, every: 0.2, buff: { who: 'enemies', id: 'fog', dur: 0.4, m: { fog: 1, spd: a => 1 - a / 100 } } }] },
    E: { aim: 'passive', self: { fourth: a => a / 100 } },
    R: { aim: 'point', ai: 'ult', fx: [{ k: 'lure', dur: 3, heroDur: 1.5, dtype: 'Magic' }] },
  },
  // Bronzehorn
  HE_Tarek: {
    Q: { aim: 'dir', ai: 'aoe', fx: [{ k: 'cone', cos: 0.2, slow: 0.7, slowDur: 1.5 }] },
    W: { aim: 'self', ai: 'buff', fx: [{ k: 'shield', at: 'self', dur: 6 }] },
    E: { aim: 'passive', self: { take: a => 1 - a / 100 } },
    R: { aim: 'dir', ai: 'ult', fx: [{ k: 'line', stun: 1.2 }] },
  },
  HE_Nara: {
    Q: { aim: 'dir', ai: 'aoe', fx: [{ k: 'dash', speed: 22 }] },
    W: { aim: 'dir', ai: 'aoe', fx: [{ k: 'line' }] },
    E: { aim: 'passive', aura: { id: 'leitochse', who: 'soldiers', m: { spd: a => 1 + a / 100 } } },
    R: { aim: 'self', ai: 'ult', fx: [{ k: 'stamp', n: 3, every: 0.6, stun: 0.5 }] },
  },
  HE_Batur: {
    Q: { aim: 'dir', ai: 'pflock', fx: [{ k: 'first', root: 1.5, rund: 3, anteil: 0.5 }] },
    W: { aim: 'point', ai: 'heal', fx: [{ k: 'zone', dur: 6, every: 1, square: true, heal: 1 / 6 }] },
    E: { aim: 'passive', aura: { id: 'zelt', m: { fern: a => a / 100 } } },
    R: { aim: 'dir', ai: 'ult', fx: [{ k: 'wave', speed: 13, dtype: 'Magic', stun: 0.6, knock: 1.5 }] },
  },
  // Tideshell
  HE_Iva: {
    Q: { aim: 'dir', ai: 'snipe', fx: [{ k: 'first', hook: true }] },
    W: { aim: 'self', ai: 'aoe', fx: [{ k: 'circle', at: 'self', knock: 1.5 }] },
    E: { aim: 'passive', self: { resin: a => a } },
    R: { aim: 'dir', ai: 'ult', fx: [{ k: 'wave', speed: 12, dtype: 'Magic', heal: 0.3 }] },
  },
  HE_Anchor: {
    Q: { aim: 'point', ai: 'aoe', fx: [{ k: 'circle', slow: 0.6, slowDur: 2.5 }] },
    W: { aim: 'self', ai: 'buff', raw: true, fx: [{ k: 'buff', who: 'allies', id: 'tau', dur: 6, m: { take: a => 1 - Math.min(0.4, a / 100) } }] },
    E: { aim: 'passive', aura: { id: 'schweresee', m: { arm: a => a } } },
    R: { aim: 'self', ai: 'ult', fx: [{ k: 'circle', at: 'self', pull: 4, stun: 1 }] },
  },
  HE_Haldor: { // tide: Flut stößt weg, Ebbe zieht heran
    Q: { aim: 'dir', ai: 'aoe', fx: [{ k: 'cone', cos: 0.6, tide: 3 }] },
    W: { aim: 'point', ai: 'aoe', fx: [{ k: 'zone', dur: 5, every: 0.5, dtype: 'Magic', dps: true, slow: 0.6 }] },
    E: { aim: 'passive', self: { seebeine: a => a / 100 } },
    R: { aim: 'self', ai: 'ult', fx: [{ k: 'stamp', n: 3, every: 0.8, tide: 2.5 }] },
  },
  // Dunefang
  HE_Rauk: {
    Q: { aim: 'self', ai: 'buff', raw: true, fx: [{ k: 'buff', who: 'allies', id: 'rudel', dur: 6, m: { spd: 1.15, dmg: a => 1 + a / 100 } }] },
    W: { aim: 'dir', ai: 'aoe', fx: [{ k: 'dash', speed: 20, knock: 2 }] },
    E: { aim: 'passive', self: { hunt: a => a / 100 } },
    R: { aim: 'point', ai: 'ult', fx: [{ k: 'leap', speed: 18, stun: 1.2 }] },
  },
  HE_Hekka: {
    Q: { aim: 'dir', ai: 'aoe', fx: [{ k: 'line', stun: 0.5 }] },
    W: { aim: 'self', ai: 'aoe', fx: [{ k: 'circle', at: 'self', knock: 1 }] },
    E: { aim: 'passive', self: { rot: a => a / 100 } },
    R: { aim: 'point', ai: 'ult', fx: [{ k: 'stamp', n: 3, every: 0.4, share: 0.3, leap: { k: 'leap', speed: 16, knock: 1.5 } }] },
  },
  HE_Varga: {
    Q: { aim: 'unit', ai: 'netz', fx: [{ k: 'netz', root: 1.2, prey: 2 }] },
    W: { aim: 'unit', ai: 'gap', fx: [{ k: 'ruecken', speed: 22, rund: 3.2, anteil: 0.75 }] },
    E: { aim: 'passive', self: { witterung: a => a / 100 } },
    R: { aim: 'unit', heroOnly: true, ai: 'mark', fx: [{ k: 'stoesse', n: 5, every: 0.25 }] },
  },
};

// Volksfähigkeiten (upgrades.csv: Racial<Volk>). per = je Stufe, base = immer da, trait = Sonderregel (gilt ab Stufe 0, wächst mit perTrait).
// Felder: hp, dmg, as, spd (Faktor-Zuwachs), arm, regen (absolut), rangedTake (Grundsoldaten), rageAs (unter 50% Leben), ls (Lebensraub), evade, evade0 (nur Grundsoldaten), return + returnHp (Grundsoldaten stehen einmal wieder auf), range
export const RACIALS = {
  Human: { per: { hp: 0.05 }, trait: { rangedTake: 0.8 } },
  Orc: { per: { as: 0.05, dmg: 0.03 }, trait: { rageAs: 0.2 } },
  Elf: { per: { evade: 0.03 }, trait: { evade0: 0.12 } },
  Undead: { per: { hp: 0.03, return: 0.05 }, trait: { return: 0.18, returnHp: 0.3 } },
  Bronzehorn: { per: { hp: 0.04, dmg: 0.02 }, trait: { rangedTake: 0.9 } },
  Tideshell: { per: { arm: 1 }, trait: { rangedTake: 0.85 } },
  Dunefang: { per: { spd: 0.03, as: 0.04 }, trait: { rageAs: 0.15 } },
};
export function racialSpec(data, race) {
  const over = data.tuning.racials?.[race]; const base = RACIALS[race]; if (base || over) return { per: {}, trait: {}, ...base, ...over };
  const row = data.race[race]?.racial, per = {}, trait = {}; if (!row) return { per, trait };
  const read = (txt, o) => { for (const m of String(txt).matchAll(/([+-]?\d+(?:[.,]\d+)?)\s*(%?)\s*(?:der |mehr |schnelleres? )?([\p{L}-]+)/gu)) {
    const v = +m[1].replace(',', '.') / (m[2] ? 100 : 1), w = m[3].toLowerCase();
    if (/lebensraub|lebensentzug/.test(w)) o.ls = v; else if (/^leben$/.test(w)) o.hp = v; else if (/angriffstempo/.test(w)) o.as = v; else if (/schaden/.test(w) && v > 0) o.dmg = v; else if (/tempo|lauf/.test(w)) o.spd = v; else if (/ruestung|rüstung/.test(w)) o.arm = v; else if (/ausweich/.test(w)) o.evade = v; else if (/reichweite/.test(w)) o.range = v;
  } };
  read(row.EffectPerLevel, per); return { per, trait };
}

// Geschosse: Art, Tempo (m/s), Bogen (m). Fehlt eine Einheit, entscheidet die Schadensart.
export const PROJECTILES = {
  HU_Crossbow: ['bolt', 26, 0.4], OR_AxeThrower: ['axe', 17, 1.2], HU_RuneGuard: ['magic', 16, 0.3], HU_Cannon: ['cannonball', 20, 4],
  HE_StormMage: ['magic', 20, 0.4], HE_Shaman: ['magic', 18, 0.6], SU_FireTotem: ['fire', 18, 1], tower: ['towerbolt', 24, 1],
  EL_AntlerBow: ['arrow', 28, 1], EL_ThornWeaver: ['magic', 18, 0.5], HE_Huntress: ['arrow', 30, 0.6], HE_MothSeer: ['magic', 18, 0.6],
  UN_RibArcher: ['bolt', 24, 0.5], UN_Necromancer: ['magic', 15, 0.5], UN_CoffinThrower: ['cannonball', 17, 5], HE_Mourner: ['magic', 17, 0.5],
  BH_HornArcher: ['arrow', 26, 1], BH_AmberCaller: ['magic', 16, 0.5], TS_Harpooner: ['bolt', 24, 0.4], TS_TidePriestess: ['magic', 17, 0.5], TS_HarpoonCrab: ['bolt', 22, 1.5],
  DF_TuskThrower: ['axe', 18, 1.2], DF_SaltCaller: ['magic', 17, 0.5],
  '*Pierce': ['arrow', 26, 0.8], '*Magic': ['magic', 18, 0.4], '*Siege': ['cannonball', 20, 4], '*Normal': ['bolt', 24, 0.5],
};

export const HERO_DTYPE = {}; // normale Angriffe aller Helden sind Normal, alle Fähigkeiten Magic (klarstellungen.md B)

export function genericSpec(r) {
  const t = String(r.Effect).toLowerCase(), has = re => re.test(t), sec = (re, d) => { const m = re.exec(t); return m ? +m[1].replace(',', '.') : d; };
  const dur = sec(/(\d+(?:[.,]\d+)?) ?s\b/, 5), stun = has(/betaeub|betäub/) ? sec(/([\d.,]+) ?s (?:lang )?bet/, 1) : 0, root = has(/wurzel|fessel/) ? dur : 0, slow = has(/langsam/) ? 0.7 : 0;
  if (has(/passiv/)) return { aim: 'passive', aura: { id: 'aura_' + r.Hero, m: has(/ruest|rüst/) ? { arm: a => a } : has(/leben pro|heil/) ? { regen: a => a } : has(/raub/) ? { ls: a => a / 100 } : has(/ausweich/) ? { evade: a => a / 100 } : has(/tempo/) ? { spd: a => 1 + a / 100 } : { dmg: a => 1 + a / 100 } } };
  const ult = r.Key === 'R', aim = r.Range > 0 ? 'point' : 'self', at = aim === 'self' ? 'self' : 'target';
  if (has(/unverwund/)) return { aim, ai: 'save', fx: [{ k: 'zone', dur, every: 0.2, buff: { who: 'allies', id: 'sanctuary', dur: 0.3, m: { invul: 1 } } }] };
  if (has(/schild|schutz/) && r.Amount1 > 0) return { aim, ai: 'heal', fx: [{ k: 'shield', dur }] };
  if (has(/heil/)) return { aim, ai: 'heal', fx: [{ k: 'heal' }] };
  if (has(/erweck|erheb|auferst|skelett/)) return { aim, ai: 'summon', fx: [{ k: 'raise', n: 3, dur: Math.max(dur, 10) }] };
  if (has(/doppelg/)) return { aim: 'self', ai: 'summon', fx: [{ k: 'clones', n: 2, dur, dmg: 0.3 }] };
  if (has(/ruft|beschw|totem/)) return { aim, ai: 'summon', fx: [{ k: 'summon', type: 'SU_' + r.Hero.slice(3) + r.Key, dur: Math.max(8, dur), hp: 350, interval: 1.2, dtype: 'Normal' }] };
  if (has(/kette|springt auf/)) return { aim: 'unit', ai: 'nuke', fx: [{ k: 'chain', jumps: 5, hop: 6, falloff: 0.88, dtype: 'Magic' }] };
  if (has(/springt zu|blink/)) return { aim: 'unit', ai: 'gap', fx: [{ k: 'blink' }, { k: 'circle', at: 'self', dtype: 'Normal', stun }] };
  if (has(/sturmlauf|ansturm/)) return { aim: 'dir', ai: ult ? 'ult' : 'gap', fx: [{ k: 'dash', speed: 24, dtype: 'Normal', stun }] };
  if (has(/linie|strahl/)) return { aim: 'dir', ai: ult ? 'ult' : 'aoe', fx: [{ k: 'line', dtype: 'Magic', stun, slow, slowDur: dur, root }] };
  if (has(/kegel/)) return { aim: 'dir', ai: 'aoe', fx: [{ k: 'cone', cos: 0.5, dtype: 'Magic', stun, slow, slowDur: dur, root }] };
  if (has(/pro sekunde|flaeche brennt/)) return { aim, ai: ult ? 'ult' : 'aoe', fx: [{ k: 'zone', dur, every: 0.5, dtype: 'Magic', dps: true, slow }] };
  if (!r.Amount1 && has(/verbuendet|verbündet/)) return { aim: 'self', ai: 'buff', fx: [{ k: 'buff', who: 'allies', id: 'haste', dur, m: { spd: 1.15, dmg: 1.1 } }] };
  return { aim, ai: ult ? 'ult' : 'aoe', fx: [{ k: 'circle', at, dtype: 'Magic', stun, slow, slowDur: dur, root }] };
}
export function abilitySpec(data, hero, key) {
  const s = ABILITIES[hero]?.[key] ?? (data.abilities[hero]?.[key] ? genericSpec(data.abilities[hero][key]) : null);
  return s;
}
