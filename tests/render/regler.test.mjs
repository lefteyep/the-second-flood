// node regler.test.mjs [pfad/zu/regler.js]: spielt die Regelung mit einer nachgebildeten Karte durch.
// Karte: ms = fest + je * s², gemessen auf der RX 5700 XT bei 4K (0,56 = 10,2 ms, 0,88 = 14,9 ms): fest 7, je 10,2
import path from 'node:path'; import { pathToFileURL } from 'node:url';
const { createRegler } = await import(pathToFileURL(path.resolve(process.argv[2] || import.meta.dirname + '/../../game/js/render/regler.js')));
const S = [1, .92, .84, .76, .70, .65, .60, .56, .52, .5]; let schlecht = 0, z = 7; const zufall = () => (z = z * 16807 % 2147483647) / 2147483647;
/** last(t) = { fest, je, cpu }; uhr = Zeitmessung vorhanden; hz = Bildschirm */
function lauf(sek, last, { uhr = true, hz = 60, start = 3, oben = 2 } = {}) {
  const r = createRegler(S); r.start(start, oben); let t = 0, ema = 0, n = 0, vor = 0, k = 0, wechsel = 0, spur = []; const T = 1000 / hz;
  while (t < sek) { const l = last(t), g = (l.fest + (++k % 2 ? 1 : -1) * (l.schatten ?? 1) + l.je * r.wert ** 2) * (1 + (zufall() - .5) * .06), h = n ? Math.max(g, vor) : g, roh = Math.max(g + .8, l.cpu || 4), ms = Math.max(1, Math.ceil((roh - .3) / T)) * T; t += ms / 1000; n++; ema = n < 3 ? h : ema + (h - ema) * .08; vor = g;
    if (r.melde(ms, uhr && n > 12 ? ema : 0, uhr)) { wechsel++; n = 0; } if (!uhr) n = 0; spur.push([t, r.wert, ms]); }
  const nach = spur.filter(p => p[0] > sek * .6), fps = 1000 / (nach.reduce((s, p) => s + p[2], 0) / nach.length); return { ende: r.wert, wechsel, fps, spur, anteil: r.anteil, min: Math.min(...spur.map(p => p[1])) };
}
const pruef = (name, e, ok) => { if (!ok) schlecht++; console.log(ok ? 'ok    ' : 'FEHLER', name.padEnd(62), 'Ende', e.ende, 'kleinste', e.min, 'Wechsel', e.wechsel, 'Bilder/s', e.fps.toFixed(0)); };
let e; const ruhig = { fest: 7, je: 10.2 };
e = lauf(60, () => ruhig); pruef('ruhige Szene, gemessene Karte', e, e.ende >= .76 && e.wechsel <= 2 && e.fps > 58);
e = lauf(60, () => ({ ...ruhig, cpu: 26 })); pruef('Prozessor bremst auf 30: Auflösung bleibt oben', e, e.min >= .76);
e = lauf(60, t => t < 8 ? { ...ruhig, cpu: 60 } : ruhig); pruef('Startruckler 8 s', e, e.min >= .76);
e = lauf(60, t => ({ ...ruhig, cpu: Math.floor(t * 60) % 70 === 0 ? 120 : 4 })); pruef('einzelne Hänger etwa jede Sekunde', e, e.min >= .76);
const H = { 3: 217, 4: 167, 5: 117 }; let war = new Set(); e = lauf(60, t => { const k = Math.floor(t); if (H[k] && !war.has(k)) { war.add(k); return { ...ruhig, cpu: H[k] }; } return ruhig; }); pruef('Hänger am Anfang wie auf dem PC (217, 167, 117 ms)', e, e.min >= .76 && e.wechsel <= 2);
e = lauf(90, t => t > 10 && t < 30 ? { fest: 11, je: 16 } : ruhig); pruef('große Schlacht 20 s, danach wieder hinauf', e, e.min < .7 && e.ende >= .76);
e = lauf(90, t => t > 10 && t < 30 ? { fest: 11, je: 16, cpu: 5 } : { ...ruhig, cpu: 22 }); pruef('danach Prozessor am Anschlag: steigt trotzdem', e, e.ende >= .76);
e = lauf(120, () => ({ fest: 9, je: 14 })); pruef('dauernd schwer: findet Stufe und bleibt ruhig', e, e.fps > 55 && e.wechsel <= 6);
e = lauf(90, () => ({ fest: 8, je: 11, schatten: 2.5 })); pruef('Mittel passt, jedes zweite Bild verpasst den Takt', e, e.fps > 57 && e.ende >= .6);
e = lauf(120, t => ({ fest: 8 + 2.5 * Math.sin(t / 3), je: 12 })); pruef('schwankende Last: springt nicht ständig', e, e.wechsel <= 24);
e = lauf(60, () => ruhig, { hz: 72 }); pruef('Bildschirm mit 72 Hz', e, e.ende >= .7 && e.wechsel <= 4);
e = lauf(60, () => ({ fest: 2, je: 5 }), { start: 5 }); pruef('schnelle Karte steigt bis zur Obergrenze', e, e.ende === .84);
e = lauf(90, () => ({ ...ruhig, cpu: 26 }), { uhr: false }); pruef('ohne Zeitmessung, Prozessor bremst: Versuch wird zurückgenommen', e, e.ende >= .76);
e = lauf(90, () => ({ fest: 6, je: 22 }), { uhr: false }); pruef('ohne Zeitmessung, Karte bremst', e, e.ende < .76 && e.fps > 50);
e = lauf(120, t => t < 20 ? { fest: 6, je: 22 } : ruhig, { uhr: false }); pruef('ohne Zeitmessung: steigt wieder', e, e.ende >= .76);
process.exit(schlecht ? 1 : 0);
