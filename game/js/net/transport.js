// Transport: "jeder hat ein kleines Zustandsobjekt, alle sehen alle". Zwei Ausführungen mit gleicher Form:
//   RoomTransport  die Fähigkeit `room` von claude.ai (nur Presence, die darf jeder setzen)
//   BusTransport   für Tests: BroadcastChannel (mehrere Tabs) oder ein Bus im Speicher (Node), mit künstlicher Verzögerung und Verlust
// Form: { me, connected, dead, peers() -> [{id, state, at}], onPeers(fn), onConnection(fn), setState(patch) -> bool, join(name) -> Promise<Transport>, leave() }
// setState mischt Felder (null löscht), wird zusammengefasst und immer ganz verschickt. Zwischenstände können fehlen.
import { LIMIT_BYTES, Listeners, bytesOf, createTicker, isObj, randomInt } from './util.js';

class Mirror {                                             // eigener Zustand mit 4-KiB-Grenze
  constructor() { this.state = {}; this.bytes = 2; this.peak = 0; }
  merge(patch) {
    const next = { ...this.state };
    for (const k in patch) if (patch[k] === null || patch[k] === undefined) delete next[k]; else next[k] = patch[k];
    const b = bytesOf(next); if (b > LIMIT_BYTES) return false;
    this.state = next; this.bytes = b; if (b > this.peak) this.peak = b; return true;
  }
}

// ---- claude.ai ---------------------------------------------------------------------------------------------------
const RETRY = new Set(['limit_reached', 'upstream_error']);
export class RoomTransport {
  constructor(room, root = null, name = null) {
    this.kind = 'room'; this._root = root; this._name = name; this._mirror = new Mirror(); this._peersL = new Listeners(); this._connL = new Listeners();
    this._cache = new WeakMap(); this._snap = null; this._list = []; this._me = null; this.dead = null; this._left = false; this._bind(room);
  }
  _bind(room) {
    this._room = room;
    const err = e => this._lost(e?.code ?? 'upstream_error', room);
    this._off = [room.onPeers(() => this._peersL.emit(this.peers()), err), room.onConnection(c => this._connL.emit(c), err)];
  }
  get me() { if (!this._me) this._me = this._root?.me ?? this._room.peers().find(p => p.sameTab)?.peer ?? null; return this._me; }
  get connected() { return !this.dead && !this._rejoining && !!this._room.connected(); }
  get stateBytes() { return this._mirror.bytes; }
  peers() {
    const src = this._room.peers(); if (src === this._snap) return this._list;
    this._snap = src; this._list = [];
    for (const p of src) {
      if (p.kind !== 'viewer') continue;
      let q = this._cache.get(p); if (!q) { q = { id: p.peer, state: isObj(p.presence) ? p.presence : {}, at: p.updatedAt }; this._cache.set(p, q); }
      this._list.push(q);
    }
    return this._list;
  }
  onPeers(fn) { return this._peersL.add(fn); }
  onConnection(fn) { return this._connL.add(fn); }
  setState(patch) {
    patch = JSON.parse(JSON.stringify(patch));             // reines JSON, unabhängig von späteren Änderungen
    if (this.dead || this._left || !this._mirror.merge(patch)) return false;
    if (!this._rejoining) this._room.presence(patch).catch(() => {});       // Verbindungsfehler melden die Zuhörer
    return true;
  }
  async join(name) { return new RoomTransport(await this._room.join(name), this, name); }
  async leave() {
    this._left = true; for (const f of this._off) f(); this._peersL.clear(); this._connL.clear();
    if (this._name) { try { await this._room.leave(); } catch { /* schon weg */ } } else this._room.presence(Object.fromEntries(Object.keys(this._mirror.state).map(k => [k, null]))).catch(() => {});
  }
  async _lost(code, room) {                                // Raum von der Plattform beendet: wenn sinnvoll, neu beitreten
    if (this._left || this.dead || this._rejoining || room !== this._room) return;
    if (this._name && RETRY.has(code) && this._root && !this._root.dead) {
      this._rejoining = true; this._connL.emit(false);
      for (let i = 0; i < 15 && !this._left; i++) {
        await new Promise(r => setTimeout(r, 1500 + i * 200));
        try {
          const next = await this._root._room.join(this._name);
          if (this._left) { next.leave().catch(() => {}); return; }
          this._rejoining = false; for (const f of this._off) f(); this._bind(next); next.presence(this._mirror.state).catch(() => {}); this._connL.emit(true); return;
        } catch (e) { if (!RETRY.has(e?.code)) break; }
      }
      this._rejoining = false;
    }
    this.dead = code; this._connL.emit(false);
  }
}

// ---- Test-Transport ----------------------------------------------------------------------------------------------
// bus: { post(msg), on(fn) -> off }.  tick(now) muss regelmäßig laufen (Browser: Worker-Takt, Node: Testuhr).
export class BusTransport {
  constructor({ bus, now, random = Math.random, lag = 0, jitter = 0, loss = 0, raf = null, id = null, root = null, name = '' }) {
    Object.assign(this, { kind: 'local', bus, now, random, lag, jitter, loss, raf, name, root });
    this.me = id ?? 'p' + randomInt(2 ** 31).toString(36) + randomInt(2 ** 31).toString(36);
    this._mirror = new Mirror(); this._n = 0; this._dirty = false; this._lastSend = -1e9; this._in = []; this._others = new Map(); this._list = null;
    this._peersL = new Listeners(); this._connL = new Listeners(); this.connected = true; this.dead = null; this._rooms = new Map(); this._pending = false; this._changed = true;
    this.stats = { sent: 0, bytes: 0, lost: 0 }; this._lastDue = new Map();
    this._off = bus.on(m => this._receive(m)); bus.post({ k: 'hi', room: name, from: this.me });
    this._self = { id: this.me, state: {}, at: now() };
  }
  get stateBytes() { return this._mirror.bytes; }
  _receive(m) {
    if (!isObj(m) || m.room !== this.name || m.from === this.me || typeof m.from !== 'string' || !this.connected) return;
    if (m.k === 's' && this.random() < this.loss) { this.stats.lost++; return; }
    let due = this.now() + this.lag + this.jitter * this.random(); const last = this._lastDue.get(m.from) ?? 0;
    if (due < last) due = last; this._lastDue.set(m.from, due);            // Reihenfolge je Absender bleibt
    this._in.push({ due, m });
  }
  tick(now = this.now()) {
    for (const r of this._rooms.values()) r.tick(now);
    if (!this.connected) return;
    if (this._in.length) {
      const rest = [];
      for (const e of this._in) if (e.due <= now) this._handle(e.m, now); else rest.push(e);
      this._in = rest;
    }
    for (const [id, p] of this._others) if (now - p.heard > 6000) { this._others.delete(id); this._mark(); }
    if ((this._dirty && now - this._lastSend >= 33) || now - this._lastSend >= 1000) this._post(now);
    if (this._changed && !this._pending) {
      this._changed = false; const go = () => { this._pending = false; this._peersL.emit(this.peers()); };
      if (this.raf) { this._pending = true; this.raf(go); } else go();
    }
  }
  _mark() { this._list = null; this._changed = true; }
  _post(now) {
    this._dirty = false; this._lastSend = now; this.stats.sent++; this.stats.bytes += this._mirror.bytes;
    this.bus.post({ k: 's', room: this.name, from: this.me, n: this._n, s: JSON.stringify(this._mirror.state) });
  }
  _handle(m, now) {
    if (m.k === 'hi') { this._dirty = true; return; }
    if (m.k === 'bye') { if (this._others.delete(m.from)) this._mark(); return; }
    const p = this._others.get(m.from);
    if (p && p.n >= m.n) { p.heard = now; return; }
    this._others.set(m.from, { n: m.n, heard: now, peer: Object.freeze({ id: m.from, state: JSON.parse(m.s), at: now }) }); this._mark();
  }
  peers() { return this._list ??= [this._self, ...[...this._others.values()].map(p => p.peer)]; }
  onPeers(fn) { this._changed = true; return this._peersL.add(fn); }
  onConnection(fn) { queueMicrotask(() => fn(this.connected)); return this._connL.add(fn); }
  setState(patch) {
    if (this._left || !this._mirror.merge(patch)) return false;
    this._n++; this._dirty = true; this._self = { id: this.me, state: JSON.parse(JSON.stringify(this._mirror.state)), at: this.now() }; this._mark(); return true;
  }
  setConnected(b) {                                         // Test: Leitung ziehen
    if (this.connected === b) return; this.connected = b; this._in = [];
    if (b) { this.bus.post({ k: 'hi', room: this.name, from: this.me }); this._dirty = true; const n = this.now(); for (const p of this._others.values()) p.heard = n; }
    for (const r of this._rooms.values()) r.setConnected(b);
    this._connL.emit(b);
  }
  async join(name) {
    const r = new BusTransport({ bus: this.bus, now: this.now, random: this.random, lag: this.lag, jitter: this.jitter, loss: this.loss, raf: this.raf, id: this.me, root: this, name });
    this._rooms.set(name, r); return r;
  }
  async leave() {
    if (this._left) return; this._left = true; for (const r of this._rooms.values()) r.leave();
    this.bus.post({ k: 'bye', room: this.name, from: this.me }); this._off(); this.root?._rooms.delete(this.name); this._stop?.(); this._peersL.clear(); this._connL.clear();
  }
}

function localTransport({ lag = 0, jitter = 0, loss = 0, channel = 'fw-net' }) {
  const bc = new BroadcastChannel(channel);
  const t = new BusTransport({ bus: { post: m => bc.postMessage(m), on: fn => { const h = e => fn(e.data); bc.addEventListener('message', h); return () => bc.removeEventListener('message', h); } },
    now: () => performance.now(), lag, jitter, loss, raf: f => requestAnimationFrame(f) });
  t._stop = createTicker(() => t.tick(), 10);
  addEventListener('pagehide', () => t.leave());
  return t;
}

// null = online hier nicht möglich. Kann lange dauern: nie das Menü darauf warten lassen.
export async function connectNet({ mode, lag, jitter, loss } = {}) {
  const q = new URLSearchParams(globalThis.location?.search ?? ''), num = (v, k) => v ?? (Number(q.get(k)) || 0);
  mode ??= q.get('net') === 'local' ? 'local' : 'room';
  try {
    if (mode === 'local') return typeof BroadcastChannel === 'function' ? localTransport({ lag: num(lag, 'lag'), jitter: num(jitter, 'jitter'), loss: num(loss, 'loss') }) : null;
    const room = await globalThis.claude?.use?.('room');
    return room ? new RoomTransport(room) : null;
  } catch { return null; }
}
