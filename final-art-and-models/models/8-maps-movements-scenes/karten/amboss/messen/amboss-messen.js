// Misst die Karte „Amboss“ auf der echten Grafikkarte. Im Spiel (index.html?karte=amboss, laufende Partie) in der Konsole einfügen.
// Hält das Spiel in fünf Momenten an, zeichnet je Fassung 150 Bilder bei gleicher Auflösung und gibt ms der Grafikkarte je Bild aus.
(async () => {
  const f = window.__fw, v = f.view, A = v.arena, am = A.amboss, s = f.sim, aus = [], echt = f.session.update; if (!am) return console.log('Karte Amboss ist nicht an');
  const kopf = { gpu: A.gpu ? 'ok' : 'noch keine Zeit', breite: A.width, hoehe: A.height, massstab: A.scale, dynamisch: A.dynamic }; A.dynamic = false; f.session.update = () => {};
  const bilder = n => new Promise(r => { let i = 0; const z = () => ++i > n ? r() : requestAnimationFrame(z); z(); });
  const bis = t => { let g = 0; while (s.time < t && !s.over && g++ < 1e5) { echt.call(f.session, 50); f.session.takeEvents?.(); } }, H = s.hammer; v.cam.focus(0, 2, true); v.cam.th = v.cam.height = 48;
  const miss = async (moment, teil) => { if (teil) am.teile[teil] = false; await bilder(150); aus.push({ moment, ohne: teil || '', ms: +A.gpu.toFixed(2), einheiten: v.stats.units, aufrufe: v.stats.calls }); if (teil) am.teile[teil] = true; };
  try {
    await miss('jetzt'); if (H.schlag - s.time > 14) bis(H.schlag - 14); const ziel = H.schlag; await miss('ruhig'); await miss('ruhig', 'see');
    bis(ziel - 1); await miss('Schatten'); await miss('Schatten', 'schatten'); bis(ziel - .1); await miss('Hammer fällt'); await miss('Hammer fällt', 'hammer');
    bis(ziel + .3); await miss('Aufprall'); await miss('Aufprall', 'staub'); await miss('Aufprall', 'funken'); await miss('Aufprall', 'hammer'); bis(ziel + 6); await miss('Sterneisen');
  } finally { f.session.update = echt; A.dynamic = kopf.dynamisch; }
  console.log(JSON.stringify(kopf)); console.table(aus); window.ambossMessung = { kopf, aus }; return aus;
})();
