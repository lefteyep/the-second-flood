// Befehle <-> kurzer Text. Jeder Client führt das DEKODIERTE aus (auch die eigenen Befehle), darum ist das Ergebnis überall gleich.
// Ein "Frame" sind die Befehle eines Spielers für einen Zug: Befehle mit ';' getrennt.
import { B64, isInt } from './util.js';
export const FRAME_MAX = 240;                 // Zeichen je Frame
export const CMDS_MAX = 16;                   // Befehle je Frame
export const IDS_MAX = 96;                    // Einheiten je Befehl
const ID_LIMIT = 36 ** 6;
const HELD = /^HE_[A-Za-z0-9]{1,24}$/;        // zweiter Held: 'bS' oder 'bS,HE_Name'
const BUY = { H: 'Hero', T: 'Tier', W: 'Weapon', A: 'Armor', R: 'Racial', I: 'HeroItem', S: 'Hero2' };
const BUY_CODE = Object.fromEntries(Object.entries(BUY).map(([k, v]) => [v, k]));

const encCoord = v => { let n = Math.round((v + 80) * 25); n = n < 0 ? 0 : n > 4000 ? 4000 : n; return B64[n >> 6] + B64[n & 63]; };
const decCoord = (s, i) => { const a = B64.indexOf(s[i]), b = B64.indexOf(s[i + 1]); if (a < 0 || b < 0) return null; const n = a * 64 + b; return n > 4000 ? null : n / 25 - 80; };
const finite = v => typeof v === 'number' && Number.isFinite(v);

export function encodeIds(ids) {
  if (ids === 'all') return '*';
  if (ids === 'army') return '+';
  const a = [...new Set(ids)].sort((x, y) => x - y), out = [];
  for (let i = 0, prev = 0; i < a.length;) {
    let j = i; while (j + 1 < a.length && a[j + 1] === a[j] + 1) j++;
    out.push((a[i] - prev).toString(36) + (j > i ? '~' + (j - i).toString(36) : ''));
    prev = a[j]; i = j + 1;
  }
  return out.join('.');
}
export function decodeIds(s) {
  if (s === '*') return 'all';
  if (s === '+') return 'army';
  if (!/^[0-9a-z]{1,6}(~[0-9a-z]{1,2})?(\.[0-9a-z]{1,6}(~[0-9a-z]{1,2})?)*$/.test(s)) return null;
  const out = []; let prev = 0;
  for (const part of s.split('.')) {
    const [g, n] = part.split('~');
    let id = prev + parseInt(g, 36); const len = n ? parseInt(n, 36) : 0;
    if (out.length + len + 1 > IDS_MAX || id + len >= ID_LIMIT) return null;
    for (let i = 0; i <= len; i++) out.push(id + i);
    prev = id + len;
  }
  return out;
}
const encTarget = t => typeof t === 'number' ? t.toString(36) : '!' + t;
function decTarget(s) {
  if (/^![A-Za-z0-9_]{1,12}$/.test(s)) return s.slice(1);
  return /^[0-9a-z]{1,6}$/.test(s) ? parseInt(s, 36) : null;
}
const okTarget = t => isInt(t, 0, ID_LIMIT - 1) || (typeof t === 'string' && /^[A-Za-z0-9_]{1,12}$/.test(t));
const okIds = ids => ids === 'all' || ids === 'army' || (Array.isArray(ids) && ids.length > 0 && ids.every(i => isInt(i, 0, ID_LIMIT - 1)));

// Prüft einen Befehl der Oberfläche. Ergebnis: Liste kurzer Texte (sehr große Auswahlen werden geteilt) oder null.
export function encodeCommand(c) {
  if (!c || typeof c !== 'object') return null;
  const xy = finite(c.x) && finite(c.z) ? encCoord(c.x) + encCoord(c.z) : null;
  switch (c.t) {
    case 'move': case 'amove': return xy && okIds(c.ids) ? split(c.ids, s => (c.t === 'move' ? 'm' : 'a') + xy + s) : null;
    case 'attack': return okIds(c.ids) && okTarget(c.target) ? split(c.ids, s => 't' + encTarget(c.target) + ',' + s) : null;
    case 'stop': return okIds(c.ids) ? split(c.ids, s => 's' + s) : null;
    case 'hold': return okIds(c.ids) ? split(c.ids, s => 'h' + s) : null;
    case 'cast': {
      if (!/^[QWER]$/.test(c.key)) return null;
      const t = c.target === undefined || c.target === null ? '' : okTarget(c.target) ? ',' + encTarget(c.target) : null;
      if (c.id !== undefined && !isInt(c.id, 0, ID_LIMIT - 1)) return null; const wer = c.id === undefined ? '' : '@' + c.id.toString(36); // welcher der beiden Helden zaubert
      return t === null ? null : ['c' + c.key + (xy ?? '') + t + wer];
    }
    case 'buy': if (!Object.hasOwn(BUY_CODE, c.item)) return null; if (c.item !== 'Hero2' || c.hero == null) return ['b' + BUY_CODE[c.item]]; return HELD.test(c.hero) ? ['bS,' + c.hero] : null;
    case 'camp': return c.off ? ['xo'] : xy ? ['xc' + xy] : null; // Sonderregeln der neuen Völker
    case 'stampede': return ['xs']; case 'tide': return ['xt']; case 'wall': return ['xw'];
    case 'prey': return isInt(c.target, 0, ID_LIMIT - 1) ? ['xp' + c.target.toString(36)] : null;
    case 'rally': return xy ? ['r' + xy] : null;
    case 'ai': return ['q'];
  }
  return null;
}
function split(ids, make) {
  const whole = encodeIds(ids);
  if (whole.length <= FRAME_MAX - 24 && (typeof ids === 'string' || ids.length <= IDS_MAX)) return [make(whole)];
  const a = [...new Set(ids)].sort((x, y) => x - y), out = [];
  for (let i = 0; i < a.length;) {
    let n = Math.min(IDS_MAX, a.length - i), s;
    while ((s = encodeIds(a.slice(i, i + n))).length > FRAME_MAX - 24) n = Math.max(1, Math.floor(n * 0.7));
    out.push(make(s)); i += n;
  }
  return out;
}
export function decodeCommand(s, p) {
  if (typeof s !== 'string' || !s) return null;
  const k = s[0];
  if (k === 'm' || k === 'a') { const x = decCoord(s, 1), z = decCoord(s, 3), ids = decodeIds(s.slice(5)); return x === null || z === null || !ids ? null : { p, t: k === 'm' ? 'move' : 'amove', ids, x, z }; }
  if (k === 't') { const i = s.indexOf(','); if (i < 0) return null; const target = decTarget(s.slice(1, i)), ids = decodeIds(s.slice(i + 1)); return target === null || !ids ? null : { p, t: 'attack', ids, target }; }
  if (k === 's' || k === 'h') { const ids = decodeIds(s.slice(1)); return ids ? { p, t: k === 's' ? 'stop' : 'hold', ids } : null; }
  if (k === 'c') {
    if (!/^c[QWER]/.test(s)) return null;
    let id; const w = s.indexOf('@'); if (w >= 0) { if (!/^[0-9a-z]{1,6}$/.test(s.slice(w + 1))) return null; id = parseInt(s.slice(w + 1), 36); s = s.slice(0, w); }
    const i = s.indexOf(','), xy = s.slice(2, i < 0 ? undefined : i), c = { p, t: 'cast', key: s[1] }; if (id !== undefined) c.id = id;
    if (xy.length === 4) { c.x = decCoord(xy, 0); c.z = decCoord(xy, 2); if (c.x === null || c.z === null) return null; } else if (xy.length) return null;
    if (i >= 0) { c.target = decTarget(s.slice(i + 1)); if (c.target === null) return null; }
    return c;
  }
  if (k === 'b' && s.startsWith('bS,')) return HELD.test(s.slice(3)) ? { p, t: 'buy', item: 'Hero2', hero: s.slice(3) } : null;
  if (k === 'b') return s.length === 2 && Object.hasOwn(BUY, s[1]) ? { p, t: 'buy', item: BUY[s[1]] } : null;
  if (k === 'r') { const x = decCoord(s, 1), z = decCoord(s, 3); return s.length !== 5 || x === null || z === null ? null : { p, t: 'rally', x, z }; }
  if (k === 'x') {
    if (s === 'xo') return { p, t: 'camp', off: true }; if (s === 'xs') return { p, t: 'stampede' }; if (s === 'xt') return { p, t: 'tide' }; if (s === 'xw') return { p, t: 'wall' };
    if (s[1] === 'p') return /^xp[0-9a-z]{1,6}$/.test(s) ? { p, t: 'prey', target: parseInt(s.slice(2), 36) } : null;
    if (s[1] === 'c' && s.length === 6) { const x = decCoord(s, 2), z = decCoord(s, 4); return x === null || z === null ? null : { p, t: 'camp', x, z }; }
    return null;
  }
  if (k === 'q') return s === 'q' ? { p, t: 'ai', level: 'normal' } : null;
  return null;
}
export const validFrame = s => typeof s === 'string' && s.length <= FRAME_MAX && !s.includes('|');
// Reine Funktion des Textes: Ungültiges fällt bei allen gleich weg.
export function decodeFrame(s, p) {
  if (!s) return [];
  const out = [];
  for (const part of s.split(';').slice(0, CMDS_MAX)) { const c = decodeCommand(part, p); if (c) out.push(c); }
  return out;
}

// Warteschlange der eigenen Befehle: gleiche Befehle in Folge (schnelles Rechtsklicken) ersetzen einander.
const REPLACES = new Set(['m', 'a', 't', 's', 'h']);
const idsPart = s => s[0] === 'm' || s[0] === 'a' ? s.slice(5) : s[0] === 't' ? s.slice(s.indexOf(',') + 1) : s.slice(1);
export class CommandQueue {
  constructor() { this.items = []; }                     // {s, at}
  push(texts, at) {
    const last = this.items[this.items.length - 1];
    if (texts.length === 1 && last) {
      const a = texts[0], b = last.s;
      if ((REPLACES.has(a[0]) && REPLACES.has(b[0]) && idsPart(a) === idsPart(b)) || (a[0] === 'r' && b[0] === 'r')) { last.s = a; return; }
    }
    if (this.items.length > 200) return;                 // Schutz gegen Dauerfeuer
    for (const s of texts) this.items.push({ s, at });
  }
  take(max = FRAME_MAX) {                                 // -> {s, at:[...]}; der Rest bleibt für den nächsten Zug
    let s = ''; const at = [];
    while (this.items.length && at.length < CMDS_MAX) {
      const n = this.items[0].s; if (s.length + (s ? 1 : 0) + n.length > max) break;
      s += (s ? ';' : '') + n; at.push(this.items.shift().at);
    }
    return { s, at };
  }
}
