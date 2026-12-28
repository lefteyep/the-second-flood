// Misst die Karte „Hafen“ auf der echten Grafikkarte. Im Spiel (index.html?karte=hafen, laufende Partie) in der Konsole einfügen.
// Hält das Spiel in fünf Momenten an, zeichnet je Fassung 150 Bilder bei gleicher Auflösung und gibt ms der Grafikkarte je Bild aus.
(async () => {
  const f = window.__fw, v = f.view, A = v.arena, ha = A.hafen, s = f.sim, aus = [], echt = f.session.update; if (!ha) return console.log('Karte Hafen ist nicht an');
  const kopf = { gpu: A.gpu ? 'ok' : 'noch keine Zeit', breite: A.width, hoehe: A.height, massstab: A.scale, dynamisch: A.dynamic }; A.dynamic = false; f.session.update = () => {};
  const bilder = n => new Promise(r => { let i = 0; const z = () => ++i > n ? r() : requestAnimationFrame(z); z(); });
  const bis = t => { let g = 0; while (s.time < t && !s.over && g++ < 1e5) { echt.call(f.session, 50); f.session.takeEvents?.(); } }, H = s.hafen;
  const miss = async (moment, teil) => { if (teil) ha.teile[teil] = false; await bilder(150); aus.push({ moment, ohne: teil || '', ms: +A.gpu.toFixed(2), einheiten: v.stats.units, aufrufe: v.stats.calls }); if (teil) ha.teile[teil] = true; };
  try {
    v.cam.focus(0, 4, true); v.cam.th = v.cam.height = 48; await miss('jetzt');
    let g = 0; while (H.phase !== 'warnung' && !s.over && g++ < 600) bis(s.time + .5); const ziel = H.bruch, T = ha.TORE[H.quelle]; await miss('Warnung, Mitte');
    v.cam.focus(T.x * .85, T.z * .8, true); bis(ziel - .8); await miss('Schere am Tor'); await miss('Schere am Tor', 'krebs'); await miss('Schere am Tor', 'meer');
    bis(ziel + .7); await miss('Mauer bricht'); await miss('Mauer bricht', 'gischt'); await miss('Mauer bricht', 'bruch'); await miss('Mauer bricht', 'strom'); await miss('Mauer bricht', 'straehnen'); await miss('Mauer bricht', 'staub'); await miss('Mauer bricht', 'splitter');
    v.cam.focus(0, 4, true); bis(ziel + 6); await miss('Strom, Mitte'); await miss('Strom, Mitte', 'strom'); await miss('Strom, Mitte', 'gischt'); await miss('Strom, Mitte', 'fuesse');
    v.cam.th = v.cam.height = 20; await miss('Strom, nah'); await miss('Strom, nah', 'strom');
  } finally { f.session.update = echt; A.dynamic = kopf.dynamisch; }
  console.log(JSON.stringify(kopf)); console.table(aus); window.hafenMessung = { kopf, aus }; return aus;
})();
