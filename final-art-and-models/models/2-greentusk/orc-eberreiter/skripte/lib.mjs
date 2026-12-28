// open game from given source root, seeded random, gl counters
import { createRequire } from 'node:module'; import { spawn } from 'node:child_process';
const { chromium } = createRequire('/root/w/spiel/package.json')('playwright-core');
export async function game(root, { w = 1280, h = 720, t = 150, opts = {}, js = '' } = {}) {
  const port = 9000 + Math.floor(Math.random() * 900), srv = spawn('node', [root + '/tools/serve.mjs', port], { stdio: 'ignore', env: { ...process.env, FW_ROOT: root + '/game' } }); await new Promise(r => setTimeout(r, 500));
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--enable-precise-memory-info', '--js-flags=--expose-gc'] });
  const page = await b.newPage({ viewport: { width: w, height: h } }); page.setDefaultTimeout(600000);
  page.on('console', m => ['error', 'warning'].includes(m.type()) && !/404|GPU stall/.test(m.text()) && console.log('[' + m.type() + ']', m.text().slice(0, 1500))); page.on('pageerror', e => console.log('[pageerror]', e.stack || e.message));
  await page.addInitScript(() => { let s = 12345; window.__seed = v => { s = v; }; Math.random = () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
    const P = WebGL2RenderingContext.prototype, G = window.__gl = { on: false, draws: [], subN: 0, subB: 0, calls: 0, other: {} };
    for (const k of Object.getOwnPropertyNames(P)) { let d; try { d = Object.getOwnPropertyDescriptor(P, k); } catch { continue; } if (typeof d.value !== 'function') continue; const f = d.value; if (/^(draw|bufferSubData|bufferData|texSub|uniform|useProgram|bind|vertexAttrib|enable|disable)/.test(k)) P[k] = function (...a) { if (G.on) { G.calls++; G.other[k] = (G.other[k] || 0) + 1; if (k === 'bufferSubData') { G.subB += (a[4] || a[2].length) * (a[2].BYTES_PER_ELEMENT || 1); } } return f.apply(this, a); }; } });
  await page.goto(`http://localhost:${port}/index.html?roh`);
  await page.waitForFunction(() => window.__fw || window.__fwStart); await page.waitForTimeout(1500);
  await page.evaluate(o => { window.__seed(99); return window.__fwStart({ manual: true, seed: 7, races: null, ...o }).then(() => 0); }, opts);
  await page.evaluate(([t, js]) => { const f = window.__fw; f.view.arena && (f.view.arena.dynamic = false); let g = 0; while (f.sim.time < t && !f.sim.over && g++ < 1e6) { f.session.update(50); f.session.takeEvents(); } window.__seed(1); if (js) new Function('f', js)(f); for (let i = 0; i < 60; i++) f.step(40, false); 
    window.fight = () => { let b = null, bs = -1; for (const u of f.sim.units.values()) { let s = 0, T = new Set(); for (const q of f.sim.units.values()) if ((q.x - u.x) ** 2 + (q.z - u.z) ** 2 < 49) { s++; T.add(q.team); } s *= T.size; if (s > bs) { bs = s; b = u; } } return b; };
    window.look = (d, x, z) => { const c = f.view.cam, p = x === undefined ? fight() : { x, z }; c.focus(p.x, p.z, true); c.th = d; c.x = c.tx; c.z = c.tz; c.height = d; }; }, [t, js]);
  return { page, close: async () => { await b.close(); srv.kill(); } };
}
