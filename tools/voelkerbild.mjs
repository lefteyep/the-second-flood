// node tools/voelkerbild.mjs <ordner> '<opts>' "zeiten" [breite] [höhe] [js] [zusatz]: wie play.mjs, aber mit eingeschalteten neuen Völkern (?voelker=neu)
import { open } from './browser.mjs'; import fs from 'node:fs';
const [dir, o = '{}', ts = '30', w = 1280, h = 720, js = '', mehr = ''] = process.argv.slice(2); fs.mkdirSync('shots/' + dir, { recursive: true });
const { page, close } = await open('index.html?voelker=neu&roh&ohnevorladen' + mehr, { w: +w, h: +h });
try {
  let t0 = Date.now(); await page.waitForFunction(() => window.__fwStart, null, { timeout: 60000 }); await page.evaluate(o => window.__fwStart({ manual: true, seed: 7, races: null, ...o }), JSON.parse(o)); console.log('Start', Date.now() - t0, 'ms', await page.evaluate(() => JSON.stringify({ r: window.__fw.sim.players.filter(Boolean).map(p => p.race[0] + ':' + p.hero), fehlt: window.__fw.view.crowd.missing })));
  for (const t of ts.split(',').map(Number)) {
    await page.evaluate(([t, js]) => { const f = window.__fw; f.session.pause?.(false); let g = 0; while (f.sim.time < t && !f.sim.over && g++ < 1e6) { f.session.update(50); f.view.frame && (f._ev = f.session.takeEvents()); } if (js) new Function('f', js)(f); for (let i = 0; i < 12; i++) f.step(40, i > 8); }, [t, js]);
    await page.waitForTimeout(300); const p = `shots/${dir}/${t}.jpg`; await page.screenshot({ path: p, type: 'jpeg', quality: 88 }); console.log(p, Date.now() - t0);
  }
} finally { await close(); }
