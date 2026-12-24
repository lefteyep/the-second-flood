// node tools/flut-film.mjs <ordner> <teil> <teile> [breite] [höhe] "von-bis,von-bis": filmt die Flut Bild für Bild (s = Sekunden seit dem ersten Zeichen), 24 je Sekunde. Mehrere Aufrufe teilen sich die Bilder.
import { open } from './browser.mjs'; import fs from 'node:fs';
const [dir, teil = 0, teile = 1, w = 960, h = 540, spannen = '6-14,34-94'] = process.argv.slice(2); fs.mkdirSync(dir, { recursive: true });
const { page, close } = await open('index.html?roh', { w: +w, h: +h });
await page.evaluate(() => { let z = 7; Math.random = () => { z = (z * 16807) % 2147483647; return z / 2147483647; }; return window.__fwStart({ manual: true, seed: 7, races: null, flut: 62 }); });
await page.evaluate(() => { const f = window.__fw; f.view.arena.dynamic = false; f.view.cam.focus(0, 3, true); f.view.cam.th = f.view.cam.height = 17; f.nurSim = ms => { const v = f.view, a = v.arena.render, b = v.hud.draw; v.arena.render = () => {}; v.hud.draw = () => {}; f.step(ms, true); v.arena.render = a; v.hud.draw = b; }; let g = 0; while (f.sim.time < 50 && g++ < 1e5) { f.session.update(50); f.session.takeEvents(); } });
const prog = () => page.evaluate(() => window.__fw.view.renderer.info.programs.length); console.log('Programme', await prog());
const bilder = []; let n = 0; for (const s of spannen.split(',')) { const [a, b] = s.split('-').map(Number); for (let t = a; t < b - 1e-6; t += 1 / 24) bilder.push([n++, t]); }
const von = Math.floor(bilder.length * teil / teile), bis = Math.floor(bilder.length * (+teil + 1) / teile), T = Date.now();
for (let i = 0; i < bis; i++) { const [k, t] = bilder[i], zeig = i >= von; if (!zeig && i % 2) continue;
  await page.evaluate(([t, zeig]) => { const f = window.__fw, F = f.sim.flut, now = () => (F.t0 < 0 ? f.sim.time - 62 : f.sim.time - F.t0); let g = 0; while (now() < t - .3 && g++ < 5000) f.nurSim(50); f._t ??= null; const ms = f._t === null || t - f._t > .3 ? 1000 / 24 : (t - f._t) * 1000; f._t = t; zeig ? f.step(ms, true) : f.nurSim(ms); }, [t, zeig]);
  if (zeig) await page.screenshot({ path: `${dir}/${String(k).padStart(5, '0')}.jpg`, type: 'jpeg', quality: 92 }); if (i === von + 9) console.log('Bild', (Date.now() - T) / 1000); }
console.log('Programme', await prog()); console.log('fertig', bis - von, (Date.now() - T) / 1000); await close();
