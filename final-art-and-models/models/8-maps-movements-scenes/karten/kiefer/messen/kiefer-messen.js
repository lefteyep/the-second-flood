// Misst „The Howling Jaw“ auf der echten Grafikkarte. Im Spiel (index.html?karte=kiefer, laufende Partie) in der Konsole einfügen.
// Hält das Spiel in sechs Momenten an, zeichnet je Fassung 150 Bilder bei gleicher Auflösung und gibt ms der Grafikkarte je Bild aus.
(async () => {
  const f = window.__fw, v = f.view, A = v.arena, ki = A.kiefer, s = f.sim, aus = [], echt = f.session.update; if (!ki) return console.log('Karte Kiefer ist nicht an');
  const kopf = { gpu: A.gpu ? 'ok' : 'noch keine Zeit', breite: A.width, hoehe: A.height, massstab: A.scale, dynamisch: A.dynamic }; A.dynamic = false; f.session.update = () => {};
  const bilder = n => new Promise(r => { let i = 0; const z = () => ++i > n ? r() : requestAnimationFrame(z); z(); });
  const bis = t => { let g = 0; while (s.time < t && !s.over && g++ < 1e5) { echt.call(f.session, 50); f.session.takeEvents?.(); } }, K = s.kiefer;
  const miss = async (moment, teil) => { if (teil) ki.teile[teil] = false; await bilder(150); aus.push({ moment, ohne: teil || '', ms: +A.gpu.toFixed(2), prozessor: +v.stats.cpu.toFixed(2), einheiten: v.stats.units, aufrufe: v.stats.calls }); if (teil) ki.teile[teil] = true; };
  const blick = (x, z, h) => { v.cam.focus(x, z, true); v.cam.th = v.cam.height = h; };
  try {
    v.film('intro', { x: -62, z: -61 }, () => {}); await miss('Auftakt'); v.film(null);
    blick(0, 0, 48); for (const q of ['', 'zaehne']) await miss('Mitte, ruhig', q);
    blick(0, -48, 48); for (const q of ['', 'schaedel', 'sandfall', 'duenen', 'tuch']) await miss('Schädel im Norden', q);
    blick(0, 0, 48); let g = 0; while (K.phase !== 'warnung' && !s.over && g++ < 900) bis(s.time + .5); const biss = K.biss;
    bis(biss - 2); await miss('Warnung'); bis(biss + 1); for (const q of ['', 'staub', 'faenge']) await miss('Zähne schließen', q);
    bis(biss + 8); await miss('Kampf im Maul'); blick(0, 0, 13.5); await miss('Kampf im Maul, nah');
  } finally { f.session.update = echt; A.dynamic = kopf.dynamisch; }
  console.log(JSON.stringify(kopf)); console.table(aus); window.kieferMessung = { kopf, aus }; return aus;
})();
