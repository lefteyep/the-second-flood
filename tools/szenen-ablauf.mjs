// node tools/szenen-ablauf.mjs <ablauf|sieg|ohne|spaet|zuspaet>   Prüft die Szenen im echten Spielablauf (Schleife läuft, nur das Zeichnen ist abgeschaltet)
//   ablauf: Anflug überspringen, zweiten Helden über die Spielregeln kaufen (Stillstand, richtiger Held, volles Modell), überspringen, Rückkauf online ohne Kamera, Niederlage überspringen, Endbild
//   sieg:   Anflug und Sieg ungekürzt bis zum Endbild, mit den Sicherheitsregeln der Spielseite (FW_CSP=1)
//   spaet:  zweiter Held sofort gekauft, seine Figur braucht noch 2,5 s: der Auftritt kommt nach. zuspaet: 7 s, der Auftritt entfällt
//   ohne:   volle Modelle fehlen, Grafik niedrig: alles läuft mit den Kampfmodellen weiter
const was = process.argv[2] || 'ablauf'; if (was === 'sieg') process.env.FW_CSP = '1'; const { open } = await import('./browser.mjs');
const { page, close } = await open('index.html?roh&ohnevorladen', { w: 640, h: 360 }); let schlecht = 0; const pruefe = (n, ok, mehr = '') => { if (!ok) schlecht++; console.log(ok ? 'gut     ' : 'SCHLECHT', n, mehr); };
page.on('pageerror', e => { schlecht++; console.log("Seitenfehler", String(e.stack || e).slice(0, 400)); });
const stand = () => page.evaluate(() => ({ t: +__fw.sim.time.toFixed(2), szene: __fw.regie?.laeuft || null, sek: +(__fw.regie?.szene?.t || 0).toFixed(1), voll: !!__fw.regie?.szene?.held?.voll, held: __fw.regie?.szene?.held?.art || null, mb: __fw.regie ? +(__fw.regie.lader.bytes / 1e6).toFixed(1) : 0, film: __fw.view.filming, hudZu: document.querySelector('.hud')?.classList.contains('zu'), schrift: document.querySelectorAll('.film:not(.weg) h2').length, balken: document.querySelectorAll('.film').length, state: __fw.state, ende: !!document.querySelector('.ende, .endbild, .end, [class*=end]'), prog: __fw.view.renderer.info.programs.length, weg: __fw.view.crowd.recs.size, buehne: !!__fw.view.buehne }));
const warte = async (f, ms, n) => { const t = Date.now(); while (Date.now() - t < ms) { const s = await stand(); if (f(s)) return s; await page.waitForTimeout(80); } const s = await stand(); pruefe('Zeit abgelaufen: ' + n, false, JSON.stringify(s)); return s; };
try {
  if (was === 'ohne') await page.route('**/voll/*.glb', r => r.fulfill({ status: 404, body: '' }));
  await page.evaluate(q => localStorage.setItem('fw.settings', JSON.stringify({ quality: q })), was === 'ohne' ? 'low' : 'high'); if (was === 'ohne') await page.reload();
  await page.evaluate(() => { const f = setInterval(() => { const a = window.__fw?.view?.arena; if (a && window.__fw.sim && window.__fw.regie) { clearInterval(f); a.render = () => {}; a.dynamic = false; } }, 5); return __fwStart({ auto: true, teamSize: 1, race: 'Human', hero: 'HE_StormMage', team: 0 }).then(() => 1); });
  let s = await stand(); pruefe('Anflug läuft als Szene', s.szene === 'auftritt' && s.film, JSON.stringify(s)); pruefe(was === 'ohne' ? 'ohne volles Modell' : 'volles Modell von Anfang an', was === 'ohne' ? !s.voll : s.voll);
  if (was === 'sieg') { s = await warte(q => !q.film, 14000, 'Anflug endet von selbst'); pruefe('danach Spiel frei', !s.szene && !s.hudZu && s.balken <= 1, JSON.stringify(s)); }
  else { await page.waitForTimeout(600); await page.keyboard.press('Space'); await page.waitForTimeout(150); s = await stand(); pruefe('Taste beendet den Anflug', !s.szene && !s.film && !s.hudZu, JSON.stringify(s)); }
  if (was === 'ablauf') {
    const kauf = online => page.evaluate(online => { const g = __fw; g.regie.neu(); if (online) Object.defineProperty(g.session, 'online', { value: true, configurable: true }); const p = g.sim.players[0]; const S = g.session, alt = S.takeEvents; S.takeEvents = () => { S.takeEvents = alt; return [...alt.call(S), { type: 'upgrade', what: 'Hero', slot: 0, id: p.heroId }]; }; }, online);
    await warte(q => q.t > 5.2, 20000, 'Spielzeit'); await page.evaluate(async () => { const g = __fw, p = g.sim.players[0]; await g.view.crowd.loadType('HE_WarPriest'); p.ai = null; g.sim.T.hero2At = 0; p.gold = 9999; g.sim.refreshCosts(p); g.session.submit({ t: 'buy', item: 'Hero2', hero: 'HE_WarPriest' }); });
    s = await warte(q => q.szene, 20000, 'Kauf startet'); pruefe('zweiter Held: der gekaufte tritt auf', s.held === 'HE_WarPriest', JSON.stringify(s)); const t0 = s.t; await page.waitForTimeout(700); s = await stand(); pruefe('Kauf: Spiel steht still, Szene läuft', s.szene === 'auftritt' && s.t - t0 < .11, JSON.stringify(s));
    s = await warte(q => q.voll, 6000, 'volles Modell kommt nach'); await page.mouse.click(300, 180); await page.waitForTimeout(500); const s2 = await stand(); pruefe('Klick beendet sie, Spiel läuft weiter', !s2.szene && !s2.film && !s2.hudZu && s2.t > s.t, JSON.stringify(s2)); pruefe('Speicher wieder frei', s2.mb === 0, s2.mb + ' MB');
    await page.waitForTimeout(3500); await kauf(true); await page.waitForTimeout(700); s = await stand(); pruefe('online: keine Kamera, Spiel läuft', !s.film && s.t > s2.t, JSON.stringify(s)); await page.evaluate(() => { delete __fw.session.online; });
  }
  if (was === 'spaet' || was === 'zuspaet') {
    await page.route('**/units/HE_WarPriest.*', async r => { await new Promise(ok => setTimeout(ok, was === 'spaet' ? 2500 : 7000)); await r.continue(); });
    await warte(q => q.t > 5.2, 20000, 'Spielzeit'); await page.evaluate(() => { const g = __fw, p = g.sim.players[0]; p.ai = null; g.sim.T.hero2At = 0; p.gold = 9999; g.sim.refreshCosts(p); g.session.submit({ t: 'buy', item: 'Hero2', hero: 'HE_WarPriest' }); }); const t0 = (await stand()).t;
    await page.waitForTimeout(1000); s = await stand(); pruefe('gekauft, Figur fehlt noch: Partie läuft weiter', !s.szene && s.t > t0, JSON.stringify(s));
    if (was === 'spaet') { s = await warte(q => q.szene, 9000, 'Auftritt kommt nach'); pruefe('Auftritt mit der richtigen Figur', s.held === 'HE_WarPriest' && s.t - t0 < 5.3, (s.t - t0).toFixed(1) + ' s nach dem Kauf'); s = await warte(q => !q.szene, 9000, 'Auftritt endet'); const t1 = s.t; await page.waitForTimeout(500); s = await stand(); pruefe('danach läuft die Partie', s.t > t1 && !s.hudZu, JSON.stringify(s)); }
    else { await page.waitForFunction(() => { const t = __fw.view.crowd.types.get('HE_WarPriest'); return t && !t.dummy; }, null, { timeout: 60000 }); await page.waitForTimeout(1000); s = await stand(); pruefe('zu spät: kein Auftritt mehr', !s.szene && !s.film && !s.hudZu, (s.t - t0).toFixed(1) + ' s nach dem Kauf'); }
    console.log(schlecht ? schlecht + ' FEHLER' : 'alles gut'); await close(); process.exit(schlecht ? 1 : 0);
  }
  const sieg = was !== 'ablauf'; await page.evaluate(sieg => { const m = __fw.sim; for (const b of m.barracks.filter(b => sieg ? b.team !== 0 : b.team === 0 && b.alive)) m.downBarracks(b, null); if (!sieg) for (const b of m.barracks.filter(b => b.team > 1)) m.downBarracks(b, null); }, sieg);
  s = await warte(q => q.szene, 6000, 'Ende beginnt'); console.log('         ', JSON.stringify(s)); 
  if (sieg) { s = await warte(q => q.szene === 'sieg', 9000, 'Siegerbild'); await page.waitForTimeout(2600); s = await stand(); pruefe('Sieg: Schrift steht', s.schrift === 1 && s.buehne, JSON.stringify(s)); s = await warte(q => q.ende, 12000, 'Endbild'); pruefe('Endbild kommt von selbst', !s.szene, JSON.stringify(s)); }
  else { await page.waitForTimeout(900); await page.keyboard.press('Enter'); s = await warte(q => q.ende, 4000, 'Endbild'); pruefe('Niederlage übersprungen, Endbild steht', !s.szene, JSON.stringify(s)); }
  console.log(schlecht ? schlecht + ' FEHLER' : 'alles gut');
} finally { await close(); }
