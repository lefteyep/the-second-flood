// Misst „The Walking Mountain“ auf der echten Grafikkarte. Im Spiel (index.html?karte=ochse, laufende Partie) in der Konsole einfügen.
// Hält das Spiel in fünf Momenten an, zeichnet je Fassung 150 Bilder bei gleicher Auflösung und gibt ms der Grafikkarte je Bild aus.
(async () => {
  const f = window.__fw, v = f.view, A = v.arena, ox = A.ochse, s = f.sim, aus = [], echt = f.session.update; if (!ox) return console.log('Karte Ochse ist nicht an');
  const kopf = { gpu: A.gpu ? 'ok' : 'noch keine Zeit', breite: A.width, hoehe: A.height, massstab: A.scale, dynamisch: A.dynamic }; A.dynamic = false; f.session.update = () => {};
  const bilder = n => new Promise(r => { let i = 0; const z = () => ++i > n ? r() : requestAnimationFrame(z); z(); });
  const bis = t => { let g = 0; while (s.time < t && !s.over && g++ < 1e5) { echt.call(f.session, 50); f.session.takeEvents?.(); } }, O = s.ochse;
  const miss = async (moment, teil) => { if (teil) ox.teile[teil] = false; await bilder(150); aus.push({ moment, ohne: teil || '', ms: +A.gpu.toFixed(2), prozessor: +v.stats.cpu.toFixed(2), einheiten: v.stats.units, aufrufe: v.stats.calls }); if (teil) ox.teile[teil] = true; };
  const blick = (x, z, h) => { v.cam.focus(x, z, true); v.cam.th = v.cam.height = h; };
  try {
    v.film('intro', { x: -62, z: -61 }, () => {}); for (const q of ['', 'ochse', 'fell', 'steppe']) await miss('Auftakt', q); v.film(null);
    blick(0, 4, 48); for (const q of ['', 'lager', 'staub']) await miss('Mitte, ruhig', q);
    blick(72, 0, 34); for (const q of ['', 'fell', 'rand', 'lager', 'ochse']) await miss('Ostrand mit Flanke', q); blick(0, 4, 48);
    bis(O.fall - 3); await miss('Warnung'); bis(O.fall + 3); for (const q of ['', 'faesser', 'staub']) await miss('Gekippt', q);
  } finally { f.session.update = echt; A.dynamic = kopf.dynamisch; }
  console.log(JSON.stringify(kopf)); console.table(aus); window.ochseMessung = { kopf, aus }; return aus;
})();
