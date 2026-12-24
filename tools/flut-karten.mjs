// node tools/flut-karten.mjs <ordner> <karte|''> [sekunden]: Flut auf einer Karte, je Sekunde ein Bild; meldet Fehler und spät gebaute Shader
import { open } from './browser.mjs'; import fs from 'node:fs';
const [dir, karte = '', liste = '61,69,76,85.5'] = process.argv.slice(2); fs.mkdirSync(dir, { recursive: true });
const { page, close } = await open('index.html?roh' + (karte ? '&karte=' + karte : ''), { w: 1280, h: 720 }); const T = Date.now();
await page.evaluate(() => window.__fwStart({ manual: true, seed: 7, races: null, flut: 40 }));
await page.evaluate(() => { const f = window.__fw; let g = 0; while (f.sim.time < 36 && g++ < 1e5) { f.session.update(50); f.session.takeEvents(); } f.view.arena.dynamic = false; f.step(40, true); });
const lage = () => page.evaluate(() => { const f = window.__fw; return { t0: f.sim.flut.t0, lebend: f.sim.list.filter(u => !u.dead).length, kasernen: f.sim.barracks.filter(b => b.alive).length, programme: f.view.renderer.info.programs.length }; }); console.log(karte || 'sonnenuhr', 'Start', JSON.stringify(await lage()));
for (const s of liste.split(',').map(Number)) {
  const url = await page.evaluate(s => { const f = window.__fw, F = f.sim.flut, v = f.view, now = () => F.t0 < 0 ? -1 : f.sim.time - F.t0, a = v.arena.render, b = v.hud.draw; let g = 0; v.arena.render = () => {}; v.hud.draw = () => {}; while (now() < s - .13 && g++ < 9000) f.step(50, true); v.arena.render = a; v.hud.draw = b; f.step(50, true); f.step(50, true); return v.renderer.domElement.toDataURL('image/jpeg', .9); }, s);
  fs.writeFileSync(`${dir}/${karte || 'sonnenuhr'}-${s}.jpg`, Buffer.from(url.split(',')[1], 'base64')); console.log(karte || 'sonnenuhr', s, JSON.stringify(await lage()), Math.round((Date.now() - T) / 1000)); }
await close();
