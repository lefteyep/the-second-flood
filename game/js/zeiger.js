import { T } from './texte/index.js';
// Mauszeiger im Vollbild festhalten (Pointer Lock), damit er nicht auf einen zweiten Bildschirm rutscht.
// Solange er festgehalten wird, liefert der Browser nur Bewegungen. Dieser Baustein führt dafür einen eigenen Zeiger
// und schickt der Oberfläche gewöhnliche Mausereignisse an der richtigen Stelle. Verbietet die Seite das Festhalten, bleibt alles beim Alten.
const MAUS = { pointerdown: 'mousedown', pointerup: 'mouseup', pointermove: 'mousemove' };
let eins = null;
export function zeiger() { return eins ||= bauen(); }
function bauen() {
  const bild = document.createElement('div'); bild.className = 'spielzeiger'; bild.setAttribute('aria-hidden', 'true');
  bild.style.cssText = 'position:fixed;left:0;top:0;z-index:2147483647;pointer-events:none;display:none;background-repeat:no-repeat;will-change:transform'; document.body.append(bild);
  let x = innerWidth / 2, y = innerHeight / 2, ort = null, fest = null, unten = null, knopf = 0, soll = null, melde = null, stand = 'frei', letzter = '', form = [0, 0], versuch = 0, laeuft = false, eigen = false, gemeldet = '', mk = 1, sc = 0, sm = 0;
  const an = () => !!ort && document.pointerLockElement === ort;
  const sag = (k, t) => { if (gemeldet === k) return; gemeldet = k; melde?.(t); };
  // :hover greift nur beim echten Zeiger, darum bekommt jede solche Regel ein Gegenstück mit der Klasse .drueber
  function regeln() { const lauf = l => { for (let i = l.cssRules.length - 1; i >= 0; i--) { const r = l.cssRules[i]; if (r.selectorText) { if (r.selectorText.includes(':hover')) try { l.insertRule(r.cssText.replaceAll(':hover', '.drueber'), i + 1); } catch { /* egal */ } } else if (r.cssRules) lauf(r); } }; for (const s of document.styleSheets) try { lauf(s); } catch { /* fremdes Blatt */ } regeln = () => {}; }
  function aussehen(el) {
    const c = getComputedStyle(el || document.body).cursor; if (c === letzter) return; letzter = c; const m = /url\((["']?)(.*?)\1\)\s*([\d.]+)?\s*([\d.]+)?/.exec(c.replace(/\\"/g, '"')); if (!m) return; form = [+m[3] || 0, +m[4] || 0];
    const im = new Image(); im.onload = () => { bild.style.width = im.width + 'px'; bild.style.height = im.height + 'px'; bild.style.backgroundImage = `url("${m[2].replaceAll('"', '%22')}")`; male(); }; im.src = m[2];
  }
  const male = () => { bild.style.transform = `translate(${x - form[0]}px,${y - form[1]}px)`; };
  const unter = () => document.elementFromPoint(x, y) || document.body, kette = el => { const l = []; for (let e = el; e; e = e.parentElement) l.push(e); return l; };
  const gib = (el, typ, q, o = {}) => { const d = { bubbles: true, cancelable: true, composed: true, view: window, clientX: x, clientY: y, screenX: x, screenY: y, button: q?.button ?? -1, buttons: q?.buttons ?? knopf, shiftKey: !!q?.shiftKey, ctrlKey: !!q?.ctrlKey, altKey: !!q?.altKey, metaKey: !!q?.metaKey, ...o };
    if (typ.startsWith('pointer')) { const r = el.dispatchEvent(new PointerEvent(typ, { ...d, pointerId: 1, pointerType: 'mouse', isPrimary: true })); if (MAUS[typ]) el.dispatchEvent(new MouseEvent(MAUS[typ], { ...d, button: Math.max(0, d.button) })); return r; } return el.dispatchEvent(new MouseEvent(typ, { ...d, button: Math.max(0, d.button) })); };
  function schweben(el, q) {
    if (el === fest) return; const alt = kette(fest?.isConnected ? fest : null), neu = kette(el), raus = alt.filter(e => !neu.includes(e)), rein = neu.filter(e => !alt.includes(e)); if (fest && !fest.isConnected) fest.classList?.remove('drueber');
    const n = { button: -1, bubbles: false }; for (const e of raus) { e.classList.remove('drueber'); gib(e, 'pointerleave', q, n); gib(e, 'mouseleave', q, n); } fest = el; for (const e of rein.reverse()) { e.classList.add('drueber'); gib(e, 'pointerenter', q, n); gib(e, 'mouseenter', q, n); }
  }
  function ereignis(e) {
    if (!e.isTrusted || e.pointerType === 'touch') return;
    if (!an()) { if (e.type === 'pointermove') { const dx = e.clientX - x, m = e.movementX; if (Math.abs(m) > 1 && Math.abs(dx) > 1 && Math.sign(m) === Math.sign(dx) && !e.buttons) { sc += Math.abs(dx); sm += Math.abs(m); if (sm > 400) { mk = Math.min(3, Math.max(.33, sc / sm)); sc *= .5; sm *= .5; } } x = e.clientX; y = e.clientY; } if (e.type === 'pointerup') fange(true); return; }
    if (e.type === 'wheel') return; e.stopImmediatePropagation(); if (e.type === 'contextmenu') return void e.preventDefault(); knopf = e.buttons;
    if (e.type === 'pointermove') { x = Math.min(innerWidth - 1, Math.max(0, x + e.movementX * mk)); y = Math.min(innerHeight - 1, Math.max(0, y + e.movementY * mk)); male(); const u = unter(); schweben(u, e); aussehen(u); gib(unten || u, 'pointermove', e, { button: -1 }); }
    else if (e.type === 'pointerdown') { const u = unter(); schweben(u, e); unten ||= u; gib(u, 'pointerdown', e); }
    else if (e.type === 'pointerup') { const u = unter(), d = unten; gib(d || u, 'pointerup', e); if (!e.buttons) unten = null; if (e.button === 0 && d) { const k = kette(d), ziel = kette(u).find(q => k.includes(q)); if (ziel) gib(ziel, 'click', e, { button: 0, detail: 1 }); } }
  }
  for (const t of ['pointermove', 'pointerdown', 'pointerup', 'mousemove', 'mousedown', 'mouseup', 'click', 'dblclick', 'auxclick', 'contextmenu']) window.addEventListener(t, ereignis, { capture: true });
  async function fange(geste) {
    if (stand === 'verboten' || an() || laeuft || !ort || !soll?.() || (!geste && performance.now() < versuch)) return; if (!ort.requestPointerLock) { stand = 'verboten'; return; }
    laeuft = true; versuch = performance.now() + 1500;
    try { await ort.requestPointerLock(); } catch (e) { if (e?.name === 'SecurityError' || e?.name === 'NotSupportedError') { stand = 'verboten'; sag('nein', T('Diese Seite darf die Maus nicht festhalten. Am Rand fährt die Kamera trotzdem weiter.')); } } laeuft = false;
  }
  document.addEventListener('pointerlockchange', () => {
    if (an()) { stand = 'gefangen'; regeln(); eigen = false; letzter = ''; bild.style.display = 'block'; const u = unter(); aussehen(u); male(); sag('ja', T('Die Maus bleibt im Spiel. Esc gibt sie frei.')); }
    else { if (stand === 'gefangen') stand = 'frei'; bild.style.display = 'none'; schweben(null, null); if (unten) { gib(unten, 'pointercancel', null); unten = null; } knopf = 0; versuch = eigen ? 0 : Infinity; }   // nach Esc fängt erst der nächste Klick sie wieder ein
  });
  document.addEventListener('fullscreenchange', () => { gemeldet = ''; versuch = 0; });
  return {
    get stand() { return stand; }, get x() { return x; }, get y() { return y; }, get gefangen() { return an(); }, get faktor() { return mk; },
    /** el = Element, das die Maus hält, wenn = Bedingung, text = Meldung an den Spieler */
    binde(el, wenn, text) { ort = el; soll = wenn; melde = text; },
    /** je Bild rufen: fängt oder gibt frei, wie es gerade passt */
    pruefe() { if (an() && !soll?.()) { eigen = true; document.exitPointerLock(); } else if (!an()) fange(false); },
    los() { soll = null; if (an()) { eigen = true; document.exitPointerLock(); } },
  };
}
