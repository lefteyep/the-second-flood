// Testwelt mit künstlicher Uhr: n Tabs, jeder mit eigenem Transport (Verzögerung, Streuung, Verlust, 30 Sendungen/s, Bildtakt für onPeers).
import { BusTransport } from '../../game/js/net/transport.js';
import { Lobby } from '../../game/js/net/lobby.js';
export const CATALOG = { Human: ['HE_Captain', 'HE_StormMage', 'HE_WarPriest'], Orc: ['HE_Warlord', 'HE_BladeDancer', 'HE_Shaman'] };
export function rng(seed) { let a = seed >>> 0; return () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
export class World {
  constructor(seed = 1) { this.time = 1000; this.tabs = []; this.subs = new Set(); this.random = rng(seed); this.bus = { post: m => { const c = structuredClone(m); for (const f of [...this.subs]) f(c); }, on: f => { this.subs.add(f); return () => this.subs.delete(f); } }; }
  add(name, { lag = 40, jitter = 10, loss = 0, version = 'test' } = {}) {
    const tab = { name, frozen: false, closed: false, hidden: false, nextFrame: 0, nextLobby: 0, rafs: [], wake: null, session: null, match: null, ended: null };
    const now = () => this.time;
    tab.t = new BusTransport({ bus: this.bus, now, random: rng(this.random() * 1e9), lag, jitter, loss, id: 'tab' + this.tabs.length + 'xyz', raf: f => tab.rafs.push(f) });
    tab.lobby = new Lobby({ transport: tab.t, version, catalog: CATALOG, nickname: name, clock: { now, manual: true } });
    tab.lobby.onStart(m => { tab.match = m; }); this.tabs.push(tab); return tab;
  }
  close(tab) { tab.closed = true; tab.t.leave(); tab.frozen = true; }                 // Tab zu
  kill(tab) { tab.closed = true; tab.frozen = true; tab.t.setConnected(false); }       // Rechner aus: kein Abschied
  step(ms = 4) {
    this.time += ms;
    for (const tab of this.tabs) {
      if (tab.frozen) continue;
      tab.t.tick(this.time);
      if (this.time >= tab.nextFrame) {                                               // 60 Bilder/s; verdeckt: nur Worker-Takt 25 ms und kein Bildtakt
        tab.nextFrame = this.time + (tab.hidden ? 25 : 16.7);
        if (!tab.hidden) for (const f of tab.rafs.splice(0)) f();
        if (tab.session) { if (tab.hidden) tab.session._pump(); else { tab.session.update(16.7); tab.onFrame?.(tab); } }
      }
      if (this.time >= tab.nextLobby) { tab.nextLobby = this.time + 100; tab.lobby._tick(); }
    }
  }
  run(ms, until) { const end = this.time + ms; while (this.time < end) { this.step(); if (until?.()) return true; } return !until; }
  // Aktionen sind async, die Uhr läuft daneben
  async act(p, ms = 9000) { let done = false, v; p.then(x => { done = true; v = x; }); const end = this.time + ms; while (!done && this.time < end) { this.step(); await null; await null; } return v; }
}
export async function startMatch(w, tabs, makeSim, { teamSize = 3, ai = 'none', options } = {}) {
  const host = tabs[0]; let r = await w.act(host.lobby.create({ teamSize, ai })); if (!r.ok) throw new Error('create ' + r.text);
  w.run(1500); const code = host.lobby.state.room.code;
  for (const t of tabs.slice(1)) { r = await w.act(t.lobby.join(code)); if (!r?.ok) throw new Error('join ' + JSON.stringify(r)); }
  w.run(2500); if (tabs.length === 2) tabs[1].lobby.setTeam(1); w.run(2500);
  for (const t of tabs) t.lobby.setReady(true); w.run(20000, () => host.lobby._refresh() ?? host.lobby.state.room.canStart);
  r = host.lobby.start(); if (!r.ok) throw new Error('start ' + r.text);
  if (!w.run(8000, () => tabs.every(t => t.match))) throw new Error('nicht alle gestartet');
  for (const t of tabs) { t.sim = makeSim(t.match); t.session = t.lobby.createSession(t.sim, options); t.session.setReady(); }
  return code;
}
