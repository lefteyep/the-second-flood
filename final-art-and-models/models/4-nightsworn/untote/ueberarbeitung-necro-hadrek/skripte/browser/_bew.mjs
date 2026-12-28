import { open } from './browser.mjs';
const { page, close } = await open('index.html?roh&ohnevorladen', { w: 1600, h: 900 });
try {
  await page.evaluate(() => __fwStart({ manual: true, seed: 7, races: null, race: 'Undead', hero: 'HE_GraveKing', teamSize: 1 }).then(() => 1));
  const r = await page.evaluate(async () => { const f = __fw, v = f.view, s = f.sim, c = v.cam; document.getElementById('ui').style.display = 'none'; if (v.arena) v.arena.dynamic = false; s.units.clear(); s.tick = () => { s.events = []; };
    const sc = v.scene || v.arena?.scene; if (!sc) return Object.keys(v); const out = []; window.__so = []; let z = 4.2;
    for (const n of ['UN_Necromancer', 'HE_GraveKing']) { const t = await v.crowd.loadType(n); out.push(Object.keys(t.clips).join(' ')); let x = -4.2;
      for (const [k, u] of [['walk', .25], ['walk', .75], ['attack', .5], ['attack2', .5], ['death', .45], ['death', .99]]) { if (!t.clips[k]) { out.push('ohne ' + k); continue; } const o = await v.crowd.solo(n, window.__so.length % 4); o.x = x; o.z = z; o.yaw = .3; o.y = 0; o.pose(k, u); o.update(0); sc.add(o.group); window.__so.push(o); x += 1.9; } z += 3.6; }
    c.focus(.5, 6.6, true); c.th = c.height = 9.5; c.x = c.tx; c.z = c.tz; for (let i = 0; i < 8; i++) f.step(60, i > 4); return out; });
  console.log(JSON.stringify(r)); await page.screenshot({ path: '/tmp/schau/bew.jpg', type: 'jpeg', quality: 92 });
} finally { await close(); }
