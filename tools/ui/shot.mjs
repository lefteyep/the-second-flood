// node tools/ui/shot.mjs <szene[,szene]> [breite höhe]   Bilder nach shots/ui
import { open } from '../browser.mjs'; import fs from 'node:fs';
const [which = 'title', w = 1920, h = 1080, tag = ''] = process.argv.slice(2), sel = which.split(',');
const o = await open('dev/ui.html' + (sel.includes('load') ? '?langsam=900' : sel.includes('raum') ? '?net=local' : ''), { w: +w, h: +h }), p = o.page, S = n => p.screenshot({ path: `/root/fw/shots/ui/${n}${tag || (w == 1920 ? '' : '-' + w)}.png` }).then(() => console.log('bild', n));
await p.route('**/dev/ref/bild.jpg', r => r.fulfill({ body: fs.readFileSync('/root/fw/ref/02-spielansicht-nah.jpg'), contentType: 'image/jpeg' })); await p.reload();
await p.waitForSelector(".titel", { timeout: 20000 }); await p.waitForTimeout(600); const click = t => p.click(`button:has-text("${t}")`), settle = () => p.waitForTimeout(500);
const back = async () => { await p.evaluate(() => { __fw.app.show('title'); }); };
for (const s of sel) try {
  if (s === 'title') await S('titel');
  if (s === 'setup') { await click('Spiel gegen Computer'); await settle(); await S('volk'); await click('Weiter'); await settle(); await S('held'); await click('Weiter'); await settle(); await S('karte'); await back(); }
  if (s === 'vier') { // erfundene Völker drei und vier: hält die Oberfläche das aus?
    const D = '/root/fw/game/data/', add = (f, fn) => p.route('**/data/' + f, r => { const t = fs.readFileSync(D + f, 'utf8').trimEnd(), L = t.split('\n'); r.fulfill({ body: t + '\n' + fn(L.slice(1)).join('\n') + '\n', contentType: 'text/csv' }); });
    const X = [['Elf', 'EL'], ['Undead', 'UD']], hu = L => L.filter(q => /Human|HE_(Captain|StormMage|WarPriest),/.test(q)), re = (q, [n, k]) => q.replace(/\bHuman\b/g, n).replace(/HU_/g, k + '_').replace(/HE_/g, 'HE_' + k).replace('RacialHuman', 'Racial' + n);
    for (const f of ['units.csv', 'heroes.csv', 'abilities.csv', 'upgrades.csv']) await add(f, L => X.flatMap(x => (f === 'upgrades.csv' ? L.filter(q => q.startsWith('RacialHuman')) : hu(L)).map(q => re(q, x)))); await p.reload(); await p.waitForSelector('.titel');
    await click('Spiel gegen Computer'); await settle(); await S('vier-volk'); await p.click('.volk:nth-child(3)'); await click('Weiter'); await settle(); await S('vier-held'); await click('Sofort starten'); await p.waitForFunction(() => __fw.state === 'game'); await p.waitForTimeout(600); await S('vier-spiel'); await back(); }
  if (s === 'orc') { await click('Spiel gegen Computer'); await p.click('.volk:nth-child(2)'); await click('Weiter'); await settle(); await S('held-orc'); await back(); }
  if (s === 'settings') { await click('Einstellungen'); await settle(); await S('einstellungen'); await p.keyboard.press('Escape'); await p.evaluate(() => document.querySelector('.schleier')?.remove()); }
  if (s === 'load') { await p.evaluate(() => { const a = __fw.app; a.start({ manual: true, hints: false }); }); await p.waitForTimeout(2300); await S('laden'); await p.waitForTimeout(3500); await back(); }
  if (s === 'raum') { await click('Online spielen'); await p.waitForSelector('.lobby .eingabe'); await settle(); await S('online'); await click('Spiel eröffnen'); await p.waitForSelector('.platz'); await settle(); const p2 = await p.context().newPage(); p2.on('pageerror', e => console.log('p2', e.message)); await p2.goto(p.url()); await p2.click('button:has-text("Online spielen")'); await p2.waitForSelector('.raum button', { timeout: 15000 }); await p2.click('.raum button'); await p2.waitForSelector('.platz'); await p2.fill('.tippen', 'Ich nehme Orcs, ok?'); await p2.press('.tippen', 'Enter'); await p2.click('button:has-text("Bereit")'); await p.bringToFront(); await click('Bereit'); await p.waitForTimeout(800); await S('raum'); await click('Schlacht starten'); await p.waitForFunction(() => __fw.state === 'game', null, { timeout: 60000 }); await p.waitForTimeout(3000); console.log('online', await p.evaluate(() => [__fw.sim.time, JSON.stringify(__fw.session.status).slice(0, 300)])); await S('online-spiel'); }
  if (s === 'lobby') { await click('Online spielen'); await p.waitForTimeout(1500); await S('online'); await back(); }
  if (['hud', 'tip', 'end', 'tab', 'tut', 'pause', 'dead', 'say'].includes(s)) {
    await p.evaluate(async ({ s }) => { const f = await __fwStart({ manual: true, seed: 5, teamSize: 3, team: 0, difficulty: 'normal', race: 'Human', hero: 'HE_Captain', hints: s === 'tut' }); const n = s === 'end' ? 9000 : s === 'tut' ? 100 : 7800; for (let i = 0; i < n && !f.sim.over; i++) { f.sim.tick([]); } const me = f.sim.players[0]; if (s !== 'dead') for (let i = 0; i < 3000 && !me.heroAlive; i++) f.sim.tick([]); if (s === 'dead') for (let i = 0; i < 9000 && me.heroAlive; i++) f.sim.tick([]);
      const u = f.sim.units.get(me.heroId); if (u && s === 'hud') { me.gold = 1240; u.hp = u.maxHp * .78; u.mana = u.maxMana * .6; u.cd.W = 7; } f.input.selectAll(); if (u) f.view.cam.focus(u.x, u.z); f.step(1); await new Promise(r => setTimeout(r, 150)); f.step(1); }, { s });
    if (s === 'say') await p.evaluate(() => { const f = __fw; f.hud.announce('Erstes Blut', 'Du schlägst als Erster zu'); f.step(1); });
    if (s === 'tab') await p.evaluate(() => __fw.hud.overview(true)); if (s === 'end') await p.evaluate(() => __fw.finish()); if (s === 'pause') await p.evaluate(() => __fw.app.pauseMenu());
    if (s === 'tip') { await p.hover('.taste:nth-child(1)'); await p.waitForTimeout(400); await S('tip1'); await p.hover('.ware:nth-of-type(1)'); } await p.waitForTimeout(700); await S(s); await back();
  }
} catch (e) { console.log('FEHLER', s, e.message.slice(0, 600)); }
await o.close();
