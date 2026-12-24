// Tabellen: Lautstärke (dB), Vorrang, Höchstzahl gleichzeitiger Stimmen, Mindestabstand (s), Musikabsenkung (dB).
// Neue Helden und Völker brauchen hier nichts: pickAbility, voiceOf, deathSound und hitSound wählen nach Text, Schadensart und Rolle.
export const SOUND = {
  hammer_warn: { vol: 1, prio: 9, max: 1, gap: 6, pitch: 0, duck: -6, bus: 'big' }, hammer_schlag: { vol: 5, prio: 12, max: 1, gap: 3, far: 7, pitch: 0, duck: -16, bus: 'big', wait: true }, hammer_glut: { vol: -1, prio: 6, max: 1, gap: 3, far: 2.5, pitch: 0, bus: 'big' }, hammer_sterneisen: { vol: -1, prio: 8, max: 1, gap: 3, pitch: 0, duck: -6, bus: 'big', wait: true }, hammer_kalt: { vol: -3, prio: 5, max: 1, gap: 3, far: 2, pitch: 0 }, loop_sterneisen: { vol: 3 },
  strom_warn: { vol: 0, prio: 9, max: 1, gap: 6, far: 6, pitch: 0, duck: -5, bus: 'big' }, strom_bruch: { vol: 3, prio: 11, max: 1, gap: 3, far: 7, pitch: 0, duck: -12, bus: 'big', wait: true }, strom_zu: { vol: -2, prio: 5, max: 1, gap: 3, far: 4, pitch: 0, bus: 'big' }, loop_strom: { vol: 3 },
  maelis_schuss: { vol: -7, prio: 1.6, max: 2, gap: .08, pitch: 1 }, maelis_treffer: { vol: -6, prio: 1.8, max: 2, gap: .08, pitch: 1 }, $_band: { vol: -5, prio: 4, max: 2, gap: 0, pitch: 0, jit: 0, far: 1.4 },
  nacht_warn: { vol: 0, prio: 9, max: 1, gap: 6, pitch: 0, jit: 0, duck: -5, bus: 'big' }, nacht_beginn: { vol: 0, prio: 10, max: 1, gap: 3, pitch: 0, jit: 0, bus: 'big', wait: true }, nacht_ende: { vol: 0, prio: 8, max: 1, gap: 3, pitch: 0, jit: 0, bus: 'big', wait: true }, loop_nacht: { vol: 2 }, loop_mond: { vol: 2 },
  $_ruf: { vol: -2, prio: 7, max: 1, gap: 4, pitch: 0, duck: -5, bus: 'big', wait: true, far: 2.5 }, $_ecke: { vol: -1 }, ochse: { vol: -6, prio: 1.8, max: 2, gap: .6, far: 1.4 }, die_ochse: { vol: -4, prio: 2, max: 2, gap: .3, far: 1.4 },
  $_ack: { vol: -5, prio: 6, max: 1, gap: .3, bus: 'ui' }, $_attack: { vol: -8, prio: 2, max: 2, gap: .25 }, $_hurt: { vol: -11, prio: .7, max: 2, gap: .2, pitch: 1.2 }, $_die: { vol: -8, prio: .9, max: 3, gap: .16, pitch: 1.2 },
  hammer: { vol: -3, prio: 2, max: 4, gap: .06, pitch: 1.2, jit: 2, far: 1.2 }, kettenkeule: { vol: -4, prio: 2, max: 4, gap: .06, pitch: 1.4, jit: 2, far: 1.15 }, kettenschwung: { vol: -6, prio: .6, max: 4, gap: .06, pitch: 1.6 },
  '*': { vol: 0, prio: 2, max: 3, gap: .05 },
  steel: { vol: -8, prio: 1, max: 8, gap: .022, pitch: 1.6, jit: 2.5 }, shield: { vol: -7, prio: 1, max: 5, gap: .035, pitch: 1.4, jit: 2 }, flesh: { vol: -6, prio: .9, max: 5, gap: .03, pitch: 1.6, jit: 2 }, club: { vol: -4, prio: 1.4, max: 3, gap: .06, pitch: 1.2 },
  swing: { vol: -7, prio: .5, max: 5, gap: .04, pitch: 2 }, bow: { vol: -8, prio: .8, max: 5, gap: .035, pitch: 1.4, jit: 2 }, bolthit: { vol: -9, prio: .7, max: 5, gap: .03, pitch: 1.6, jit: 2 }, axethrow: { vol: -6, prio: .8, max: 4, gap: .05, pitch: 1.6 }, axehit: { vol: -8, prio: .9, max: 5, gap: .035, pitch: 1.4 },
  cannon: { vol: -2, prio: 3, max: 3, gap: .12, far: 1.7, pitch: 1 }, cannonhit: { vol: -3, prio: 2.6, max: 3, gap: .1, far: 1.5, pitch: 1 }, stomp: { vol: -3, prio: 2.4, max: 3, gap: .12, far: 1.3, pitch: 1 }, magicshot: { vol: -8, prio: .9, max: 4, gap: .05, pitch: 1.2 }, magichit: { vol: -8, prio: .9, max: 4, gap: .05, pitch: 1.2 }, firehit: { vol: -7, prio: .9, max: 4, gap: .06, pitch: 1.2 },
  building_hit: { vol: -7, prio: 1.2, max: 3, gap: .11, far: 1.3, pitch: 1.4 }, building_collapse: { vol: 2, prio: 8, max: 2, gap: .3, far: 3.5, pitch: .3, duck: -7, bus: 'big', wait: true }, tower_shot: { vol: -7, prio: 1.1, max: 3, gap: .09, far: 1.2 },
  die_human: { vol: -9, prio: .9, max: 3, gap: .16, pitch: 1.6 }, die_orc: { vol: -9, prio: .9, max: 3, gap: .16, pitch: 1.6 }, die_beast: { vol: -4, prio: 2, max: 2, gap: .3, far: 1.3 }, roar_beast: { vol: -4, prio: 1.8, max: 1, gap: 1.5 },
  // Helden sprechen: immer nur einer zugleich und mittig, wenn es der eigene ist
  $_voice: { vol: 1, prio: 7, max: 1, gap: .3, pitch: 0, jit: .6, bus: 'ui', far: 1.3, wait: true, duck: -4.5 },
  steel_h: { vol: -5, prio: 2, max: 4, gap: .05, pitch: 1.2, jit: 2, far: 1.15 }, shield_h: { vol: -5, prio: 2, max: 3, gap: .06, pitch: 1.2, jit: 2, far: 1.15 }, flesh_h: { vol: -5, prio: 1.8, max: 3, gap: .06, pitch: 1.2, jit: 2, far: 1.15 }, swing_h: { vol: -5, prio: 1, max: 3, gap: .08, pitch: 1.2 },
  die_elf: { vol: -9, prio: .9, max: 3, gap: .16, pitch: 1.2 }, die_undead: { vol: -8, prio: .9, max: 3, gap: .16, pitch: 1.2 }, hurt_human: { vol: -11, prio: .7, max: 2, gap: .2, pitch: 1.4 }, hurt_orc: { vol: -11, prio: .7, max: 2, gap: .2, pitch: 1.4 }, hurt_elf: { vol: -11, prio: .7, max: 2, gap: .2, pitch: 1.2 }, hurt_undead: { vol: -11, prio: .7, max: 2, gap: .2, pitch: 1.2 },
  ack_elf: { vol: -5, prio: 6, max: 1, gap: .3, bus: 'ui' }, ack_undead: { vol: -5, prio: 6, max: 1, gap: .3, bus: 'ui' }, attack_elf: { vol: -8, prio: 2, max: 2, gap: .25 }, attack_undead: { vol: -7, prio: 2, max: 2, gap: .25 },
  ack_human: { vol: -5, prio: 6, max: 1, gap: .3, bus: 'ui' }, ack_orc: { vol: -5, prio: 6, max: 1, gap: .3, bus: 'ui' }, ack_humanf: { vol: -5, prio: 6, max: 1, gap: .3, bus: 'ui' }, ack_orcf: { vol: -5, prio: 6, max: 1, gap: .3, bus: 'ui' }, attack_human: { vol: -7, prio: 2, max: 2, gap: .25 }, attack_orc: { vol: -7, prio: 2, max: 2, gap: .25 },
  $_cast: { vol: -3, prio: 3, max: 2, gap: .06, far: 1.15, pitch: .5 }, $_hit: { vol: -1, prio: 4, max: 3, gap: .07, far: 1.35, pitch: .5 },
  HE_Captain_R_hit: { vol: 0, prio: 5, max: 1, gap: .5, far: 1.6, duck: -4 }, HE_StormMage_R_hit: { vol: 0, prio: 5, max: 3, gap: .15, far: 1.8, duck: -4 }, HE_WarPriest_R_hit: { vol: 0, prio: 5, max: 1, gap: .5, far: 1.6, duck: -5 }, HE_Warlord_R_hit: { vol: 1, prio: 5, max: 2, gap: .3, far: 1.8, duck: -5 }, HE_BladeDancer_R_hit: { vol: -3, prio: 5, max: 4, gap: .09, far: 1.3, pitch: 1.2 }, HE_Shaman_R_hit: { vol: 0, prio: 5, max: 1, gap: .5, far: 1.6, duck: -4 },
  heal: { vol: -9, prio: 1, max: 2, gap: .3 }, levelup: { vol: -3, prio: 7, max: 1, gap: .4, pitch: 0, duck: -4, bus: 'big', wait: true }, gold: { vol: -7, prio: 4, max: 3, gap: .11, pitch: 1, bus: 'ui' }, purchase: { vol: -4, prio: 7, max: 2, gap: .06, pitch: .4, bus: 'ui' }, denied: { vol: -4, prio: 7, max: 1, gap: .18, pitch: .2, bus: 'ui' },
  tier_up: { vol: -1, prio: 9, max: 1, gap: .5, pitch: 0, duck: -6, bus: 'big', wait: true }, hero_death: { vol: -1, prio: 9, max: 1, gap: .5, pitch: 0, duck: -7, bus: 'big', wait: true }, respawn: { vol: -3, prio: 8, max: 1, gap: .5, pitch: 0, duck: -4, bus: 'big' }, first_blood: { vol: 0, prio: 9, max: 1, gap: 1, pitch: 0, duck: -7, bus: 'big', wait: true }, streak: { vol: -1, prio: 8, max: 1, gap: .4, pitch: 0, duck: -5, bus: 'big', wait: true },
  alarm: { vol: -3, prio: 9, max: 1, gap: 3, pitch: 0, duck: -5, bus: 'big' }, siege: { vol: -3, prio: 6, max: 1, gap: 1, pitch: 0, bus: 'big' }, center: { vol: -5, prio: 6, max: 1, gap: 2.5, pitch: 0, bus: 'big' }, center_lost: { vol: -6, prio: 6, max: 1, gap: 2.5, pitch: 0, bus: 'big' }, team_out: { vol: 0, prio: 9, max: 1, gap: 1, pitch: 0, duck: -8, bus: 'big', wait: true }, final_phase: { vol: 1, prio: 10, max: 1, gap: 5, pitch: 0, duck: -10, bus: 'big', wait: true },
  bridge_warn: { vol: -1, prio: 8, max: 1, gap: 4, pitch: 0, duck: -5, bus: 'big', wait: true }, bridge_stop: { vol: 0, prio: 6, max: 1, gap: 2, far: 2.5, pitch: 0 },
  ui_hover: { vol: 0, prio: 5, max: 2, gap: .05, pitch: .6, bus: 'ui' }, ui_click: { vol: -2, prio: 9, max: 3, gap: .04, pitch: .4, bus: 'ui' }, ui_back: { vol: -2, prio: 9, max: 2, gap: .04, pitch: .3, bus: 'ui' }, ui_open: { vol: -2, prio: 8, max: 1, gap: .1, bus: 'ui' }, ui_ready: { vol: -2, prio: 9, max: 1, gap: .4, pitch: 0, bus: 'ui' }, ui_ping: { vol: -4, prio: 8, max: 2, gap: .25, pitch: 0, bus: 'ui' }, count: { vol: -4, prio: 8, max: 1, gap: .3, pitch: 0, bus: 'ui' },
  flut_zeichen: { vol: 0, prio: 10, max: 1, gap: 5, pitch: 0, jit: 0, duck: -5, bus: 'big', wait: true }, flut_horn: { vol: 0, prio: 10, max: 1, gap: 5, pitch: 0, jit: 0, duck: -9, bus: 'big', wait: true }, flut_eis: { vol: 0, prio: 11, max: 1, gap: 5, pitch: 0, jit: 0, duck: -9, bus: 'big', wait: true }, flut_schlag: { vol: 3, prio: 12, max: 1, gap: 5, pitch: 0, jit: 0, bus: 'big', wait: true }, flut_ablauf: { vol: 0, prio: 10, max: 1, gap: 5, pitch: 0, jit: 0, bus: 'big', wait: true },
  flut_donner_1: { vol: 1, prio: 11, max: 1, gap: 1, pitch: 1, jit: 1, bus: 'big', wait: true }, flut_donner_2: { vol: 0, prio: 10, max: 1, gap: 1, pitch: 1, jit: 1, bus: 'big', wait: true }, flut_donner_3: { vol: -2, prio: 9, max: 1, gap: 1, pitch: 1, jit: 1, bus: 'big', wait: true },
  loop_flut: { vol: 5 }, loop_march: { vol: -4 }, loop_hooves: { vol: -4 }, loop_boars: { vol: -4 }, loop_crowd1: { vol: -4 }, loop_crowd2: { vol: -5 }, loop_crowd3: { vol: -6 }, loop_wind: { vol: 0 }, loop_canyon: { vol: -2 }, loop_fire: { vol: -1 }, loop_water: { vol: -3 }, loop_bridge: { vol: 1 },
};
export const UI = { klick: 'ui_click', click: 'ui_click', hover: 'ui_hover', zurueck: 'ui_back', back: 'ui_back', open: 'ui_open', oeffnen: 'ui_open', nein: 'denied', ping: 'ui_ping', bereit: 'ui_ready', ready: 'ui_ready', kauf: 'purchase', buy: 'purchase', zaehler: 'count' };
export const SHOOT = { bolt: 'bow', arrow: 'bow', axe: 'axethrow', cannonball: 'cannon', magic: 'magicshot', fire: 'magicshot', towerbolt: 'tower_shot' };
// Helden mit eigenem Geschossklang: [Abschuss, Treffer]
export const GESCHOSS = { HE_MothSeer: ['maelis_schuss', 'maelis_treffer'] };
export const IMPACT = { bolt: 'bolthit', arrow: 'bolthit', axe: 'axehit', cannonball: 'cannonhit', magic: 'magichit', fire: 'firehit', towerbolt: 'bolthit' };

const FEMALE = /Captain|BladeDancer|queen|ess$|witch|maiden|lady|dancer|oracle|banshee|huntress|priestess|harpooner|outrider|skullhyena|AmberCaller|HE_(Iva|Nara|Hekka)/i;
// Neue Völker: Kürzel der Dateien -> Name der Klänge. Wer im Spiel anders heißt, wird nur hier eingetragen
export const VOLK = { dune: 'dunefang', ember: 'bronzehorn', keel: 'tideshell', steelcrown: 'human', greentusk: 'orc', silentwing: 'elf', nightsworn: 'undead' };
export const volkId = r => { const k = String(r || 'human').toLowerCase(); return VOLK[k] || k; };
// Heldenstimmen heißen nach der Rolle, weil die Namen noch wechseln können: hier die Kennung aus heroes.csv eintragen
export const ROLLE = { HE_Rauk: 'HE_HammerWolf', HE_Hekka: 'HE_SkullHyena', HE_Tarek: 'HE_AxeChief', HE_Nara: 'HE_Outrider', HE_Iva: 'HE_Harpooner', HE_Anchor: 'HE_AnchorBearer' };
/** Lautstärketabelle für alles, was keinen eigenen Eintrag hat */
export const eintrag = n => SOUND[n] || SOUND[/^HE_\w+_(start|move|attack|q|w|r|kill|die)(_de)?$/.test(n) ? '$_voice' : /_cast$/.test(n) ? '$_cast' : /_hit$/.test(n) ? '$_hit' : /^ruf_/.test(n) ? '$_ruf' : /_band_[a-e]$/.test(n) ? '$_band' : /^loop_ecke_/.test(n) ? '$_ecke' : '$_' + (/^(ack|attack|hurt|die)_/.exec(n)?.[1] || '')] || SOUND['*'];
export const isFemale = t => FEMALE.test(t || '');
export function voiceOf(race, sfx, kind) { // eigene Stimme, sonst Mensch mit anderer Lage
  const r = volkId(race); if (sfx[`${kind}_${r}`]) return { id: r, rate: 1 };
  const deep = /undead|untot|dead|demon|daemon|dwarf|zwerg|troll|giant|nord/.test(r), high = /elf|elv|fey|fae|nymph/.test(r); return { id: deep ? 'orc' : 'human', rate: deep ? .88 : high ? 1.12 : 1 };
}
const MACHINE = /cannon|catapult|ballista|wagon|golem|machine|engine|ram$|tower|turm/i, BEAST = /TentOx|Zeltochse|OxRider|Mastodon|beast|crab|bear|wolf|boar|dragon|drake|hydra|treant|spider|stag|owl|worm|giant|colossus|abomination|unicorn|rhino/i;
export function deathSound(e, d, sfx) {
  const t = e.utype || ''; if (MACHINE.test(t)) return ['building_hit', .85]; if ((/(Ox|ox)(?![a-z])/.test(t) || /musk|bull|ochse/i.test(t)) && sfx.die_ochse) return ['die_ochse', 1]; if (BEAST.test(t) && volkId(e.race) !== 'dunefang' && (d?.Radius ?? 1) >= 1.2) return ['die_beast', 1]; const v = voiceOf(e.race, sfx, 'die'); return ['die_' + v.id, v.rate * ((d?.Radius ?? .5) >= .85 ? .78 : 1)];
}
// Spalte Weapon in units.csv / heroes.csv: Hammer oder ChainMace. [Treffer, Schwung]; ohne Eintrag gilt die Auswahl nach Rüstung
export const WEAPON = { Hammer: ['hammer', 'swing_h'], ChainMace: ['kettenkeule', 'kettenschwung'] };
export function hitSound(e, a, t) { // [Klang, Tonhöhe, dB]
  const dt = e.dtype || a?.DamageType || 'Normal', ar = t?.ArmorType || (t?.Mana ? 'Hero' : 'Medium'), big = (a?.Radius ?? .5) >= .85 && !/Cavalry/.test(a?.Role || ''), r = Math.random(), w = e.wucht, own = WEAPON[a?.Weapon];
  if (own && dt !== 'Magic' && dt !== 'Siege' && ar !== 'Fortified' && w?.stoff !== 'stein') return [own[0], 1, 0];
  if (w && dt !== 'Magic') { // der Treffer selbst sagt, was er trifft und wie schwer (Baustein wucht/)
    if (dt === 'Siege') return ['stomp', 1, 0]; if (w.stoff === 'stein') return ['building_hit', 1, 0]; const h = w.schwer || w.kraft > .62;
    if (big && w.stoff === 'leder') return ['club', 1, 0]; return [(w.stoff === 'schild' ? r < .85 ? 'shield' : 'steel' : w.stoff === 'stahl' ? r < .85 ? 'steel' : 'flesh' : r < .85 ? 'flesh' : 'steel') + (h ? '_h' : ''), h ? 1.04 - w.kraft * .1 : 1, 0];
  }
  if (dt === 'Siege') return ['stomp', 1, 0]; if (dt === 'Magic') return ['magichit', 1, 0]; if (big) return ['club', 1, 0]; if (ar === 'Fortified') return [r < .5 ? 'building_hit' : 'steel', 1, -2]; if (ar === 'Heavy' || ar === 'Hero') return [r < .3 ? 'shield' : r < .82 ? 'steel' : 'flesh', 1, 0]; if (ar === 'Light') return [r < .7 ? 'flesh' : 'steel', 1, 0]; return [r < .45 ? 'steel' : r < .6 ? 'shield' : 'flesh', 1, 0];
}
export const cavalryKind = (type, d) => /boar|eber/i.test(type) ? 'boars' : /Cavalry/.test(d?.Role || '') || /knight|rider|horse|stag|centaur/i.test(type) ? 'hooves' : null;

// Unbekannte Fähigkeit: Klangfamilie aus Name und Beschreibung. [Muster, Klang für normale, Klang für R]
const FAMILY = [
  [/heil|segen|licht|gebet|sonn|erhol|lebens/i, 'HE_WarPriest_Q', 'HE_WarPriest_R'], [/frost|eis|kaelt|kält|schnee|winter/i, 'HE_StormMage_Q', 'HE_StormMage_Q'], [/schatten|tod|toten|knochen|fluch|gift|seele|grab|nacht|dunk|seuche|geist|skelett|leiche|verderb|gruft/i, 'gen_shadow', 'gen_shadow'],
  [/blitz|donner|gewitter/i, 'HE_StormMage_W', 'HE_StormMage_R'], [/natur|wurzel|dorn|wald|blatt|ranke|mond|stern|wind|pfeil|baum|hain|bluete|blüte|wild/i, 'gen_nature', 'gen_nature'], [/feuer|flamm|asche|brand|glut|brenn/i, 'HE_Shaman_Q', 'HE_Shaman_R'],
  [/schrei|gebruell|gebrüll|\bruf/i, 'HE_Warlord_W', 'HE_Warlord_W'], [/spalt|beben|erd|stampf|riss|fels|stein/i, 'HE_Warlord_R', 'HE_Warlord_R'], [/sturmlauf|ansturm/i, 'HE_Captain_R', 'HE_Captain_R'], [/spring|sprung|klinge|schnitt|dolch/i, 'HE_BladeDancer_Q', 'HE_BladeDancer_R'], [/wirbel|rundum|hieb|schlag|stoss|stoß/i, 'HE_Warlord_Q', 'HE_Captain_Q'], [/doppelg|trugbild|unsichtbar|schleier/i, 'HE_BladeDancer_W', 'HE_BladeDancer_W'],
];
// Tideshell, Bronzehorn, Dunefang haben noch keine eigenen Klänge: der passendste vorhandene, etwas tiefer oder höher. [Klang, Tonhöhe]
const GELIEHEN = {
  HE_Iva_Q: ['HE_Captain_Q', 1.1], HE_Iva_W: ['HE_Warlord_Q', 1.12], HE_Iva_R: ['HE_StormMage_Q', .72], HE_Anchor_Q: ['HE_Warlord_R', 1.1], HE_Anchor_W: ['HE_Captain_W', .84], HE_Anchor_R: ['HE_StormMage_Q', .62],
  HE_Tarek_Q: ['HE_Warlord_Q', .9], HE_Tarek_W: ['HE_Warlord_W', .84], HE_Tarek_R: ['HE_Warlord_R', .88], HE_Nara_Q: ['HE_Captain_R', .86], HE_Nara_W: ['HE_Captain_Q', .95], HE_Nara_R: ['HE_Warlord_R', 1],
  HE_Rauk_Q: ['HE_Warlord_W', 1.1], HE_Rauk_W: ['HE_Captain_R', .9], HE_Rauk_R: ['HE_Warlord_R', .92], HE_Hekka_Q: ['HE_Captain_Q', .85], HE_Hekka_W: ['HE_Warlord_Q', 1], HE_Hekka_R: ['HE_Warlord_Q', .86],
};
const memo = new Map(), AT = { HE_Captain_Q: 'dir', HE_Captain_R: 'dir', HE_Warlord_R: 'dir' };
export function pickAbility(hero, key, part, row, sfx) {
  const own = `${hero}_${key}_${part}`; if (sfx[own]) return { name: own, rate: 1, at: AT[`${hero}_${key}`] || (row?.Range > 0 ? 'point' : 'self') };
  const g = GELIEHEN[`${hero}_${key}`]; if (g) return { name: `${g[0]}_${part}`, rate: g[1], at: row?.Range > 0 ? 'point' : 'self' };
  if (!memo.has(own)) { const t = `${row?.DisplayDE || ''} ${row?.Effect || ''}`, f = FAMILY.find(q => q[0].test(row?.DisplayDE || '')) || FAMILY.find(q => q[0].test(t)); let b = f ? f[key === 'R' ? 2 : 1] : /schaden/i.test(t) ? 'HE_WarPriest_W' : 'HE_Captain_W'; if (!sfx[`${b}_${part}`]) b = 'gen_shadow'; let s = 0; for (const c of hero + key) s = (s * 31 + c.charCodeAt(0)) >>> 0; memo.set(own, { name: `${b}_${part}`, rate: (key === 'R' ? .86 : .94) + (s % 7) * .02, at: row?.Range > 0 ? 'point' : 'self' }); }
  return memo.get(own);
}
