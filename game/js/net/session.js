// Wer treibt die Simulation an? BaseSession = gemeinsame Teile, LocalSession = Spiel gegen den Computer.
import { T } from '../texte/index.js';
import { Listeners } from './util.js';
import { encodeCommand, decodeCommand } from './codec.js';

export const TICK_MS = 50;                    // 20 Schritte je Sekunde
const EVENT_TICKS = 40;                       // höchstens 2 s Ereignisse aufheben

export class BaseSession {
  constructor({ sim, localSlot }) {
    this.sim = sim; this.localSlot = localSlot; this.online = false;
    this.alpha = 0; this.ended = null; this.paused = false; this.speed = 1;
    this._ev = []; this._feedback = new Listeners(); this._statusL = new Listeners(); this._acc = 0; this._afterOver = 0;
  }
  takeEvents() { const out = []; for (const e of this._ev) for (const x of e) out.push(x); this._ev.length = 0; return out; }
  onFeedback(fn) { return this._feedback.add(fn); }
  onStatus(fn) { return this._statusL.add(fn); }
  _tick(cmds) {
    this.sim.tick(cmds);
    const e = this.sim.events; this._ev.push(e && e.length ? e.slice() : []);
    if (this._ev.length > EVENT_TICKS) this._ev.shift();
    if (this.sim.over && !this.ended) this._end('over', this._overText());
  }
  _overText() {
    const me = this.sim.players?.[this.localSlot];
    return me && this.sim.winner === me.team ? T('Sieg! Alle gegnerischen Kasernen sind gefallen.') : T('Niederlage. Die Kasernen deines Teams sind gefallen.');
  }
  _end(reason, text) { if (this.ended) return; this.ended = { reason, text }; this._statusL.emit(this.status); }
  _prepare(cmd) {                                          // -> Liste kurzer Texte oder null
    if (this.ended || this.paused || !cmd || cmd.t === 'ai') return null;
    return encodeCommand(cmd);
  }
  _emitFeedback(cmd, delayMs) { this._feedback.emit({ ...cmd, p: this.localSlot, delayMs }); }
}

export class LocalSession extends BaseSession {
  constructor(o) { super(o); this._queue = []; this.setSpeed(o.speed ?? 1); }
  get status() {
    return { ping: 0, inputDelay: 0, waitingFor: [], waitingText: '', waitingSince: 0, dropIn: null, connected: true, desync: null, loading: null, players: [], notices: [], chat: [] };
  }
  submit(cmd) {
    const enc = this._prepare(cmd); if (!enc) return false;
    for (const s of enc) this._queue.push(decodeCommand(s, this.localSlot));     // gleicher Weg wie online: gleiche Rundung
    this._emitFeedback(cmd, 0); return true;
  }
  update(dtMs) {
    if (this.paused || !(dtMs > 0)) return 0;
    if (this.ended && (this.ended.reason !== 'over' || this._afterOver > 60)) return 0;
    this._acc += Math.min(dtMs, 250) * this.speed;          // nach einer langen Pause nicht alles nachholen
    let n = 0; const max = 8;
    while (this._acc >= TICK_MS && n < max) {
      const q = this._queue; this._queue = [];
      this._acc -= TICK_MS; n++;
      if (this.ended) this._afterOver++;
      this._tick(q);
    }
    if (this._acc > TICK_MS) this._acc = TICK_MS;           // Rechner zu langsam: Zeit fallen lassen statt aufstauen
    this.alpha = this._acc / TICK_MS;
    return n;
  }
  pause(b) { this.paused = !!b; this._statusL.emit(this.status); return true; }
  setSpeed(v) { if ([1, 1.5, 2].includes(v)) this.speed = v; return this.speed; }
  setReady() {}
  chat() { return false; }
  surrender() { this._end('surrender', T('Du hast aufgegeben.')); }
  leave() { this._end('left', ''); this._feedback.clear(); this._statusL.clear(); this._ev.length = 0; }
}
