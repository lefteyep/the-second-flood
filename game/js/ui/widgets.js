// Tooltip, Fenster, Schalter: überall gleich.
import { T, LANG, SPRACHEN, sprache } from '../texte/index.js';
import { zeiger } from '../zeiger.js';
import { hdrMoeglich } from '../render/hdr.js';
import { h, clear, svg } from './dom.js';
import { settings, change } from './settings.js';
import { tippsVonVorn } from './tutorial.js';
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
  const laden = side === 'links' && el.closest('.laden-tafel');   // über dem Laden, damit Held und Gegenstände frei bleiben
  if (laden) { const l = laden.getBoundingClientRect(); x = innerWidth - b.width - 6; y = l.top - b.height - 6; }
  else if (side === 'links') { x = r.left - b.width - g; y = r.top + r.height / 2 - b.height / 2; if (x < 4) { x = r.left + r.width / 2 - b.width / 2; y = r.top - b.height - g; } }
  else if (side === 'unten') { x = r.left + r.width / 2 - b.width / 2; y = r.bottom + g; } else { x = r.left + r.width / 2 - b.width / 2; y = r.top - b.height - g; if (y < 4) y = r.bottom + g; }
  box.style.left = Math.max(6, Math.min(W - b.width - 6, x)) + 'px'; box.style.top = Math.max(6, Math.min(H - b.height - 6, y)) + 'px';
}
export const refreshTip = () => { if (box && cur) draw(); };
export const button = (text, onclick, c = '', p = {}) => h('button.knopf' + (c ? '.' + c : ''), { type: 'button', onclick, ...p }, text);
/** Zwei Wasserstreifen am unteren Bildrand: einer hinter den Steinplatten, einer davor */
export const wasser = () => ['hinten', 'vorn'].map(w => h('div.wasser.' + w, { 'aria-hidden': 'true' }, h('i')));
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
  const m = modal(title, [h('p', { style: { textAlign: 'center', maxWidth: '60rem' } }, text), h('div.enden', button(T('Abbrechen'), () => m.close()), button(yes, () => { m.close(); onyes(); }, 'rot'))]); return m;
}
const row = (name, hint, ctl) => h('div.zeile', h('span', name, hint && h('small', hint)), ctl);
const range = (k, max = 1, min = 0) => h('input', { type: 'range', min, max, step: .05, value: settings[k], 'aria-label': { master: T('Gesamtlautstärke'), music: T('Musik'), sfx: T('Effekte und Stimmen'), camSpeed: T('Tempo der Kamera') }[k] || k, oninput() { change(k, +this.value); } });
// An, aus oder alles noch einmal; wirkt auch mitten in der Schlacht
function tippZeile() {
  const c = choice([[true, T('An')], [false, T('Aus')], ['neu', T('Von vorn')]], settings.tipps, v => { if (v !== 'neu') return change('tipps', v); tippsVonVorn(); c.lastChild.textContent = T('Alle wieder da'); });
  return row(T('Tipps im Spiel'), T('Kurze Hilfen, jede nur einmal'), c);
}
export function settingsBox(onclose) {
  const m = modal(T('Einstellungen'), [
    row(T('Grafik'), T('Niedriger läuft flüssiger'), choice([['low', T('Niedrig')], ['medium', T('Mittel')], ['high', T('Hoch')]], settings.quality, v => change('quality', v))),
    hdrMoeglich() && row(T('HDR'), T('Feuer und Zauber leuchten heller als Weiß'), choice([[true, T('An')], [false, T('Aus')]], !!settings.hdr, v => change('hdr', v))),
    row(T('Gesamtlautstärke'), '', range('master')), row(T('Musik'), '', range('music')), row(T('Effekte und Stimmen'), '', range('sfx')),
    row(T('Fähigkeiten auslösen'), T('Wie Q, W, E und R wirken'), choice([['hold', T('Halten, loslassen')], ['click', T('Taste, dann Klick')]], settings.cast, v => change('cast', v))),
    row(T('Kamera am Bildrand'), T('Maus an den Rand schiebt das Bild'), choice([[true, T('An')], [false, T('Aus')]], settings.edgePan, v => change('edgePan', v))),
    row(T('Maus im Vollbild festhalten'), zeiger().stand === 'verboten' ? T('Diese Seite erlaubt es nicht. Am Rand fährt die Kamera trotzdem weiter') : T('Sie bleibt auf diesem Bildschirm, Esc gibt sie frei'), choice([[true, T('An')], [false, T('Aus')]], settings.fang !== false, v => change('fang', v))),
    row(T('Tempo der Kamera'), '', range('camSpeed', 2, .3)),
    row(T('Filmszenen'), T('Jede Taste überspringt sie'), choice([['an', T('Alle')], ['rand', T('Anfang und Ende')], ['aus', T('Aus')]], settings.szenen || 'an', v => change('szenen', v))),
    row(T('Sprache'), T('Die Seite lädt dabei neu'), choice(Object.entries(SPRACHEN), LANG, v => v !== LANG && sprache(v))),
    tippZeile(),
    h('div.enden', button(T('Fertig'), () => m.close(), 'haupt'))], { onclose });
  return m;
}
export const KEYS = [
  [T('Rechtsklick'), T('Gehen oder angreifen')], [T('A, dann Klick'), T('Vorrücken und alles angreifen')], [T('Rahmen ziehen'), T('Truppen auswählen')], [T('Umschalt'), T('Zur Auswahl dazunehmen')],
  [T('Doppelklick'), T('Alle dieser Art im Bild')], ['S', T('Anhalten')], ['H', T('Stellung halten')], ['Q W E R', T('Fähigkeiten des Helden')],
  [T('1 bis 6'), T('Ausbauen und kaufen')], [T('F1 oder D'), T('Held wählen, zweimal: hinspringen')], [T('F3'), T('Zweiten Helden wählen')], [T('F2 oder F'), T('Alle Truppen wählen')], [T('Umschalt + 7 bis 9'), T('Gruppe merken (auch Strg)')],
  [T('7 bis 9'), T('Gruppe wählen, zweimal: hinspringen')], [T('Leertaste'), T('Zum letzten Ereignis')], [T('Pfeiltasten'), T('Kamera bewegen')], [T('Mausrad'), T('Näher und weiter')],
  [T('Mittlere Maustaste'), T('Kamera ziehen')], [T('G, dann Klick'), T('Stelle für das Team markieren')], ['Tab', T('Übersicht aller Spieler')], [T('Esc oder F10'), T('Menü')],
];
/** Nur wenn eines der Völker mit eigenen Befehlen spielbar ist */
export const volkstasten = () => { if (!KEYS.some(k => k[0] === 'T C')) KEYS.splice(8, 0, ['T C', T('Befehle deines Volkes')]); };
export function keysBox(onclose) {
  const m = modal(T('Steuerung'), [h('div.tasten', KEYS.flatMap(([k, t]) => [h('span', h('kbd', k)), h('span', t)])),
    h('p.leise', { style: { marginTop: '2.4rem', maxWidth: '96rem' } }, T('Mit Touchpad: Zwei-Finger-Tippen ist der Rechtsklick, mit zwei Fingern streichen zoomt. M und dann Klick bewegt ohne Rechtsklick.')),
    h('div.enden', button(T('Verstanden'), () => m.close(), 'haupt'))], { onclose });
  return m;
}
export function toggleFullscreen(ontext) {
  const d = document, r = d.documentElement;
  if (d.fullscreenElement) return d.exitFullscreen?.();
  const p = r.requestFullscreen?.({ navigationUI: 'hide' }); if (!p) return ontext?.(T('Vollbild geht in diesem Browser nicht'));
  p.then(() => navigator.keyboard?.lock?.(['Escape']).catch(() => {})).catch(() => ontext?.(T('Vollbild ist hier gesperrt. Öffne die Seite in einem eigenen Fenster.')));
}
export const fullButton = ontext => { const b = h('button.quadrat', { type: 'button', 'aria-label': T('Vollbild'), onclick: () => toggleFullscreen(ontext) }, svg('voll')); return tip(b, () => [h('span', T('Vollbild'))], 'unten'); };
