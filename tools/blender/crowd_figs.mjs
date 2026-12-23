// node tools/blender/crowd_figs.mjs EL_BarkGuard,EL_AntlerBow [name]  -> shots/figs/menge_<name>.jpg: gemischte Menge in dev/crowd.html, dazu Messung, ob der Treffer im Bild zur hitFrac der JSON passt
import { open } from '../browser.mjs'; import fs from 'node:fs';
const [only, nm = 'alle'] = process.argv.slice(2), out = `${import.meta.dirname}/../../shots/figs/`; fs.mkdirSync(out, { recursive: true }); const { page, close } = await open(`dev/crowd.html?still&n=140&only=${only}`, { w: 1280, h: 720 });
try { await page.waitForFunction('window.ready', null, { timeout: 170000 });
  const r = await page.evaluate(async names => { for (const n of names) await view.crowd.loadType(n); for (let i = 0; i < 160; i++) step(.05, i % 40 === 39); const c = view.crowd, res = {};
    // Bild genau im Moment des Treffers: Stelle im Clip / Cliplänge
    for (let i = 0; i < 400; i++) { step(.01, true); if (Object.keys(res).length === names.length || i > 60) break; for (const q of c.recs.values()) if (q.act === 1 && Math.abs(q.e - q.hitAt) < .0051) res[q.t.name] ||= [+(q.ta / q.a.dur).toFixed(3), q.t.hitFrac]; }
    return { treffer: res, fehlt: c.missing, stats: view.stats, muzzle: names.map(n => c.types.get(n)?.muzzle) }; }, only.split(',')); console.log(JSON.stringify(r));
  for (const [k, h] of [['', 32], ['_nah', 9]]) { await page.evaluate(h => { view.cam.focus(0, 6, true); for (let i = 0; i < 40; i++) { view.cam.zoom(Math.log(h / view.cam.height) / .09); step(.05, i > 30); } }, h); await page.screenshot({ path: `${out}menge_${nm}${k}.jpg`, type: 'jpeg', quality: 90 }); }
} finally { await close(); }
