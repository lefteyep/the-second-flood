// Online: Liste offener Spiele, Raum mit Plätzen, Chat. Logik liegt in ../net/lobby.js (siehe docs/NET.md).
import { T } from '../texte/index.js';
import { versionOf } from '../net/util.js';
import { h, clear, store, set } from './dom.js';
import { button, choice, modal, wasser } from './widgets.js';
import { raceInfo, heroName, LEVELS } from './texts.js';
import { TEAM_COLORS, TEAM_NAMES } from '../shared/map.js';
export function lobbyScreen(app) {
  const el = h('div.bild.vor'), head = h('div.kopfzeile', h('span.an', T('Online spielen'))), body = h('div'), foot = h('div'), data = app.data; let lobby = null, off = [], dead = false, sig = '', started = false;
  const back = button(T('Hauptmenü'), () => leave()); el.append(h('div.helden', { style: { backgroundImage: `url(${new URL('../../assets/ui/art/titel.webp', import.meta.url)})` } }), body, ...wasser(), head, h('div.fusszeile', back, foot));
  body.append(h('div.lobby', { style: { display: 'grid', gridTemplateColumns: '1fr', placeItems: 'center' } }, h('p.leer', T('Verbindung wird aufgebaut …'))));
  const none = text => { clear(foot); clear(body).append(h('div.lobby', { style: { gridTemplateColumns: 'minmax(0,80rem)', justifyContent: 'center', alignContent: 'center' } }, h('div.tafel', { style: { padding: '5rem', textAlign: 'center', display: 'block' } }, h('h3', T('Online geht es hier gerade nicht')), h('p', text), h('p', { style: { marginTop: '3rem' } }, button(T('Gegen den Computer spielen'), () => app.show('setup'), 'haupt'))))); };
  (async () => {
    try {
      const [{ connectNet }, { Lobby }] = await Promise.all([import('../net/transport.js'), import('../net/lobby.js')]); const tr = await connectNet(); if (dead) return;
      if (!tr) return none(T('Online-Spiel ist hier nicht verfügbar. Gegen den Computer geht immer.'));
      const catalog = Object.fromEntries(data.races.map(r => [r, data.race[r].heroes])); lobby = new Lobby({ transport: tr, version: versionOf(data, app.version), catalog, nickname: store.get('name', '') || T('Spieler ') + (10 + Math.floor(Math.random() * 90)) });
      app.lobby = lobby; off.push(lobby.onChange(draw), lobby.onStart(m => { started = true; app.startOnline(m, lobby); })); draw(lobby.state);
    } catch (e) { console.warn('Netz', e); if (!dead) none(T('Die Verbindung kam nicht zustande. Versuche es später noch einmal.')); }
  })();
  function leave() { if (lobby?.state.room) { lobby.leave(); return; } app.show('title'); }
  const err = h('div.meldung');
  function draw(s) { if (dead || !s) return; set(err, s.error && Date.now() - (s.error.at || 0) < 9000 ? s.error.text : ''); s.room ? room(s) : list(s); }
  function list(s) {
    back.textContent = T('Hauptmenü'); const k = 'L' + JSON.stringify([s.games, s.connected]); if (k === sig) return; const fresh = sig[0] !== 'L'; sig = k;
    if (fresh) {
      const name = h('input.eingabe', { value: s.nickname || '', maxLength: 16, 'aria-label': T('Dein Name'), onchange() { const v = this.value.trim(); if (v) { lobby.setNickname(v); store.set('name', v); } } }), code = h('input.eingabe', { placeholder: T('z. B. K7MPQ'), maxLength: 8, 'aria-label': T('Code'), onkeydown(e) { if (e.key === 'Enter') lobby.join(this.value.trim()); } });
      const o = { teamSize: 2, bridge: true, ai: 'normal' };
      clear(body).append(h('div.lobby', h('div.tafel', h('h3', T('Offene Spiele')), h('div.liste')), h('div.tafel', { style: { gap: '1.2rem' } }, h('h3', { style: { margin: 0 } }, T('Dein Name')), name, h('h3', { style: { margin: '1.6rem 0 0' } }, T('Mit Code beitreten')), h('div', { style: { display: 'flex', gap: '1.2rem' } }, code, button(T('Beitreten'), () => lobby.join(code.value.trim()), 'klein')),
        h('h3', { style: { margin: '1.6rem 0 0' } }, T('Neues Spiel')), choice([[1, T('Allein')], [2, T('Zu zweit')], [3, T('Zu dritt')]], o.teamSize, v => { o.teamSize = v; }), choice([['none', T('Ohne Computer')], ['easy', T('Leicht')], ['normal', T('Mittel')], ['hard', T('Schwer')]], o.ai, v => { o.ai = v; }), choice([[true, T('Brücke dreht')], [false, T('Brücke steht')]], o.bridge, v => { o.bridge = v; }), button(T('Spiel eröffnen'), () => lobby.create(o), 'haupt'), err)));
      clear(foot);
    }
    const l = body.querySelector('.liste'); clear(l); if (!s.games.length) l.append(h('p.leer', T('Gerade ist kein Spiel offen. Eröffne eins und schick den Code an deine Freunde.')));
    for (const g of s.games) l.append(h('div.raum', h('b.gold', g.code), h('span', T('Spiel von ') + g.host), h('span', g.teamSize === 1 ? T('jeder allein') : g.teamSize + T(' je Team')), h('span', T`${g.players} von ${g.max}`), button(g.running ? T('Läuft') : T('Beitreten'), () => lobby.join(g.code), 'klein', { disabled: !g.joinable })));
  }
  function room(s) {
    const r = s.room; back.textContent = T('Raum verlassen'); const k = 'R' + JSON.stringify([r, s.connected]); if (k === sig) return; const fresh = sig[0] !== 'R', typing = body.querySelector('.tippen'), draft = typing?.value || '', focus = document.activeElement === typing; if (document.activeElement?.tagName === 'SELECT') return; sig = k; void fresh;
    const list = h('div.liste'), me = r.me || {}; let team = -1; const sel = (opts, v, on, dis) => { const e = h('select', { disabled: dis, onchange() { this.blur(); on(this.value); } }, opts.map(([a, t]) => h('option', { value: a }, t))); e.value = v ?? opts[0][0]; return e; };
    for (const p of r.slots) {
      if (p.team !== team) { team = p.team; list.append(h('div.teamkopf', { style: { '--c': TEAM_COLORS[team] } }, h('i'), T('Team ') + TEAM_NAMES[team])); }
      const mine = p.isMe && (r.isHost || !p.ready) && r.phase === 'open';
      list.append(h('div.platz' + (p.isMe ? '.ich' : ''),
        p.kind === 'human' ? h('span', p.name, p.isHost ? h('small.gold', T('  Gastgeber')) : r.isHost && !p.isMe ? h('small' + (p.ready ? '.gold' : '.leise'), p.ready ? T('  bereit') : T('  wählt noch')) : '', p.away ? h('small.schlecht', T('  weg')) : '') : r.isHost ? sel([['none', T('Frei')], ['easy', T('Computer, leicht')], ['normal', T('Computer, mittel')], ['hard', T('Computer, schwer')]], p.kind === 'ai' ? p.ai : 'none', v => lobby.setSlotAI(p.slot, v)) : h('span.leise', p.kind === 'ai' ? T('Computer, ') + (LEVELS[p.ai] || '').toLowerCase() : T('Frei')),
        mine && me.volkFrei !== false ? sel(data.races.map(x => [x, raceInfo(data, x).name]), p.race, v => lobby.setRace(v)) : h('span', p.race ? raceInfo(data, p.race).name : ''), mine ? sel(data.race[p.race].heroes.map(x => [x, heroName(data, x)]), p.hero, v => lobby.setHero(v)) : h('span', p.hero ? heroName(data, p.hero) : ''),
        p.kind === 'human' ? (r.isHost && !p.isMe ? h('button.textknopf', { type: 'button', onclick: () => lobby.kick(p.slot) }, T('Entfernen')) : h('span' + (p.ready ? '.gold' : '.leise'), p.ready ? T('Bereit') : T('wählt noch'))) : p.isMe ? null : h('button.textknopf', { type: 'button', disabled: me.ready && !r.isHost, onclick: () => lobby.setSlot(p.slot) }, T('Hierher'))));
    }
    const chat = h('div.chat', r.chat.map(c => h('p', h('b', c.name + ': '), c.text))), inp = h('input.eingabe.tippen', { value: draft, placeholder: T('Nachricht schreiben, Eingabetaste sendet'), maxLength: 120, onkeydown(e) { if (e.key === 'Enter' && this.value.trim()) { lobby.sendChat(this.value.trim()); this.value = ''; } } }), st = r.settings, dis = !r.isHost || r.phase !== 'open';
    const scroll = body.querySelector('.liste')?.scrollTop || 0;
    clear(body).append(h('div.lobby', h('div.tafel', list), h('div.tafel', { style: { gap: '1.2rem' } }, h('h3', { style: { margin: 0, display: 'flex', justifyContent: 'space-between' } }, T('Code zum Mitspielen'), h('span.gold', { style: { userSelect: 'text', letterSpacing: '.1em' } }, r.code)),
      choice([[1, T('Allein')], [2, T('Zu zweit')], [3, T('Zu dritt')]], st.teamSize, v => lobby.setSettings({ ...st, teamSize: v }), dis), choice([[true, T('Brücke dreht')], [false, T('Brücke steht')]], st.bridge, v => lobby.setSettings({ ...st, bridge: v }), dis), chat, inp, err)));
    body.querySelector('.liste').scrollTop = scroll; chat.scrollTop = 1e6; if (focus) { inp.focus(); inp.setSelectionRange(draft.length, draft.length); }
    clear(foot).append(h('div', { style: { display: 'flex', gap: '2rem', alignItems: 'center' } }, h('span.leise', r.phase === 'countdown' ? T`Start in ${r.countdown} …` : r.isHost ? r.blockedText : ''), !r.isHost && button(me.ready ? T('Doch nicht bereit') : T('Bereit'), () => { app.sound('bereit'); lobby.setReady(!me.ready); }, me.ready ? '' : 'haupt'),
      r.isHost && (r.phase === 'countdown' ? button(T('Abbrechen'), () => lobby.cancelStart(), 'rot') : button(T('Schlacht starten'), () => lobby.start(), 'haupt', { disabled: !r.canStart }))));
  }
  return { el, back: leave, dispose() { dead = true; off.forEach(f => f()); if (!started) { lobby?.close(); app.lobby = null; } } };
}
