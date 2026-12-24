// node tools/szenen-bewegungen.mjs <Volk> <Held> <Bewegung,Bewegung> [nah|tot]
// Bewegungen eines Helden aus der Nähe, je sechs Bilder über die Länge der Bewegung: hilft bei der Wahl für HELD in szenen/drehbuch.js. nah = genau vor dem Körper, tot = liegend. shots/szenen/bewegungen/<Held>-<Bewegung>-<n>.jpg
import { open } from './browser.mjs'; import fs from 'node:fs';
const [volk, held, liste, art = 'nah'] = process.argv.slice(2), ziel = 'shots/szenen/bewegungen'; fs.mkdirSync(ziel, { recursive: true });
const { page, close } = await open('index.html?roh&ohnevorladen&ohnemarken&voelker=neu', { w: 480, h: 270 });
try {
  await page.evaluate(async ([volk, held]) => { while (!__fw?.app?.data?.race) await new Promise(r => setTimeout(r, 50)); const races = {}; for (let t = 0; t < 4; t++) races[t * 3] = volk; await __fwStart({ manual: true, auto: true, teamSize: 1, seed: 7, race: volk, hero: held, team: 0, races }).then(() => 1); }, [volk, held]);
  const n = await page.evaluate(async ([held, art]) => {
    const f = __fw, v = f.view, R = f.regie, s = f.sim; v.arena.dynamic = false; document.querySelector('.hud').style.visibility = 'hidden'; for (let i = 0; i < 6; i++) f.step(50, i > 4);
    const u = s.units.get(s.players[0].heroId); await v.crowd.loadType(held); await R.lader.sofort(v.crowd.types.get(held).datei, 60000); const yaw = Math.atan2(-u.x, -u.z), ort = { x: u.x, z: u.z, y: 0, yaw }, t = art === 'tot', K = { blick: t ? [0, .4, -.3] : [0, 1.75, 0], d: t ? 5 : 4.6, p: t ? 22 : 2, w: t ? 40 : 20, f: 36 };
    const sz = R.beginne({ art: 'probe', buch: { kamera: [{ von: 0, bis: 99, a: K, b: K }], spiel: [], dauer: 999 }, ort, verdeckt: u.id }), F = sz.held = R.figur(sz, held, 0); ort.mass = Math.min(1.18, F.hoehe / 2.33); R.setze(F, ort); ort.y = F.y; sz.platz = 4.2; window.__f = F; return F.voll; }, [held, art]);
  for (const b of liste.split(',')) for (let i = 0; i < 6; i++) {
    const r = await page.evaluate(([b, i]) => { const F = __f, v = __fw.view, da = F.hat(b), d = da ? F.dauer(b) : 0; F.spiele([b], { ab: d * i / 5.05, blende: 0 }); __fw.regie.takt(.0001); v.frame(1, 0, []); v.arena.raw.schatten?.(); v.frame(1, 0, []); return { t: d * i / 5.05, da, d: v.renderer.domElement.toDataURL('image/jpeg', .86) }; }, [b, i]);
    if (!r.da) { console.log('fehlt', b); break; } fs.writeFileSync(`${ziel}/${held}-${b}-${i}.jpg`, Buffer.from(r.d.split(',')[1], 'base64')); if (i === 5) console.log(held, b, (r.t * 1.01).toFixed(2) + ' s');
  }
} finally { await close(); }
