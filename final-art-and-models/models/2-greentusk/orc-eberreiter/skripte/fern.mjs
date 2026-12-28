// node tools/fern.mjs OUT.jpg : both animals beside other orcs from near to the farthest zoom, real game view, cut to the same size
import { open } from './browser.mjs'; const [out] = process.argv.slice(2); const { page, close } = await open('index.html?roh', { w: 1600, h: 900 });
try {
  await page.evaluate(() => window.__fwStart({ manual: true, seed: 7, races: null }));
  await page.evaluate(async () => { document.getElementById('ui').style.display = 'none'; const m = await import('/dev/wucht.js'), s = window.s = m.buehne(window.__fw, { th: 14 }); s.view.cam.max = 48; [['OR_BoarRider', 1, -4, -1.5, .6], ['OR_WarBeast', 2, 0, -2, 2.4], ['OR_BoarRider', 0, 4, -1.5, 5.2], ['OR_WarBeast', 3, -2.6, 2.4, 1.2], ['OR_BoarRider', 2, 2.4, 2.6, 3.6]].forEach(([t, k, x, z, r]) => { const u = s.add(t, k, x, z); u.state = 'idle'; s.face(u, { x: x + 6.5 + Math.sin(r) * 5, z: z + 9.5 + Math.cos(r) * 5 }); u.x; }); for (let i = 0; i < 12; i++) s.step(.05); });
  for (const d of [12, 20, 30, 44]) { await page.evaluate(d => { const c = s.view.cam; c.th = c.height = d; s.step(.05); s.step(.05); }, d); const w = Math.min(1600, 1500 * 12 / d), h = w * .5625; await page.screenshot({ path: `${out}-${d}.jpg`, type: 'jpeg', quality: 93, clip: { x: 800 - w / 2, y: 450 - h / 2, width: w, height: h } }); }
} finally { await close(); }
