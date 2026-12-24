// Vorraum: offene Spiele, Plätze, Volk/Held/bereit, Chat, Start. Alles über Presence (jeder setzt nur sich selbst).
// Im gemeinsamen Raum kündigen Gastgeber ihr Spiel an (Feld g). Jedes Spiel ist ein eigener Raum "fw.<code>":
//   l = Angaben jedes Mitglieds, h = Raumzustand, den nur der Gastgeber schreibt, f = Spielbefehle (netsession.js).
import { T } from '../texte/index.js';
import { NetSession } from './netsession.js';
import { Listeners, PROTO, cleanName, cleanText, createTicker, hash32, isInt, isObj, isStr, randomInt } from './util.js';
import { eckenVoelker, heldenVerteilen, heldFuer } from '../shared/aufstellung.js';

const CODE_CHARS = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789', CODE_LEN = 5;
const AI = ['none', 'easy', 'normal', 'hard'], AI_CH = 'nemh';
const GONE_MS = 4000, HOST_GONE_MS = 3000, JOIN_MS = 6000;
const TEXT = {
  notfound: T('Kein Spiel mit diesem Code gefunden.'), full: T('Das Spiel ist voll.'), running: T('Dieses Spiel läuft schon. Du kannst beim nächsten mitspielen.'),
  kicked: T('Der Gastgeber hat dich aus dem Spiel entfernt.'), version: T('Deine Spielversion passt nicht zu den anderen. Bitte lade die Seite neu.'),
  offline: T('Keine Verbindung. Bitte versuche es gleich noch einmal.'), code: T('Der Code hat fünf Zeichen, zum Beispiel K7MPQ.'), nothost: T('Das darf nur der Gastgeber.'),
  toomany: T('Für diese Teamgröße sind zu viele Spieler im Raum.'), limit: T('Gerade sind zu viele Räume offen. Bitte versuche es gleich noch einmal.'), lost: T('Die Verbindung zum Spiel ist abgebrochen.'), hostgone: T('Der Raum wurde geschlossen.'),
  denied: T('Online-Spiel ist für dich hier nicht freigegeben.'), busy: T('Bitte einen Moment warten.'),
};
const teamOf = s => Math.floor(s / 3), idx = s => s % 3;
const isPeer = v => typeof v === 'string' && v.length > 0 && v.length <= 64;

export class Lobby {
  constructor({ transport, version = '', catalog, nickname, clock }) {
    this.t = transport; this.version = hash32(PROTO + '|' + version).toString(36); this.catalog = catalog;
    this._now = clock?.now ?? (() => performance.now()); this._clock = clock;
    this.nickname = cleanName(nickname) || T('Spieler ') + (10 + randomInt(90));
    this._changeL = new Listeners(); this._startL = new Listeners(); this._error = null; this.r = null; this.session = null; this._closed = false; this._lastKey = ''; this._lastEmit = -1e9;
    this._off = [transport.onPeers(() => this._tick()), transport.onConnection(() => this._tick())];
    if (!clock?.manual) this._stop = createTicker(() => this._tick(), 100);
    this.state = this._build();
  }
  onChange(fn) { return this._changeL.add(fn); }
  onStart(fn) { return this._startL.add(fn); }
  _fail(code) { this._error = { code, text: TEXT[code] ?? TEXT.offline, at: Date.now() }; this._refresh(); return { ok: false, code, text: this._error.text }; }
  _ok() { this._error = null; this._refresh(); return { ok: true }; }

  // ---- Aktionen ----------------------------------------------------------------------------------------------------
  setNickname(v) { const n = cleanName(v); if (!n) return; this.nickname = n; if (this.r) { this.r.mine.n = n; this._publish(); } this._refresh(); }
  async create({ teamSize = 3, bridge = true, ai = 'normal' } = {}) {
    if (this.r || this._joining) return this._fail('busy');
    let code = ''; for (let i = 0; i < CODE_LEN; i++) code += CODE_CHARS[randomInt(CODE_CHARS.length)];
    const e = await this._enter(code); if (e) return this._fail(e);
    const r = this.r; r.hostId = this.t.me; r.joined = true;
    r.h = { e: 1, o: [this.t.me], s: [0], ts: isInt(teamSize, 1, 3) ? teamSize : 3, br: bridge ? 1 : 0, ai: Math.max(0, AI.indexOf(ai)), as: '-'.repeat(12), rs: 1, ph: 0, cd: 0, x: [] };
    r.isHost = true; this._publish(); this._publishHost(); this._announce(); return this._ok();
  }
  async join(raw) {
    const code = String(raw ?? '').toUpperCase().replace(/[^A-Z0-9]/g, '');
    if (code.length !== CODE_LEN) return this._fail('code');
    if (this.r || this._joining) return this._fail('busy');
    const e = await this._enter(code); if (e) return this._fail(e);
    const res = await new Promise(resolve => { this.r.pending = { resolve, until: this._now() + JOIN_MS }; this._tick(); });
    return res ? this._fail(res) : this._ok();
  }
  async _enter(code) {
    if (!this.t.connected || !this.t.me) return 'offline';
    this._joining = true;
    try {
      const room = await this.t.join('fw.' + code.toLowerCase());
      const race = Object.keys(this.catalog)[0];
      this.r = { code, room, hostId: null, isHost: false, joined: false, h: null, seenGone: new Map(), wishes: new Map(), chat: [], chatSeen: new Map(), chatSeq: 0, hostGoneAt: null, started: null,
        mine: { v: this.version, n: this.nickname, w: [-1, 0], r: race, h: this.catalog[race][0], d: 0, H: '', c: [], p: 0 }, off: [] };
      this.r.off.push(room.onPeers(() => this._tick()), room.onConnection(() => this._tick()));
      this._publish(); return null;
    } catch (e) { return e?.code === 'limit_reached' ? 'limit' : e?.code === 'not_permitted' || e?.code === 'not_granted' ? 'denied' : 'offline'; }
    finally { this._joining = false; }
  }
  async leave() { this._exit(); this._refresh(); return { ok: true }; }
  _exit(error) {
    const r = this.r; if (!r) return; this.r = null; for (const f of r.off) f();
    r.pending?.resolve(error ?? 'left'); r.room.leave(); this.t.setState({ g: null }); this._ann = null;
    if (error) this._fail(error);
  }
  close() { if (this._closed) return; this.session?.leave(); this._exit(); this._closed = true; this._stop?.(); for (const f of this._off) f(); this.t.leave(); this._changeL.clear(); this._startL.clear(); }

  _edit(fn) { const r = this.r; if (!r || r.started || !r.joined) return false; fn(r.mine, r); this._publish(); this._tick(); return true; }
  setSlot(slot) { return isInt(slot, 0, 11) && this._edit(m => { m.w = [slot, m.w[1] + 1]; }); }
  setTeam(team) {
    const s = this.state.room?.slots.find(s => s.team === team && s.kind !== 'human'); return s ? this.setSlot(s.slot) : false;
  }
  setRace(race) { return Object.hasOwn(this.catalog, race) && this._edit(m => { if (m.r !== race) { m.r = race; m.h = this.catalog[race][0]; } }); }
  setHero(hero) { const r = Object.keys(this.catalog).find(x => this.catalog[x].includes(hero)); return !!r && this._edit(m => { m.r = r; m.h = hero; }); }
  setReady(b) { return this._edit((m, r) => { m.d = b && r.h ? r.h.rs : 0; }); }
  sendChat(text) {
    const t = cleanText(text, 120), r = this.r; if (!t || !r || r.started) return false;
    const id = ++r.chatSeq; r.mine.c = [...r.mine.c, [id, t]].slice(-3); this._addChat(this.t.me, id, t, r.mine.n); this._publish(); this._refresh(); return true;
  }
  _host(fn) { const r = this.r; if (!r?.isHost || r.started) { this._fail('nothost'); return false; } const e = fn(r.h, r); if (e) { this._fail(e); return false; } this._publishHost(); this._announce(); this._refresh(); return true; }
  setSettings({ teamSize, bridge, ai } = {}) {
    return this._host((h, r) => {
      if (teamSize !== undefined) {
        if (!isInt(teamSize, 1, 3)) return 'busy'; if (h.o.length > teamSize * 4) return 'toomany';
        const was = h.s; h.ts = teamSize; h.s = h.s.map((s, i) => idx(s) < teamSize ? s : null); h.s.forEach((s, i) => { if (s === null) h.s[i] = this._freeSlot(h, teamOf(was[i])); });
      }
      if (bridge !== undefined) h.br = bridge ? 1 : 0;
      if (ai !== undefined && AI.includes(ai)) h.ai = AI.indexOf(ai);
      h.rs++; h.ph = 0;
    });
  }
  setSlotAI(slot, ai) { return isInt(slot, 0, 11) && this._host(h => { const c = AI.includes(ai) ? AI_CH[AI.indexOf(ai)] : '-'; h.as = h.as.slice(0, slot) + c + h.as.slice(slot + 1); h.ph = 0; }); }
  kick(slot) { return this._host(h => { const i = h.s.indexOf(slot); if (i < 0 || h.o[i] === this.t.me) return; h.x = [...h.x, h.o[i]].slice(-8); h.o.splice(i, 1); h.s.splice(i, 1); h.ph = 0; }); }
  start() {
    const st = this.state.room; if (!st?.isHost) return this._fail('nothost');
    this._refresh(); const now = this.state.room; if (!now.canStart) return { ok: false, code: 'blocked', text: now.blockedText };
    this._host((h, r) => { h.ph = 1; h.cd = 3; r.cdEnd = this._now() + 3000; }); return { ok: true };
  }
  cancelStart() { return this._host(h => { h.ph = 0; }); }
  setLoading(f) { const r = this.r; if (!r?.started) return; const p = Math.max(0, Math.min(100, Math.floor(f * 100))); if (p >= r.mine.p + 4 || p === 100 && r.mine.p !== 100) { r.mine.p = p; this._publish(); } }

  createSession(sim, options) {
    const r = this.r; if (!r?.started) throw new Error('createSession nur nach onStart');
    if (this.session) return this.session;
    this.session = new NetSession({ sim, match: r.started, room: r.room, clock: this._clock, options, onLeave: () => { this.session = null; if (this.r === r) { this._exit(); this._refresh(); } } });
    return this.session;
  }

  // ---- Veröffentlichen ---------------------------------------------------------------------------------------------
  _publish() { const r = this.r; if (r) r.room.setState({ l: r.started ? { v: r.mine.v, n: r.mine.n, m: 1, a: r.started.id, p: r.mine.p } : { ...r.mine } }); }
  _publishHost() { const r = this.r; if (r?.isHost && r.h) r.room.setState({ h: { ...r.h } }); }
  _announce() {
    const r = this.r; let g = null;
    if (r?.isHost && r.h) g = { v: this.version, c: r.code, h: this.nickname, n: r.h.o.length, m: r.h.ts * 4, t: r.h.ts, b: r.h.br, r: r.started ? 1 : 0 };
    const key = JSON.stringify(g); if (key !== this._ann) { this._ann = key; this.t.setState({ g }); }
  }

  // ---- Takt --------------------------------------------------------------------------------------------------------
  _tick() {
    if (this._closed || this._busy) return; this._busy = true;
    try { if (this.r) this._room(this._now()); } finally { this._busy = false; }
    this._refresh(true);
  }
  _members() {                                             // geprüfte Angaben aller im Raum
    const out = new Map();
    for (const p of this.r.room.peers()) { const l = p.id === this.t.me ? this.r.mine : this._parseMember(p); if (l) out.set(p.id, l); }
    return out;
  }
  _parseMember(p) {
    this._mCache ??= new WeakMap(); const c = this._mCache.get(p); if (c !== undefined) return c;
    const l = p.state.l; let m = null;
    if (isObj(l) && isStr(l.v, 16)) {
      const race = isStr(l.r, 24) && Object.hasOwn(this.catalog, l.r) ? l.r : Object.keys(this.catalog)[0];
      m = { v: l.v, n: cleanName(l.n) || T('Spieler'), w: Array.isArray(l.w) && isInt(l.w[0], -1, 11) && isInt(l.w[1], 0, 1e6) ? l.w : [-1, 0], r: race, h: this.catalog[race].includes(l.h) ? l.h : this.catalog[race][0],
        d: isInt(l.d, 0, 1e6) ? l.d : 0, H: isStr(l.H, 64) ? l.H : '', p: isInt(l.p, 0, 100) ? l.p : 0, m: l.m === 1 ? 1 : 0, a: isStr(l.a, 16) ? l.a : '',
        c: Array.isArray(l.c) ? l.c.slice(-3).filter(c => Array.isArray(c) && isInt(c[0], 1, 1e6)).map(c => [c[0], cleanText(c[1], 120)]).filter(c => c[1]) : [] };
    }
    this._mCache.set(p, m); return m;
  }
  _parseHost(p) {
    this._hCache ??= new WeakMap(); const c = this._hCache.get(p); if (c !== undefined) return c;
    const h = p.state.h; let o = null;
    if (isObj(h) && isInt(h.e, 1, 1e6) && isInt(h.ts, 1, 3) && Array.isArray(h.o) && h.o.length >= 1 && h.o.length <= 12 && h.o.every(isPeer) && new Set(h.o).size === h.o.length && h.o.includes(p.id) &&
      Array.isArray(h.s) && h.s.length === h.o.length && h.s.every(s => isInt(s, 0, 11) && idx(s) < h.ts) && new Set(h.s).size === h.s.length && isInt(h.ai, 0, 3) && isStr(h.as, 12) && /^[-nemh]{12}$/.test(h.as) && isInt(h.rs, 1, 1e6) && isInt(h.ph, 0, 2) && isInt(h.cd, 0, 3)) {
      o = { e: h.e, o: [...h.o], s: [...h.s], ts: h.ts, br: h.br ? 1 : 0, ai: h.ai, as: h.as, rs: h.rs, ph: h.ph, cd: h.cd, x: Array.isArray(h.x) ? h.x.filter(isPeer).slice(0, 8) : [] };
      if (h.ph === 2) { o.go = this._parseGo(h.go, o); if (!o.go) o = null; }
    }
    this._hCache.set(p, o); return o;
  }
  _parseGo(g, h) {
    if (!isObj(g) || !isStr(g.i, 16) || !g.i || !isInt(g.sd, 0, 0xffffffff) || !Array.isArray(g.P) || g.P.length < 2 || g.P.length > 12) return null;
    const P = [], used = new Set(), who = new Set();
    for (const e of g.P) {
      if (!Array.isArray(e) || !isInt(e[0], 0, 11) || idx(e[0]) >= h.ts || used.has(e[0]) || !isInt(e[1], -1, h.o.length - 1) || (e[1] >= 0 && who.has(e[1])) || !Object.hasOwn(this.catalog, e[2]) || !(e[3] === null ? e[1] < 0 : this.catalog[e[2]].includes(e[3])) || !isInt(e[5], 0, 3) || (e[1] < 0) !== (e[5] > 0)) return null;
      used.add(e[0]); who.add(e[1]); P.push([e[0], e[1], e[2], e[3], cleanName(e[4]) || T('Spieler'), e[5]]);
    }
    return { i: g.i, sd: g.sd, P };
  }

  _room(now) {
    const r = this.r, me = this.t.me;
    if (r.room.dead) return this._exit('lost');
    const mem = this._members(); if (r.started) { this._running(mem); return; }
    if (!r.room.connected) { if (r.pending && now > r.pending.until) this._exit('offline'); return; }
    // --- wer ist Gastgeber? ---
    const claims = [];
    for (const p of r.room.peers()) { if (p.id === me) continue; const h = this._parseHost(p); if (h) claims.push({ id: p.id, h }); }
    if (r.isHost) {
      const others = [...mem].filter(([id]) => id !== me);
      const rival = claims.find(c => c.h.e > r.h.e && others.filter(([, m]) => m.H === c.id).length > others.length / 2);   // wir waren weg, die Mehrheit folgt jemand anderem
      if (rival) { r.isHost = false; r.room.setState({ h: null }); this.t.setState({ g: null }); this._ann = null; this._follow(rival); }
      else this._hostDuties(mem, now);
    } else {
      let cur = claims.find(c => c.id === r.hostId);
      if (!cur && r.h) {                                   // Gastgeber weg: der Nächste in der Reihenfolge übernimmt
        r.hostGoneAt ??= now; const next = r.h.o.filter(id => id !== r.hostId && mem.has(id));
        cur = claims.find(c => c.h.e > r.h.e && next.includes(c.id));
        const i = next.indexOf(me);
        if (!cur && i >= 0 && now - r.hostGoneAt > HOST_GONE_MS * (1 + i)) return this._takeOver(next);
      }
      if (!cur && !r.h && claims.length) { const votes = id => [...mem.values()].filter(m => m.H === id).length; claims.sort((a, b) => votes(b.id) - votes(a.id) || b.h.e - a.h.e || (a.id < b.id ? -1 : 1)); cur = claims[0]; }
      if (cur) this._follow(cur);
      if (!this.r || this.r !== r) return;
      if (r.pending) this._pending(r, mem, claims, now);
      else if (r.h && !r.h.o.includes(me)) {               // nach einer Unterbrechung ausgetragen: der Gastgeber nimmt uns gleich wieder auf
        if (r.h.x.includes(me)) return this._exit('kicked');
        if (r.h.ph === 2) return this._exit('running');
        r.outSince ??= now; if (now - r.outSince > 6000) return this._exit(r.h.o.length >= r.h.ts * 4 ? 'full' : 'lost');
      } else r.outSince = undefined;
    }
    if (!this.r) return;
    this._chats(mem);
    if (r.h?.ph === 2 && r.h.go) this._go(r.h);
  }
  _pending(r, mem, claims, now) {
    const me = this.t.me, end = c => c ? this._exit(c) : (r.pending.resolve(null), r.pending = null, r.joined = true);
    if ([...mem].some(([id, m]) => id !== me && m.m)) return end('running');
    const h = r.h;
    if (h) {
      const host = mem.get(r.hostId); if (host && host.v !== this.version) return end('version');
      if (h.x.includes(me)) return end('kicked');
      if (h.o.includes(me)) return end(null);
      if (h.ph === 2) return end('running');
      if (h.o.length >= h.ts * 4) return end('full');
    }
    if (now > r.pending.until) end(h ? 'offline' : 'notfound');
  }
  _follow(c) {
    const r = this.r; r.hostGoneAt = null;
    if (r.hostId !== c.id || r.h !== c.h) { r.hostId = c.id; r.h = c.h; if (r.mine.H !== c.id) { r.mine.H = c.id; this._publish(); } }
  }
  _takeOver(present) {
    const r = this.r, me = this.t.me, old = r.h, keep = old.o.map((id, i) => [id, old.s[i]]).filter(([id]) => present.includes(id));
    keep.sort((a, b) => (b[0] === me) - (a[0] === me));
    r.h = { ...old, e: old.e + 1, o: keep.map(k => k[0]), s: keep.map(k => k[1]), ph: 0, cd: 0, go: undefined }; r.hostId = me; r.isHost = true; r.hostGoneAt = null; r.mine.H = me; r.wishes.clear(); r.seenGone.clear();
    this._publish(); this._publishHost(); this._announce();
  }
  _freeSlot(h, preferTeam = -1) {
    const free = []; for (let t = 0; t < 4; t++) for (let i = 0; i < h.ts; i++) if (!h.s.includes(t * 3 + i)) free.push(t * 3 + i);
    const count = t => h.s.filter(s => s !== null && teamOf(s) === t).length;
    free.sort((a, b) => (teamOf(b) === preferTeam) - (teamOf(a) === preferTeam) || count(teamOf(a)) - count(teamOf(b)) || a - b);
    return free[0];
  }
  _hostDuties(mem, now) {
    const r = this.r, h = r.h, me = this.t.me; const before = JSON.stringify(h);
    for (let i = h.o.length - 1; i >= 0; i--) {            // Verschwundene nach kurzer Schonzeit austragen
      const id = h.o[i]; if (mem.has(id)) { r.seenGone.delete(id); continue; }
      if (id === me) continue; if (!r.seenGone.has(id)) r.seenGone.set(id, now);
      if (now - r.seenGone.get(id) > GONE_MS) { h.o.splice(i, 1); h.s.splice(i, 1); r.seenGone.delete(id); h.ph = 0; }
    }
    for (const [id, m] of mem) {
      if (h.o.includes(id) || h.x.includes(id) || m.v !== this.version || m.m || h.o.length >= h.ts * 4 || !isPeer(id)) continue;
      h.s.push(this._freeSlot(h)); h.o.push(id); r.wishes.set(id, m.w[1]); h.ph = 0;
    }
    h.o.forEach((id, i) => {                               // Platzwünsche
      const m = mem.get(id); if (!m) return; const last = r.wishes.get(id) ?? (id === me ? 0 : m.w[1]); if (m.w[1] <= last) { r.wishes.set(id, last); return; }
      r.wishes.set(id, m.w[1]); const s = m.w[0]; if (h.ph === 0 && s >= 0 && idx(s) < h.ts && !h.s.includes(s)) h.s[i] = s;
    });
    if (h.ph === 1) {
      if (this._blocked(h, mem, me)) h.ph = 0;
      else { const left = r.cdEnd - now; h.cd = Math.max(1, Math.min(3, Math.ceil(left / 1000))); if (left <= 0) { h.ph = 2; h.cd = 0; h.go = this._makeGo(h, mem); } }
    }
    if (JSON.stringify(h) !== before) { this._publishHost(); this._announce(); }
  }
  /** Das Volk eines Teams bestimmt sein erster Mensch (kleinster Platz) */
  _volk(h, mem, t) { let b = null; h.s.forEach((s, i) => { if (s !== null && teamOf(s) === t && mem.get(h.o[i]) && (b === null || s < h.s[b])) b = i; }); return b === null ? null : { id: h.o[b], race: mem.get(h.o[b]).r }; }
  _wahl(h, mem, i) { const m = mem.get(h.o[i]); if (!m) return null; const race = (h.s[i] === null ? null : this._volk(h, mem, teamOf(h.s[i])))?.race ?? m.r; return { race, hero: heldFuer(this.catalog, race, m.h) }; }
  _aiAt(h, slot) { const c = h.as[slot]; return c === '-' ? h.ai : AI_CH.indexOf(c); }
  _slots(h) { const out = []; for (let t = 0; t < 4; t++) for (let i = 0; i < h.ts; i++) out.push(t * 3 + i); return out; }
  _blocked(h, mem, hostId) {
    for (const id of h.o) { const m = mem.get(id); if (!m) return T('Ein Spieler ist gerade nicht erreichbar.'); if (id !== hostId && m.d !== h.rs) return T`${m.n} ist noch nicht bereit.`; }
    const teams = new Set(this._slots(h).filter(s => h.s.includes(s) || this._aiAt(h, s) > 0).map(teamOf));
    return teams.size < 2 ? T('Es braucht mindestens zwei Teams. Füge Computergegner hinzu oder warte auf Mitspieler.') : '';
  }
  _makeGo(h, mem) {
    const P = [], fest = {}; let n = 0; for (let t = 0; t < 4; t++) { const v = this._volk(h, mem, t); if (v) fest[t] = v.race; }
    const plaetze = this._slots(h).filter(s => h.s.includes(s) || this._aiAt(h, s)).map(slot => { const i = h.s.indexOf(slot); return { slot, i, held: i < 0 ? null : this._wahl(h, mem, i).hero }; });
    const ecken = eckenVoelker(Object.keys(this.catalog), fest, randomInt), helden = heldenVerteilen(plaetze, ecken, r => this.catalog[r], randomInt);
    for (const { slot, i } of plaetze) P.push([slot, i, ecken[teamOf(slot)], helden[slot], i < 0 ? T('Computer ') + ++n : mem.get(h.o[i]).n, i < 0 ? this._aiAt(h, slot) : 0]);
    return { i: randomInt(2 ** 31).toString(36), sd: randomInt(2 ** 31), P };
  }
  _go(h) {
    const r = this.r, me = this.t.me, g = h.go, mine = g.P.find(e => e[1] >= 0 && h.o[e[1]] === me); if (!mine || r.started) return;
    const peers = {}; for (const e of g.P) if (e[1] >= 0) peers[e[0]] = h.o[e[1]];
    r.started = { id: g.i, seed: g.sd, teamSize: h.ts, bridge: !!h.br, localSlot: mine[0], peers,
      players: g.P.slice().sort((a, b) => a[0] - b[0]).map(e => ({ slot: e[0], race: e[2], hero: e[3], name: e[4], ai: e[5] ? AI[e[5]] : null })) };
    r.mine.p = 0; this._publish(); this._announce(); this._refresh(); this._startL.emit(r.started);
  }
  _running(mem) {                                          // Startdaten stehen lassen, bis alle sie haben; danach Platz im Presence-Objekt freigeben
    const r = this.r; if (!r.isHost || r.cleared) return;
    const ids = Object.values(r.started.peers); if (ids.every(id => id === this.t.me || !mem.has(id) || mem.get(id).a === r.started.id)) { r.cleared = true; r.room.setState({ h: null }); }
  }
  _addChat(id, seq, text, name) { const r = this.r; r.chat.push({ id: id + ':' + seq, peer: id, name, text, isMe: id === this.t.me }); if (r.chat.length > 40) r.chat.shift(); }
  _chats(mem) {
    const r = this.r;
    for (const [id, m] of mem) { if (id === this.t.me || !r.h?.o.includes(id)) continue; for (const [seq, text] of m.c) if (seq > (r.chatSeen.get(id) ?? 0)) { r.chatSeen.set(id, seq); this._addChat(id, seq, text, m.n); } }
  }

  // ---- Zustand für die Oberfläche ----------------------------------------------------------------------------------
  _build() {
    return { connected: !!this.t.connected, nickname: this.nickname, games: this._games(), room: this._roomState(), error: this._error };
  }
  _games() {
    const out = new Map();
    for (const p of this.t.peers()) {
      const g = p.state.g; if (p.id === this.t.me || !isObj(g) || g.v !== this.version || !isStr(g.c, CODE_LEN) || g.c.length !== CODE_LEN || [...g.c].some(c => !CODE_CHARS.includes(c)) || !isInt(g.t, 1, 3) || !isInt(g.n, 1, 12) || out.has(g.c)) continue;
      const max = g.t * 4, running = g.r === 1; out.set(g.c, { code: g.c, host: cleanName(g.h) || T('Spieler'), players: Math.min(g.n, max), max, teamSize: g.t, bridge: !!g.b, running, joinable: !running && g.n < max });
      if (out.size >= 50) break;
    }
    return [...out.values()].sort((a, b) => b.joinable - a.joinable || (a.code < b.code ? -1 : 1));
  }
  _roomState() {
    const r = this.r; if (!r || !r.joined || !r.h) return null;
    const h = r.h, me = this.t.me, mem = this._members(), hostId = r.hostId;
    const slots = this._slots(h).map(s => {
      const i = h.s.indexOf(s), base = { slot: s, team: teamOf(s), index: idx(s) };
      if (i >= 0) { const id = h.o[i], m = mem.get(id); return { ...base, kind: 'human', name: m?.n ?? '…', race: this._wahl(h, mem, i)?.race ?? null, hero: this._wahl(h, mem, i)?.hero ?? null, ready: id === hostId || !!m && m.d === h.rs, isMe: id === me, isHost: id === hostId, away: !m, ai: null }; }
      const a = this._aiAt(h, s); return { ...base, kind: a ? 'ai' : 'open', name: a ? T('Computer') : '', race: null, hero: null, ready: !!a, isMe: false, isHost: false, away: false, ai: a ? AI[a] : null };
    });
    const blocked = this._blocked(h, mem, hostId), slotOf = id => { const i = h.o.indexOf(id); return i < 0 ? null : h.s[i]; };
    return {
      code: r.code, isHost: r.isHost, phase: r.started ? 'starting' : ['open', 'countdown', 'starting'][h.ph], countdown: h.ph === 1 ? h.cd || 3 : null,
      settings: { teamSize: h.ts, bridge: !!h.br, ai: AI[h.ai] }, slots, me: { slot: slotOf(me), ...(h.o.includes(me) && this._wahl(h, mem, h.o.indexOf(me)) || { race: r.mine.r, hero: r.mine.h }), volkFrei: slotOf(me) === null || (this._volk(h, mem, teamOf(slotOf(me)))?.id ?? me) === me, ready: r.isHost || r.mine.d === h.rs },
      canStart: r.isHost && !r.started && h.ph === 0 && !blocked, blockedText: blocked,
      loading: r.started ? r.started.players.filter(p => !p.ai).map(p => { const m = r.started.peers[p.slot] === me ? r.mine : mem.get(r.started.peers[p.slot]); return { name: p.name, slot: p.slot, progress: (m?.p ?? 0) / 100, isMe: p.slot === r.started.localSlot }; }) : null,
      chat: r.chat.map(c => ({ id: c.id, name: c.name, slot: slotOf(c.peer), text: c.text, isMe: c.isMe })),
    };
  }
  _refresh(throttle) {
    if (this._closed) return; const now = this._now(); if (throttle && now - this._lastEmit < 100) return;
    if (this.session?._started) return;                    // im Spiel braucht niemand den Vorraum
    this._lastEmit = now; const s = this._build(), key = JSON.stringify(s); if (key === this._lastKey) return;
    this._lastKey = key; this.state = s; this._changeL.emit(s);
  }
}
