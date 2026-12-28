// node tools/harp5.mjs ORDNER : Harpunier dreimal in ihrer Ecke, Spielkamera, drei Entfernungen und Richtungen
import { open } from './browser.mjs'; import fs from 'node:fs';
const dir = process.argv[2]; fs.mkdirSync('shots/' + dir, { recursive: true });
const { page, close } = await open('index.html?voelker=neu&roh&ohnevorladen', { w: 1600, h: 900 });
try {
  await page.waitForFunction(() => window.__fwStart, null, { timeout: 60000 });
  await page.evaluate(() => { let a = 7; Math.random = () => { a = (a * 16807) % 2147483647; return a / 2147483647; }; return window.__fwStart({ manual: true, seed: 7, race: 'Tideshell', hero: 'HE_Iva', teamSize: 1, races: { 3: 'Tideshell', 6: 'Tideshell', 9: 'Human' } }).then(() => 1); });
  await page.evaluate(async () => { const f = window.__fw, s = f.sim; document.getElementById('ui').style.display = 'none'; for (const n of ['TS_Harpooner']) await f.view.crowd.loadType(n);
    for (const u of [...s.units.values()]) s.units.delete(u.id); s.list.length = 0; const b = s.barracks.find(b => b.team === 0), P = s.players.filter(Boolean); window.B = b;
    const D = [[.25, 1], [1, .15], [-.3, -1]]; D.forEach(([dx, dz], i) => { const x = b.x + (i - 1) * 2.2, z = b.z + 12, p = P.find(p => p.team === 0), u = s.base('soldier', 'TS_Harpooner', p, x, z, s.data.units.TS_Harpooner); const l = Math.hypot(dx, dz); u.dx = dx / l; u.dz = dz / l; s.put(u); u.x = u.px = x; u.z = u.pz = z; });
    s.update = () => {}; s.tick = () => {}; f.session.pause?.(true); });
  for (const [n, dx, h] of [['g', 0, 7]]) {
    await page.evaluate(([dx, h]) => { const f = window.__fw, c = f.view.cam; c.focus(B.x + dx, B.z + 10.6, true); c.th = c.height = h; for (let k = 0; k < 14; k++) f.view.frame(1, .12, []); }, [dx, h]);
    await page.waitForTimeout(200); await page.screenshot({ path: `shots/${dir}/${n}.jpg`, type: 'jpeg', quality: 92 });
  }
} finally { await close(); }
