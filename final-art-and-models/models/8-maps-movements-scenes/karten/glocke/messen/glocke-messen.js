// Misst „The First King“ auf der echten Grafikkarte. Im Spiel (index.html?karte=glocke, laufende Partie) in der Konsole einfügen.
// Hält das Spiel in sechs Momenten an, zeichnet je Fassung 150 Bilder bei gleicher Auflösung und gibt ms der Grafikkarte je Bild aus.
(async () => {
  const f = window.__fw, v = f.view, A = v.arena, gl = A.glocke, s = f.sim, aus = [], echt = f.session.update; if (!gl) return console.log('Karte Glocke ist nicht an');
  const kopf = { gpu: A.gpu ? 'ok' : 'noch keine Zeit', breite: A.width, hoehe: A.height, massstab: A.scale, dynamisch: A.dynamic }; A.dynamic = false; f.session.update = () => {};
  const bilder = n => new Promise(r => { let i = 0; const z = () => ++i > n ? r() : requestAnimationFrame(z); z(); });
  const bis = t => { let g = 0; while (s.time < t && !s.over && g++ < 1e5) { echt.call(f.session, 50); f.session.takeEvents?.(); } }, G = s.glocke;
  const miss = async (moment, teil) => { if (teil) gl.teile[teil] = false; await bilder(150); aus.push({ moment, ohne: teil || '', ms: +A.gpu.toFixed(2), prozessor: +v.stats.cpu.toFixed(2), einheiten: v.stats.units, aufrufe: v.stats.calls }); if (teil) gl.teile[teil] = true; };
  const blick = (x, z, h) => { v.cam.focus(x, z, true); v.cam.th = v.cam.height = h; };
  try {
    v.film('intro', { x: -62, z: -61 }, () => {}); await miss('Auftakt'); v.film(null);
    blick(0, 4, 48); for (const q of ['', 'koenig', 'kerzen']) await miss('Mitte, ruhig', q);
    blick(0, -26, 34); for (const q of ['', 'koenig', 'kerzen']) await miss('Blick ins Grab, Schädel', q); blick(0, 30, 34); for (const q of ['', 'glocke']) await miss('Blick ins Grab, Glocke', q); blick(0, 4, 48);
    let g = 0; while (G.phase !== 'laeuten' && !s.over && g++ < 900) bis(s.time + .5); const schlag = G.schlag;
    bis(schlag - 2); await miss('Läuten, zehnter Schlag'); bis(schlag + .6); for (const q of ['', 'strahlen']) await miss('Blick des Königs', q);
    bis(schlag + 5); await miss('Die Toten kämpfen');
  } finally { f.session.update = echt; A.dynamic = kopf.dynamisch; }
  console.log(JSON.stringify(kopf)); console.table(aus); window.glockeMessung = { kopf, aus }; return aus;
})();
