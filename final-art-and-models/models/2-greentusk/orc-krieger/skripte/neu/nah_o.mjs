import { open } from '/root/w/q11/tools/browser.mjs'; import fs from 'node:fs'; const D = '/root/w/q11/shots/sicht/'; fs.mkdirSync(D, { recursive: true });
const { page, close } = await open('index.html?roh&ohnevorladen', { w: 1600, h: 900 }); page.on?.('pageerror', e => console.log('FEHLER', e.message)); page.on?.('console', m => /error|warn/i.test(m.type()) && console.log(m.text().slice(0, 300)));
try {
  await page.evaluate(() => { const H = 'Human', O = 'Orc'; return window.__fwStart({ manual: true, seed: 7, race: H, hero: 'HE_Captain', races: [H,H,H, O,O,O, H,H,H, O,O,O] }); });
  await page.evaluate(() => { const f = window.__fw; let g = 0; while (f.sim.time < 228 && g++ < 1e6) { f.session.update(50); f.session.takeEvents(); } for (let i = 0; i < 30; i++) f.step(40, false); });
  const at = async (n, js) => { const r = await page.evaluate(js => { const f = window.__fw, v = f.view, c = v.cam, me = [...f.sim.units.values()].find(u => u.kind === 'hero' && u.slot === 0); const out = new Function('f', 'v', 'c', 'me', js)(f, v, c, me); c.x = c.tx; c.z = c.tz; c.height = c.th; for (let i = 0; i < 4; i++) f.step(16, i > 1); return JSON.stringify(out ?? null); }, js); await page.screenshot({ path: D + n + '.jpg', type: 'jpeg', quality: 90 }); console.log(n, r); };
  const setz = (x, z, h = 20) => `me.x=me.px=${x};me.z=me.pz=${z};me.state='idle';me.order=null;c.focus(${x},${z},true);c.th=${h};`;
  for (const a of process.argv.slice(2)) { const [n, ...r] = a.split('='); await at(n, r.join('=').replace(/SETZ\(([^)]*)\)/g, (_, q) => setz(...q.split(',')))); }
} finally { await close(); }
