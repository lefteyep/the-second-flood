// Lange Arbeit beim Laden in kleine Stücke teilen: Hinter dem Vorladen läuft das Menü, und jedes Stück über etwa 16 ms kostet dort ein Bild.
// `await luft()` kostet fast nichts, solange das Stück kurz ist; ist es zu lang geworden, kommen erst Eingaben und Bilder dran.
// Läuft eine Partie (sanft(true)), sind die Stücke kleiner, und zwischen zweien liegt immer ein ganzes Bild.
const STUECK = 6, IM_SPIEL = 3; let seit = 0, spielt = false;
export const sanft = an => { spielt = !!an; }, istSanft = () => spielt;
/** das nächste Bild abwarten und danach weitermachen, also nicht vor dem Zeichnen; die Uhr hilft in verdeckten Fenstern */
export const naechstesBild = () => new Promise(r => { let da = false; const los = () => { if (da) return; da = true; const c = new MessageChannel(); c.port1.onmessage = () => { c.port1.close(); seit = performance.now(); r(); }; c.port2.postMessage(0); }; requestAnimationFrame(los); setTimeout(los, 250); });
export const luft = () => performance.now() - seit < (spielt ? IM_SPIEL : STUECK) ? undefined : spielt ? naechstesBild() : new Promise(r => { const c = new MessageChannel(); c.port1.onmessage = () => { c.port1.close(); seit = performance.now(); r(); }; c.port2.postMessage(0); });   // kein setTimeout: das bremst verschachtelt auf 4 ms und in verdeckten Fenstern auf eine Sekunde
/** Arbeit, die an yield-Stellen teilbar ist (function*): am Stück oder mit Luft dazwischen. Ergebnis ist der Rückgabewert */
export const amStueck = g => { let s; do s = g.next(); while (!s.done); return s.value; };
export async function inStuecken(g) { for (;;) { await luft(); const s = g.next(); if (s.done) return s.value; } }
/** Base64 zu Bytes, ohne Rückruf je Byte */
export const bytes = t => { if (t instanceof Uint8Array) return t; if (Uint8Array.fromBase64) return Uint8Array.fromBase64(t); const s = atob(t), n = s.length, a = new Uint8Array(n); for (let i = 0; i < n; i++) a[i] = s.charCodeAt(i); return a; };
/** Antwort als ArrayBuffer; mit gzip gepackte Dateien werden entpackt, alle anderen bleiben, wie sie sind */
export async function entpackt(r) { const b = await r.arrayBuffer(), k = new Uint8Array(b, 0, Math.min(2, b.byteLength)); return k[0] === 0x1f && k[1] === 0x8b ? new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer() : b; }
/** JSON mit langen Base64-Reihen. In der veröffentlichten Fassung liegt daneben eine dichte .bin (tools/schlank.mjs, dicht): dort stehen die Reihen als fertige Bytes, bytes() reicht sie durch */
export async function ladeJson(url) {
  const da = globalThis.FW_DICHT, r = await fetch(da ? url.replace(/\.json$/, '.bin') : url); if (!r.ok) throw new Error(url + ': ' + r.status); if (!da) return r.json();
  const b = await entpackt(r), l = new DataView(b).getUint32(0, true), von = 4 + l, alle = new Uint8Array(b, von), J = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 4, l)));
  const reihe = ([o, n, w, d]) => { const a = new Uint8Array(n), m = n / w | 0; if (d) for (let i = 1; i < n; i++) alle[o + i] += alle[o + i - 1]; for (let c = 0; c < w; c++) for (let i = 0, q = o + c * m, z = c; i < m; i++, z += w) a[z] = alle[q + i]; for (let i = m * w; i < n; i++) a[i] = alle[o + i]; return a; };
  const geh = async x => { for (const k in x) { const v = x[k]; if (v && typeof v === 'object') { if (v.$b) { x[k] = reihe(v.$b); await luft(); } else await geh(v); } } }; await geh(J); return J;
}
