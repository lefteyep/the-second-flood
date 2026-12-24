// Online: offene Spiele und Raum. Die Logik liegt in ../net/lobby.js (siehe docs/NET.md).
import { versionOf } from '../net/util.js';
import { h, clear, store, set } from '../ui/dom.js';
import { button, choice, tip } from '../ui/widgets.js';
import { LEVELS } from '../ui/texts.js';
import { TEAM_COLORS, TEAM_NAMES } from '../shared/map.js';
import { raceOf, heroName } from './texte.js';
import { A, face, link } from './teile.js';
import { heroTip } from './bilder.js';
const SIZES = [[1, 'Allein'], [2, 'Zu zweit'], [3, 'Zu dritt']], BRIDGE = [[true, 'Brücke dreht'], [false, 'Brücke steht']];
export function lobbyScreen(app) {
  const data = app.data, title = h('h1', 'Online spielen'), back = link('Zurück', () => leave(), 'zurueck'), body = h('div.online'), foot = h('div.fusszeile'), err = h('div.fehlzeile', { role: 'alert' }), el = h('div.bild.netz', h('div.gemaelde'), h('div.dunkel'), h('div.kopf', back, title), body, foot);
  let lobby = null, off = [], dead = false, sig = '', started = false; body.append(h('p.leer', 'Verbindung wird aufgebaut …'));
  const none = text => { clear(foot); clear(body).append(h('div.tafel.allein', h('h2', 'Online geht es hier gerade nicht'), h('p', text), button('Gegen den Computer', () => app.show('setup'), 'haupt'))); };
  (async () => {
    try {
      const [{ connectNet }, { Lobby }] = await Promise.all([import('../net/transport.js'), import('../net/lobby.js')]), tr = await connectNet(); if (dead) return; if (!tr) return none('Gegen den Computer geht immer.');
      lobby = new Lobby({ transport: tr, version: versionOf(data, app.version), catalog: Object.fromEntries(data.races.map(r => [r, data.race[r].heroes])), nickname: store.get('name', '') || 'Spieler ' + (10 + Math.floor(Math.random() * 90)) });
      app.lobby = lobby; off.push(lobby.onChange(draw), lobby.onStart(m => { started = true; app.startOnline(m, lobby); })); draw(lobby.state);
    } catch (e) { console.warn('Netz', e); if (!dead) none('Die Verbindung kam nicht zustande. Versuche es später noch einmal.'); }
  })();
  function leave() { if (lobby?.state.room) return void lobby.leave(); app.show('title'); }
  function draw(q) { if (dead || !q) return; set(err, q.error && Date.now() - (q.error.at || 0) < 9000 ? q.error.text : ''); q.room ? room(q) : list(q); }
  const field = (name, ctl) => h('div.feld', h('h3', name), ctl);
  function list(q) {
    set(title, 'Online spielen'); set(back, 'Zurück'); const k = 'L' + JSON.stringify([q.games, q.connected]); if (k === sig) return; const fresh = sig[0] !== 'L'; sig = k;
    if (fresh) {
      const name = h('input.eingabe', { value: q.nickname || '', maxLength: 16, 'aria-label': 'Dein Name', onchange() { const v = this.value.trim(); if (v) { lobby.setNickname(v); store.set('name', v); } } }), code = h('input.eingabe', { placeholder: 'z. B. K7MPQ', maxLength: 8, 'aria-label': 'Code eines Spiels', onkeydown(e) { if (e.key === 'Enter') lobby.join(this.value.trim()); } }), o = { teamSize: 2, bridge: true, ai: 'normal' };
      clear(body).append(h('div.tafel.links', h('h2', 'Offene Spiele'), h('div.rolle.liste')), h('div.tafel.rechts', h('div.rolle', field('Dein Name', name), field('Mit Code beitreten', h('div.neben', code, button('Beitreten', () => lobby.join(code.value.trim()), 'klein'))), field('Neues Spiel', h('div.stapel', choice(SIZES, o.teamSize, v => { o.teamSize = v; }), choice([['none', 'Ohne'], ...Object.entries(LEVELS)], o.ai, v => { o.ai = v; }), choice(BRIDGE, o.bridge, v => { o.bridge = v; }))), err))); clear(foot).append(button('Spiel eröffnen', () => lobby.create(o), 'haupt'));
    }
    const l = clear(body.querySelector('.liste')); if (!q.games.length) l.append(h('p.leer', 'Gerade ist kein Spiel offen. Eröffne eins und schick den Code an deine Freunde.'));
    for (const g of q.games) l.append(h('div.spiel', h('b.gold', g.code), h('span', g.host, h('small', g.teamSize === 1 ? 'Jeder für sich' : `Teams zu ${g.teamSize === 2 ? 'zweit' : 'dritt'}`)), h('span', `${g.players} von ${g.max}`), button(g.running ? 'Läuft' : 'Beitreten', () => lobby.join(g.code), 'klein', { disabled: !g.joinable })));
  }
  function room(q) {
    const r = q.room, me = r.me || {}, k = 'R' + JSON.stringify([r, q.connected]); set(title, 'Dein Raum'); set(back, 'Raum verlassen'); if (k === sig) return; const old = body.querySelector('.tippen'), draft = old?.value || '', focus = document.activeElement === old; if (document.activeElement?.tagName === 'SELECT') return; sig = k;
    const seat = p => {
      const right = p.kind === 'human' ? (r.isHost && !p.isMe ? link('Entfernen', () => lobby.kick(p.slot)) : null) : h('button.link', { type: 'button', disabled: me.ready && !r.isHost, onclick: () => lobby.setSlot(p.slot) }, 'Hierher');
      let ai = null; if (p.kind !== 'human' && r.isHost && r.phase === 'open') { ai = h('select', { 'aria-label': 'Platz besetzen', onchange() { this.blur(); lobby.setSlotAI(p.slot, this.value); } }, [['none', 'Frei'], ...Object.entries(LEVELS).map(([a, t]) => [a, 'Computer, ' + t.toLowerCase()])].map(([a, t]) => h('option', { value: a }, t))); ai.value = p.kind === 'ai' ? p.ai : 'none'; }
      return h('div.platzzeile' + (p.isMe ? '.ich' : '') + (p.kind === 'open' ? '.frei' : ''), p.hero && p.kind !== 'open' ? tip(h('span.muenze', face(p.hero), h('i')), () => heroTip(data, p.hero)) : h('span.muenze.leerer', p.kind === 'ai' ? h('img', { src: A + 'teile/helm.webp', alt: '' }) : null, h('i')), h('span', ai || (p.kind === 'human' ? p.name : p.kind === 'ai' ? 'Computer, ' + (LEVELS[p.ai] || '').toLowerCase() : 'Frei'), h('small', p.kind === 'human' ? [p.away ? 'nicht da' : p.isHost ? 'Gastgeber' : p.ready ? 'bereit' : 'wählt noch', ', ', heroName(data, p.hero)] : p.hero && p.kind === 'ai' ? heroName(data, p.hero) : '')), right);
    };
    const teams = h('div.lager', [0, 1, 3, 2].map(t => h('div.team', { style: { '--c': TEAM_COLORS[t] } }, h('h3', h('i'), 'Team ' + TEAM_NAMES[t]), r.slots.filter(p => p.team === t).map(seat)))); // wie auf der Karte: Blau, Rot oben; Gelb, Grün unten
    const free = r.phase === 'open' && (r.isHost || !me.ready), mine = h('div.meinheld' + (free ? '' : '.fest'), data.races.filter(x => me.volkFrei !== false || x === me.race).map(x => h('div', h('small', raceOf(data, x).name), h('div.helden', data.race[x].heroes.map(id => tip(h('button.held' + (id === me.hero ? '.an' : ''), { type: 'button', disabled: !free, 'aria-pressed': id === me.hero, 'aria-label': heroName(data, id), onclick: () => { lobby.setHero(id); } }, face(id), h('i')), () => heroTip(data, id)))))));
    const talk = h('div.chat', r.chat.map(c => h('p', h('b.gold', c.name + ': '), c.text))), inp = h('input.eingabe.tippen', { value: draft, placeholder: 'Nachricht schreiben', 'aria-label': 'Nachricht schreiben', maxLength: 120, onkeydown(e) { if (e.key === 'Enter' && this.value.trim()) { lobby.sendChat(this.value.trim()); this.value = ''; } } }), st = r.settings, fix = !r.isHost || r.phase !== 'open', y = body.querySelector('.links .rolle')?.scrollTop || 0;
    clear(body).append(h('div.tafel.links', h('div.rolle', teams, h('h3.mein', 'Dein Held'), me.volkFrei === false ? h('p.leise', `Dein Team spielt ${raceOf(data, me.race).name}. Das Volk wählt der erste Platz.`) : null, mine)), h('div.tafel.rechts', h('div.rolle', field('Code für deine Freunde', h('div.code', r.code)), choice(SIZES, st.teamSize, v => lobby.setSettings({ ...st, teamSize: v }), fix), choice(BRIDGE, st.bridge, v => lobby.setSettings({ ...st, bridge: v }), fix), talk, inp, err)));
    body.querySelector('.links .rolle').scrollTop = y; talk.scrollTop = 1e6; if (focus) { inp.focus(); inp.setSelectionRange(draft.length, draft.length); }
    clear(foot).append(r.isHost ? (r.phase === 'countdown' ? button('Abbrechen', () => lobby.cancelStart()) : button('In die Schlacht', () => lobby.start(), 'haupt', { disabled: !r.canStart })) : button(me.ready ? 'Doch nicht bereit' : 'Bereit', () => { app.sound('bereit'); lobby.setReady(!me.ready); }, me.ready ? '' : 'haupt'), h('p.leise', r.phase === 'countdown' ? `Start in ${r.countdown} …` : r.isHost ? r.blockedText : ''));
  }
  return { el, back: leave, dispose() { dead = true; off.forEach(f => f()); if (!started) { lobby?.close(); app.lobby = null; } } };
}
