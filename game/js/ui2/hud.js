import { T } from '../texte/index.js';
// Spielansicht der neuen Oberfläche: Runenring, Karte, Altar, Kasse. Alles Weitere erscheint erst beim Zeigen mit der Maus.
import { h, set, cls, css, attr, clear, clock, num, dec, svg } from '../ui/dom.js';
import { tip, hideTip, refreshTip } from '../ui/widgets.js';
import { unitName, heroName, skill, ware, heroText, raceOf } from './texte.js';
import { DENIED, FLUTTEXT, BUFFS, STREAK } from '../ui/texts.js';
import { TEAM_COLORS, TEAM_NAMES } from '../shared/map.js';
import { hiddenFrom } from '../ui/sicht.js';
import { createMap } from './karte.js';
import { table } from './tabelle.js';
import { A, arc, s, face, faceUrl, icon, skillIcon } from './teile.js';
const KEYS = ['Q', 'W', 'E', 'R'], SHOP = ['Tier', 'Weapon', 'Armor', 'Racial', 'HeroItem'], CORNER = [270, 0, 90, 180]; // Team 0 links oben, 1 rechts oben, 2 rechts unten, 3 links unten
const gold4 = v => (v < 10000 ? String(Math.floor(v)) : num(Math.floor(v))); // vierstellig ohne Punkt, wie in der Vorlage
export function createHud(app, { sim, data, me, session, view }) {
  const P = () => sim.players[me], hero = () => { const p = P(); return p?.heroAlive ? sim.units.get(p.heroId) : null; }, home = () => sim.barracks.find(b => b.slot === me);
  const myTeam = P().team, race = P().race, heroId = P().hero, hist = [], el = h('div.hud'); let input = null;
  // ---------- Runenring
  const glow = s('g', { filter: 'url(#rg)' }), dim = s('g'), gold = s('g'), needle = s('path', { fill: '#9fdcff' }), core = s('circle', { cx: 92, cy: 92, r: 48, fill: 'url(#rm)' }), stops = [s('stop', { offset: .35, 'stop-opacity': 0 }), s('stop', { offset: 1, 'stop-opacity': .6 })];
  const defs = s('defs', {}, s('filter', { id: 'rg', x: '-20%', y: '-20%', width: '140%', height: '140%' }, s('feGaussianBlur', { stdDeviation: 2.2, result: 'b' }), s('feMerge', {}, s('feMergeNode', { in: 'b' }), s('feMergeNode', { in: 'SourceGraphic' }))), s('radialGradient', { id: 'rm' }, ...stops));
  const parts = []; for (let t = 0; t < 4; t++) { const bs = sim.barracks.filter(b => b.team === t).sort((a, b) => a.slot - b.slot), W = 72 / bs.length; bs.forEach((b, i) => {
    const a = CORNER[t] + 9 + i * W + 1.6, z = a + W - 3.2, q = { b, a, z, dim: s('path', { d: arc(66, 77.5, a, z), fill: TEAM_COLORS[t], opacity: .28 }), full: s('path', { fill: TEAM_COLORS[t] }), gold: s('path', { d: arc(65, 78.5, a - .7, z + .7), fill: 'none', stroke: '#f0cf8a', 'stroke-width': 2.2 }) };
    dim.append(q.dim); glow.append(q.full); gold.append(q.gold); parts.push(q); }); }
  glow.append(needle); const time = h('div.zeit', '0:00'), ring = h('button.teil.ring.fest', { type: 'button', 'aria-label': 'Übersicht aller Spieler', onclick: () => overview(!board) }, s('svg', { viewBox: '0 0 184 184', 'aria-hidden': 'true' }, defs, core, dim, gold, glow), time);
  tip(ring, () => { const B = sim.bridge, c = sim.center?.team ?? -1; return [h('h4', 'Kasernen'), h('div.staende', [0, 1, 2, 3].map(t => h('div', h('i', { style: { background: TEAM_COLORS[t] } }), h('span', TEAM_NAMES[t]), h('b', parts.filter(q => q.b.team === t).map(q => (q.b.alive ? Math.ceil(q.b.hp / q.b.maxHp * 100) + ' %' : 'gefallen')).join(', '))))),
    h('p', c < 0 ? 'Die Mitte ist frei.' : c === myTeam ? 'Dein Team hält die Mitte.' : `Team ${TEAM_NAMES[c]} hält die Mitte.`), sim.burning ? h('p', 'Die Kasernen brennen.') : sim.time < (data.match.barracksInvulnerableUntil || 0) && h('p', `Kasernen sind bis ${clock(data.match.barracksInvulnerableUntil)} unverwundbar.`),
    h('div.k', B && B.enabled !== false && h('span', B.state === 'turn' ? 'Die Brücke dreht sich' : `Brücke dreht in ${clock(B.nextAt - sim.time)}`), h('span', 'Tab: Übersicht'))]; }, 'unten');
  // ---------- Karte
  const mm = h('canvas'), mapBox = h('div.karte.fest', mm, h('div.teil.rand'));
  const mini = createMap(mm, { onMove: (x, z) => view.cam.focus(x, z), onOrder: (x, z, m) => input?.orderGround(x, z, m), onPing: (x, z) => { ping(x, z); input?.setMode(null); }, mode: () => input?.mode });
  // ---------- Altar
  const lp = bar('leben', true), mp = bar('mana', false), level = h('span', '1'), left = h('b.frist'), pic = face(heroId, true, 'portrait');
  const portrait = h('button.bildnis.fest', { type: 'button', 'aria-label': heroName(data, heroId), onclick: () => { const p = P(); if (!p.heroAlive && p.costs?.Hero != null) buy(4); else input?.selectHero(); } }, pic, left);
  const stage = h('div.stufe.fest', level), info = heroText(data, heroId);
  tip(portrait, () => { const u = hero(), b = u ? buffs(u) : []; return [h('h4', info.name), h('p', u ? info.text : 'Dein Held ist gefallen und kehrt von selbst zurück.'), b.length > 0 && h('p.gold', b.join(', ')), h('div.k', u ? [h('span', 'Taste F1'), h('span', 'zweimal: hinspringen')] : P().costs?.Hero != null && h('span', `Sofort zurück: ${num(P().costs.Hero)} Gold, Taste 5`))]; });
  tip(stage, () => { const u = hero(); return u ? [h('h4', 'Heldenstufe ' + u.level), h('p', u.xpNext ? `${num(u.xp)} von ${num(u.xpNext)} Erfahrung bis zur nächsten Stufe` : 'Höchste Stufe erreicht')] : null; });
  tip(lp.el, () => { const u = hero(); return u && [h('h4', 'Leben und Mana'), h('p', `${num(Math.ceil(u.hp))} von ${num(u.maxHp)} Leben`), h('p', `${num(Math.floor(u.mana))} von ${num(u.maxMana)} Mana`)]; }); tip(mp.el, () => lp.el && hero() && [h('h4', 'Mana'), h('p', `${num(Math.floor(hero().mana))} von ${num(hero().maxMana)}`)]);
  const slots = KEYS.map((k, i) => {
    const a = skill(data, heroId, k, 1), wait = h('span.dreh'), rest = h('span.rest'), key = h('span.taste', k), b = h('button.platz.fest' + (a?.passive ? '.passiv' : '') + (k === 'R' ? '.ultimativ' : ''), { type: 'button', 'aria-label': a?.name || k, style: { left: [5.8, 14, 38.8, 47][i] + 'rem' }, onclick: () => input?.castKey(k, true) }, skillIcon(heroId, k), wait, rest, a?.passive ? null : key); Object.assign(b, { k, a, wait, rest, key });
    tip(b, () => { const u = hero(), l = u?.abilityLevel?.[k] ?? 0, d = skill(data, heroId, k, l || 1); if (!d) return null; return [h('h4', d.name, l > 0 && h('span', 'Stufe ' + l)), h('p', d.text), h('div.k', !l ? h('span', k === 'R' ? 'Ab Heldenstufe 6' : 'Noch nicht gelernt') : d.passive ? h('span', 'Wirkt immer') : [h('span', `${u?.manaCost?.[k] ?? d.mana} Mana`), h('span', `alle ${dec(u?.cdMax?.[k] || d.cooldown)} Sekunden`)])]; }); return b;
  });
  const altar = h('div.teil.altar.fest', portrait, stage, slots, lp.el, mp.el);
  function bar(c, text) { const f = h('i'), t = text && h('b'), e = h('div.balken.' + c + '.fest', f, t); return { el: e, set(v, m) { const x = m > 0 ? Math.max(0, Math.min(1, v / m)) : 0; css(f, 'width', (x * 100).toFixed(1) + '%'); if (t) set(t, m > 0 ? `${Math.ceil(v)} / ${Math.round(m)}` : ''); cls(e, 'wenig', m > 0 && x < .3); } }; }
  // ---------- Kasse
  const coin = h('span'), men = h('span'), buys = SHOP.map((what, i) => {
    const p = h('span.preis'), l = h('span.lvl'), ic = what === 'Racial' ? raceOf(data, race).buy : { Tier: 'Stufe', Weapon: 'Waffen', Armor: 'Ruestung', HeroItem: 'Gegenstand' }[what], im = h('img', { src: icon('KAUF_' + ic), alt: '', draggable: false }), save = s('circle', { cx: 29, cy: 29, r: 26, fill: 'none', stroke: '#e0b765', 'stroke-width': 3, pathLength: 100, 'stroke-dasharray': '0 200', transform: 'rotate(-90 29 29)' });
    const b = h('button.kauf.fest', { type: 'button', style: { left: 3.1 + 6.2 * i + 'rem' }, onclick: () => buy(i) }, im, h('span.rand'), s('svg', { viewBox: '0 0 58 58' }, save), l, p); Object.assign(b, { what, now: what, p, l, im, src0: im.src, save });
    tip(b, () => { const w = ware(data, P(), b.now), miss = Math.ceil((w.price ?? 0) - P().gold); return [h('h4', w.name), h('p', w.price == null && !w.full ? 'Ohne Kaserne geht das nicht mehr.' : w.text), h('div.k', w.price != null ? h('span', num(w.price) + ' Gold') : w.full && h('span', 'Voll ausgebaut'), w.price != null && miss > 0 ? h('span.schlecht', `Es fehlen ${num(miss)}`) : h('span', 'Taste ' + (i + 1)))]; }); return b;
  });
  const goldBox = h('div.gold.fest', h('img', { src: A + 'teile/goldmuenze.webp', alt: '' }), coin), menBox = h('button.truppen.fest', { type: 'button', 'aria-label': 'Alle Truppen wählen', onclick: () => input?.selectAll() }, h('img', { src: A + 'teile/helm.webp', alt: '' }), men);
  tip(goldBox, () => [h('h4', 'Gold'), h('p', 'Kommt von selbst, durch besiegte Gegner und durch die Mitte.')]); tip(menBox, () => [h('h4', 'Truppen'), h('p', 'Neue Soldaten kommen von allein, bis dein Heer voll ist.'), h('div.k', h('span', 'Klick oder F2: alle wählen'))]);
  const till = h('div.teil.kasse.fest', menBox, goldBox, buys);
  function buy(i) { if (!document.documentElement.matches(':has(.kauf:focus-visible)')) buys[i].blur(); const b = buys[i], r = ware(data, P(), b.now); if (r.price == null) return no(r.full ? DENIED.max : DENIED.barracks); if (P().gold < r.price) return no(`Es fehlen ${num(Math.ceil(r.price - P().gold))} Gold`); session.submit({ t: 'buy', item: b.now }); flash(b, 'gekauft'); }
  const flash = (e, c) => { e.classList.remove(c); void e.offsetWidth; e.classList.add(c); }, no = t => { app.sound?.('nein'); toast(t); };
  // ---------- Meldungen: nie mehr als eine
  const nT = h('h2'), nP = h('p'), news = h('div.meldung', { 'aria-live': 'polite' }, nT, nP), call = h('div.zuruf', { role: 'status' }), chosen = h('div.auswahl'), talk = h('div.funk'), edge = h('div.alarmrand'), hold = h('div.warten.tafel'); hold.style.display = 'none';
  const menu = tip(h('button.menueknopf.fest', { type: 'button', 'aria-label': 'Menü', onclick: () => app.pauseMenu() }, svg('menue')), () => [h('h4', 'Menü', h('span', 'Esc'))], 'unten');
  el.append(h('div.grund'), edge, ring, news, mapBox, talk, h('div.ueber', chosen, call), altar, till, menu, hold);
  let ct = 0; function toast(t) { set(call, t); call.classList.add('an'); clearTimeout(ct); ct = setTimeout(() => call.classList.remove('an'), 1800); }
  function feed(_, text, __, who, color) { const m = h('p', who && h('b', { style: { color } }, who + ': '), text); talk.append(m); while (talk.children.length > 4) talk.firstChild.remove(); setTimeout(() => m.classList.add('weg'), 7500); setTimeout(() => m.remove(), 8200); }
  let shown = null, nextUp = null, nt = 0;
  function announce(t, sub = '', { bad = false, prio = 1 } = {}) { const n = { t, sub, bad, prio }; if (!shown) return say(n); const age = performance.now() - shown.at; if (prio > shown.prio || age > 2600) return say(n); if (!nextUp || prio >= nextUp.prio) nextUp = n; if (prio > 0) { clearTimeout(nt); nt = setTimeout(done, 2600 - age); } }
  function say(n) { shown = n; n.at = performance.now(); set(nT, n.t); set(nP, n.sub); news.className = 'meldung an' + (n.bad ? ' schlecht' : ''); clearTimeout(nt); nt = setTimeout(done, 6000); }
  function done() { shown = null; const n = nextUp; nextUp = null; if (n) say(n); else news.classList.remove('an'); }
  function alarm() { edge.classList.add('an'); setTimeout(() => edge.classList.remove('an'), 250); }
  let lastSpot = null; const spot = (x, z) => { if (Number.isFinite(x)) lastSpot = { x, z }; };
  function ping(x, z, c) { mini.ping(x, z, c); view.orderMarker?.(x, z, 'cast'); spot(x, z); app.sound?.('ping', x, z); }
  let board = null, boardAt = 0; function overview(on) { if (!on) { board?.remove(); board = null; return; } const n = h('div.uebersicht.tafel', table(sim, data, me)); board ? board.replaceWith(n) : el.append(n); board = n; }
  // ---------- Ereignisse
  const near = {}, once = (k, t) => { if (sim.time < (near[k] ?? -1e9) + t) return false; near[k] = sim.time; return true; };
  function events(list) {
    for (const e of list) {
      const k = e.type;
      if (k === 'death' && e.kind === 'hero' && e.slot === me && !e.clone) { const u = e.killer != null && typeof e.killer !== 'object' ? sim.units.get(e.killer) : null, kp = typeof e.killer === 'object' ? e.killer : u && sim.players[u.slot]; announce('Dein Held ist gefallen', kp?.name ? `Besiegt von ${kp.name}` : '', { bad: true, prio: 2 }); spot(e.x, e.z); }
      else if (k === 'firstBlood') { const p = sim.players[e.slot]; if (p) announce('Erstes Blut', e.slot === me ? 'Du schlägst als Erster zu' : `${p.name} schlägt als Erster zu`, { prio: 1 }); }
      else if (k === 'streak') { const p = sim.players[e.slot]; if (p && (e.slot === me ? e.count >= 2 : e.count >= 3)) announce(STREAK[Math.min(7, e.count)], e.slot === me ? `Du hast ${e.count} Helden in Folge besiegt` : `${p.name}: ${e.count} Helden in Folge`, { bad: p.team !== myTeam }); }
      else if (k === 'glocke') { if (e.state === 'laeuten') announce(T('Die Mitternachtsglocke schlägt'), T('Wer beim zwölften Schlag die meisten in der Mitte hat, bekommt die Toten'), { prio: 4 }); else if (e.state === 'blick') announce(e.team === myTeam ? T('Die Gefallenen kämpfen für euch') : T`Die Toten stehen für Team ${TEAM_NAMES[e.team]} auf`, '', { bad: e.team !== myTeam, prio: 4 }); else if (e.state === 'zu') announce(T('Der König schläft weiter'), T('Keiner war stärker in der Mitte'), { prio: 3 }); }
      else if (k === 'kiefer') { if (e.state === 'heulen') announce(T('Der Schädel heult'), T('Gleich schließen die Zähne die Mitte ein. Beute im Maul zählt doppelt'), { prio: 4 }); else if (e.state === 'zu') announce(T('Das Maul ist zu'), T('Niemand kommt hinein oder heraus'), { prio: 4 }); else if (e.state === 'auf' && e.team >= 0) announce(e.team === myTeam ? T('Eure Meute geht auf die Jagd') : T`Team ${TEAM_NAMES[e.team]} geht auf die Jagd`, T('Mehr Schaden und Tempo für 25 Sekunden'), { prio: 3 }); }
      else if (k === 'schwinge') { if (e.state === 'ruf') announce(T('Der Stahlfalke ruft'), T('Gleich breitet er die Schwingen über den Abgrund'), { prio: 4 }); else if (e.state === 'auf') announce(T('Die Schwingen sind offen'), T('Im Westen und Osten trägt euch der Wind hinüber'), { prio: 4 }); else if (e.state === 'rasseln') announce(T('Runter von den Federn!'), T('Wer stehen bleibt, wird abgeworfen'), { bad: true, prio: 4 }); }
      else if (k === 'nacht') { if (e.state === 'warn') announce(T('Der Hirsch schließt die Augen'), T('Gleich wird es Nacht'), { bad: true, prio: 4 }); else if (e.state === 'nacht') announce(T('Es ist Nacht'), T('Ihr seht nur, was nah ist. Im Mondlicht sieht euch jeder'), { bad: true, prio: 4 }); }
      else if (k === 'ochse') { if (e.state === 'warn') announce(T('Der Berg strauchelt'), e.ecke === myTeam ? T('Gleich rutscht alles in eure Ecke') : T('Gleich rutschen alle in Pfeilrichtung'), { bad: e.ecke === myTeam, prio: 4 }); else if (e.state === 'kippt') announce(T('Der Boden kippt'), T('Bergauf kommt ihr nur langsam voran'), { bad: e.ecke === myTeam, prio: 4 }); }
      else if (k === 'strom') { if (e.state === 'warn') announce(T('Der Krebs greift nach der Mauer'), T('Runter von der leuchtenden Bahn'), { bad: true, prio: 4 }); else if (e.state === 'bruch') announce(T('Die Mauer bricht'), T('Der Strom teilt das Feld'), { bad: true, prio: 4 }); }
      else if (k === 'hammer') { if (e.state === 'warn') announce(T('Der Hammer fällt'), T('Raus aus dem Schatten'), { bad: true, prio: 4 }); else if (e.state === 'glut') announce(T('Das Sterneisen glüht'), T('Haltet die Mitte und nehmt es euch'), { prio: 3 }); else if (e.state === 'sterneisen') announce(e.team === myTeam ? T('Eure Waffen glühen') : T`Team ${TEAM_NAMES[e.team]} holt das Sterneisen`, '', { bad: e.team !== myTeam, prio: 3 }); }
      else if (k === 'bridge') { if (e.state === 'warn') announce('Die Brücke dreht sich', `In ${data.match.bridge?.warning ?? 10} Sekunden wechseln die Wege`); }
      else if (k === 'barracksHit') { const b = sim.barracks.find(x => x.id === e.id); if (b?.team === myTeam) { spot(b.x, b.z); const q = parts.find(x => x.b === b); if (q) { q.full.classList.add('alarm'); clearTimeout(q.t); q.t = setTimeout(() => q.full.classList.remove('alarm'), 2600); } if (once('b' + b.id, 14)) { mini.ping(b.x, b.z, '#ff5a40'); if (b.slot === me) { alarm(); app.sound?.('alarm', b.x, b.z); announce('Deine Kaserne wird angegriffen', 'Leertaste: hinspringen', { bad: true, prio: 2 }); } } } }
      else if (k === 'barracksDown') { const by = sim.players[e.by]; spot(e.x, e.z); mini.ping(e.x, e.z, TEAM_COLORS[e.team]); announce(e.slot === me ? 'Deine Kaserne ist gefallen' : 'Eine Kaserne ist gefallen', e.slot === me ? 'Dein Held kämpft weiter' : `Team ${TEAM_NAMES[e.team]}${by ? ', zerstört von ' + by.name : ''}`, { bad: e.team === myTeam, prio: 3 }); }
      else if (k === 'teamOut') announce(`Team ${TEAM_NAMES[e.team]} ist ausgeschieden`, '', { bad: e.team === myTeam, prio: 4 });
      else if (k === 'center') { if (e.team === myTeam && once('c', 40)) announce('Die Mitte gehört euch', `+${dec(data.match.centerHoldBonusGoldPerSecond)} Gold pro Sekunde`); }
      else if (k === 'flut') { const t = FLUTTEXT[e.phase]; if (t) announce(t[0], t[1], { prio: 4 }); }
      else if (k === 'finalPhase') announce('Die letzte Schlacht', 'Kasernen heilen nicht mehr', { prio: 3 });
      else if (k === 'burn') announce('Die Kasernen brennen', data.match.burnSparesCenter ? 'Haltet die Mitte, dann bleiben eure verschont' : 'Jetzt entscheidet der letzte Angriff', { bad: true, prio: 4 });
      else if (k === 'levelup') { const u = sim.units.get(e.id); if (u?.slot === me && u.kind === 'hero') { flash(stage, 'steigt'); refreshTip(); } }
      else if (k === 'respawn') { const u = sim.units.get(e.id); if (u?.slot === me && sim.time > 5) { toast('Dein Held ist zurück'); spot(u.x, u.z); } }
      else if (k === 'upgrade' && e.slot === me) refreshTip();
      else if (k === 'denied' && e.slot === me) no(DENIED[e.reason] || 'Das geht gerade nicht');
      else if (k === 'ping') ping(e.x, e.z);
    }
  }
  // ---------- laufende Anzeige
  let last = 0, lastHist = -9, sel = '', busy = {}; const seen = new Set();
  function update(now, evs) {
    if (evs.length) events(evs); const u = hero(), p = P(); if (!p) return;
    for (const b of slots) { const cd = u?.cd?.[b.k] || 0, m = u?.cdMax?.[b.k] || b.a?.cooldown || 1; css(b.wait, '--p', cd > 0 ? (100 * (1 - Math.min(1, cd / m))).toFixed(1) : '100'); set(b.rest, cd > 0 ? Math.ceil(cd) : ''); cls(b, 'wartet', cd > 0); if (busy[b.k] && cd <= 0 && u) flash(b, 'bereit'); busy[b.k] = cd > 0; cls(b, 'zielt', input?.aiming === b.k); }
    if (now - last < 90) return; last = now;
    // Ring
    set(time, clock(sim.time)); const c = sim.center?.team ?? -1, B = sim.bridge; for (const q of stops) attr(q, 'stop-color', c >= 0 ? TEAM_COLORS[c] : '#6b7480'); attr(core, 'opacity', c >= 0 ? 1 : .35);
    for (const q of parts) { const f = q.b.alive ? Math.max(.08, Math.round(q.b.hp / q.b.maxHp * 40) / 40) : 0; attr(q.full, 'd', f ? arc(66, 66 + 11.5 * f, q.a, q.z) : ''); attr(q.dim, 'visibility', f ? null : 'hidden'); attr(q.gold, 'visibility', q.b.alive && q.b.invulnerable ? null : 'hidden'); }
    const I = data.match.bridge?.interval || 180, on = B && B.enabled !== false, f = !on ? 0 : B.state === 'turn' ? 1 : Math.max(0, Math.min(1, 1 - (B.nextAt - sim.time) / I)); attr(needle, 'd', on && f > .004 ? arc(54.8, 58.2, 2, 2 + 356 * Math.round(f * 180) / 180) : ''); cls(ring, 'warnt', on && B.state !== 'idle'); cls(ring, 'brennt', sim.burning);
    // Altar
    cls(altar, 'tot', !u); if (u) { lp.set(u.hp, u.maxHp); mp.set(u.mana, u.maxMana); set(level, u.level); set(left, ''); } else { lp.set(0, 0); mp.set(0, 0); set(left, p.heroRespawnAt ? Math.max(0, Math.ceil(p.heroRespawnAt - sim.time)) : ''); }
    for (const b of slots) { const l = u?.abilityLevel?.[b.k] ?? 0, m = u?.manaCost?.[b.k] ?? b.a?.mana ?? 0; cls(b, 'fern', !l); cls(b, 'ohnemana', !!l && !b.a?.passive && u.mana < m); }
    // Kasse
    set(coin, gold4(p.gold)); set(men, `${p.unitCount} / ${p.unitCap}`);
    for (const b of buys) { b.now = b.what === 'HeroItem' && p.costs?.Hero != null ? 'Hero' : b.what; const r = ware(data, p, b.now), ok = r.price != null && p.gold >= r.price, src = b.now === 'Hero' ? faceUrl(heroId) : b.src0; if (b._src !== src) { b._src = src; b.im.src = src; } set(b.p, r.price != null ? gold4(r.price) : r.full ? 'voll' : '–'); set(b.l, r.level); cls(b, 'null', b.now === 'Hero'); cls(b, 'zu-teuer', !ok && !r.full); cls(b, 'voll', r.full); attr(b.save, 'stroke-dasharray', (r.price && !ok ? Math.round(100 * Math.min(1, p.gold / r.price)) : 0) + ' 200'); attr(b, 'aria-label', `${r.name}${r.price != null ? ', ' + num(r.price) + ' Gold' : ''}, Taste ${SHOP.indexOf(b.what) + 1}`); }
    selection(); mini.draw(sim, me, app.view4);
    if (sim.time - lastHist >= 5) { lastHist = sim.time; const v = [0, 0, 0, 0]; for (const q of sim.players) if (q) v[q.team] += q.goldEarned || 0; hist.push({ t: sim.time, v }); }
    if (board && now - boardAt > 900) { boardAt = now; overview(true); } net();
  }
  const buffs = u => [...new Set((u.buffs || []).map(b => b.id))].map(i => BUFFS[i]).filter(Boolean);
  function selection() {
    const by = new Map(); let foe = null; for (const i of input?.selection || []) { const u = sim.units.get(i); if (!u) continue; if (u.slot !== me) foe = u; else by.set(u.type, (by.get(u.type) || 0) + 1); }
    let ins = input?.inspect != null ? sim.units.get(input.inspect) || sim.barracks.find(b => b.id === input.inspect) : foe; if (hiddenFrom(ins, myTeam)) ins = null;
    const k = ins ? 'x' + ins.id + '|' + Math.ceil(ins.hp / 5) + '|' + !!input?.rally : [...by].map(q => q.join()).join() + !!input?.rally; if (k === sel) return; sel = k; clear(chosen);
    if (input?.rally) return void chosen.append(h('span', 'Rechtsklick setzt den Sammelpunkt deiner Kaserne'));
    if (ins) return void chosen.append(h('span', h('b', { style: { color: `color-mix(in srgb, ${TEAM_COLORS[ins.team]} 60%, #fff)` } }, sim.players[ins.slot]?.name || ''), ins.type ? unitName(data, ins.type) : `Kaserne, Stufe ${ins.tier}`), h('span.gold', `${Math.ceil(ins.hp)} / ${Math.round(ins.maxHp)}`));
    if (by.size === 1 && by.has(heroId)) return; for (const [t, n] of by) if (t !== heroId) chosen.append(h('button.fest', { type: 'button', onclick: e => input.filterType(t, e.shiftKey) }, h('b.gold', n + ' ×'), unitName(data, t)));
  }
  function net() {
    const q = session.status; if (!q || !session.online) return; const w = q.waitingFor?.length || !q.connected; hold.style.display = w ? '' : 'none'; if (w) { const t = q.connected ? q.waitingText : 'Verbindung unterbrochen'; if (hold._t !== t + q.dropIn) { hold._t = t + q.dropIn; clear(hold).append(h('h2', t), q.dropIn != null ? h('p', `In ${Math.ceil(q.dropIn)} Sekunden übernimmt der Computer.`) : ''); } }
    for (const n of q.notices || []) if (!seen.has('n' + n.id)) { seen.add('n' + n.id); feed('', n.text); } for (const c of q.chat || []) if (!seen.has('c' + c.id)) { seen.add('c' + c.id); feed('', c.text, '', c.name, `color-mix(in srgb, ${TEAM_COLORS[Math.floor((c.slot || 0) / 3)]} 60%, #fff)`); }
  }
  function chat() { if (!session.online || el.querySelector('.plaudern')) return; const i = h('input.eingabe.plaudern.fest', { maxLength: 120, placeholder: 'Nachricht an alle, Eingabetaste sendet', 'aria-label': 'Nachricht an alle', onkeydown(e) { e.stopPropagation(); if (e.key === 'Enter') { if (this.value.trim()) session.chat(this.value.trim()); this.blur(); } if (e.key === 'Escape') this.blur(); }, onblur() { setTimeout(() => this.remove(), 0); } }); el.append(i); i.focus(); }
  return { el, update, toast, announce, feed, buy, ping, overview, chat, hist, get lastSpot() { return lastSpot; }, get overviewOpen() { return !!board; }, bind(i) { input = i; }, dispose() { hideTip(); clearTimeout(nt); clearTimeout(ct); el.remove(); } };
}
