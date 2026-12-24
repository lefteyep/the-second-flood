// Titel, Volkswahl, Heldenwahl, Karte, Laden, Spielende
import { T } from '../texte/index.js';
import { h, set, css, img, clear, ASSET, bildUrl, SVG, svg, clock, num, store } from './dom.js';
import { button, choice, settingsBox, keysBox, fullButton, tip, wasser } from './widgets.js';
import { GAME, raceInfo, heroInfo, heroName, ability, TIPS, TIPS_ANFANG, LEVELS, FELDER } from './texts.js';
import { TEAM_COLORS, TEAM_NAMES } from '../shared/map.js';
export const ICON = n => bildUrl('icons/' + n + '.webp');
export const PORTRAIT = id => bildUrl('art/portrait_' + id + '.webp');
const calm = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
// Neue Helden ohne eigene Symbole: ein passendes nach der Wirkung
const LIKE = [[/heil|leben pro/i, 'HE_WarPriest_Q'], [/doppelg|trugbild|spiegel/i, 'HE_BladeDancer_W'], [/unverwund|schild|schutz/i, 'HE_WarPriest_R'], [/totem/i, 'HE_Shaman_Q'], [/beschw|ruft|erweck|tote|skelett|geist/i, 'HE_Shaman_E'], [/mana/i, 'HE_StormMage_E'], [/\beis|frost|kalt|langsam/i, 'HE_StormMage_Q'], [/blitz/i, 'HE_StormMage_W'], [/feuer|brenn|flamm/i, 'HE_Shaman_R'], [/springt|sprung/i, 'HE_BladeDancer_Q'], [/linie|riss|erde|stein/i, 'HE_Warlord_R'], [/tempo|schneller/i, 'HE_Captain_W'], [/ruestung|rüstung|weniger schaden/i, 'HE_Captain_E'], [/chance|doppelt/i, 'HE_BladeDancer_E'], [/rundum|umkreis/i, 'HE_Warlord_Q']];
export function abIcon(data, hero, k) { const r = data?.abilities?.[hero]?.[k], t = `${r?.DisplayDE} ${r?.Effect}`; return img(ICON(hero + '_' + k), '', ICON(LIKE.find(q => q[0].test(t))?.[1] || { Q: 'HE_Captain_Q', W: 'HE_WarPriest_W', E: 'HE_WarPriest_E', R: 'HE_StormMage_R' }[k])); }
/** Porträts, für die es kein Bild gibt, aus dem 3D-Modell malen */
export function paintPortraits(view, ids) { for (const id of ids) { const p = new Image(); p.onerror = async () => { try { const c = await view.portrait?.(id, 256); if (!c) return; const u = c.toDataURL('image/jpeg', .9); for (const i of document.querySelectorAll('img')) if (i.dataset.f === '1' && i.dataset.src === PORTRAIT(id)) i.src = u; } catch (e) { console.warn('Porträt', id, e); } }; p.src = PORTRAIT(id); } }

function embers(cv) {                                        // Funken vor dem Titelbild
  const c = cv.getContext('2d'); let run = true, last = 0; const P = Array.from({ length: 70 }, () => ({ x: Math.random(), y: Math.random(), z: .3 + Math.random(), s: Math.random() * 6 }));
  const f = t => {
    if (!run || !cv.isConnected) return; requestAnimationFrame(f); if (t - last < 30) return; const dt = Math.min(.1, (t - last) / 1000); last = t;
    const W = cv.width = cv.clientWidth, H = cv.height = cv.clientHeight; c.globalCompositeOperation = 'lighter';
    for (const p of P) {
      p.y -= dt * .045 * p.z; p.x += dt * (.012 + .012 * Math.sin(t / 900 + p.s)) * p.z; if (p.y < .02) { p.y = 1.02; p.x = Math.random(); }
      const r = p.z * H / 620, a = Math.min(1, (p.y) * 1.6) * (.45 + .35 * Math.sin(t / 260 + p.s * 5)); if (a <= 0) continue;
      const g = c.createRadialGradient(p.x * W, p.y * H, 0, p.x * W, p.y * H, r * 5); g.addColorStop(0, `rgba(255,224,150,${a})`); g.addColorStop(.25, `rgba(255,140,40,${a * .5})`); g.addColorStop(1, 'rgba(255,90,10,0)');
      c.fillStyle = g; c.fillRect(p.x * W - r * 5, p.y * H - r * 5, r * 10, r * 10);
    }
  };
  requestAnimationFrame(f); return () => { run = false; };
}
export function titleScreen(app) {
  const cv = h('canvas'), note = h('small', ''), el = h('div.bild.titel', h('div.kunst'), h('div.schatten'), cv, wasser(),
    h('div.marke', h('h1', h('img', { src: ASSET + '../ui2/marke/logo-gross.webp', alt: GAME.name }))),
    h('div.titelmenue', button(T('Schnelles Spiel'), () => app.quick(), 'haupt'), note,
      h('div.reihe', button(T('Spiel gegen Computer'), () => app.show('setup')), button(T('Online spielen'), () => app.show('lobby')), button(T('Einführung'), () => app.tutorial()), button(T('Einstellungen'), () => settingsBox()))),
    h('div.eck', tip(h('button.quadrat', { type: 'button', 'aria-label': T('Steuerung'), onclick: () => keysBox() }, '?'), () => [h('span', T('Steuerung'))], 'unten'), fullButton(app.toast)));
  const q = app.quickOpts(); note.textContent = T`${raceInfo(app.data, q.race).name} mit ${heroName(app.data, q.hero)}, ${q.teamSize === 1 ? T('jeder für sich') : q.teamSize + T(' Spieler je Team')}, Computer: ${LEVELS[q.difficulty].toLowerCase()}`;
  const stop = calm() ? null : embers(cv); return { el, dispose: () => stop?.() };
}
export function raceArt(r, name) { return h('div.art', { style: { backgroundImage: `url(${bildUrl(`art/volk_${r}.webp`)})`, backgroundPosition: ({ Human: '78% 20%', Orc: '26% 20%' })[r] || null, '--schmal': ({ Human: '51% 20%', Orc: '54% 20%' })[r] || 'center 20%' } }); }
export function raceColumns(data, value, onpick) {
  const el = h('div.voelker', { 'data-n': data.races.length, role: 'radiogroup' });
  const cols = data.races.map(r => {
    const t = raceInfo(data, r), b = h('span.knopf', T('Wählen'));
    const c = h('button.volk', { type: 'button', role: 'radio', style: { background: `radial-gradient(70% 60% at 50% 38%, ${t.tint}, #070a11)` }, onclick() { el.value = r; mark(); onpick(r); }, ondblclick() { onpick(r, true); } },
      raceArt(r), h('div.grund'), h('div.wort', h('h2', t.name), h('p', `${t.passiveName}: ${t.short}`), h('p.leise', t.style), t.ersatz && h('p.leise.ersatz', T('Einige Figuren sind noch Platzhalter')), b)); c.b = b;
    const probe = new Image(); probe.onerror = () => c.insertBefore(img(ICON('emblem_' + r), 'zeichen', [ICON('up_Racial' + r), ICON('up_Racial')]), c.children[2]); probe.src = `${bildUrl(`art/volk_${r}.webp`)}`;
    tip(b, () => [h('h4', t.passiveName), h('p', t.passive)]); return c;
  });
  const mark = () => cols.forEach((c, i) => { const on = data.races[i] === el.value; c.classList.toggle('an', on); c.setAttribute('aria-checked', on); c.b.classList.toggle('haupt', on); c.b.textContent = on ? T('Gewählt') : T('Wählen'); });
  el.append(...cols); el.value = value; mark(); return el;
}
export function abilityRow(data, hero, k) {
  const a = ability(data, hero, k, 1); if (!a) return null;
  return h('div.faeh', h('div.bildchen', abIcon(data, hero, k), h('b', k)), h('h4', a.name, h('small', a.passive ? T('wirkt immer') : T`${a.mana} Mana, alle ${a.cooldown} s`)), h('p', a.text));
}
export function heroPicker(data, race, value, onpick) {
  const el = h('div.heldwahl'), cards = h('div.karten', { role: 'radiogroup' }), text = h('div.heldtext.tafel'), list = data.race[race].heroes; el.append(cards, text);
  const draw = () => {
    const i = heroInfo(data, el.value), r = i.row; clear(text).append(h('h2', i.name), h('p', i.text), h('div.werte', h('span', T('Leben'), h('b', r.Health)), h('span', T('Schaden'), h('b', r.Damage)), h('span', T('Mana'), h('b', r.Mana)), h('span', T('Reichweite'), h('b', r.Range > 4 ? T('fern') : T('nah')))), ...['Q', 'W', 'E', 'R'].map(k => abilityRow(data, el.value, k)).filter(Boolean));
    [...cards.children].forEach((c, j) => { c.classList.toggle('an', list[j] === el.value); c.setAttribute('aria-checked', list[j] === el.value); });
  };
  for (const id of list) { const i = heroInfo(data, id); cards.append(h('button.karte', { type: 'button', role: 'radio', onclick() { el.value = id; draw(); onpick(id); }, ondblclick() { onpick(id, true); } }, h('div.schein', { style: { '--s': raceInfo(data, race).tint } }), img(bildUrl(`art/held_${id}.webp`), '', [PORTRAIT(id), ICON('up_Hero')]), h('div.unter', h('h3', i.name), h('span', i.role)))); }
  el.value = list.includes(value) ? value : list[0]; draw(); return el;
}
/** Auswahl des Schlachtfelds: links die acht Bilder, rechts was dort geschieht. Die Bilder liegen als zwei Spalten zu vier in einer Datei (tools/feldbilder.py) */
export function fieldPicker(value, onpick) {
  const el = h('div.heldwahl.feldwahl'), cards = h('div.felder', { role: 'radiogroup', 'aria-label': T('Schlachtfeld') }), text = h('div.heldtext.tafel'); el.append(cards, text);
  const draw = () => { const f = FELDER.find(f => f.id === el.value); clear(text).append(h('h2', f.name), h('p.heim', f.heim), h('p', f.ort), h('h3', f.was), h('p', f.regel), h('h3', T('Wege')), h('p', f.wege)); [...cards.children].forEach((c, i) => { const on = FELDER[i].id === el.value; c.classList.toggle('an', on); c.setAttribute('aria-checked', on); }); };
  FELDER.forEach((f, i) => cards.append(h('button.feldbild', { type: 'button', role: 'radio', onclick() { el.value = f.id; draw(); onpick(f.id); }, ondblclick() { onpick(f.id, true); } }, h('i', { style: { backgroundImage: `url(${bildUrl('felder.webp')})`, backgroundPosition: `${i % 2 * 100}% ${(i >> 1) * 100 / 3}%` } }), h('span', f.name))));
  el.value = FELDER.some(f => f.id === value) ? value : ''; draw(); return el;
}
export function setupScreen(app) {
  const o = app.lastOpts(); let data = app.data, step = 0; if (!data.races.includes(o.race)) o.race = data.races[0]; if (!data.race[o.race].heroes.includes(o.hero)) o.hero = data.race[o.race].heroes[0];
  const SCHRITTE = ['volk', 'held', ...(app.karten ? ['feld'] : []), 'schlacht'], NAMEN = { volk: T('Volk'), held: T('Held'), feld: T('Schlachtfeld'), schlacht: T('Schlacht') }, ende = SCHRITTE.length - 1;
  const el = h('div.bild.vor'), body = h('div'), head = h('div.kopfzeile', SCHRITTE.map((n, i) => h('button', { type: 'button', onclick: () => go(i) }, NAMEN[n])));
  const next = button(T('Weiter'), () => step < ende ? go(step + 1) : app.start(o), 'haupt'), back = button(T('Zurück'), () => step ? go(step - 1) : app.show('title')), fast = button(T('Sofort starten'), () => app.start(o));
  el.append(body, ...wasser(), head, h('div.fusszeile', back, h('div', { style: { display: 'flex', gap: '2rem' } }, fast, next)));
  function go(i) {
    step = i; const s = SCHRITTE[i]; [...head.children].forEach((b, j) => b.classList.toggle('an', j === i)); clear(body); next.textContent = i === ende ? T('In die Schlacht') : T('Weiter'); fast.style.display = i === ende ? 'none' : ''; back.textContent = i ? T('Zurück') : T('Hauptmenü');
    if (s === 'volk') body.append(raceColumns(data, o.race, (r, dbl) => { if (r !== o.race) { o.race = r; o.hero = data.race[r].heroes[0]; } if (dbl) go(i + 1); }));
    if (s === 'held') body.append(h('div.helden', { style: { backgroundImage: `url(${bildUrl(`art/volk_${o.race}.webp`)})`, backgroundColor: raceInfo(data, o.race).tint } }), heroPicker(data, o.race, o.hero, (id, dbl) => { o.hero = id; if (dbl) go(i + 1); }));
    if (s === 'feld') body.append(h('div.helden', { style: { backgroundImage: `url(${ASSET}art/titel.webp)` } }), fieldPicker(o.karte, (k, dbl) => { o.karte = k; if (dbl) go(i + 1); }));
    if (s === 'schlacht') body.append(h('div.helden', { style: { backgroundImage: `url(${ASSET}art/titel.webp)` } }), optionsPanel(data, o));
    app.sound?.('klick');
  }
  go(0); return { el, wahl: o, back: () => (step ? go(step - 1) : app.show('title')), go, voelkerNeu() { data = app.data; if (step === 0) go(0); } };
}
function optionsPanel(data, o) {
  const t1 = h('p'), t2 = h('p'), t3 = h('p'), t4 = h('p'), dreht = !FELDER.find(f => f.id === o.karte)?.offen;
  const say = () => {
    t1.textContent = o.teamSize === 1 ? T('Vier Heere, jeder gegen jeden. Übersichtlich.') : T`Vier Teams mit je ${o.teamSize} Spielern. ${o.teamSize === 3 ? T('Die ganz große Schlacht.') : T('Ein Verbündeter hilft dir.')}`;
    t2.textContent = { easy: T('Der Computer baut langsam aus und zieht sich selten zurück.'), normal: T('Der Computer spielt ordentlich und greift gemeinsam an.'), hard: T('Der Computer nutzt jede Fähigkeit und verschwendet kein Gold.') }[o.difficulty];
    t3.textContent = !dreht ? T('Auf diesem Schlachtfeld gibt es keine Drehbrücke.') : o.bridge ? T('Alle 3 Minuten dreht sich die Brücke und verbindet andere Wege.') : T('Die Brücke zeigt immer in die vier Ecken.');
    t4.textContent = T`Dein Heer startet ${[T('oben links'), T('oben rechts'), T('unten rechts'), T('unten links')][o.team]} und trägt ${TEAM_NAMES[o.team]}.`;
  }; say();
  const i = heroInfo(data, o.hero), farben = h('div.farben', TEAM_COLORS.map((c, k) => h('button' + (k === o.team ? '.an' : ''), { type: 'button', style: { background: `linear-gradient(160deg, ${c}, color-mix(in srgb, ${c} 55%, #000))` }, onclick() { o.team = k; [...farben.children].forEach((b, j) => b.classList.toggle('an', j === k)); say(); } }, TEAM_NAMES[k])));
  return h('div.optionen.tafel', h('div', { style: { gridColumn: '1/-1' } }, h('div.zusammen', img(PORTRAIT(o.hero), '', ICON('up_Hero')), h('div', h('h2', i.name), h('p.leise', `${i.title}, ${raceInfo(data, o.race).name}`)))),
    h('div', h('div.feld', h('h3', T('Teamgröße')), choice([[1, T('Allein')], [2, T('Zu zweit')], [3, T('Zu dritt')]], o.teamSize, v => { o.teamSize = v; say(); }), t1), h('div.feld', h('h3', T('Computergegner')), choice([['easy', T('Leicht')], ['normal', T('Mittel')], ['hard', T('Schwer')]], o.difficulty, v => { o.difficulty = v; say(); }), t2)),
    h('div', h('div.feld', h('h3', T('Drehbrücke')), choice([[true, T('Dreht sich')], [false, T('Bleibt stehen')]], dreht && o.bridge, v => { o.bridge = v; say(); }, !dreht), t3), h('div.feld', h('h3', T('Teamfarbe')), farben, t4)));
}
export function loadingScreen(app, o) {
  const f = h('i'), was = h('div.was'), tp = h('span'), mit = h('div.mitlader'), tipps = [...(store.get('gelernt', false) ? [] : TIPS_ANFANG), ...[...TIPS].sort(() => Math.random() - .5)]; let n = 0; tp.textContent = tipps[0];
  const el = h('div.bild.laden', h('div.kunst', { style: { backgroundImage: `${o?.race ? `url(${bildUrl(`art/laden_${o.race}.webp`)}), url(${bildUrl(`art/volk_${o.race}.webp`)}), ` : ''}url(${ASSET}art/titel.webp)` } }), h('div.schatten'), wasser(), h('div.ladetext', h('img.ladelogo', { src: ASSET + '../ui2/marke/logo-laden.webp', alt: GAME.name }), h('h2', T('Die Heere sammeln sich')), h('div.balken', { role: 'progressbar' }, f), was, mit, h('p.rat', h('b', T('Tipp: ')), tp)));
  const iv = setInterval(() => { tp.textContent = tipps[++n % tipps.length]; }, 6500);
  return { el, progress(v, label) { const x = Math.max(0, Math.min(1, v)); css(f, '--f', x.toFixed(3)); css(el, '--pegel', x.toFixed(2)); if (label != null) set(was, label); }, others(list) { set(mit, (list || []).map(p => `${p.name} ${p.ready ? T('ist bereit') : Math.round((p.progress || 0) * 100) + ' %'}`).join('     ')); }, dispose: () => clearInterval(iv) };
}
/** Tabelle aller Spieler, für Tab-Übersicht und Spielende */
export function statTable(sim, data, me) {
  const rows = []; let team = -1;
  for (const p of (Array.isArray(sim.players) ? sim.players : Object.values(sim.players)).filter(Boolean).sort((a, b) => a.slot - b.slot)) {
    const b = sim.barracks.find(x => x.slot === p.slot), u = sim.units.get(p.heroId);
    rows.push(h('tr' + (p.slot === me ? '.ich' : '') + (p.team !== team ? '.neu' : '') + (!b?.alive ? '.weg' : ''), { style: { '--c': TEAM_COLORS[p.team] } }, h('td', p.team !== team ? T('Team ') + TEAM_NAMES[p.team] : ''), h('td', img(p.hero ? PORTRAIT(p.hero) : ICON('up_Tier' + p.race), '', ICON('up_Hero')), p.h2 && img(PORTRAIT(p.h2.hero), '', ICON('up_Hero')), p.name + (p.slot === me && p.name !== T('Du') ? T(' (du)') : '')),
      h('td', p.hero ? u?.level ?? p.heroLevel ?? '–' : T('nur Heer')), h('td', num(p.kills || 0)), h('td', num(p.heroKills || 0)), h('td', num(p.deaths || 0)), h('td', num(p.goldEarned || 0)), h('td', p.tier ?? 0), h('td', b?.alive ? Math.round(b.hp / b.maxHp * 100) + ' %' : T('gefallen')))); team = p.team;
  }
  return h('table', h('thead', h('tr', ['', '', T('Heldenstufe'), T('Besiegte Truppen'), T('Besiegte Helden'), T('Eigene Tode'), T('Gold gesamt'), T('Kasernenstufe'), T('Kaserne')].map(t => h('th', t)))), h('tbody', rows));
}
export function historyChart(cv, hist) {
  const d = Math.min(2, devicePixelRatio || 1), W = cv.width = cv.clientWidth * d, H = cv.height = cv.clientHeight * d, c = cv.getContext('2d'); if (hist.length < 2 || !W) return;
  const m = Math.max(1, ...hist.flatMap(s => s.v)), T = hist[hist.length - 1].t || 1, fs = parseFloat(getComputedStyle(cv).fontSize) * .85 * d, L = fs * .4; c.font = `${fs}px "Alegreya Sans"`; c.lineJoin = 'round';
  c.strokeStyle = 'rgba(226,189,107,.18)'; c.lineWidth = d; c.fillStyle = '#a9a595';
  const step = T > 900 ? 300 : T > 300 ? 120 : 60; for (let t = step; t < T; t += step) { const x = L + t / T * (W - L); c.beginPath(); c.moveTo(x, 0); c.lineTo(x, H - fs * 1.2); c.stroke(); c.textAlign = 'center'; if (x < W - fs * 2) c.fillText(clock(t), x, H - fs * .2); }
  for (let k = 0; k < 4; k++) { c.strokeStyle = TEAM_COLORS[k]; c.lineWidth = 2.6 * d; c.beginPath(); hist.forEach((s, i) => { const x = L + s.t / T * (W - L), y = (H - fs * 1.4) * (1 - s.v[k] / m) + 2 * d; i ? c.lineTo(x, y) : c.moveTo(x, y); }); c.stroke(); }
}
export function endScreen(app, { sim, data, me, hist, title, text, won, again, watch }) {
  const cv = h('canvas.verlauf'), el = h('div.bild.ende' + (won ? '' : '.verloren'), h('div.endbild'), wasser(), h('h1', title), h('p', text), h('div.stand.tafel', statTable(sim, data, me), h('p.leise', { style: { marginTop: '1.6rem', fontSize: '1.8rem' } }, T`Verdientes Gold der Teams im Verlauf. Dauer: ${clock(sim.time)}`), cv),
    h('div.knoepfe', button(T('Hauptmenü'), () => app.leave()), watch && button(T('Weiter zuschauen'), watch), again && button(T('Noch einmal'), again, 'haupt')));
  requestAnimationFrame(() => historyChart(cv, hist)); return { el };
}
export function errorScreen(app, title, text) { return { el: h('div.bild.fehler', h('div', h('h2', title), h('p', text), button(T('Hauptmenü'), () => app.leave(), 'haupt'))) }; }
