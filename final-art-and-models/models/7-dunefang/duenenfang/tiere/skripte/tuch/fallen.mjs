// node tools/fallen.mjs OUTDIR TYPE [zoom]: one animal in the real game view: walks, strikes, falls; 8 pictures each
import { open } from './browser.mjs'; import fs from 'node:fs'; const [out, T = 'OR_BoarRider', th = '9', nur = ''] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true }); const { page, close } = await open('index.html?voelker=neu&roh&ohnevorladen', { w: 960, h: 600 });
try {
  await page.waitForFunction(() => window.__fwStart, null, { timeout: 60000 }); await page.evaluate(() => window.__fwStart({ manual: true, seed: 7, races: null }).then(() => 1));
  await page.evaluate(async ([th, T]) => { document.getElementById('ui').style.display = 'none'; const U_ = window.__fw.sim.data.units; U_.DF_GoldWolf ??= { ...U_.DF_JawHyena, Id: 'DF_GoldWolf' }; for (const t of [T, 'OR_Warrior']) await window.__fw.view.crowd.loadType(t); const m = await import('/dev/wucht.js'), s = window.s = m.buehne(window.__fw, { th }); window.draw = on => { const v = s.view.arena; v.__r ??= v.render; v.render = on ? v.__r : () => {}; };
    window.a = s.add(T, 1, -2.2, 0); window.b = s.add('OR_Warrior', 2, /Masto/.test(T) ? 3 : 1.4, 0); a.state = 'idle'; b.state = 'idle'; s.face(a, b); s.face(b, a); draw(false); for (let i = 0; i < 20; i++) s.step(.05); }, [+th, T]);
  const run = async (name, js, dt, n = 8) => { await page.evaluate(js); for (let i = 0; i < n; i++) { await page.evaluate(([dt, name]) => { draw(false); const k = Math.round(dt / .04); for (let j = 0; j < k; j++) { if (name === 'walk') { a.px = a.x; a.x += a.def.MoveSpeed * .04 || .1; s.view.cam.focus(a.x + 1, a.z, true); } if (j === k - 1) draw(true); s.step(.04); if (name === 'walk') a.px = a.x; } }, [dt, name]); await page.screenshot({ path: `${out}/${name}-${T}-${i}.jpg`, type: 'jpeg', quality: 88 }); } };
  await run('schlag', () => { a.state = 'attack'; s.schlag(a, b, .05); if (a.type === 'OR_WarBeast') for (let i = 0; i < 26; i++) { draw(false); s.step(.04); } }, T === 'OR_WarBeast' ? .12 : .16);
  if (nur) process.exitCode = 0; else {
  await page.evaluate(() => { a.x = a.px = 2; b.x = b.px = 40; a.state = 'move'; a.dx = 1; a.dz = 0; }); await run('walk', () => 0, .16);
  await page.evaluate(() => { b.x = b.px = a.x + 3.2; b.state = 'attack'; a.state = 'attack'; s.face(b, a); }); await run('fall', () => { s.schlag(b, a, .02, { tot: true }); }, .28);
  }
  console.log(await page.evaluate(() => JSON.stringify(Object.keys(a.def)) + a.def.MoveSpeed));
} finally { await close(); }
