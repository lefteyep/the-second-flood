// Kamera am Bildrand: Fenster und Vollbild, alle Ränder und Ecken, Maus rutscht hinaus, festgehaltene Maus
import { open } from '../../tools/browser.mjs';
const { page, close } = await open(process.argv[2] || 'index.html', { w: 1000, h: 600 }); let schlecht = 0; const ok = (n, b, x = '') => { console.log((b ? 'gut      ' : 'SCHLECHT ') + n, x); if (!b) schlecht++; };
try {
  await page.evaluate(() => window.__fwStart({ manual: true, seed: 7, teamSize: 3, race: 'Human' }));
  const fahr = (n = 20, warte = 0) => page.evaluate(([n, warte]) => { const f = window.__fw, c = f.view.cam; c.focus(0, 0, true); if (warte) { const t = performance.now(); while (performance.now() - t < warte); } for (let i = 0; i < n; i++) f.input.update(.033); return [c.tx, c.tz].map(v => Math.round(v * 10) / 10); }, [n, warte]);
  const passt = (r, x, z) => Math.sign(r[0]) === x && Math.sign(r[1]) === z && Math.hypot(...r) > 3;
  async function raender(name, W, H) { for (const [n, x, y, a, b] of [['links', 1, H / 2, -1, 0], ['rechts', W - 1, H / 2, 1, 0], ['oben', W / 2, 1, 0, -1], ['unten', W / 2, H - 1, 0, 1], ['oben links', 1, 1, -1, -1], ['oben rechts', W - 1, 1, 1, -1], ['unten links', 1, H - 1, -1, 1], ['unten rechts', W - 1, H - 1, 1, 1], ['Mitte steht', W / 2, H / 2, 0, 0]]) { await page.mouse.move(W / 2, H / 2 + 5); await page.mouse.move(x, y, { steps: 3 }); const r = await fahr(); ok(`${name} ${n}`, a || b ? passt(r, a, b) : !r[0] && !r[1], r); } }
  await raender('Fenster', 1000, 600);
  const raus = (x, y) => page.evaluate(([x, y]) => document.documentElement.dispatchEvent(new PointerEvent('pointerleave', { clientX: x, clientY: y, pointerType: 'mouse' })), [x, y]);
  await page.mouse.move(500, 300); await raus(1003, 300); ok('Fenster, Maus rechts hinaus', passt(await fahr(), 1, 0)); ok('Fenster, nach 1,6 s Halt', (await fahr(20, 1600))[0] === 0);
  // Vollbild mit Festhalten
  await page.mouse.move(500, 300); await page.keyboard.press('KeyV'); await page.waitForTimeout(600); await page.evaluate(() => window.__fw.input.update(.016)); await page.waitForTimeout(600);
  let z = await page.evaluate(async () => { const { zeiger } = window.__fwZeiger ? { zeiger: () => window.__fwZeiger } : await import('/js/zeiger.js'); window.__fwZeiger = zeiger(); return [!!document.fullscreenElement, zeiger().stand, innerWidth, innerHeight]; }); console.log('Vollbild, Stand, Größe:', z); ok('Vollbild an', z[0]);
  if (z[1] !== 'gefangen') { await page.mouse.click(z[2] / 2, z[3] / 2); await page.waitForTimeout(500); z[1] = await page.evaluate(() => window.__fwZeiger.stand); } ok('Maus wird festgehalten', z[1] === 'gefangen', z[1]);
  if (z[1] === 'gefangen') {
    const lage = () => page.evaluate(() => [window.__fwZeiger.x, window.__fwZeiger.y].map(Math.round)); let mx = z[2] / 2, my = z[3] / 2;
    const schieb = async (dx, dy) => { mx += dx; my += dy; await page.mouse.move(mx, my, { steps: 4 }); };
    await schieb(20, 10); console.log('Spielzeiger bei', await lage()); await schieb(3000, 0); ok('festgehalten rechts', passt(await fahr(), 1, 0), await lage()); await schieb(0, 3000); ok('festgehalten unten rechts', passt(await fahr(), 1, 1), await lage()); await schieb(-6000, 0); ok('festgehalten unten links', passt(await fahr(), -1, 1), await lage()); await schieb(0, -6000); ok('festgehalten oben links', passt(await fahr(), -1, -1), await lage());
    // Oberfläche bedienen: einen Knopf der Anzeige anklicken, Hinweis erscheint
    const k = await page.evaluate(() => { window.__fw.view.frame(1, .016, []); const b = document.querySelector('.hud .taste.fest').getBoundingClientRect(); return [b.x + b.width / 2, b.y + b.height / 2]; }); const l = await lage(); await schieb(k[0] - l[0], k[1] - l[1]); await page.waitForTimeout(350);
    ok('Hinweis unter dem Spielzeiger', await page.evaluate(() => !!document.querySelector('.tipp') && !!document.querySelector('.taste.drueber'))); await page.mouse.down(); await page.mouse.up(); ok('Klick auf eine Fähigkeit wirkt', await page.evaluate(() => !!window.__fw.input.aiming || window.__fw.input.stats.cast > 0 || !!document.querySelector('.meldung,.hinweis,.toast')));
    await page.screenshot({ path: 'shots/spielzeiger.png' });
    await page.evaluate(() => window.__fw.input.update(.016)); await page.evaluate(() => window.__fw.app.pauseMenu()); await page.evaluate(() => window.__fw.input.update(.016)); await page.waitForTimeout(400); ok('Menü gibt die Maus frei', await page.evaluate(() => !document.pointerLockElement));
    await page.evaluate(() => { [...document.querySelectorAll('button')].find(b => b.textContent === 'Weiterspielen').click(); }); await page.waitForTimeout(100); await page.evaluate(() => window.__fw.input.update(.016)); await page.waitForTimeout(500); console.log('nach dem Menü:', await page.evaluate(() => window.__fwZeiger.stand));
  }
  // Ersatzweg: Festhalten verboten
  await page.evaluate(() => { document.exitPointerLock(); HTMLElement.prototype.requestPointerLock = async () => { throw new DOMException('x', 'SecurityError'); }; Element.prototype.requestPointerLock = HTMLElement.prototype.requestPointerLock; }); await page.waitForTimeout(300); await page.mouse.click(z[2] / 2, z[3] / 2); await page.waitForTimeout(300);
  ok('Verbot erkannt', await page.evaluate(() => window.__fwZeiger.stand) === 'verboten'); await raender('Vollbild ohne Festhalten', z[2], z[3]);
  for (const [n, x, y, a, b] of [['rechts', z[2] + 4, 300, 1, 0], ['links', -3, 300, -1, 0], ['oben', 400, -2, 0, -1], ['unten', 400, z[3] + 5, 0, 1]]) { await page.mouse.move(z[2] / 2, z[3] / 2); await raus(x, y); const r = await fahr(20, 1700); ok('zweiter Bildschirm ' + n + ', fährt nach 1,7 s weiter', passt(r, a, b), r); }
} finally { await close(); } console.log(schlecht ? schlecht + ' schlecht' : 'alles gut'); process.exit(schlecht ? 1 : 0);
