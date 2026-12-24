// Tooltip, Fenster, Schalter: überall gleich.
import { zeiger } from '../zeiger.js';
import { h, clear, svg } from './dom.js';
import { settings, change } from './settings.js';
let box = null, cur = null, t0 = 0;
/** el zeigt beim Überfahren fn() -> Array von Knoten. side: 'oben' | 'links' | 'unten' */
export function tip(el, fn, side = 'oben') {
  const show = () => { cur = { el, fn, side }; t0 = performance.now(); clearTimeout(show.t); show.t = setTimeout(() => cur?.el === el && draw(), 120); };
  el.addEventListener('pointerenter', e => e.pointerType !== 'touch' && show()); el.addEventListener('pointerleave', hideTip);
  el.addEventListener('focus', () => el.matches(':focus-visible') && show()); el.addEventListener('blur', hideTip); el.addEventListener('pointerdown', () => setTimeout(() => cur?.el === el && draw(), 150));
  return el;
}
export function hideTip() { cur = null; if (box) { box.remove(); box = null; } }
function draw() {
  const { el, fn, side } = cur; if (!el.isConnected) return hideTip();
  const c = fn(); if (!c) return hideTip(); box?.remove(); box = h('div.tipp', { role: 'tooltip' }, c); document.body.append(box);
  const r = el.getBoundingClientRect(), b = box.getBoundingClientRect(), W = innerWidth, H = innerHeight, g = 10; let x, y;
  if (side === 'links') { x = r.left - b.width - g; y = r.top + r.height / 2 - b.height / 2; if (x < 4) { x = r.left + r.width / 2 - b.width / 2; y = r.top - b.height - g; } }
  else if (side === 'unten') { x = r.left + r.width / 2 - b.width / 2; y = r.bottom + g; } else { x = r.left + r.width / 2 - b.width / 2; y = r.top - b.height - g; if (y < 4) y = r.bottom + g; }
  box.style.left = Math.max(6, Math.min(W - b.width - 6, x)) + 'px'; box.style.top = Math.max(6, Math.min(H - b.height - 6, y)) + 'px';
}
export const refreshTip = () => { if (box && cur) draw(); };
export const button = (text, onclick, c = '', p = {}) => h('button.knopf' + (c ? '.' + c : ''), { type: 'button', onclick, ...p }, text);
export function choice(opts, value, onpick, disabled) {
  const el = h('div.wahl', { role: 'radiogroup' }), bs = opts.map(([v, t]) => h('button', { type: 'button', role: 'radio', disabled, onclick() { el.value = v; mark(); onpick(v); } }, t));
  const mark = () => bs.forEach((b, i) => { const on = opts[i][0] === el.value; b.classList.toggle('an', on); b.setAttribute('aria-checked', on); });
  el.append(...bs); el.value = value; mark(); return el;
}
const open = [];
export function modal(title, body, { onclose, c = '', closable = true } = {}) {
  hideTip(); const before = document.activeElement;
  const el = h('div.schleier', { role: 'dialog', 'aria-modal': 'true', 'aria-label': title }, h('div.fenster.tafel' + (c ? '.' + c : ''), title && h('h2', title), h('div.inhalt', body)));
  const m = { el, close(r) { const i = open.indexOf(m); if (i < 0) return; open.splice(i, 1); el.remove(); hideTip(); try { before?.focus?.({ preventScroll: true }); } catch { /* egal */ } onclose?.(r); }, closable };
  if (closable) el.addEventListener('pointerdown', e => e.target === el && m.close());
  document.getElementById('ui').append(el); open.push(m); (el.querySelector('button.haupt') || el.querySelector('button'))?.focus({ preventScroll: true }); return m;
}
export const topModal = () => open[open.length - 1] || null;
export const closeAll = () => { while (open.length) { const m = open[open.length - 1]; m.close(); if (open.includes(m)) open.pop(); } };
export function confirmBox(title, text, yes, onyes) {
  const m = modal(title, [h('p', { style: { textAlign: 'center', maxWidth: '60rem' } }, text), h('div.enden', button('Abbrechen', () => m.close()), button(yes, () => { m.close(); onyes(); }, 'rot'))]); return m;
}
const row = (name, hint, ctl) => h('div.zeile', h('span', name, hint && h('small', hint)), ctl);
const range = (k, max = 1, min = 0) => h('input', { type: 'range', min, max, step: .05, value: settings[k], 'aria-label': k, oninput() { change(k, +this.value); } });
export function settingsBox(onclose) {
  const m = modal('Einstellungen', [
    row('Grafik', 'Niedriger läuft flüssiger', choice([['low', 'Niedrig'], ['medium', 'Mittel'], ['high', 'Hoch']], settings.quality, v => change('quality', v))),
    row('Gesamtlautstärke', '', range('master')), row('Musik', '', range('music')), row('Effekte und Stimmen', '', range('sfx')),
    row('Fähigkeiten auslösen', 'Wie Q, W, E und R wirken', choice([['hold', 'Halten, loslassen'], ['click', 'Taste, dann Klick']], settings.cast, v => change('cast', v))),
    row('Kamera am Bildrand', 'Maus an den Rand schiebt das Bild', choice([[true, 'An'], [false, 'Aus']], settings.edgePan, v => change('edgePan', v))),
    row('Maus im Vollbild festhalten', zeiger().stand === 'verboten' ? 'Diese Seite erlaubt es nicht. Am Rand fährt die Kamera trotzdem weiter' : 'Sie bleibt auf diesem Bildschirm, Esc gibt sie frei', choice([[true, 'An'], [false, 'Aus']], settings.fang !== false, v => change('fang', v))),
    row('Tempo der Kamera', '', range('camSpeed', 2, .3)),
    row('Hinweise im Spiel', 'Sechs kurze Tipps im nächsten Spiel', choice([[true, 'An'], [false, 'Aus']], settings.hints, v => change('hints', v))),
    h('div.enden', button('Fertig', () => m.close(), 'haupt'))], { onclose });
  return m;
}
export const KEYS = [
  ['Rechtsklick', 'Gehen oder angreifen'], ['A, dann Klick', 'Vorrücken und alles angreifen'], ['Rahmen ziehen', 'Truppen auswählen'], ['Umschalt', 'Zur Auswahl dazunehmen'],
  ['Doppelklick', 'Alle dieser Art im Bild'], ['S', 'Anhalten'], ['H', 'Stellung halten'], ['Q W E R', 'Fähigkeiten des Helden'],
  ['1 bis 5', 'Ausbauen und kaufen'], ['F1 oder D', 'Held wählen, zweimal: hinspringen'], ['F2 oder F', 'Alle Truppen wählen'], ['Umschalt + 6 bis 9', 'Gruppe merken (auch Strg)'],
  ['6 bis 9', 'Gruppe wählen, zweimal: hinspringen'], ['Leertaste', 'Zum letzten Ereignis'], ['Pfeiltasten', 'Kamera bewegen'], ['Mausrad', 'Näher und weiter'],
  ['Mittlere Maustaste', 'Kamera ziehen'], ['G, dann Klick', 'Stelle für das Team markieren'], ['Tab', 'Übersicht aller Spieler'], ['Esc oder F10', 'Menü'],
];
export function keysBox(onclose) {
  const m = modal('Steuerung', [h('div.tasten', KEYS.flatMap(([k, t]) => [h('span', h('kbd', k)), h('span', t)])),
    h('p.leise', { style: { marginTop: '2.4rem', maxWidth: '96rem' } }, 'Mit Touchpad: Zwei-Finger-Tippen ist der Rechtsklick, mit zwei Fingern streichen zoomt. M und dann Klick bewegt ohne Rechtsklick.'),
    h('div.enden', button('Verstanden', () => m.close(), 'haupt'))], { onclose });
  return m;
}
export function toggleFullscreen(ontext) {
  const d = document, r = d.documentElement;
  if (d.fullscreenElement) return d.exitFullscreen?.();
  const p = r.requestFullscreen?.({ navigationUI: 'hide' }); if (!p) return ontext?.('Vollbild geht in diesem Browser nicht');
  p.then(() => navigator.keyboard?.lock?.(['Escape']).catch(() => {})).catch(() => ontext?.('Vollbild ist hier gesperrt. Öffne die Seite in einem eigenen Fenster.'));
}
export const fullButton = ontext => { const b = h('button.quadrat', { type: 'button', 'aria-label': 'Vollbild', onclick: () => toggleFullscreen(ontext) }, svg('voll')); return tip(b, () => [h('span', 'Vollbild')], 'unten'); };
