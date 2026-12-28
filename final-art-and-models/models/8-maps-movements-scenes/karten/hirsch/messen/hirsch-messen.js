// Misst die Karte „Hirsch“ auf der echten Grafikkarte. Im Spiel (index.html?karte=hirsch, laufende Partie) in der Konsole einfügen.
// Hält das Spiel in sechs Momenten an, zeichnet je Fassung 150 Bilder bei gleicher Auflösung und gibt ms der Grafikkarte je Bild aus.
(async () => {
  const f = window.__fw, v = f.view, A = v.arena, hi = A.hirsch, s = f.sim, aus = [], echt = f.session.update; if (!hi) return console.log('Karte Hirsch ist nicht an');
  const kopf = { gpu: A.gpu ? 'ok' : 'noch keine Zeit', breite: A.width, hoehe: A.height, massstab: A.scale, dynamisch: A.dynamic }; A.dynamic = false; f.session.update = () => {};
  const bilder = n => new Promise(r => { let i = 0; const z = () => ++i > n ? r() : requestAnimationFrame(z); z(); });
  const bis = t => { let g = 0; while (s.time < t && !s.over && g++ < 1e5) { echt.call(f.session, 50); f.session.takeEvents?.(); } }, N = s.nacht;
  const miss = async (moment, teil) => { if (teil) hi.teile[teil] = false; await bilder(150); aus.push({ moment, ohne: teil || '', ms: +A.gpu.toFixed(2), prozessor: +v.stats.cpu.toFixed(2), einheiten: v.stats.units, aufrufe: v.stats.calls }); if (teil) hi.teile[teil] = true; };
  try {
    for (const q of ['', 'hirsch', 'dunst']) { v.film('intro', { x: -62, z: -61 }, () => {}); await miss('Auftakt, Blick auf den Hirsch', q); v.film(null); } // die ersten 2,5 s der Fahrt
    v.cam.focus(0, 4, true); v.cam.th = v.cam.height = 48; await miss('Tag, Mitte'); await miss('Tag, Mitte', 'blaetter'); await miss('Tag, Mitte', 'wasser');
    v.cam.focus(-58, -20, true); v.cam.th = v.cam.height = 40; for (const q of ['', 'wasser', 'nebel', 'ufer', 'weiden', 'lichter']) await miss('Teich am Rand', q); v.cam.focus(0, 4, true); v.cam.th = v.cam.height = 48;
    let g = 0; while (N.phase !== 'daemmerung' && !s.over && g++ < 600) bis(s.time + .5); const ziel = N.beginn;
    bis(ziel - 1); await miss('Dämmerung');
    bis(ziel + 6); await miss('Nacht, Mitte'); await miss('Nacht, Mitte', 'nacht'); await miss('Nacht, Mitte', 'strahl');
    const k = N.kegel[0]; v.cam.focus(k.x, k.z, true); v.cam.th = v.cam.height = 20; await miss('Mondlicht, nah'); await miss('Mondlicht, nah', 'nacht'); await miss('Mondlicht, nah', 'strahl');
  } finally { f.session.update = echt; A.dynamic = kopf.dynamisch; }
  console.log(JSON.stringify(kopf)); console.table(aus); window.hirschMessung = { kopf, aus }; return aus;
})();
