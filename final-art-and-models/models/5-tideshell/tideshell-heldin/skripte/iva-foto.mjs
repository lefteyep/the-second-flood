// node tools/iva-foto.mjs OUT : HE_Iva alone in the real game: four turns standing, then the throw, from the play camera
import { open } from './browser.mjs'; import fs from 'node:fs'; const O = process.argv[2]; fs.mkdirSync(O, { recursive: true });
const { page, close } = await open('index.html?voelker=neu&roh&ohnevorladen', { w: 1600, h: 900 });
try {
  await page.waitForFunction(() => window.__fwStart, null, { timeout: 90000 });
  await page.evaluate(() => window.__fwStart({ manual: true, seed: 7, race: 'Tideshell', hero: 'HE_Iva', teamSize: 1, races: { 3: 'Tideshell', 6: 'Tideshell', 9: 'Tideshell' } }).then(() => 1));
  console.log(await page.evaluate(async () => { const f = window.__fw, s = f.sim; document.getElementById('ui').style.display = 'none'; await f.view.crowd.loadType('HE_Iva'); const p = s.players.find(p => p && p.heroId !== undefined && s.units.get(p.heroId)?.type === 'HE_Iva'), h = s.units.get(p.heroId); for (const u of [...s.units.values()]) if (u !== h) s.units.delete(u.id); s.list.length = 0; s.list.push(h); window.H = h; h.x = h.px += 7; h.z = h.pz += 9; s.update = () => {}; s.tick = () => {}; return JSON.stringify({ x: h.x, z: h.z, tris: f.view.crowd.types.get('HE_Iva').tris }); }));
  let n = 0; for (const [yaw, th, cast] of [[.5, 6, 0], [2.6, 6, 0], [4.4, 6, 0], [.5, 14, 0], [.6, 6, 1]]) {
    await page.evaluate(([yaw, th, cast]) => { const v = __fw.view, c = v.cam, H = window.H; H.yaw = H.pyaw = H.facing = yaw; H.dx = Math.sin(yaw); H.dz = Math.cos(yaw); const r = [...(v.crowd.recs?.values?.() || [])].find(r => r.id === H.id); if (r) r.yaw = yaw; if (cast) { H.castKey = 'Q'; H.castSeq = (H.castSeq || 0) + 1; } c.focus(H.x, H.z-(th < 10 ? 1.75 : 1.2), true); c.th = c.height = th; for (let k = 0; k < (cast ? 5 : 14); k++) { c.th = c.height = th; v.frame(1, .1, []); } }, [yaw, th, cast]);
    await page.screenshot({ path: `${O}/${n++}.jpg`, type: 'jpeg', quality: 92 });
  }
} finally { await close(); }
