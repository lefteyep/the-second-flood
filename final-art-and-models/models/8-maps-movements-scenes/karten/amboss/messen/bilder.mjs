// node amb.mjs <vorspann-js-datei> <aus-präfix> 'name=js;;…' [w] [h]
import fs from 'node:fs'; process.chdir('/root/work/q8'); const { open } = await import('/root/work/q8/tools/browser.mjs');
const [pre, out, list, w = 960, h = 540, hammer = '1'] = process.argv.slice(2); const T0 = Date.now();
const { page, close } = await open('index.html?roh&karte=amboss', { w: +w, h: +h });
try {
  await page.waitForFunction(() => window.__fwStart, null, { timeout: 120000 });
  await page.evaluate(h => window.__fwStart({ manual: true, seed: 7, races: null, teamSize: 3, amboss: h === '1' }), hammer);
  console.log('start', (Date.now() - T0) / 1000);
  if (pre && fs.existsSync(pre)) console.log(await page.evaluate(js => JSON.stringify(new Function('f', 'v', js)(window.__fw, window.__fw.view)), fs.readFileSync(pre, 'utf8')));
  for (const e of list.split(';;')) { const i = e.indexOf('='), n = e.slice(0, i);
    const r = await page.evaluate(js => { const f = window.__fw, v = f.view, c = v.cam; f.view.arena.dynamic = false; const bis = t => { let g = 0; while (f.sim.time < t && !f.sim.over && g++ < 1e6) { f.session.update(50); v.frame && f.session.takeEvents(); } };
      const o = new Function('f', 'v', 'c', 'bis', js)(f, v, c, bis); return JSON.stringify([o ?? null, v.stats.calls, v.stats.tris, f.sim.time]); }, e.slice(i + 1));
    await page.screenshot({ path: `/root/work/shots/${out}${n}.jpg`, type: 'jpeg', quality: 88 }); console.log(n, r, (Date.now() - T0) / 1000); }
} finally { await close(); }
