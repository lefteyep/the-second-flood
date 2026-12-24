// Kleine Karte: Untergrund, Brücke, Einheiten, Kameraausschnitt, Zeichen.
import { MAP, TEAM_COLORS, OBSTACLES, CORNERS } from '../shared/map.js';
import { ASSET } from './dom.js';
import { hiddenFrom } from './sicht.js';
import { istAmboss, schlacke, amboss } from './karte-amboss.js';
import { istHafen, hafen } from './karte-hafen.js';
import { istOchse, ochse } from './karte-ochse.js';
import { istHirsch, hirsch } from './karte-hirsch.js';
import { istGlocke, grab, glocke } from './karte-glocke.js';
import { istKiefer, wueste, kiefer } from './karte-kiefer.js';
import { istFalke, falke } from './karte-falke.js';
const team0 = me => Math.floor(me / 3);
const S = 512, half = MAP.half, K = S / (2 * half), P = v => (v + half) * K;
function painted() {                                         // Ersatz, bis die Bilder da sind
  const c = document.createElement('canvas'); c.width = c.height = S; const g = c.getContext('2d');
  g.fillStyle = '#3c4433'; g.fillRect(0, 0, S, S); const r = (x, z, a, b, f) => { g.fillStyle = f; g.fillRect(P(x) - a * K / 2, P(z) - b * K / 2, a * K, b * K); };
  for (let i = 0; i < 900; i++) { g.fillStyle = `rgba(${40 + Math.random() * 40},${48 + Math.random() * 30},36,.35)`; const s = 4 + Math.random() * 16; g.fillRect(Math.random() * S, Math.random() * S, s, s); }
  for (const q of [-1, 1]) { r(0, q * MAP.sideRoad, 150, 10, '#8a7c65'); r(q * MAP.sideRoad, 0, 10, 150, '#8a7c65'); }
  for (const a of [-1, 1]) for (const b of [-1, 1]) { g.fillStyle = '#6d6a62'; g.beginPath(); g.arc(P(a * 62), P(b * 62), 20 * K, 0, 7); g.fill(); }
  g.fillStyle = '#18222c'; g.beginPath(); g.arc(P(0), P(0), MAP.canyonOuter * K, 0, 7); g.fill();
  for (const o of OBSTACLES) { g.fillStyle = o.kind ? '#5c5a55' : '#26351f'; g.beginPath(); g.arc(P(o.x), P(o.z), o.r * K * 1.3, 0, 7); g.fill(); }
  return c;
}
export function createMinimap(canvas, { onMove, onOrder, onPing, mode }) {
  let bg = painted(), fertig = '', bereit = null;   // je Ecke ein Viertel aus dem Bild ihres Volks, von oben aus der echten Arena gezeichnet
  // tools/karte.mjs; lädt nur die Völker der Partie. Als ImageBitmap, weil ein <img> erst beim ersten Zeichnen entpackt wird: vier davon hielten das erste Bild der Partie 80 ms an
  const bilder = {}, hole = n => fetch(ASSET + `karte-${n}.webp`).then(r => { if (!r.ok) throw new Error('fehlt'); return r.blob(); }).then(b => createImageBitmap(b)), bild = n => bilder[n] ||= hole(n).catch(() => n === 'human' ? null : bild('human'));
  const grund = sim => {
    const v = CORNERS.map((_, t) => (sim.players[t * 3]?.race || 'Human').toLowerCase()), k = v.join(); if (k === fertig) return bereit; fertig = k;
    return bereit = Promise.all(v.map(bild)).then(v => {
      if (k !== fertig || v.some(i => !i)) return; const c = document.createElement('canvas'), h = S / 2; c.width = c.height = S; const q = c.getContext('2d');
      CORNERS.forEach(([x, z], t) => { const i = v[t], n = i.width / 2, a = x > 0 ? 1 : 0, b = z > 0 ? 1 : 0; q.drawImage(i, a * n, b * n, n, n, a * h, b * h, h, h); }); bg = c; for (const i of new Set(v)) i.close(); for (const n in bilder) delete bilder[n];
    });
  };
  const g = canvas.getContext('2d'), pings = []; let drag = false, weg = [], wegT = -9;
  const at = e => { const r = canvas.getBoundingClientRect(); return { x: Math.max(-half, Math.min(half, (e.clientX - r.left) / r.width * 2 * half - half)), z: Math.max(-half, Math.min(half, (e.clientY - r.top) / r.height * 2 * half - half)) }; };
  canvas.addEventListener('contextmenu', e => e.preventDefault());
  canvas.addEventListener('pointerdown', e => {
    e.preventDefault(); const p = at(e); if (e.button === 2 || (e.button === 0 && e.ctrlKey)) return onOrder(p.x, p.z, 'move');
    if (e.button !== 0) return; const m = mode(); if (m === 'ping' || e.altKey) return onPing(p.x, p.z); if (m === 'attack' || m === 'move') return onOrder(p.x, p.z, m); drag = true; try { canvas.setPointerCapture(e.pointerId); } catch { /* egal */ } onMove(p.x, p.z);
  });
  canvas.addEventListener('pointermove', e => { if (drag) { const p = at(e); onMove(p.x, p.z); } });
  for (const n of ['pointerup', 'pointercancel']) canvas.addEventListener(n, () => { drag = false; });
  return {
    /** fertig, sobald der Untergrund steht; hinter dem Ladebild abwarten */
    vorbereiten: sim => grund(sim),
    ping(x, z, color = '#ffe08a') { pings.push({ x, z, color, t: performance.now(), dur: 2600 }); },
    /** Ziel eines Befehls: ein ruhiger Ring, der sich in 1,6 s zusammenzieht */
    order(x, z, attack) { for (let i = pings.length; i--;) if (pings[i].order) pings.splice(i, 1); pings.push({ x, z, color: attack ? '#ff6a4a' : '#8fe07a', t: performance.now(), dur: 1600, order: true }); },
    draw(sim, me, view, w, h) {
      const d = Math.min(2, devicePixelRatio || 1), W = Math.round(canvas.clientWidth * d); if (!W) return; if (canvas.width !== W) canvas.width = canvas.height = W; const s = W / S;
      g.setTransform(s, 0, 0, s, 0, 0); g.globalAlpha = 1; grund(sim); g.drawImage(bg, 0, 0, S, S); g.fillStyle = 'rgba(8,10,16,.16)'; g.fillRect(0, 0, S, S);
      const eisen = istAmboss(sim); if (eisen) schlacke(g, S / 2, K); else if (istGlocke(sim)) grab(g, S / 2, K); else if (istKiefer(sim)) wueste(g, S / 2, K); else if (istFalke(sim)) falke(g, sim, S / 2, K);
      const b = sim.bridge; g.save(); g.translate(S / 2, S / 2); g.rotate(b?.angle || 0); const L = MAP.armOuter * K, A = MAP.armHalfWidth * K; g.fillStyle = b?.state === 'warn' ? (performance.now() % 600 < 300 ? '#e9c06a' : '#9d907a') : b?.state === 'turn' ? '#c9b070' : '#9b9184'; g.strokeStyle = 'rgba(20,16,12,.75)'; g.lineWidth = 2.5; g.beginPath();
      g.moveTo(-A, -L); g.lineTo(A, -L); g.lineTo(A, -A); g.lineTo(L, -A); g.lineTo(L, A); g.lineTo(A, A); g.lineTo(A, L); g.lineTo(-A, L); g.lineTo(-A, A); g.lineTo(-L, A); g.lineTo(-L, -A); g.lineTo(-A, -A); g.closePath(); g.fill(); g.stroke(); g.restore();
      // Weg der eigenen Verstärkung, vor der Drehung zusätzlich der nächste gestrichelt
      if (sim.route && Math.abs(sim.time - wegT) > 1) { wegT = sim.time; weg = sim.players[me]?.alive ? [sim.route(me), b?.state === 'warn' ? sim.route(me, true) : null] : []; }
      weg.forEach((l, i) => { if (!l?.length) return; g.beginPath(); l.forEach((p, k) => k ? g.lineTo(P(p.x), P(p.z)) : g.moveTo(P(p.x), P(p.z))); g.setLineDash(i ? [9, 8] : []); g.lineJoin = 'round'; g.strokeStyle = 'rgba(6,8,12,.55)'; g.lineWidth = 6; g.stroke(); g.strokeStyle = i ? '#ffd27a' : TEAM_COLORS[team0(me)]; g.globalAlpha = i ? .9 : .6; g.lineWidth = 2.6; g.stroke(); g.globalAlpha = 1; g.setLineDash([]); });
      const ct = sim.center?.team; if (eisen) amboss(g, sim, S / 2, K); else if (istOchse(sim)) ochse(g, sim, S / 2, K); else if (istHafen(sim)) hafen(g, sim, S / 2, K); else if (istHirsch(sim)) hirsch(g, sim, S / 2, K); else if (istGlocke(sim)) glocke(g, sim, S / 2, K); else if (istKiefer(sim)) kiefer(g, sim, S / 2, K); else { g.fillStyle = '#857b6e'; g.beginPath(); g.arc(S / 2, S / 2, MAP.discRadius * K, 0, 7); g.fill(); g.strokeStyle = ct >= 0 ? TEAM_COLORS[ct] : 'rgba(20,16,12,.75)'; g.lineWidth = ct >= 0 ? 5 : 2.5; g.stroke(); g.fillStyle = '#7cc8ff'; g.beginPath(); g.arc(S / 2, S / 2, 9, 0, 7); g.fill(); }
      const heroes = [], team = Math.floor(me / 3);
      for (const u of sim.units.values()) { if (hiddenFrom(u, team)) continue; if (u.kind === 'hero') { heroes.push(u); continue; } const r = u.slot === me ? 4.6 : 4; g.fillStyle = 'rgba(0,0,0,.75)'; g.fillRect(P(u.x) - r - 1.2, P(u.z) - r - 1.2, r * 2 + 2.4, r * 2 + 2.4); g.fillStyle = u.slot === me ? '#eaf6ff' : TEAM_COLORS[u.team]; g.fillRect(P(u.x) - r, P(u.z) - r, r * 2, r * 2); if (u.slot === me) { g.fillStyle = TEAM_COLORS[u.team]; g.fillRect(P(u.x) - r + 2, P(u.z) - r + 2, r * 2 - 4, r * 2 - 4); } }
      for (const q of sim.barracks) { const x = P(q.x), z = P(q.z), r = 13; g.beginPath(); g.moveTo(x, z - r * 1.15); g.lineTo(x + r, z - r * .2); g.lineTo(x + r, z + r); g.lineTo(x - r, z + r); g.lineTo(x - r, z - r * .2); g.closePath(); g.fillStyle = q.alive ? TEAM_COLORS[q.team] : '#4a4a4e'; g.strokeStyle = '#0a0a0c'; g.lineWidth = 3.5; g.fill(); g.stroke(); if (q.slot === me) { g.strokeStyle = '#fff3cf'; g.lineWidth = 1.8; g.stroke(); } }
      for (const u of heroes) { const x = P(u.x), z = P(u.z), r = u.slot === me ? 12.5 : 10.5; g.beginPath(); g.arc(x, z, r, 0, 7); g.fillStyle = '#0a0a0c'; g.fill(); g.beginPath(); g.arc(x, z, r - 2, 0, 7); g.fillStyle = TEAM_COLORS[u.team]; g.fill(); g.strokeStyle = u.slot === me ? '#fff' : '#ffe2a0'; g.lineWidth = u.slot === me ? 3.2 : 2; g.stroke(); const a = Math.atan2(u.dz, u.dx); g.beginPath(); g.moveTo(x + Math.cos(a) * (r + 7), z + Math.sin(a) * (r + 7)); g.lineTo(x + Math.cos(a + .5) * (r + 1), z + Math.sin(a + .5) * (r + 1)); g.lineTo(x + Math.cos(a - .5) * (r + 1), z + Math.sin(a - .5) * (r + 1)); g.fillStyle = '#fff'; g.fill(); }
      const c = view?.ground4?.(w, h); if (c) { g.beginPath(); c.forEach((p, i) => i ? g.lineTo(P(p.x), P(p.z)) : g.moveTo(P(p.x), P(p.z))); g.closePath(); g.strokeStyle = 'rgba(0,0,0,.8)'; g.lineWidth = 5; g.stroke(); g.strokeStyle = '#fff'; g.lineWidth = 2.4; g.stroke(); }
      const now = performance.now(); for (let i = pings.length; i--;) { const p = pings[i], t = (now - p.t) / p.dur; if (t > 1) { pings.splice(i, 1); continue; } g.strokeStyle = p.color; g.globalAlpha = 1 - t; g.lineWidth = 5; g.beginPath(); g.arc(P(p.x), P(p.z), p.order ? 26 - 16 * t : 8 + 44 * ((t * 3) % 1), 0, 7); g.stroke(); g.globalAlpha = 1; }
    },
  };
}
