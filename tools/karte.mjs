import fs from 'node:fs'; import path from 'node:path'; process.chdir(path.join(import.meta.dirname, '..')); const { open } = await import('./browser.mjs');
// node tools/karte.mjs [Höhe] [Volk ...]   danach python3 tools/karte.py [Volk ...]
const HOCH = +(process.argv[2] || 45);   // unter Wolken und Dunst der Arena, über den Dächern
const KARTE = process.env.KARTE || '';   // KARTE=hafen: die Heimatkarte statt der Sonnenuhr, Bild /tmp/karte-hafen.png
const HELD = { Human: 'HE_Captain', Orc: 'HE_Warlord', Elf: 'HE_Huntress', Undead: 'HE_Mourner', Tideshell: 'HE_Iva', Bronzehorn: 'HE_Tarek', Dunefang: 'HE_Rauk' }, WER = process.argv.slice(3);
for (const race of WER.length ? WER : Object.keys(HELD)) {
  const { page, close } = await open('index.html?voelker=neu&roh&ohnevorladen' + (KARTE ? '&karte=' + KARTE : ''), { w: 640, h: 360 });
  try {
    await page.evaluate(([r, hero]) => window.__fwStart({ manual: true, seed: 7, race: r, hero, teamSize: 1, auto: true, races: Array(12).fill(r) }), [race, HELD[race]]);
    const url = await page.evaluate(async hoch => {
      const f = window.__fw, v = f.view, a = v.arena.raw, T = await import('three'), M = (await import('./js/shared/map.js'));
      for (let i = 0; i < 4; i++) f.step(16, true);
      const H = M.WORLD?.half ?? M.MAP.half, R = v.renderer, S = 1024; const HOCH = hoch;
      let sc = a.root; while (sc.parent) sc = sc.parent;
      const keep = new Set([a.welt, a.sun, a.sun.target, a.sky]); const names = sc.children.map(c => [c.type, c.name, keep.has(c)]);
      let up = a.root; for (const c of sc.children) if (!c.isLight && !keep.has(c) && c !== a.root && !c.getObjectById?.(a.root.id)) c.visible = false;
      const cam = new T.OrthographicCamera(-H, H, H, -H, 1, 400); cam.position.set(0, HOCH, 0); cam.up.set(0, 0, -1); cam.lookAt(0, 0, 0); cam.updateMatrixWorld();
      a.sky.visible = false; sc.traverse(o => { if (o.isMesh && [o.material].flat().some(m => m.transparent)) o.visible = false; }); R.shadowMap.enabled = false; a.sun.castShadow = false; a.U.fx.value = 0; R.setRenderTarget(null); R.setPixelRatio(1); R.setSize(S, S, false); R.toneMapping = T.ACESFilmicToneMapping; R.toneMappingExposure = 2.6; sc.fog = null;
      const G = new T.Box3(); sc.traverse(o => { if (o.isMesh) { G.setFromObject(o); if (G.max.x - G.min.x > 300 || G.min.y > 25) o.visible = false; } }); sc.background = null; R.setClearColor(0x0c1a22, 1); window.__sc = sc;
      const netze = [], B = new T.Box3(); sc.traverseVisible(o => { if (o.isMesh) { B.setFromObject(o); netze.push([o.name || o.material?.name || o.material?.type, +(B.max.x - B.min.x).toFixed(0), +B.min.y.toFixed(0), +B.max.y.toFixed(0)]); } });
      R.render(sc, cam); R.render(sc, cam); return { u: R.domElement.toDataURL('image/png'), H, names, netze };
    }, HOCH);
    console.log(race, url.H, JSON.stringify(url.netze.filter(n => n[1] > 60)).slice(0, 2500)); fs.writeFileSync(`/tmp/karte-${KARTE || race}.png`, Buffer.from(url.u.split(',')[1], 'base64'));
  } finally { await close(); }
}
