import fs from 'node:fs'; process.chdir('/root/fw-61'); const { open } = await import('/root/fw-61/tools/browser.mjs');
for (const race of ['Human', 'Orc']) {
  const { page, close } = await open('index.html?roh', { w: 640, h: 360 });
  try {
    await page.evaluate(r => window.__fwStart({ manual: true, seed: 7, race: r, hero: r === 'Human' ? 'HE_Captain' : 'HE_Warlord', teamSize: 1, auto: true, races: Array(12).fill(r) }), race);
    const url = await page.evaluate(async () => {
      const f = window.__fw, v = f.view, a = v.arena.raw, T = await import('three'), M = (await import('./js/shared/map.js'));
      for (let i = 0; i < 4; i++) f.step(16, true);
      const H = M.WORLD?.half ?? M.MAP.half, R = v.renderer, S = 1024;
      let sc = a.root; while (sc.parent) sc = sc.parent;
      const keep = new Set([a.welt, a.sun, a.sun.target, a.sky]); const names = sc.children.map(c => [c.type, c.name, keep.has(c)]);
      let up = a.root; for (const c of sc.children) if (!c.isLight && !keep.has(c) && c !== a.root && !c.getObjectById?.(a.root.id)) c.visible = false;
      const cam = new T.OrthographicCamera(-H, H, H, -H, 1, 400); cam.position.set(0, 200, 0); cam.up.set(0, 0, -1); cam.lookAt(0, 0, 0); cam.updateMatrixWorld();
      a.sky.visible = false; sc.traverse(o => { if (o.isMesh && [o.material].flat().some(m => m.transparent)) o.visible = false; }); R.shadowMap.enabled = false; a.sun.castShadow = false; a.U.fx.value = 0; R.setRenderTarget(null); R.setPixelRatio(1); R.setSize(S, S, false); R.toneMapping = T.ACESFilmicToneMapping; R.toneMappingExposure = 2.6; sc.fog = null;
      R.render(sc, cam); R.render(sc, cam); return { u: R.domElement.toDataURL('image/png'), H, names };
    });
    console.log(race, url.H, JSON.stringify(url.names).slice(0, 900)); fs.writeFileSync(`/tmp/karte-${race}.png`, Buffer.from(url.u.split(',')[1], 'base64'));
  } finally { await close(); }
}
