// node tools/blick.mjs <ordner> '<opts>' <spielzeit> 'name=js;;name=js' [breite] [höhe]: eine Partie, mehrere Blicke. js bekommt f (window.__fw), v (view), c (Kamera), fight() = dichtester Kampf {x,z}, hero(i)
import { open } from './browser.mjs'; import fs from 'node:fs';
const [dir, o = '{}', t = '60', list = 'mitte=c.focus(0,0,true)', w = 1280, h = 720] = process.argv.slice(2); fs.mkdirSync('shots/' + dir, { recursive: true });
const { page, close } = await open('index.html', { w: +w, h: +h });
try {
  await page.evaluate(o => window.__fwStart({ manual: true, seed: 7, races: null, ...o }), JSON.parse(o));
  await page.evaluate(t => { const f = window.__fw; f.view.arena && (f.view.arena.dynamic = false); let g = 0; while (f.sim.time < t && !f.sim.over && g++ < 1e6) { f.session.update(50); f.session.takeEvents(); } for (let i = 0; i < 30; i++) f.step(40, false); }, +t);
  for (const e of list.split(';;')) { const i = e.indexOf('='), n = e.slice(0, i);
    const r = await page.evaluate(js => { const f = window.__fw, v = f.view, c = v.cam; const fight = () => { let b = null, bs = -1; for (const u of f.sim.units.values()) { let s = 0, T = new Set(); for (const q of f.sim.units.values()) if ((q.x - u.x) ** 2 + (q.z - u.z) ** 2 < 49) { s++; T.add(q.team); } s *= T.size; if (s > bs) { bs = s; b = u; } } return b; }, hero = i => f.sim.units.get(f.sim.players.filter(Boolean)[i].heroId) || { x: 0, z: 0 };
      const out = new Function('f', 'v', 'c', 'fight', 'hero', js)(f, v, c, fight, hero); c.x = c.tx; c.z = c.tz; c.height = c.th; f.step(16, true); v.crowd.recs.forEach(r => { r.age = 1; }); for (let i = 0; i < 4; i++) f.step(16, i > 1); return JSON.stringify([out ?? null, v.stats.calls, v.stats.tris, v.stats.units]); }, e.slice(i + 1));
    await page.screenshot({ path: `shots/${dir}/${n}.jpg`, type: 'jpeg', quality: 90 }); console.log(n, r); }
} finally { await close(); }
