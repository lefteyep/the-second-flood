// Kleine Karte der neuen Oberfläche: ruhiger, dunkler Untergrund, die Brücke dreht sich im Bild mit.
import { MAP, TEAM_COLORS, CORNERS } from '../shared/map.js';
import { hiddenFrom } from '../ui/sicht.js';
import { istAmboss, schlacke, amboss } from '../ui/karte-amboss.js';
import { istHafen, hafen } from '../ui/karte-hafen.js';
import { istOchse, ochse } from '../ui/karte-ochse.js';
import { istHirsch, hirsch } from '../ui/karte-hirsch.js';
import { istGlocke, grab, glocke } from '../ui/karte-glocke.js';
import { istKiefer, wueste, kiefer } from '../ui/karte-kiefer.js';
import { istFalke, falke } from '../ui/karte-falke.js';
import { bildUrl } from '../ui/dom.js';
const S = 512, half = MAP.half, K = S / (2 * half), P = v => (v + half) * K, C = S / 2;
export function createMap(canvas, { onMove, onOrder, onPing, mode }) {
  const g = canvas.getContext('2d'), pings = []; let drag = false, art = null;
  const base = document.createElement('canvas'); base.width = base.height = S; let ecken = '';
  function paint() {                                          // Untergrund ohne Brücke
    const c = base.getContext('2d'); c.fillStyle = '#23271f'; c.fillRect(0, 0, S, S); if (art) { c.filter = 'saturate(.72) contrast(1.05)'; c.drawImage(art, 0, 0, S, S); c.filter = 'none'; }
    const w = c.createRadialGradient(C, C, 16 * K, C, C, 46 * K); w.addColorStop(0, '#15394a'); w.addColorStop(.8, '#0f2a38'); w.addColorStop(1, '#0a161d'); c.fillStyle = w; c.beginPath(); c.arc(C, C, MAP.canyonOuter * K, 0, 7); c.fill();
  } paint();
  /** Je Ecke ein Viertel aus dem Bild ihres Volks (tools/karte.mjs). Lädt nur die Völker der Partie; fehlt ein Bild, gilt das der Menschen */
  const lade = n => new Promise(ok => { const im = new Image(); im.onload = () => ok(im); im.onerror = () => ok(n === 'human' ? null : lade('human')); im.src = bildUrl(`karte-${n}.webp`); });
  async function grund(sim) {
    const v = CORNERS.map((_, t) => (sim.players[t * 3]?.race || 'Human').toLowerCase()), k = v.join(); if (k === ecken) return; ecken = k;
    const b = Object.fromEntries(await Promise.all([...new Set(v)].map(async n => [n, await lade(n)]))); if (k !== ecken) return;
    const c = document.createElement('canvas'), h = S / 2, q = c.getContext('2d'); c.width = c.height = S;
    CORNERS.forEach(([x, z], t) => { const i = b[v[t]]; if (!i) return; const n = i.naturalWidth / 2, r = x > 0 ? 1 : 0, u = z > 0 ? 1 : 0; q.drawImage(i, r * n, u * n, n, n, r * h, u * h, h, h); }); art = c; paint();
  }
  const cross = grow => { const L = MAP.armOuter * K, a = (MAP.armHalfWidth + grow) * K; g.beginPath(); g.rect(-a, -L, 2 * a, 2 * L); g.rect(-L, -a, 2 * L, 2 * a); g.moveTo(MAP.discRadius * K, 0); g.arc(0, 0, MAP.discRadius * K, 0, 7); };
  const at = e => { const r = canvas.getBoundingClientRect(), q = (v, o, n) => Math.max(-half, Math.min(half, (v - o) / n * 2 * half - half)); return { x: q(e.clientX, r.left, r.width), z: q(e.clientY, r.top, r.height) }; };
  canvas.addEventListener('contextmenu', e => e.preventDefault());
  canvas.addEventListener('pointerdown', e => {
    e.preventDefault(); const p = at(e), m = mode(); if (e.button === 2 || (e.button === 0 && e.ctrlKey)) return onOrder(p.x, p.z, 'move'); if (e.button !== 0) return;
    if (m === 'ping' || e.altKey) return onPing(p.x, p.z); if (m === 'attack' || m === 'move') return onOrder(p.x, p.z, m); drag = true; try { canvas.setPointerCapture(e.pointerId); } catch { /* egal */ } onMove(p.x, p.z);
  });
  canvas.addEventListener('pointermove', e => { if (drag) { const p = at(e); onMove(p.x, p.z); } }); for (const n of ['pointerup', 'pointercancel']) canvas.addEventListener(n, () => { drag = false; });
  const diamond = (x, y, r) => { g.beginPath(); g.moveTo(x, y - r); g.lineTo(x + r, y); g.lineTo(x, y + r); g.lineTo(x - r, y); g.closePath(); };
  return {
    ping(x, z, color = '#f0cf8a') { pings.push({ x, z, color, t: performance.now() }); },
    draw(sim, me, view) {
      const W = Math.round(canvas.clientWidth * Math.min(2, devicePixelRatio || 1)); if (!W) return; if (canvas.width !== W) canvas.width = canvas.height = W; const now = performance.now(), team = Math.floor(me / 3), b = sim.bridge;
      grund(sim); g.setTransform(W / S, 0, 0, W / S, 0, 0); g.globalAlpha = 1; g.drawImage(base, 0, 0); const eisen = istAmboss(sim); if (eisen) schlacke(g, C, K); else if (istGlocke(sim)) grab(g, C, K); else if (istKiefer(sim)) wueste(g, C, K); else if (istFalke(sim)) falke(g, sim, C, K);
      g.save(); g.translate(C, C); g.rotate(b?.angle || 0); g.save(); cross(0); g.clip(); g.rotate(-Math.PI / 4); g.fillStyle = '#857b6e'; g.fillRect(-S, -S, 2 * S, 2 * S); if (art && !eisen) g.drawImage(art, -C, -C, S, S); g.restore(); // das Kartenbild zeigt die Brücke bei 45 Grad
      if (b?.state !== 'idle' && b?.enabled !== false) { g.fillStyle = `rgba(159,220,255,${b.state === 'warn' ? .12 + .22 * (1 + Math.sin(now / 160)) / 2 : .22})`; cross(0); g.fill(); } g.restore();
      if (istOchse(sim)) ochse(g, sim, C, K); else if (istHafen(sim)) hafen(g, sim, C, K); else if (istHirsch(sim)) hirsch(g, sim, C, K); else if (istGlocke(sim)) glocke(g, sim, C, K); else if (istKiefer(sim)) kiefer(g, sim, C, K);
      g.fillStyle = 'rgba(8,9,11,.34)'; g.fillRect(0, 0, S, S);
      if (sim.flut?.laeuft && sim.flut.front > -82) { const F = sim.flut, s = sim.time - F.t0, y = Math.min(S, P(F.front)); g.globalAlpha = s > 72 ? Math.max(0, 1 - (s - 72) / 6) : 1; g.fillStyle = 'rgba(70,86,84,.93)'; g.fillRect(0, 0, S, y); g.fillStyle = '#dfe4de'; if (y < S) g.fillRect(0, y - 9, S, 9); g.globalAlpha = 1; }
      const ct = sim.center?.team; if (eisen) amboss(g, sim, C, K); else if (ct >= 0 && !istOchse(sim) && !istHafen(sim) && !istHirsch(sim) && !istGlocke(sim) && !istKiefer(sim)) { g.strokeStyle = TEAM_COLORS[ct]; g.lineWidth = 3; g.globalAlpha = .9; g.beginPath(); g.arc(C, C, MAP.discRadius * K, 0, 7); g.stroke(); g.globalAlpha = 1; }
      const heroes = []; for (const u of sim.units.values()) { if (hiddenFrom(u, team)) continue; if (u.kind === 'hero') { heroes.push(u); continue; } g.beginPath(); g.arc(P(u.x), P(u.z), u.slot === me ? 5 : 4.2, 0, 7); g.fillStyle = TEAM_COLORS[u.team]; g.fill(); if (u.slot === me) { g.strokeStyle = '#fff'; g.lineWidth = 1.6; g.stroke(); } }
      for (const q of sim.barracks) { diamond(P(q.x), P(q.z), 14); g.fillStyle = q.alive ? TEAM_COLORS[q.team] : '#2a2c2f'; g.strokeStyle = '#0b0d10'; g.lineWidth = 5; g.stroke(); g.fill(); if (q.slot === me) { g.strokeStyle = '#efe8d8'; g.lineWidth = 2; g.stroke(); } }
      heroes.sort((x, y) => (x.slot === me) - (y.slot === me)); for (const u of heroes) { const mine = u.slot === me; g.beginPath(); g.arc(P(u.x), P(u.z), mine ? 10 : 8, 0, 7); g.fillStyle = mine ? '#fff' : TEAM_COLORS[u.team]; g.strokeStyle = '#0b0d10'; g.lineWidth = 6; g.stroke(); g.fill(); g.strokeStyle = mine ? TEAM_COLORS[u.team] : '#efe8d8'; g.lineWidth = mine ? 4.5 : 2; g.stroke(); }
      const c = view?.ground4?.(); if (c) { g.beginPath(); c.forEach((p, i) => (i ? g.lineTo(P(p.x), P(p.z)) : g.moveTo(P(p.x), P(p.z)))); g.closePath(); g.strokeStyle = 'rgba(0,0,0,.55)'; g.lineWidth = 5; g.stroke(); g.strokeStyle = '#efe8d8'; g.lineWidth = 2.4; g.stroke(); }
      for (let i = pings.length; i--;) { const p = pings[i], t = (now - p.t) / 2600; if (t > 1) { pings.splice(i, 1); continue; } g.strokeStyle = p.color; g.globalAlpha = 1 - t; g.lineWidth = 5; g.beginPath(); g.arc(P(p.x), P(p.z), 8 + 44 * (t * 3 % 1), 0, 7); g.stroke(); g.globalAlpha = 1; }
    },
  };
}
