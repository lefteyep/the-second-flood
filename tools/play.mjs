// node tools/play.mjs <ordner> '<opts json>' "t1,t2,.." [breite] [höhe]: spielt automatisch vor (ohne Zeichnen) und macht Bilder zu den Spielzeiten
import { open } from './browser.mjs'; import fs from 'node:fs';
const [dir, o = '{}', ts = '30', w = 1280, h = 720, js = ''] = process.argv.slice(2); fs.mkdirSync('shots/' + dir, { recursive: true });
const { page, close } = await open('index.html', { w: +w, h: +h });
try {
  let t0 = Date.now(); await page.evaluate(o => window.__fwStart({ manual: true, seed: 7, races: null, ...o }), JSON.parse(o)); console.log('Start', Date.now() - t0, 'ms');
  for (const t of ts.split(',').map(Number)) {
    await page.evaluate(([t, js]) => { const f = window.__fw; f.session.pause?.(false); let g = 0; while (f.sim.time < t && !f.sim.over && g++ < 1e6) { f.session.update(50); f.view.frame && (f._ev = f.session.takeEvents()); } if (js) new Function('f', js)(f); for (let i = 0; i < 12; i++) f.step(40, i > 8); }, [t, js]);
    await page.waitForTimeout(500); const p = `shots/${dir}/${t}.jpg`; await page.screenshot({ path: p, type: 'jpeg', quality: 88 }); console.log(p);
  }
} finally { await close(); }
