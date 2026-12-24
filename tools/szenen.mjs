// node tools/szenen.mjs <auftritt|kauf|sieg|niederlage|einsturz> [Volk] [Zeiten 0.5,1.2 | film] [Breite] [Team]
// HELD=HE_Shaman nimmt einen anderen Helden, MEHR='&karte=hirsch' hängt etwas an die Adresse.
// Rechnet eine Szene ohne Grafikkarte Bild für Bild. Zeiten = Standbilder nach shots/szenen/, film = BPS (Voreinstellung 24) Bilder je Sekunde als JPEG
import { open } from './browser.mjs'; import fs from 'node:fs';
const [was = 'auftritt', volk = 'Human', zeiten = '1,2,3', breite = '960', team = '0', stufe = 'high'] = process.argv.slice(2), W = +breite, H = Math.round(W * 9 / 16), film = zeiten === 'film', ziel = `shots/szenen/${was}-${process.env.HELD || volk}-${team}${film ? '-film' : ''}`; fs.mkdirSync(ziel, { recursive: true });
const BPS = +(process.env.BPS || 24);
const { page, close } = await open('index.html?roh&ohnevorladen&ohnemarken&voelker=neu' + (process.env.MEHR || ''), { w: W, h: H });
try {
  await page.evaluate(q => { localStorage.setItem('fw.settings', JSON.stringify({ quality: q })); }, stufe);
  await page.evaluate(async ([volk, team, was, held]) => { while (!__fw?.app?.data?.race) await new Promise(r => setTimeout(r, 50)); let s = 7; Math.random = () => { s = (s * 16807) % 2147483647; return s / 2147483647; }; const andere = volk === 'Human' ? 'Orc' : 'Human', races = {}; for (let t = 0; t < 4; t++) races[t * 3] = t === team ? volk : andere; return __fwStart({ manual: true, auto: true, teamSize: 1, seed: 7, race: volk, hero: held || __fw.app.data.race[volk].heroes[0], team, races }).then(() => 1); }, [volk, +team, was, process.env.HELD || '']);
  const info = await page.evaluate(async ([was, team, volk]) => {
    const f = __fw, v = f.view, R = f.regie, s = f.sim, me = team * 3; v.arena.dynamic = false; document.querySelector('.hud').style.visibility = 'hidden'; window.__ev = [];
    const vorhang = ab => {}, bild = ab => { v.frame(1, R.takt(1 / 30), window.__ev.splice(0)); }; window.__bild = bild;
    const lauf = t => { while (s.time < t) { f.session.update(50); f.session.takeEvents(); } for (let i = 0; i < 6; i++) f.step(50); };
    if (was === 'auftritt' || was === 'kauf') { const u = s.units.get(s.players[me].heroId); await R.lader.sofort(u.type); if (was === 'kauf') lauf(8); const held = u.type; R.auftritt({ sim: s, u, art: was === 'kauf' ? 'kauf' : 'anfang', vorhang, held }); }
    else { lauf(60); const w = was === 'niederlage' ? (team + 1) % 4 : team, l = s.barracks.filter(b => b.team !== w && b.alive); if (was === 'niederlage') l.sort((a, b) => (a.team === team) - (b.team === team)); else l.sort((a, b) => (a.team === (team + 2) % 4) - (b.team === (team + 2) % 4)); 
      for (const b of l.slice(0, -1)) { s.downBarracks(b, null); } f.session.update(50); f.session.takeEvents(); for (let i = 0; i < 40; i++) f.step(50); const b = l.at(-1); s.downBarracks(b, null); const ev = s.events.slice(); s.events = []; if (was === 'einsturz') s.over = false;
      R.ereignisse(ev, s); window.__ev = ev; if (was === 'einsturz') R.untergang({ sim: s, team: b.team }); else { R.ende({ sim: s, me, won: was === 'sieg', vorhang, fertig: () => { window.__aus = true; } }); v.triumph(s.winner); { await new Promise(r => setTimeout(r, 1500)); while (R.lader.schritt()); } } }
    return { laeuft: R.laeuft, voll: R.lader.geladen, mb: (R.lader.bytes / 1e6).toFixed(1), schritt: R.lader.stat, winner: s.winner, over: s.over };
  }, [was, +team, volk]); console.log(JSON.stringify(info));
  const T = film ? null : zeiten.split(',').map(Number); let n = 0, t = 0; const max = film ? 12 : T.at(-1) + .02;
  while (t < max) {
    const bis = film ? t + 1 / BPS : T[n]; const r = await page.evaluate(([d]) => { const f = __fw, R = f.regie, v = f.view; let k = d; if (d > .05) { const af = v.arena.render; let i = 0; const m = Math.ceil(d / (1 / 30)); v.arena.render = () => {}; for (; i < m; i++) { if (i === m - 1) v.arena.render = af; v.frame(1, R.takt(d / m), window.__ev.splice(0)); if (!R.laeuft) break; } v.arena.render = af; } else v.frame(1, R.takt(d), window.__ev.splice(0)); v.arena.raw.schatten(); v.frame(1, 0, []); return { l: R.laeuft, tris: v.renderer.info.render.triangles, calls: v.renderer.info.render.calls, prog: v.renderer.info.programs.length, d: v.renderer.domElement.toDataURL('image/jpeg', .88) }; }, [bis - t]);
    t = bis; if (!r.l && film) break; fs.writeFileSync(`${ziel}/${film ? String(n).padStart(4, '0') : t.toFixed(2)}.jpg`, Buffer.from(r.d.split(',')[1], 'base64')); if (!film) console.log(t, r.l, 'Dreiecke', r.tris, 'Aufrufe', r.calls, 'Programme', r.prog); n++; if (!film && n >= T.length) break;
  }
} finally { await close(); }
