// Online-Spiel im Gleichschritt (deterministic lockstep). Ablauf und Regeln: docs/NET.md, Abschnitt 6.
//
// Zug (turn) = turnTicks Simulationsschritte. Zug T läuft erst, wenn die Befehle ALLER Menschen für T da sind.
// Beim Start von Zug t schließt jeder seinen Frame für Zug t + delay. delay ist eine rein eigene Entscheidung.
// Übertragen wird nur das Presence-Feld `f` (absoluter Zustand):
//   g Spielkennung · n laufende Nummer · y bereit · k ausgeführte Schritte · x ausgeführte Züge · b,w Fenster der eigenen Frames ab Zug b
//   d eigener delay · m Vorlauf der Frames der anderen (2 Zeichen je Platz) · h Prüfsummen · v Stimmen {platz:[letzterZug, runde]}
//   L Beschlüsse [[platz, letzterZug]] · c zurückgenommene Runden {platz:runde} · r Weitergabe [platz, abZug, frames] · q Nachrichten · z geht weg
import { T } from '../texte/index.js';
import { BaseSession, TICK_MS } from './session.js';
import { CommandQueue, FRAME_MAX, decodeFrame, validFrame } from './codec.js';
import { LIMIT_BYTES, cleanText, createTicker, isInt, isObj, isStr, bytesOf } from './util.js';

// Zuglänge nach Zahl der Menschen (bei allen gleich, weil aus den Startdaten): wenige Spieler = schnellere Antwort, viele = weniger Nachrichten.
const TURN = humans => humans <= 4 ? { turnTicks: 2, maxDelay: 6, panicDelay: 10 } : humans <= 8 ? { turnTicks: 3, maxDelay: 4, panicDelay: 8 } : { turnTicks: 4, maxDelay: 3, panicDelay: 6 };
const HASH_TICKS = 100;    // alle 5 s
const DEFAULTS = {
  minDelay: 1,             // 1 = Befehl aus Zug t läuft in Zug t+2
  goneMs: 12000,           // nicht mehr im Raum
  silentMs: 30000,         // noch im Raum, liefert aber nichts
  loadMs: 120000,          // lädt zu lange
  byeMs: 800,
  ownLossMs: 90000,        // eigene Leitung weg
  tickerMs: 25,
};
const M_OFF = 400, M_STEP = 5;
const NOTICE_MS = 700;

class Remote {
  constructor(p, peer) {
    this.slot = p.slot; this.name = p.name; this.peer = peer;
    this.frames = new Map(); this.arrived = new Map(); this.have = -1;     // have = letzter lückenlos vorhandener Zug
    this.x = 0; this.k = 0; this.delay = 1; this.margins = null; this.votes = {}; this.log = []; this.cancel = {}; this.hashes = new Map(); this.relay = null;
    this.ready = false; this.bye = false; this.present = false; this.goneAt = null; this.seen = null; this.lastTurn = -1; this.progress = 0; this.chatSeq = 0;
    this.aiFrom = Infinity; this.vote = null; this.reason = null; this.ring = []; this.ping = 0; this.n = -1; this.heard = 0; this.announcedAI = false;
  }
}

export class NetSession extends BaseSession {
  constructor({ sim, match, room, clock, options, onLeave }) {
    super({ sim, localSlot: match.localSlot });
    this.online = true; this.room = room; this.match = match; this.opt = { ...DEFAULTS, ...TURN(match.players.filter(p => !p.ai).length), ...options };
    this.opt.hashTurns = Math.ceil(HASH_TICKS / this.opt.turnTicks); this._onLeave = onLeave;
    this._now = clock?.now ?? (() => performance.now());
    this.turnMs = this.opt.turnTicks * TICK_MS; this.game = match.id;
    this.others = new Map(); this.me = null;
    for (const p of match.players) {
      if (p.ai) continue;
      const r = new Remote(p, match.peers[p.slot]);
      if (p.slot === match.localSlot) { this.me = r; r.present = true; } else this.others.set(p.slot, r);
    }
    this.players = [...this.others.values(), this.me].sort((a, b) => a.slot - b.slot);
    this.byPeer = new Map([...this.others.values()].map(r => [r.peer, r]));
    this.turn = 0; this.tickInTurn = 0; this.delay = Math.min(this.opt.maxDelay, Math.ceil(300 / this.turnMs));
    this.queue = new CommandQueue(); this._sentAt = new Map();
    this._rate = 1; this._stall = null; this._shownWaiting = ''; this._first = this._now(); this._last = this._first; this._boundary = null;
    this._dirty = true; this._lastSend = -1e9; this._n = 0; this._relayTurn = 0; this._grace = this._first; this._connLostAt = null;
    this._log = []; this._cancel = {}; this._own = new Map(); this._chat = []; this._chatOut = []; this._chatSeq = 0; this._notices = []; this._noticeId = 0; this._desync = null; this._hashDue = null;
    this._delayHold = this._first + 3000; this._lowSince = null; this._lowNeed = 8000; this._lastLower = -1e9; this._inputEma = null;
    this.stats = { sent: 0, peakBytes: 0, stalls: 0, stallMs: 0, inputLag: [], turns: 0, delayMax: 0 };
    this._dead = false; this._lingerUntil = null; this._started = false;
    this._off = [room.onPeers(() => this._pump()), room.onConnection(() => this._pump())];
    if (!clock?.manual) {
      this._stopTicker = createTicker(() => this._pump(), this.opt.tickerMs);
      if (typeof document !== 'undefined') this._hide = () => this._sayBye();
      if (this._hide) addEventListener('pagehide', this._hide);
    }
  }

  // ---- Oberfläche -------------------------------------------------------------------------------------------------
  setReady() {
    if (this.me.ready) return; this.me.ready = true;
    for (let t = 0; t < this.delay; t++) this._ownFrame(t, '');
    this._dirty = true; this._pump();
  }
  submit(cmd) {
    const enc = this._prepare(cmd); if (!enc || this.me.aiFrom !== Infinity) return false;
    this.queue.push(enc, this._now()); this._emitFeedback(cmd, this._delayEstimate()); return true;
  }
  update() { return this._pump(); }                        // eigene Uhr; dtMs wird nicht gebraucht
  pause() { return false; }
  setSpeed() { return 1; }
  chat(text) {
    const t = cleanText(text, 100); if (!t || this._dead) return false;
    this._chatOut.push([++this._chatSeq, t]); if (this._chatOut.length > 3) this._chatOut.shift();
    this._addChat(this.me, t, this._chatSeq); this._dirty = true; return true;
  }
  surrender() {
    if (this.ended) return;
    this.queue.items.length = 0; this.queue.push(['q'], this._now());
    this._end('surrender', T('Du hast aufgegeben. Der Computer übernimmt deine Armee.'));
  }
  leave() {
    if (this._dead || this._lingerUntil !== null) return;
    if (!this.ended) { this.surrender(); }
    this._feedback.clear(); this._statusL.clear();
    this._lingerUntil = this._now() + 4000;                // noch kurz im Raum bleiben, damit alle die letzten Frames bekommen
    this._pump();
  }
  _sayBye() { if (!this._dead) { this._bye = true; this._send(this._now()); } }
  _destroy() {
    if (this._dead) return; this._dead = true; this._bye = true; this._send(this._now()); this._stopTicker?.();
    if (this._hide) removeEventListener('pagehide', this._hide);
    for (const f of this._off) f(); this._ev.length = 0; this._onLeave?.();
  }

  get status() {
    const now = this._now(), st = this._stall, wait = st && now - st.since > NOTICE_MS && this._started && !this.ended ? this._missing() : [];
    const names = wait.map(r => r.name), conn = this.room.connected;
    let dropIn = null;
    if (wait.length && conn) { const t = Math.min(...wait.map(r => this._dropAt(r))); if (t - now < 20000) dropIn = Math.max(0, Math.ceil((t - now) / 1000)); }
    const alive = this._alive().filter(r => r !== this.me), pings = alive.map(r => r.ping).filter(p => p > 0);
    return {
      ping: pings.length ? Math.round(pings.reduce((a, b) => a + b, 0) / pings.length) : 0, inputDelay: Math.round(this._delayEstimate()),
      waitingFor: conn ? names : [], waitingText: !conn && this._started && !this.ended ? T('Verbindung unterbrochen. Neuer Versuch …') : names.length ? T('Warten auf ') + joinNames(names) + ' …' : '',
      waitingSince: st ? (now - st.since) / 1000 : 0, dropIn, connected: conn, desync: this._desync,
      loading: this._started ? null : this.players.map(r => ({ name: r.name, slot: r.slot, progress: r.ready ? 1 : r.progress, ready: r.ready })),
      players: this.players.map(r => ({ slot: r.slot, name: r.name, ping: r.ping, isMe: r === this.me,
        state: r.aiFrom <= this.turn ? (r.bye ? 'left' : 'ai') : r !== this.me && !r.present ? 'away' : wait.includes(r) ? 'waiting' : 'ok' })),
      notices: this._notices.slice(), chat: this._chat.slice(),
    };
  }
  _delayEstimate() { return this._inputEma ?? (this.delay + 0.5) * this.turnMs; }
  _notice(text, kind = 'info') { this._notices.push({ id: ++this._noticeId, text, kind, at: this._now() }); if (this._notices.length > 5) this._notices.shift(); this._statusL.emit(this.status); }
  _addChat(r, text, seq) { this._chat.push({ id: r.slot + ':' + seq, slot: r.slot, name: r.name, text, isMe: r === this.me }); if (this._chat.length > 20) this._chat.shift(); this._statusL.emit(this.status); }

  // ---- Takt -------------------------------------------------------------------------------------------------------
  _alive() { return this.players.filter(r => r.aiFrom > this.turn); }        // Menschen, deren Frames für den aktuellen Zug zählen
  _missing() { return this._alive().filter(r => r.have < this.turn); }

  _pump() {
    if (this._dead || this._inPump) return 0;
    this._inPump = true;
    try { return this._step(this._now()); } finally { this._inPump = false; }
  }
  _step(now) {
    let dt = now - this._last; this._last = now; if (dt < 0) dt = 0;
    if (dt > 1500) {                                       // wir selbst standen still (Tab eingefroren): anderen nichts vorwerfen
      if (this._stall) this._stall.since += dt; for (const r of this.others.values()) { if (r.goneAt !== null) r.goneAt += dt; r.heard += dt; }
      this._first += this._started ? 0 : dt; this._grace = now + 5000; this._ring10Reset(); dt = 100;
    }
    this._connection(now); this._read(now);
    if (this._dead) return 0;
    this._votes(now);
    const n = this._run(now, dt);
    this._hashes(now); this._adapt(now);
    if (this._dirty || (this._stall && now - this._lastSend >= 200) || now - this._lastSend >= 1000 || (this.delay * this.turnMs >= 600 && this.turnMs >= 150 && now - this._lastSend >= this.turnMs / 2 + 5)) this._send(now);
    const key = this._stall && now - this._stall.since > NOTICE_MS ? this._missing().map(r => r.slot).join() + '|' + Math.floor((now - this._stall.since) / 1000) : '';
    if (key !== this._shownWaiting) { this._shownWaiting = key; this._statusL.emit(this.status); }
    if (this._lingerUntil !== null && (now >= this._lingerUntil || this._allHaveMine())) this._destroy();
    return n;
  }
  _allHaveMine() {
    const end = this.me.aiFrom !== Infinity ? this.me.aiFrom : this.sim.over ? this.turn : Infinity;
    if (this.ended && ['removed', 'desync', 'connection'].includes(this.ended.reason)) return true;
    return end !== Infinity && [...this.others.values()].every(r => r.aiFrom <= this.turn || !r.present || r.x >= end);
  }
  _connection(now) {
    if (!this.room.connected) {
      if (this._connLostAt === null) { this._connLostAt = now; this._statusL.emit(this.status); }
      if (this.room.dead || now - this._connLostAt > this.opt.ownLossMs) this._stopWith('connection', T('Die Verbindung ist abgebrochen. Du kannst allein weiterspielen: Der Computer übernimmt die anderen.'));
    } else if (this._connLostAt !== null) { this._connLostAt = null; this._grace = now + 5000; for (const r of this.others.values()) { if (r.goneAt !== null) r.goneAt = now; r.heard = now; } this._dirty = true; this._statusL.emit(this.status); }
  }
  _stopWith(reason, text) { this._stopped = true; this._end(reason, text); this._dirty = true; }
  // Nach 'connection' oder 'removed': allein gegen den Computer weiter.
  continueAlone() {
    if (!this.ended || !['connection', 'removed'].includes(this.ended.reason) || this._dead) return false;
    this.ended = null; this._stopped = false; this._alone = true; this.me.aiFrom = Infinity;
    for (const r of this.others.values()) if (r.aiFrom > this.turn) { r.aiFrom = this.turn; r.reason = 'alone'; }
    if (this.me.have < this.turn) this._ownFrame(this.turn, '');
    this._stall = null; this._statusL.emit(this.status); return true;
  }

  _run(now, dt) {
    if (this._stopped) return 0;
    if (this._started) this._acc = Math.min(this._acc + dt * this._rate, 1000);
    else if (!this.me.ready) return 0;
    if (this.ended?.reason === 'over') {                   // Ausklang: Figuren laufen noch kurz weiter
      let n = 0; while (this._acc >= TICK_MS && this._afterOver < 60 && n < 4) { this._acc -= TICK_MS; this._tick([]); this._afterOver++; n++; }
      this.alpha = Math.min(1, this._acc / TICK_MS); return n;
    }
    let n = 0; const max = this._rate > 3 ? 12 : 6;
    while ((this._acc >= TICK_MS || !this._started) && n < max && !this.sim.over && !this._stopped) {
      if (this.tickInTurn === 0) {
        if (this._boundary !== this.turn) { this._boundary = this.turn; this._margins(now); }
        const miss = this._missing();
        if (miss.length) {
          if (!this._stall) { this._stall = { since: now }; if (this._started) this.stats.stalls++; }
          this._acc = Math.min(this._acc, TICK_MS); break;
        }
        if (this._stall) { if (this._started) this.stats.stallMs += now - this._stall.since; this._stall = null; }
        if (!this._started) { this._started = true; this._acc = TICK_MS; this._statusL.emit(this.status); }
        this._tick(this._beginTurn(now));
      } else this._tick([]);
      this._acc -= TICK_MS; n++;
      if (++this.tickInTurn === this.opt.turnTicks) { this.tickInTurn = 0; this.turn++; this.stats.turns++; if (this.me.aiFrom <= this.turn) this._stopped = true; }
    }
    this.alpha = this._stall ? 1 : Math.max(0, Math.min(1, this._acc / TICK_MS));
    return n;
  }
  _beginTurn(now) {
    const t = this.turn, cmds = [];
    if (t % this.opt.hashTurns === 0) { this._own.set(t, this.sim.hash() >>> 0); this._own.delete(t - 6 * this.opt.hashTurns); }
    for (const r of this.players) if (r.aiFrom === t && !r.announcedAI) {
      r.announcedAI = true; cmds.push({ p: r.slot, t: 'ai', level: 'normal' });
      if (r !== this.me) this._notice(r.bye ? T`${r.name} hat das Spiel verlassen. Der Computer übernimmt.` : T`${r.name} ist nicht mehr erreichbar. Der Computer übernimmt.`, 'warn');
    }
    for (const r of this.players) {
      if (r.aiFrom <= t) continue;
      for (const c of decodeFrame(r.frames.get(t), r.slot)) {
        cmds.push(c);
        if (c.t === 'ai') { r.aiFrom = t + 1; r.announcedAI = true; if (r !== this.me) this._notice(T`${r.name} hat aufgegeben. Der Computer übernimmt.`); break; }
      }
    }
    const sent = this._sentAt.get(t); this._sentAt.delete(t);
    if (sent) for (const at of sent) { const d = now - at; this._inputEma = this._inputEma === null ? d : this._inputEma * 0.85 + d * 0.15; this.stats.inputLag.push(d); }
    while (this.me.have < t + this.delay) {                 // eigenen Frame schließen
      const space = 3000 - this._windowBytes();
      const f = this.queue.take(Math.max(0, Math.min(FRAME_MAX, space)));
      this._ownFrame(this.me.have + 1, f.s, f.at);
    }
    this._prune(); return cmds;
  }
  _ownFrame(t, s, at) { this.me.frames.set(t, s); this.me.have = t; if (at?.length) this._sentAt.set(t, at); this._dirty = true; }
  _windowBytes() { let n = 0; for (const s of this.me.frames.values()) n += s.length + 1; return n; }
  // Ältester Zug, den irgendwer noch brauchen könnte. Wer Frame T geschickt hat, hat T - panicDelay ausgeführt; darum kann niemand das Fenster aufblähen.
  _oldestNeeded() {
    if (this._alone) return this.turn;
    let m = this.turn;
    for (const r of this.others.values()) if (r.aiFrom > this.turn || (r.x < r.aiFrom && r.present && !r.bye && !r.vote)) m = Math.min(m, Math.max(r.x, r.lastTurn - this.opt.panicDelay));
    return Math.max(0, m);
  }
  _prune() {
    const m = this._oldestNeeded();
    for (const r of this.players) { for (const t of r.frames.keys()) { if (t < m) r.frames.delete(t); else break; } for (const t of r.arrived.keys()) { if (t < this.turn - 1) r.arrived.delete(t); else break; } }
  }

  // ---- Senden -----------------------------------------------------------------------------------------------------
  _send(now) {
    this._dirty = false; this._lastSend = now; if (this._alone && !this._bye) return;
    const b = this._oldestNeeded(), w = []; for (let t = b; t <= this.me.have; t++) w.push(this.me.frames.get(t) ?? '');
    const f = { g: this.game, n: ++this._n, k: this.turn * this.opt.turnTicks + this.tickInTurn, x: this.turn, d: this.delay, b, w: w.join('|') };
    if (!w.length) f.w = null;
    if (this.me.ready) f.y = 1;
    if (this._bye) f.z = 1;
    f.m = this._marginText();
    const hs = [...this._own].slice(-2).flat(); if (hs.length) f.h = hs;
    const v = {}; for (const r of this.others.values()) if (r.vote) v[r.slot] = [r.vote.k, r.vote.round]; if (Object.keys(v).length) f.v = v;
    if (this._log.length) f.L = this._log;
    if (Object.keys(this._cancel).length) f.c = this._cancel;
    const rel = this._relayFor(); if (rel) f.r = rel;
    if (this._chatOut.length) f.q = this._chatOut;
    if (!this.room.setState({ f })) { delete f.r; if (!this.room.setState({ f })) { delete f.q; this._chatOut = []; if (!this.room.setState({ f })) console.warn('Netz: Zustand zu groß', bytesOf(f), 'von', LIMIT_BYTES); } }
    this.stats.sent++; if (this.room.stateBytes > this.stats.peakBytes) this.stats.peakBytes = this.room.stateBytes;
  }
  _relayFor() {                                            // Frames eines Verschwundenen für alle, denen welche fehlen (reihum je Sendung)
    const list = [];
    for (const r of this.others.values()) {
      if (!r.vote || r.reason === 'alone') continue;
      let from = Infinity;
      for (const o of this.others.values()) { if (o === r || o.aiFrom <= this.turn) continue; const k = o.votes[r.slot]?.[0]; if (k !== undefined && k < r.have && o.x <= r.have) from = Math.min(from, k + 1); }
      if (from <= r.have) list.push([r, from]);
    }
    if (!list.length) return null;
    const [r, from] = list[this._relayTurn++ % list.length], w = [];
    for (let t = from; t <= r.have; t++) { if (!r.frames.has(t)) return null; w.push(r.frames.get(t)); }
    return [r.slot, from, w.join('|')];
  }

  // ---- Empfangen (nichts glauben) ---------------------------------------------------------------------------------
  _read(now) {
    if (this._alone) return;
    const here = new Set();
    for (const p of this.room.peers()) {
      const r = this.byPeer.get(p.id); if (!r) continue;   // Platz gehört fest zu dieser Kennung; Fremde im Raum zählen nicht
      here.add(r);
      if (p.state === r.seen) continue; r.seen = p.state;
      if (!r.ready && isObj(p.state.l) && isInt(p.state.l.p, 0, 100)) r.progress = p.state.l.p / 100;
      const f = p.state.f; if (isObj(f) && f.g === this.game && isInt(f.n, 0, 1e9) && f.n > r.n) { r.n = f.n; r.heard = now; this._readFrom(r, f, now); }
    }
    for (const r of this.others.values()) {
      const p = here.has(r); if (p !== r.present) { r.present = p; this._statusL.emit(this.status); }
      if (p) r.goneAt = null; else r.goneAt ??= now;
    }
  }
  _readFrom(r, f, now) {
    const T = this.opt.turnTicks, horizon = this.turn + 2 * this.opt.panicDelay + 4;
    if (f.y === 1) r.ready = true;
    if (f.z === 1) r.bye = true;
    if (isInt(f.x, 0, this.me.have + 1) && f.x >= r.x) r.x = f.x;            // weiter als meine Frames kann niemand sein
    if (isInt(f.k, 0, (this.me.have + 1) * T)) r.k = f.k;
    if (isInt(f.d, 1, this.opt.panicDelay)) r.delay = f.d;
    if (isInt(f.b, 0, 1e7) && isStr(f.w, 4000)) {
      const w = f.w.split('|'); r.lastTurn = Math.max(r.lastTurn, Math.min(f.b + w.length - 1, horizon));
      if (!r.vote && r.aiFrom === Infinity) for (let i = 0; i < w.length; i++) {
        const t = f.b + i; if (t !== r.have + 1 || t > horizon) continue;
        r.frames.set(t, validFrame(w[i]) ? w[i] : ''); r.arrived.set(t, now); r.have = t;
      }
    }
    if (isStr(f.m, 24) && f.m.length === 24) r.margins = f.m;
    if (Array.isArray(f.h) && f.h.length <= 4) for (let i = 0; i + 1 < f.h.length; i += 2) if (isInt(f.h[i], 0, 1e7) && isInt(f.h[i + 1], 0, 0xffffffff)) { r.hashes.set(f.h[i], f.h[i + 1]); if (r.hashes.size > 6) r.hashes.delete(r.hashes.keys().next().value); }
    r.votes = {}; if (isObj(f.v)) for (const s in f.v) { const v = f.v[s]; if (this._slotOk(s) && Array.isArray(v) && isInt(v[0], -1, 1e7) && isInt(v[1], 1, 1000)) r.votes[s] = v; }
    r.log = Array.isArray(f.L) && f.L.length <= 12 ? f.L.filter(e => Array.isArray(e) && isInt(e[0], 0, 11) && this._slotOk(e[0]) && isInt(e[1], -1, 1e7)) : [];
    r.cancel = {}; if (isObj(f.c)) for (const s in f.c) if (this._slotOk(s) && isInt(f.c[s], 1, 1000)) r.cancel[s] = f.c[s];
    r.relay = Array.isArray(f.r) && f.r.length === 3 && this._slotOk(f.r[0]) && isInt(f.r[1], 0, 1e7) && isStr(f.r[2], 4000) ? f.r : null;
    if (Array.isArray(f.q)) for (const m of f.q.slice(0, 3)) if (Array.isArray(m) && isInt(m[0], 1, 1e6) && m[0] > r.chatSeq) { r.chatSeq = m[0]; const t = cleanText(m[1], 100); if (t) this._addChat(r, t, m[0]); }
  }
  _slotOk(s) { return +s === this.localSlot || this.others.has(+s); }

  // ---- Jemand fehlt: Stimmen, Beschluss, Übergabe an den Computer --------------------------------------------------
  _dropAt(r) {                                             // Zeitpunkt, ab dem gegen r gestimmt wird
    if (r.vote) return r.vote.at;
    const since = this._stall?.since ?? Infinity;
    if (r.bye) return since + this.opt.byeMs;
    // Fehlt sein Frame nicht, zählt nur, ob er überhaupt noch sendet (im Stillstand sendet jeder fünfmal je Sekunde).
    const from = r.have < this.turn ? since : Math.max(since, r.heard);
    const silent = from + (this._started ? this.opt.silentMs : r.present ? this.opt.loadMs : Infinity);
    return r.goneAt !== null ? Math.min(silent, Math.max(r.goneAt + this.opt.goneMs, since)) : silent;
  }
  _castVote(r, now, reason) {
    r.vote = { k: r.have, round: Math.max(this._cancel[r.slot] ?? 0, r.cancelled ?? 0) + 1, at: now }; r.reason = reason; this._dirty = true;
  }
  _votes(now) {
    if (this._alone || this._stopped || !this.room.connected || this.me.aiFrom <= this.turn) return;
    const act = [...this.others.values()].filter(r => r.aiFrom === Infinity);
    if (this._stall && now > this._grace) for (const r of act) if (!r.vote && now >= this._dropAt(r)) this._castVote(r, now, 'gone');
    const voted = act.filter(r => r.vote), rest = act.filter(r => !r.vote), leader = rest.every(r => r.slot > this.localSlot);
    if (leader) {
      // Rücknahme: der Vermisste liefert wieder, und es ist noch nichts beschlossen
      for (const r of voted) if (r.reason === 'gone' && r.present && !r.bye && r.lastTurn > r.vote.k && !this._complete(voted, rest)) { this._cancel[r.slot] = r.vote.round; r.vote = null; r.seen = null; r.n = -1; this._dirty = true; return; }
      if (voted.length && this._complete(voted, rest)) {
        for (const r of voted) this._adopt(r, Math.max(r.vote.k, ...rest.map(o => o.votes[r.slot][0])));
      }
    } else {
      const boss = rest.reduce((a, b) => a.slot < b.slot ? a : b);
      for (const r of voted) if ((boss.cancel[r.slot] ?? 0) >= r.vote.round) { r.cancelled = boss.cancel[r.slot]; r.vote = null; r.seen = null; r.n = -1; this._dirty = true; }
    }
    // Beschlüsse anderer übernehmen: vom Leitenden, oder wenn die Hälfte der übrigen sie schon hat. Immer nur mit eigener Stimme.
    const boss = leader ? null : rest.reduce((a, b) => a.slot < b.slot ? a : b), need = Math.max(1, Math.ceil(rest.length / 2)), tally = new Map();
    for (const o of rest) for (const [s, k] of o.log) {
      const key = s + ':' + k, e = tally.get(key) ?? { s, k, n: 0, boss: false }; e.n++; if (o === boss) e.boss = true; tally.set(key, e);
    }
    for (const e of tally.values()) {
      if (e.s === this.localSlot) { if (e.n > rest.length / 2) this._stopWith('removed', T('Du warst zu lange nicht erreichbar. Der Computer hat deine Armee übernommen.')); continue; }
      const r = this.others.get(e.s); if (!r || r.aiFrom !== Infinity || !r.vote || !(e.boss || e.n >= need)) continue;
      if (e.k >= r.vote.k && e.k <= r.vote.k + 2 * this.opt.panicDelay) this._adopt(r, e.k);
    }
    // fehlende Frames eines Ersetzten aus der Weitergabe
    for (const o of this.others.values()) {
      if (!o.relay) continue; const [s, from, text] = o.relay, r = this.others.get(s); if (!r || r === o || r.aiFrom === Infinity) continue;
      text.split('|').forEach((w, i) => { const t = from + i; if (t === r.have + 1 && t < r.aiFrom) { r.frames.set(t, validFrame(w) ? w : ''); r.have = t; } });
    }
  }
  _complete(voted, rest) {
    return rest.every(o => voted.every(r => { const v = o.votes[r.slot]; return v && v[1] === r.vote.round && Math.abs(v[0] - r.vote.k) <= 2 * this.opt.panicDelay; }));
  }
  _adopt(r, k) {
    r.aiFrom = k + 1; if (!this._log.some(e => e[0] === r.slot)) this._log.push([r.slot, k]);
    if (r.aiFrom < this.turn) this._stopWith('desync', DESYNC_TEXT);          // dürfte nie passieren: schon mit späteren Befehlen gerechnet
    this._dirty = true;
  }

  // ---- Prüfsummen -------------------------------------------------------------------------------------------------
  _hashes(now) {
    if (this._stopped || this._alone) return;
    for (const [t, h] of this._own) {
      if (t <= (this._checked ?? -1)) continue;
      const rs = [...this.others.values()].filter(r => r.aiFrom > t), known = rs.filter(r => r.hashes.has(t));
      const bad = known.filter(r => r.hashes.get(t) !== h);
      if (!bad.length) { if (known.length === rs.length) this._checked = t; continue; }
      this._hashDue ??= now + 3000;
      if (known.length < rs.length && now < this._hashDue) return;
      this._hashDue = null; this._checked = t;
      const count = new Map([[h, 1]]); for (const r of known) count.set(r.hashes.get(t), (count.get(r.hashes.get(t)) ?? 0) + 1);
      const total = known.length + 1, mine = count.get(h);
      this._desync = { tick: t * this.opt.turnTicks, text: DESYNC_TEXT, slots: bad.map(r => r.slot) };
      if (mine > total / 2) { for (const r of bad) if (!r.vote && r.aiFrom === Infinity) { this._castVote(r, now, 'desync'); this._notice(T`Der Spielstand von ${r.name} weicht ab. Der Computer übernimmt.`, 'warn'); } this._desync = null; }
      else this._stopWith('desync', DESYNC_TEXT);
      return;
    }
  }

  // ---- Eingabeverzögerung und Takt anpassen ------------------------------------------------------------------------
  _ring10Reset() { for (const r of this.others.values()) r.ring.length = 0; }
  _margins(now) {                                          // Wie lange vor der Zuggrenze war der Frame da? Fehlt er, wird bei Ankunft gemessen.
    for (const r of this.others.values()) {
      if (r.aiFrom <= this.turn) continue;
      r.due = null;
      if (r.arrived.has(this.turn)) this._margin(r, now - r.arrived.get(this.turn)); else r.due = { t: this.turn, at: now };
    }
  }
  _margin(r, ms) { r.ring.push(ms); if (r.ring.length > 10) r.ring.shift(); }
  _marginText() {
    let s = '';
    for (let i = 0; i < 12; i++) {
      const r = this.others.get(i); if (!r || !r.ring.length) { s += '..'; continue; }
      s += Math.max(0, Math.min(1295, Math.round(Math.min(...r.ring) / M_STEP) + M_OFF)).toString(36).padStart(2, '0');
    }
    return s;
  }
  _marginOf(r, slot) { const s = r.margins?.slice(slot * 2, slot * 2 + 2); return s && /^[0-9a-z]{2}$/.test(s) ? (parseInt(s, 36) - M_OFF) * M_STEP : null; }
  _adapt(now) {
    for (const r of this.others.values()) if (r.due && r.arrived.has(r.due.t)) { this._margin(r, r.due.at - r.arrived.get(r.due.t)); r.due = null; }
    if (!this._started || this._alone) return;
    const alive = this._alive().filter(r => r !== this.me); let worst = Infinity; const ahead = [];
    for (const r of alive) {
      const m = this._marginOf(r, this.localSlot); if (m !== null) worst = Math.min(worst, m);
      if (m !== null && r.ring.length) r.ping = Math.max(1, Math.round((this.delay + r.delay) * this.turnMs - m - Math.min(...r.ring)));
      if (r.present && !r.bye) ahead.push(r.k - (this.turn * this.opt.turnTicks + this.tickInTurn));
    }
    // Hinterher? Der Median der anderen gilt, ein einzelner falscher Wert treibt das Spiel nicht an.
    ahead.sort((a, b) => a - b); const behind = ahead.length ? ahead[ahead.length >> 1] : 0;
    this._rate = behind >= 16 ? 6 : behind >= 8 ? 2 : behind >= 3 ? 1.15 : 1;
    if (this.delay > this.stats.delayMax) this.stats.delayMax = this.delay;
    if (worst === Infinity || now < this._delayHold || this._stall && now - this._stall.since > 1500) return;
    if (worst < 15) {
      this._lowSince = null;
      const cap = worst < -100 || this.delay >= this.opt.maxDelay && worst < 0 ? this.opt.panicDelay : this.opt.maxDelay;
      const next = Math.min(cap, this.delay + Math.max(1, Math.ceil((30 - worst) / this.turnMs)), this.delay + 2);
      if (next > this.delay) { this.delay = next; if (now - this._lastLower < 20000) this._lowNeed = Math.min(60000, this._lowNeed * 2); }
      this._delayHold = now + 3500; this._ring10Reset();
    } else if (worst > this.turnMs + 30 && this.delay > this.opt.minDelay) {
      this._lowSince ??= now;
      if (now - this._lowSince > this._lowNeed) { this.delay--; this._lastLower = now; this._lowSince = null; this._delayHold = now + 3500; }
    } else this._lowSince = null;
  }
}
const DESYNC_TEXT = T('Die Spielstände der Spieler stimmen nicht mehr überein. Das Spiel kann nicht fortgesetzt werden. Bitte startet eine neue Runde.');
function joinNames(a) { return a.length < 2 ? a[0] ?? '' : a.slice(0, -1).join(', ') + T(' und ') + a[a.length - 1]; }
