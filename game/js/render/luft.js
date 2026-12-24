// Lange Arbeit beim Laden in kleine Stücke teilen: Hinter dem Vorladen läuft das Menü, und jedes Stück über etwa 16 ms kostet dort ein Bild.
// `await luft()` kostet fast nichts, solange das Stück kurz ist; ist es zu lang geworden, kommen erst Eingaben und Bilder dran.
const STUECK = 6; let seit = 0;
export const luft = () => performance.now() - seit < STUECK ? undefined : new Promise(r => { const c = new MessageChannel(); c.port1.onmessage = () => { c.port1.close(); seit = performance.now(); r(); }; c.port2.postMessage(0); });   // kein setTimeout: das bremst verschachtelt auf 4 ms und in verdeckten Fenstern auf eine Sekunde
/** Base64 zu Bytes, ohne Rückruf je Byte */
export const bytes = t => { if (Uint8Array.fromBase64) return Uint8Array.fromBase64(t); const s = atob(t), n = s.length, a = new Uint8Array(n); for (let i = 0; i < n; i++) a[i] = s.charCodeAt(i); return a; };
