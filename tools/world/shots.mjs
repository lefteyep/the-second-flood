// node tools/world/shots.mjs [Name,Name] [Breite] [Qualitaet]
import { open } from '../browser.mjs';
const V = { mitte: { x: 0, z: 2, d: 32 }, mitteB: { x: 0, z: 4, d: 38, ang: 0 }, dreh: { x: 0, z: 6, d: 40, ang: 1.15, state: 'turn' }, warn: { x: 0, z: 0, d: 26, state: 'warn' }, nah: { x: 6, z: 8, d: 24, figs: 1 }, arm: { x: 24, z: 24, d: 30, figs: 1 }, strasse: { x: 20, z: 70, d: 32, figs: 1 }, wald: { x: -56, z: -14, d: 34, figs: 1 }, rot: { x: 57, z: 10, d: 34, figs: 1 }, eckeNW: { x: -62, z: -62, d: 40 }, eckeSO: { x: 64, z: 64, d: 38 }, rand: { x: -34, z: -30, d: 34 }, randN: { x: 0, z: -42, d: 36 }, dampf: { x: 6, z: -40, d: 34, ang: 1.36, state: 'turn' }, dockN: { x: 0, z: -48, d: 28 }, kante: { x: 30, z: 74, d: 44 }, norden: { x: 10, z: -70, d: 46 }, oben: { top: 88 }, karte: { top: 80 }, karteB: { top: 80, ang: 0 } };
const pick = process.argv[2] && process.argv[2] !== 'alle' ? process.argv[2].split(',') : Object.keys(V), w = +process.argv[3] || 1280, q = process.argv[4] || 'high', dir = '/root/fw/shots/world/';
const b = await open(`dev/world.html?still&q=${q}`, { w, h: pick.every(n => V[n].top) ? w : Math.round(w * 9 / 16) }); await b.page.waitForFunction(() => window.ready, null, { timeout: 170000 });
console.log(JSON.stringify(await b.page.evaluate(() => count())));
for (const n of pick) { const t = Date.now(), r = await b.page.evaluate(v => shot(v), V[n]); await b.page.screenshot({ path: `${dir}${n}.png` }); console.log(n, JSON.stringify(r), Date.now() - t, 'ms'); }
await b.close();
