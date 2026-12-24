// node tools/szenen-helden.mjs <Volk> <Zeiten 1.9,2.4,3.0,4.2> [Breite] [Team] [Adresszusatz, z.B. &karte=hirsch] [Held,Held]
// Standbilder aus dem Auftritt jedes Helden eines Volkes, um Gesicht, Waffe und Licht zu prüfen: shots/szenen/helden/<Held>-<Zeit>.jpg
import { open } from './browser.mjs'; import fs from 'node:fs';
const [volk = 'Human', zeiten = '1.0,1.9,2.4,3.0,4.2', breite = '640', team = '0', mehr = '', nur = ''] = process.argv.slice(2), W = +breite, H = Math.round(W * 9 / 16), T = zeiten.split(',').map(Number), ziel = 'shots/szenen/helden'; fs.mkdirSync(ziel, { recursive: true });
const { page, close } = await open('index.html?roh&ohnevorladen&ohnemarken&voelker=neu' + mehr, { w: W, h: H });
try {
  const alle = await page.evaluate(async ([volk, team]) => {
    let s = 7; Math.random = () => { s = (s * 16807) % 2147483647; return s / 2147483647; }; const races = {}; for (let t = 0; t < 4; t++) races[t * 3] = volk;
    while (!__fw?.app?.data?.race) await new Promise(r => setTimeout(r, 50)); const hero = __fw.app.data.race[volk].heroes[0]; await __fwStart({ manual: true, auto: true, teamSize: 1, seed: 7, race: volk, hero, team, races }).then(() => 1); return __fw.app.data.race[volk].heroes;
  }, [volk, +team]);
  await page.evaluate(() => { const v = __fw.view; v.arena.dynamic = false; document.querySelector('.hud').style.visibility = 'hidden'; for (let i = 0; i < 6; i++) __fw.step(50, i > 4); });
  for (const held of alle.filter(h => !nur || nur.split(',').includes(h))) {
    const info = await page.evaluate(async ([held, team]) => {
      const f = __fw, v = f.view, R = f.regie, s = f.sim, me = team * 3, u = s.units.get(s.players[me].heroId); R.neu(); await v.crowd.loadType(held); await R.lader.sofort(v.crowd.types.get(held).datei, 60000);
      const ok = R.auftritt({ sim: s, u, art: 'kauf', held }); const h = R.szene?.held; return { held, ok, hoehe: h?.hoehe, cam: R.szene?.buch.kamera.filter(k => k.kopf).map(k => k.a.blick.map(x => +x.toFixed(2)).join('/') + ' w' + k.a.w.toFixed(0)), dreiecke: v.crowd.types.get(held).tris[0] };
    }, [held, +team]); let t = 0;
    for (const z of T) { const r = await page.evaluate(d => { const f = __fw, R = f.regie, v = f.view, af = v.arena.render, m = Math.max(1, Math.ceil(d * 30)); v.arena.render = () => {}; for (let i = 0; i < m; i++) { if (i === m - 1) v.arena.render = af; v.frame(1, R.takt(d / m), []); } v.arena.render = af; v.arena.raw.schatten?.(); v.frame(1, 0, []); return { voll: !!R.szene?.held?.voll, d: v.renderer.domElement.toDataURL('image/jpeg', .88) }; }, z - t); t = z; info.voll = r.voll; fs.writeFileSync(`${ziel}/${held}-${z.toFixed(1)}.jpg`, Buffer.from(r.d.split(',')[1], 'base64')); }
    console.log(JSON.stringify(info));
  }
} finally { await close(); }
