// node tools/yrsa-umhang.mjs OUTDIR : Yrsa beside Gorrak in the real game, normal zoom: running, five moments of a duel, and in a crowd
import { open } from './browser.mjs'; import fs from 'node:fs'; const O = process.argv[2]; fs.mkdirSync(O, { recursive: true });
const { page: p, close } = await open('index.html?roh&ohnevorladen', { w: 1920, h: 1080 }); p.setDefaultTimeout(240000); p.on('pageerror', e => console.log('ERR', e.message.slice(0, 300)));
await p.waitForFunction(() => window.__fw?.state === 'title'); await p.evaluate(() => { __fw.settings.quality = 'high'; let s = 7; Math.random = () => (s = s * 48271 % 2147483647) / 2147483647; });
await p.evaluate(() => window.__fwStart({ manual: true, race: 'Human', hero: 'HE_Captain', teamSize: 1, team: 0, seed: 3 }).then(() => 1));
const shot = async n => { await p.screenshot({ path: `${O}/${n}.jpg`, type: 'jpeg', quality: 92, timeout: 240000 }); };
await p.evaluate(() => { const f = __fw, s = f.sim; for (let i = 0; i < 4; i++) f.step(50, false); for (const u of s.list) s.kill(u, null, true); s.waveAt = 1e9; s.siegeAt = 1e9; s.barracks.forEach(b => b.towerAt = 1e9); f.step(50, false); });
const auf = (art) => p.evaluate(art => { let q = 11; Math.random = () => (q = q * 48271 % 2147483647) / 2147483647; const f = __fw, s = f.sim; for (const u of s.list) s.kill(u, null, true); f.step(50, false); s.corpses.length = 0;
  const P = s.players[0], E = s.players.find(q => q && q.team !== 0); P.hero = 'HE_Captain'; P.heroAlive = false; const put = (u, x, z, dx, dz) => { u.x = u.px = x; u.z = u.pz = z; u.dx = dx; u.dz = dz; u.hp = u.maxHp = 1e6; return u; }, Y = window.Y = put(s.spawnHero(P), art === 'lauf' ? -7 : -1.1, 9, 1, 0);
  if (art === 'lauf') Y.order = { k: 'move', x: 9, z: 9, sx: 9, sz: 9 }; else { E.hero = 'HE_Warlord'; E.heroAlive = false; const G = put(s.spawnHero(E), 1.3, 9, -1, 0); }
  if (art === 'menge') { for (let i = 0; i < 10; i++) put(s.addSoldier(P, 'HU_Footman', 0, 0), -2.6 - (i / 5 | 0) * 1.4, 5.8 + (i % 5) * 1.6, 1, 0); for (let i = 0; i < 15; i++) put(s.addSoldier(E, 'OR_Warrior', 0, 0), 2.6 + (i / 5 | 0) * 1.6, 5.6 + (i % 5) * 1.7, -1, 0); }
  f.view.setSelection([]); const c = f.view.cam; c.min = 4; c.height = c.th = 13.5; }, art);
const los = (n, draw) => p.evaluate(([n, draw]) => { const f = __fw; for (let i = 0; i < n; i++) f.step(50, draw && i === n - 1 || draw === 2); f.view.cam.focus(Y.x + .3, Y.z, true); f.step(1, true); return Y.attackSeq; }, [n, draw]);
const schlag = async () => { let a = await los(1, 1), b = a; for (let i = 0; i < 80 && a === b; i++) b = await los(1, 1); };   // until she starts a blow
await auf('duell'); await los(4, 1); await new Promise(r => setTimeout(r, 25000));
const W = process.argv[3] || 'ldm';   // which scenes: l running, d duel, m crowd
if (W.includes('l')) { await auf('lauf'); await los(14, 0); await los(10, 2); await shot('lauf1'); await los(4, 2); await shot('lauf2'); }
if (W.includes('d')) { await auf('duell'); await los(12, 0); await schlag(); for (let i = 0; i < 6; i++) { await los(3, 2); await shot('duell' + i); } }
if (W.includes('m')) { await auf('menge'); await los(24, 0); await schlag(); for (let i = 0; i < 4; i++) { await los(4, 2); await shot('menge' + i); } }
await close(); process.exit(0);
