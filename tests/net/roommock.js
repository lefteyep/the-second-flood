// Nachbau von window.claude.use('room') für echte Seiten (docs/room.d.ts), eine Seite je Spieler, Leitung = BroadcastChannel.
// Nachgebildet: Presence wird zusammengefasst (30/s) und als ganzes Objekt verschickt, 4-KiB-Grenze, onPeers höchstens je Bildtakt (verdeckt: gar nicht),
// eigener Verzug je Empfänger mit Streuung, verlorene Zwischenstände, Neue bekommen den Stand, Abgang erst nach Verzug, Absturz erst nach 8 s.
(() => {
  const C = window.__roomCfg = { lag: 80, jitter: 40, loss: 0, up: 0, ...window.__roomCfg }, RO = performance.now.bind(performance), raf = window.requestAnimationFrame.bind(window);
  const S = window.__roomStats = { sent: 0, lost: 0, got: 0, delays: [] }, me = 'peer_' + Math.random().toString(36).slice(2, 12), bc = new BroadcastChannel('claude-room-mock'), rooms = new Map(); let online = true;
  window.__hiddenTab = false; window.requestAnimationFrame = f => raf(function g(t) { if (window.__hiddenTab) raf(g); else f(t); }); // verdeckt: kein Bild, der Aufruf bleibt stehen, bis der Tab wieder vorn ist
  const w = new Worker(URL.createObjectURL(new Blob(['setInterval(()=>postMessage(0),5)'], { type: 'text/javascript' })));
  const deepFreeze = o => { if (o && typeof o === 'object') { Object.freeze(o); for (const k in o) deepFreeze(o[k]); } return o; };
  class R {
    constructor(name) { this.name = name; this.mine = {}; this.self = null; this.others = new Map(); this.inbox = []; this.L = new Set(); this.CL = new Set(); this.dirty = true; this.last = -1e9; this.n = 0; this.gone = false; this.snap = null; this.changed = true; this.pending = false; this.refresh(); this.post({ k: 'hi' }); }
    post(m) { if (online || m.k === 'bye') bc.postMessage({ ...m, room: this.name, from: me, at: Date.now() }); }
    refresh() { this.self = Object.freeze({ peer: me, by: null, isMe: true, sameTab: true, kind: 'viewer', presence: deepFreeze(JSON.parse(JSON.stringify(this.mine))), updatedAt: Date.now() }); this.snap = null; this.changed = true; }
    recv(m) { if (this.gone || !online) return; if (m.k === 's' && Math.random() < C.loss) { S.lost++; return; } this.inbox.push({ due: RO() + C.lag + Math.random() * C.jitter, m }); }
    tick(now) {
      if (this.gone) return; if (online && (this.dirty && now - this.last >= 33 || now - this.last > 2500)) { this.dirty = false; this.last = now; S.sent++; this.post({ k: 's', n: this.n, s: JSON.stringify(this.mine) }); }
      const rest = []; for (const e of this.inbox) { if (e.due > now) { rest.push(e); continue; } const m = e.m; if (m.k === 'hi') { this.dirty = true; continue; } if (m.k === 'bye') { if (this.others.delete(m.from)) { this.snap = null; this.changed = true; } continue; }
        const o = this.others.get(m.from); if (o) o.heard = now; if (o && o.n >= m.n) continue; S.got++; S.delays.push(Date.now() - m.at); if (S.delays.length > 4000) S.delays.shift(); this.others.set(m.from, { n: m.n, heard: now, peer: Object.freeze({ peer: m.from, by: null, isMe: false, sameTab: false, kind: 'viewer', presence: deepFreeze(JSON.parse(m.s)), updatedAt: Date.now() }) }); this.snap = null; this.changed = true; } this.inbox = rest;
      for (const [id, o] of this.others) if (now - o.heard > 8000) { this.others.delete(id); this.snap = null; this.changed = true; }
      if (this.changed && !this.pending) { this.changed = false; this.pending = true; window.requestAnimationFrame(() => { this.pending = false; for (const f of this.L) f({ peers: this.peers(), joined: [], left: [], updated: [] }); }); if (window.__hiddenTab) this.pending = false; }
    }
    peers() { return this.snap ??= Object.freeze([this.self, ...[...this.others.values()].map(o => o.peer)]); }
    presence(patch) { if (this.gone) return Promise.reject({ code: 'closed' }); const n = { ...this.mine }; for (const k in patch) { if (patch[k] === undefined) return Promise.reject({ code: 'invalid_argument' }); if (patch[k] === null) delete n[k]; else n[k] = patch[k]; } if (new TextEncoder().encode(JSON.stringify(n)).length > 4096) return Promise.reject({ code: 'too_large' }); this.mine = JSON.parse(JSON.stringify(n)); this.n++; this.dirty = true; this.refresh(); return Promise.resolve(); }
    onPeers(f) { this.L.add(f); this.changed = true; return () => this.L.delete(f); }
    connected() { return online && !this.gone; } onConnection(f) { this.CL.add(f); queueMicrotask(() => f(this.connected())); return () => this.CL.delete(f); }
    emit() { return Promise.reject({ code: 'not_permitted' }); } on() { return () => {}; }
    async leave() { this.post({ k: 'bye' }); this.gone = true; rooms.delete(this.name); }
  }
  const make = n => { const r = new R(n); rooms.set(n, r); return r; }, root = make('');
  root.join = async n => { if (!/^[a-z0-9][a-z0-9_.-]{0,47}$/.test(n)) throw { code: 'invalid_argument' }; if (rooms.size > 16) throw { code: 'limit_reached' }; await new Promise(r => { const e = RO() + C.lag * 2; const t = () => RO() >= e ? r() : later.push(t); later.push(t); }); return rooms.get(n) ?? make(n); };
  const later = []; bc.onmessage = e => { const m = e.data; rooms.get(m.room)?.recv(m); }; w.onmessage = () => { const now = RO(); for (const f of later.splice(0)) f(); for (const r of rooms.values()) r.tick(now); };
  window.__setOnline = b => { online = b; for (const r of rooms.values()) { r.inbox = []; if (b) { r.dirty = true; r.post({ k: 'hi' }); const n = RO(); for (const o of r.others.values()) o.heard = n; } for (const f of r.CL) f(b); } };
  addEventListener('pagehide', () => { if (!window.__crash) for (const r of rooms.values()) r.post({ k: 'bye' }); });
  window.claude = { use: async n => { await new Promise(r => setTimeout(r, 300)); return n === 'room' ? root : null; } };
})();
