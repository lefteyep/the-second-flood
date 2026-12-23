// node tools/blender/compare_figs.mjs EL_BarkGuard=/tmp/figs/ref/BarkGuard [...] -> shots/figs/<Name>_vergleich.jpg   oben Quelle, unten Ergebnis, beides in kit.html im Licht des Spiels
// ohne "=": nur das Ergebnis. Dazu _team.jpg (Teamfarben 0-3, LOD1) und _anim.jpg (alle Bewegungen)
import { open } from '../browser.mjs'; import fs from 'node:fs';
const out = `${import.meta.dirname}/../../shots/figs/`; fs.mkdirSync(out, { recursive: true }); const { page, close } = await open('dev/kit.html', { w: 800, h: 600 });
try {
  await page.waitForFunction('window.ready'); await page.route(/units\/REF_/, r => { const m = /REF_(\w+)\.(glb|json)/.exec(r.request().url()); r.fulfill({ body: fs.readFileSync(`${src}.${m[2]}`), contentType: m[2] === 'json' ? 'application/json' : 'model/gltf-binary' }); }); let src = '';
  const save = (n, d) => fs.writeFileSync(out + n + '.jpg', Buffer.from(d.split(',')[1], 'base64'));
  for (const a of process.argv.slice(2)) {
    await page.reload(); await page.waitForFunction('window.ready');                             // Speicher: je Figur eine frische Seite
    const [u, ref] = a.split('='); src = ref; const inf = await page.evaluate(u => load(u, 0), u), H = inf.info.height, S = H * 1.3; console.log(u, JSON.stringify(inf));
    if (ref) save(u + '_vergleich', await page.evaluate(async ([u, H, S]) => { const im = []; const c = document.createElement('canvas'), x = c.getContext('2d'); c.width = 1600; c.height = 1400; let row = 0;
      for (const n of ['REF_' + u, u]) { const f = await load(n, 0), r = H / f.info.height, d = await sheet([[0, 'idle', 0], [150, 'idle', 0], [35, 'attack', .45], [70, 'walk', .25]].map(([yaw, clip, t]) => ({ yaw, clip, t, w: 400, h: 700, span: S, target: .48 * r })), 4), i = new Image(); i.src = d; await i.decode(); x.drawImage(i, 0, 700 * row++); } return c.toDataURL('image/jpeg', .92); }, [u, H, S]));
    save(u + '_team', await page.evaluate(async ([u, S]) => { const c = document.createElement('canvas'), x = c.getContext('2d'); c.width = 1600; c.height = 900; for (let t = 0; t < 4; t++) { await load(u, t); const d = await sheet([{ yaw: 25, clip: 'idle', w: 400, h: 560, span: S }], 1), e = await sheet([0, 1].map(lod => ({ yaw: 30, lod, clip: 'idle', w: 200, h: 300, px: 130, pitch: -56, target: .45 })), 2); for (const [q, y] of [[d, 0], [e, 580]]) { const i = new Image(); i.src = q; await i.decode(); x.drawImage(i, t * 400, y); } } return c.toDataURL('image/jpeg', .92); }, [u, S]));
    await page.evaluate(u => load(u, 0), u); const an = []; for (const c of inf.clips) for (let i = 0; i < 8; i++) an.push({ clip: c, t: c === 'idle' || c === 'walk' ? i / 8 : [0, .15, .3, .4, .5, .62, .8, 1][i], yaw: c === 'walk' ? 75 : 40, w: 230, h: 230, span: H * 1.7, target: .5, pitch: -12 }); save(u + '_anim', await page.evaluate(a => sheet(a, 8), an));
  }
} finally { await close(); }
