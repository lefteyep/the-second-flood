// node tools/duell.mjs <ordner> <angreifer> <opfer> [von ms] [bilder] [ms je Bild] ['{"tot":true}'] [abstand Kamera] [breite] [höhe]
import { open } from './browser.mjs'; import fs from 'node:fs';
const [dir, A, B, von = '450', n = '12', ms = '33', o = '{}', th = '9', w = 760, h = 480] = process.argv.slice(2); fs.mkdirSync('shots/' + dir, { recursive: true });
const { page, close } = await open('index.html', { w: +w, h: +h });
try {
  await page.evaluate(() => window.__fwStart({ manual: true, seed: 7, races: null }));
  await page.evaluate(async ([A, B, von, o, th]) => { document.getElementById('ui').style.display = 'none'; document.head.insertAdjacentHTML('beforeend','<style>.eng{display:none!important}</style>'); const m = await import('/dev/wucht.js'), s = window.s = m.buehne(window.__fw, { th }), a = s.add(A, 0, -.75, .1), b = s.add(B, 1, .75 + (o.weg || 0), -.1); s.face(a, b); s.face(b, a); a.state = b.state = 'idle'; const R = s.view.arena.render; s.view.arena.render = () => {}; for (let i = 0; i < 20; i++) s.step(.05); s.schlag(a, b, 0, o); if (o.zurueck) s.schlag(b, a, .3, {}); for (let t = 0; t < von; t += 16) s.step(.016); s.view.arena.render = R; }, [A, B, +von, JSON.parse(o), +th]);
  for (let i = 0; i < +n; i++) { await page.evaluate(d => window.s.step(d / 1000), +ms); await page.screenshot({ path: `shots/${dir}/f${String(i).padStart(3, '0')}.jpg`, type: 'jpeg', quality: 88 }); }
} finally { await close(); }
