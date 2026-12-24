// node tools/nah.mjs <ordner> [zusatz] [Volk,Volk] [Blick,Blick] [Breite]: Kasernen und Boden aus der Nähe, wie in den Heldenauftritten: shots/<ordner>/<Volk>-<Blick>.jpg
// Blicke: tor (Eingang), stein (Mauer neben dem Tor), boden (tief über den Boden), spiel (Spielkamera)
import { open } from './browser.mjs'; import fs from 'node:fs';
// PAAR=1: jedes Bild auch ohne Nahsicht (-aus.jpg)
const [dir = 'nah', mehr = '', nur = '', blicke = 'tor,stein,boden,spiel', breite = '1280'] = process.argv.slice(2); fs.mkdirSync('shots/' + dir, { recursive: true });
const GRUPPEN = [['Tideshell', 'Bronzehorn', 'Dunefang', 'Human'], ['Orc', 'Elf', 'Undead', 'Human']], B = { tor: { v: 9.5, s: 1.2, h: 1.9, d: 8, p: 3, w: 10 }, stein: { v: 5.5, s: 3.4, h: 1.7, d: 4.2, p: 4, w: 22 }, boden: { v: 10, s: 0, h: .1, d: 5, p: 24, w: 30 }, spiel: { v: 3, s: 0, h: 0, d: 24, p: 50, w: 0, welt: 1 } };
for (const g of GRUPPEN) {
  const will = g.filter((r, i) => (i < 3 || g === GRUPPEN[0]) && (!nur || nur.split(',').includes(r))); if (!will.length) continue;
  const { page, close } = await open('index.html?roh&ohnevorladen&ohnemarken&voelker=neu' + mehr, { w: +breite, h: Math.round(breite * 9 / 16) });
  try {
    await page.waitForFunction(() => window.__fwStart && window.__fw?.app?.data?.race);
    await page.evaluate(async g => { let s = 7; Math.random = () => { s = (s * 16807) % 2147483647; return s / 2147483647; }; await __fwStart({ manual: true, auto: true, seed: 7, race: g[0], hero: __fw.app.data.race[g[0]].heroes[0], teamSize: 1, races: { 3: g[1], 6: g[2], 9: g[3] } }).then(() => 1);
      const f = __fw, v = f.view; v.arena.dynamic = false; document.getElementById('ui').style.display = 'none'; for (const u of [...f.sim.units.values()]) f.sim.units.delete(u.id); f.sim.list.length = 0; for (const b of f.sim.barracks) b.tier = 5; f.sim.update = f.sim.tick = () => {}; for (let i = 0; i < 20; i++) { const r = v.arena.render; if (i < 18) v.arena.render = () => {}; v.frame(1, .1, []); v.arena.render = r; } }, g);
    for (const r of will) for (const k of blicke.split(',')) {
      for (const an of process.env.PAAR ? [0, 1] : [1]) { const d = await page.evaluate(([i, k, an]) => { const f = __fw, v = f.view, nah = v.arena.raw.U.nah, b = f.sim.barracks.find(b => b.team === i), yaw = b.yaw ?? Math.atan2(-b.x, -b.z); let y = yaw; if (nah) nah.value = an; v.scene.traverse(o => { if (o.isGroup && o.visible && /_halle/.test(o.name) && Math.hypot(o.position.x - b.x, o.position.z - b.z) < .5) y = o.rotation.y; });
        const S = Math.sin(y), C = Math.cos(y), x = b.x + k.s * C + k.v * S, z = b.z - k.s * S + k.v * C; v.film(s => Object.assign(s, { x, z, h: k.h, d: k.d, p: k.p, w: k.welt ? 0 : y * 180 / Math.PI + k.w, f: k.f || 38 })); v.arena.raw.U.kontur.value = k.welt ? v.arena.raw.U.kontur.value : 0; const n = v.scene.getObjectByName('umwelt:luft'); if (n) n.visible = false;
        for (let j = 0; j < 3; j++) { v.arena.raw.schatten?.(); v.frame(1, 0, []); } return v.renderer.domElement.toDataURL('image/jpeg', .92); }, [g.indexOf(r), B[k], an]);
      fs.writeFileSync(`shots/${dir}/${r}-${k}${an ? '' : '-aus'}.jpg`, Buffer.from(d.split(',')[1], 'base64')); console.log(r, k, an); }
    }
  } finally { await close(); }
}
