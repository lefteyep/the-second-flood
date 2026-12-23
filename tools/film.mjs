// node tools/film.mjs: Standbilder aus Anflug und Siegesfahrt, dazu der echte Ablauf (Anflug läuft, Klick bricht ab, Ende führt zur Ergebnistafel)
import { open } from './browser.mjs';
const part = process.argv[2] || 'intro', { page, close } = await open('index.html', { w: 960, h: 540 }), shot = n => page.screenshot({ path: `shots/film/${n}.jpg`, type: 'jpeg', quality: 85 });
try {
  if (part === 'flow') {
    await page.evaluate(() => __fwStart({ teamSize: 1, seed: 5, hints: false })); await page.waitForSelector('.film'); console.log('Anflug', await page.evaluate(() => [__fw.view.filming, document.querySelector('.film h2').textContent, document.querySelector('.hud').className]));
    await page.keyboard.press('q'); await page.waitForTimeout(1500); console.log('nach Taste', await page.evaluate(() => [__fw.view.filming, document.querySelectorAll('.film').length, document.querySelector('.hud').className]));
    await page.evaluate(() => { const s = __fw.sim; for (const b of s.barracks) if (b.team) b.hp = 1; s.time = Math.max(s.time, 301); });
  } else {
    await page.evaluate(() => __fwStart({ manual: true, auto: true, teamSize: 2, seed: 7 })); await page.evaluate(() => { const f = __fw, u = f.sim.units.get(f.sim.players[0].heroId); f.view.arena.dynamic = false; f.hud?.el && (f.hud.el.style.visibility = 'hidden');
      document.querySelector('.hud').style.visibility = 'hidden'; f.view.frame(1, 0, []); });
    if (part === 'intro') { let last = 0; await page.evaluate(() => { const f = __fw, u = f.sim.units.get(f.sim.players[0].heroId); f.view.film('intro', u); }); for (const t of [0.1, 1.4, 2.8, 4.4, 5.6, 6.6]) { await page.evaluate(d => { const f = __fw; for (let k = d; k > 1e-3; k -= .1) f.view.frame(1, Math.min(.1, k), []); f.view.frame(1, 0, []); }, t - last); last = t; await shot('intro' + t); } }
    else { await page.evaluate(() => { const f = __fw; while (f.sim.time < 200) { f.session.update(50); f.session.takeEvents(); } for (let i = 0; i < 8; i++) f.step(50); const u = f.sim.units.get(f.sim.players[0].heroId); f.view.film('end', u); f.view.triumph(0); }); let last = 0; for (const t of [1, 2.5, 5]) { await page.evaluate(d => { const f = __fw; for (let k = d; k > 1e-3; k -= .1) f.view.frame(1, Math.min(.1, k), []); f.view.frame(1, 0, []); }, t - last); last = t; await shot('ende' + t); } }
    console.log(part, 'fertig'); }
} finally { await close(); }
