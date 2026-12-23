// Kleine Helfer für das Netzteil. Keine Abhängigkeiten.
export const PROTO = 3;                       // Version des Netzprotokolls; ungleiche Versionen spielen nicht zusammen
export const LIMIT_BYTES = 4096;              // Grenze der Plattform für ein Presence-Objekt
export const B64 = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz-_';
const encoder = new TextEncoder();
export const bytesOf = obj => encoder.encode(JSON.stringify(obj)).length;
export const isInt = (v, lo, hi) => Number.isInteger(v) && v >= lo && v <= hi;
export const isObj = v => v !== null && typeof v === 'object' && !Array.isArray(v);
export const isStr = (v, max) => typeof v === 'string' && v.length <= max;

// Fremder Text: Steuerzeichen, Richtungszeichen und unsichtbare Zeichen raus, Länge begrenzen.
export function cleanText(v, max) {
  if (typeof v !== 'string') return '';
  const s = v.slice(0, max * 8).normalize('NFC').replace(/[\p{C}\p{Zl}\p{Zp}\u115F\u1160\u3164\uFFA0]/gu, ' ').replace(/\p{M}{3,}/gu, '').replace(/\s+/g, ' ').trim();
  return [...s].slice(0, max).join('').trim();
}
export const cleanName = v => cleanText(v, 16);

export function hash32(str) {                 // FNV-1a
  let h = 0x811c9dc5;
  for (let i = 0; i < str.length; i++) { h ^= str.charCodeAt(i); h = Math.imul(h, 0x01000193); }
  return h >>> 0;
}

// Kennung aus Spielwerten und Programmstand. Wer andere Werte geladen hat, sieht das Spiel gar nicht erst.
export const versionOf = (data, build = '') => hash32(build + JSON.stringify(data)).toString(36);

export function randomInt(max) {              // nur für Raumcodes, Startwerte usw., nie in der Simulation
  const a = new Uint32Array(1); globalThis.crypto.getRandomValues(a); return a[0] % max;
}

// Taktgeber, der auch in einem verdeckten Tab weiterläuft: Zeitgeber in einem Web Worker (Blob-Adresse).
// Ist kein Worker erlaubt, dient setInterval als Ersatz (im verdeckten Tab dann nur etwa einmal je Sekunde).
export function createTicker(fn, ms) {
  let stopped = false, worker = null, timer = null, url = null;
  const run = () => { if (!stopped) fn(); };
  const fallback = () => { if (!stopped && timer === null) { timer = setInterval(run, ms); timer.unref?.(); } };
  const dropWorker = () => { worker?.terminate(); worker = null; if (url) { URL.revokeObjectURL(url); url = null; } };
  if (typeof Worker === 'function' && typeof document !== 'undefined') {
    try {
      url = URL.createObjectURL(new Blob([`setInterval(()=>postMessage(0),${ms | 0})`], { type: 'text/javascript' }));
      worker = new Worker(url);
      let alive = false;
      worker.onmessage = () => { alive = true; run(); };
      worker.onerror = () => { dropWorker(); fallback(); };
      setTimeout(() => { if (!alive && !stopped) { dropWorker(); fallback(); } }, 1500);
    } catch { dropWorker(); fallback(); }
  } else fallback();
  return () => { stopped = true; dropWorker(); if (timer !== null) clearInterval(timer); };
}

// Sammelt Zuhörer; ein Fehler in einem Zuhörer hält das Spiel nicht an.
export class Listeners {
  constructor() { this.set = new Set(); }
  add(fn) { const e = { fn }; this.set.add(e); return () => this.set.delete(e); }
  emit(...a) { for (const e of [...this.set]) { try { e.fn(...a); } catch (err) { console.error(err); } } }
  clear() { this.set.clear(); }
}
