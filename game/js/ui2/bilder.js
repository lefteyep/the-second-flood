// Titel, Volkswahl, Laden, Spielende der neuen Oberfläche
import { zeiger } from '../zeiger.js';
import { h, set, css, clock } from '../ui/dom.js';
import { button, choice, modal, tip, keysBox, toggleFullscreen, hideTip } from '../ui/widgets.js';
import { settings, change } from '../ui/settings.js';
import { LEVELS } from '../ui/texts.js';
import { TEAM_COLORS, TEAM_NAMES } from '../shared/map.js';
import { raceOf, heroText, heroName, skill, tips } from './texte.js';
import { A, crest, face, link, skillIcon } from './teile.js';
import { table } from './tabelle.js';

export function titleScreen(app) {
  const el = h('div.bild.titel', h('div.gemaelde'), h('div.dunkel'), h('div.titelblock', h('h1', h('img', { src: A + 'marke/logo-gross.webp', alt: 'The Second Flood' })),
    h('div.reihe', button('Gegen den Computer', () => app.show('setup'), 'haupt'), button('Online spielen', () => app.show('lobby'))),
    h('div.klein', link('Einführung', () => app.tutorial()), link('Einstellungen', () => settingsBox(app)))));
  return { el };
}
/** Hinweis zu einem Helden: Name, ein Satz, vier Fähigkeiten */
export const heroTip = (data, id) => { const t = heroText(data, id); return [h('h4', t.name), h('p', `${t.title}. ${t.text}`), h('div.vier', ['Q', 'W', 'E', 'R'].map(k => { const a = skill(data, id, k); return a && h('div', skillIcon(id, k), h('span', a.name)); }))]; };
export function setupScreen(app) {
  const o = app.lastOpts(), data = app.data, all = Object.keys(data.race), open = r => data.races.includes(r), el = h('div.bild.volkswahl'), halls = h('div.nischen', { role: 'radiogroup', 'aria-label': 'Volk' });
  const sum = h('span'), go = button('In die Schlacht', () => app.start(o), 'haupt');
  const cols = all.map(r => {
    const t = raceOf(data, r), ok = open(r), name = h('div.heldname', { 'aria-live': 'polite' }), coins = h('div.helden', data.race[r].heroes.map(id => { const b = h('button.held', { type: 'button', role: 'radio', 'aria-label': heroName(data, id), onclick(e) { e.stopPropagation(); o.hero = id; pick(r); } }, face(id), h('i')); b.id2 = id; return tip(b, () => heroTip(data, id)); }));
    const main = h('button.wahlflaeche', { type: 'button', role: 'radio', disabled: !ok, 'aria-label': `${t.name}. ${t.art}${ok ? '' : ' Bald spielbar.'}`, onclick: () => pick(r), ondblclick: () => ok && app.start(o) });
    const c = h('div.nische' + (ok ? '' : '.zu'), { style: { '--f': t.light } }, h('div.wand'), h('div.hell'), h('div.licht'), h('div.fuss'), h('img.wappen', { src: crest(data, r), alt: '', draggable: false }), main, h('div.schild', h('h2', t.name), h('p.art', ok ? t.art : 'Dieses Volk rüstet sich noch. Bald spielbar.'), ok && coins, ok && name)); Object.assign(c, { r, coins, name, main }); return c;
  });
  function pick(r) { hideTip(); if (r !== o.race) { o.race = r; if (!data.race[r].heroes.includes(o.hero)) o.hero = data.race[r].heroes[0]; } mark(); }
  function mark() { for (const c of cols) { const on = c.r === o.race; c.classList.toggle('an', on); c.main.setAttribute('aria-checked', on); if (!c.coins.isConnected && c.classList.contains('zu')) continue; for (const b of c.coins.children) { const x = on && b.id2 === o.hero; b.classList.toggle('an', x); b.setAttribute('aria-checked', x); b.tabIndex = on ? 0 : -1; } set(c.name, on ? heroName(data, o.hero) : ''); } }
  const say = () => set(sum, `${o.teamSize === 1 ? 'Jeder für sich' : `Vier Teams zu ${o.teamSize === 2 ? 'zweit' : 'dritt'}`}, Computer ${LEVELS[o.difficulty].toLowerCase()}`);
  function rules() {
    const colors = h('div.farben', { role: 'radiogroup', 'aria-label': 'Teamfarbe' }, TEAM_COLORS.map((c, i) => h('button', { type: 'button', role: 'radio', style: { '--c': c }, onclick() { o.team = i; paint(); } }, h('i'), TEAM_NAMES[i]))), paint = () => [...colors.children].forEach((b, i) => { b.classList.toggle('an', i === o.team); b.setAttribute('aria-checked', i === o.team); }); paint();
    const m = modal('Schlacht einstellen', [row('Teams', '', choice([[1, 'Allein'], [2, 'Zu zweit'], [3, 'Zu dritt']], o.teamSize, v => { o.teamSize = v; say(); })), row('Computer', '', choice(Object.entries(LEVELS), o.difficulty, v => { o.difficulty = v; say(); })), row('Brücke', '', choice([[true, 'Dreht sich'], [false, 'Steht still']], o.bridge, v => { o.bridge = v; })), row('Teamfarbe', '', colors), h('div.enden', button('Fertig', () => m.close(), 'haupt'))]);
  }
  halls.append(...cols); el.append(halls, h('div.kopf', link('Zurück', () => app.show('title'), 'zurueck'), h('h1', 'Wähle dein Volk')), h('div.fusszeile', go, h('button.link.einst', { type: 'button', onclick: rules }, sum, h('u', 'ändern')))); mark(); say();
  el.addEventListener('keydown', e => { // Pfeiltasten: links und rechts Volk, hoch und runter Held
    const d = { ArrowLeft: -1, ArrowRight: 1 }[e.key], v = { ArrowUp: -1, ArrowDown: 1 }[e.key]; if (d) { const l = data.races, r = l[(l.indexOf(o.race) + d + l.length) % l.length]; pick(r); cols.find(c => c.r === r).main.focus(); e.preventDefault(); } if (v) { const l = data.race[o.race].heroes; o.hero = l[(l.indexOf(o.hero) + v + l.length) % l.length]; mark(); e.preventDefault(); }
  });
  el.tabIndex = -1; requestAnimationFrame(() => el.focus({ preventScroll: true })); return { el, wahl: o, back: () => app.show('title') };
}
export function loadingScreen(app, o) {
  const f = h('i'), was = h('div.was'), tp = h('p.rat'), mates = h('div.mitlader'), T = tips(app.data); let n = Math.floor(Math.random() * T.length); if (app.data) tp.textContent = T[n];
  const el = h('div.bild.laden', o?.race ? h('div.licht', { style: { '--f': raceOf(app.data, o.race).light } }) : null, h('div.ladetext', o?.race ? h('img.wappen', { src: crest(app.data, o.race), alt: '' }) : null, h('h2', 'Die Heere sammeln sich'), h('div.fortschritt', { role: 'progressbar', 'aria-valuemin': 0, 'aria-valuemax': 100 }, f), was, mates, tp)), iv = setInterval(() => { if (app.data) tp.textContent = T[++n % T.length]; }, 6500);
  return { el, progress(v, label) { v = Math.max(0, Math.min(1, v)); css(f, 'width', (v * 100).toFixed(1) + '%'); el.querySelector('.fortschritt').setAttribute('aria-valuenow', Math.round(v * 100)); if (label != null) set(was, label); }, others(l) { set(mates, (l || []).map(p => `${p.name} ${p.ready ? 'ist bereit' : Math.round((p.progress || 0) * 100) + ' %'}`).join('   ·   ')); }, dispose: () => clearInterval(iv) };
}
export function endScreen(app, { sim, data, me, title, text, won, again, watch }) {
  return { el: h('div.bild.ende' + (won ? '.sieg' : ''), h('div.urteil', h('h1', title), h('p', `${text} Dauer: ${clock(sim.time)}`)), h('div.tafel.ergebnis', table(sim, data, me)), h('div.reihe', again && button('Noch einmal', again, 'haupt'), watch && button('Weiter zuschauen', watch), button('Hauptmenü', () => app.leave(), again ? '' : 'haupt'))) };
}
export const errorScreen = (app, title, text) => ({ el: h('div.bild.fehler', h('div', h('h2', title), h('p', text), button('Hauptmenü', () => app.leave(), 'haupt'))) });
const row = (name, hint, ctl) => h('div.zeile', h('span', name, hint && h('small', hint)), ctl);
function slider(k, name, max = 1, min = 0, late) { const out = h('output'), show = v => { out.textContent = Math.round(v * 100) + ' %'; }, e = h('input', { type: 'range', min, max, step: .05, 'aria-label': name, oninput() { show(+this.value); if (!late) change(k, +this.value); }, onchange() { if (late) change(k, +this.value); } }); e.value = settings[k] ?? 1; show(+e.value); return h('div.regler', e, out); }
export function settingsBox(app, onclose) {
  const m = modal('Einstellungen', [
    row('Grafik', 'Niedriger läuft flüssiger', choice([['low', 'Niedrig'], ['medium', 'Mittel'], ['high', 'Hoch']], settings.quality, v => change('quality', v))), row('Größe der Oberfläche', '', slider('uiSize', 'Größe der Oberfläche', 1.3, .8, true)),
    row('Lautstärke', '', slider('master', 'Lautstärke')), row('Musik', '', slider('music', 'Musik')), row('Effekte und Stimmen', '', slider('sfx', 'Effekte und Stimmen')),
    row('Fähigkeiten auslösen', '', choice([['hold', 'Halten, loslassen'], ['click', 'Taste, dann Klick']], settings.cast, v => change('cast', v))), row('Kamera am Bildrand', '', choice([[true, 'An'], [false, 'Aus']], settings.edgePan, v => change('edgePan', v))), row('Maus im Vollbild festhalten', { gefangen: 'Sie bleibt auf diesem Bildschirm', verboten: 'Diese Seite erlaubt es nicht, die Kamera fährt am Rand trotzdem' }[zeiger().stand] || 'Sie bleibt auf diesem Bildschirm, Esc gibt sie frei', choice([[true, 'An'], [false, 'Aus']], settings.fang !== false, v => change('fang', v))), row('Tempo der Kamera', '', slider('camSpeed', 'Tempo der Kamera', 2, .3)),
    row('Tipps im nächsten Spiel', '', choice([[true, 'An'], [false, 'Aus']], settings.hints, v => change('hints', v))),
    h('div.enden', link('Steuerung', () => keysBox()), button('Fertig', () => m.close(), 'haupt'), link('Vollbild', () => toggleFullscreen(app?.toast)))], { onclose, c: 'breit' }); return m;
}
