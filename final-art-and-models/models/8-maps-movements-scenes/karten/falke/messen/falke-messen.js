// Misst „The Wings of Falkenmark“ auf der echten Grafikkarte. Im Spiel (index.html?karte=falke, laufende Partie) in der Konsole einfügen.
// Hält das Spiel in sechs Momenten an, zeichnet je Fassung 150 Bilder bei gleicher Auflösung und gibt ms der Grafikkarte je Bild aus.
(async () => {
  const f = window.__fw, v = f.view, A = v.arena, fa = A.falke, s = f.sim, aus = [], echt = f.session.update; if (!fa) return console.log('Karte Falke ist nicht an');
  const kopf = { gpu: A.gpu ? 'ok' : 'noch keine Zeit', breite: A.width, hoehe: A.height, massstab: A.scale, dynamisch: A.dynamic }; A.dynamic = false; f.session.update = () => {};
  const bilder = n => new Promise(r => { let i = 0; const z = () => ++i > n ? r() : requestAnimationFrame(z); z(); });
  const bis = t => { let g = 0; while (s.time < t && !s.over && g++ < 1e5) { echt.call(f.session, 50); f.session.takeEvents?.(); } }, K = s.schwinge;
  const miss = async (moment, teil) => { if (teil) fa.teile[teil] = false; await bilder(150); aus.push({ moment, ohne: teil || '', ms: +A.gpu.toFixed(2), prozessor: +v.stats.cpu.toFixed(2), einheiten: v.stats.units, aufrufe: v.stats.calls }); if (teil) fa.teile[teil] = true; };
  const blick = (x, z, h) => { v.cam.focus(x, z, true); v.cam.th = v.cam.height = h; };
  try {
    v.film('intro', { x: -62, z: -61 }, () => {}); await miss('Auftakt'); v.film(null);
    blick(0, 0, 48); for (const q of ['', 'kopf', 'schwingen', 'rumpf', 'wolken']) await miss('Mitte, gefaltet', q);
    blick(28, 0, 48); await miss('Osten, gefaltet'); let g = 0; while (K.phase !== 'warnung' && !s.over && g++ < 900) bis(s.time + .5); const auf = K.auf;
    bis(auf - 2); await miss('Ruf'); bis(auf + .8); for (const q of ['', 'boe']) await miss('Schwingen offen, Böe', q); bis(auf + 12); for (const q of ['', 'schwingen']) await miss('Schwingen offen', q);
    blick(28, 0, 13.5); await miss('Federn ganz nah'); blick(28, 0, 48); bis(K.zu - 2); await miss('Rasseln'); bis(K.zu + .3); for (const q of ['', 'boe']) await miss('Hochschlagen', q);
  } finally { f.session.update = echt; A.dynamic = kopf.dynamisch; }
  console.log(JSON.stringify(kopf)); console.table(aus); window.falkeMessung = { kopf, aus }; return aus;
})();
