// Wählt die innere Auflösung. Herunter nur, wenn Bilder wirklich zu spät kommen und die Grafikkarte der Grund ist; hinauf durch Versuche.
// Die gemessene Kartenzeit allein löst nichts aus: Bei wenig Last senkt die Karte ihren Takt, dieselbe Arbeit dauert dann länger, und die Zeit
// bleibt hoch, obwohl viel Luft ist. Ob eine höhere Stufe hält, zeigen deshalb allein die verspäteten Bilder während des Versuchs.
// Immer eine Stufe auf einmal; hält eine Stufe nicht, wächst die Pause bis zum nächsten Versuch.
// Anteile des Bildtakts, gerechnet mit den schweren Bildern (Schatten entstehen nur in jedem zweiten). Bei 60 Hz: 15,3 / 13,8 / 13 ms.
// RAND: hier genügt ein einziges verspätetes Bild, denn bei so viel Last läuft die Karte mit vollem Takt und das nächste folgt sicher. MAX: darüber ist die Karte sicher der Grund. LUFT: darunter schneller hinauf. FREI: darunter ist die Karte an Verspätungen nicht schuld.
const MAX = .92, LUFT = .83, FREI = .78, RAND = .98;
const NORMAL = .76;     // tiefer nur bei anhaltenden Verspätungen, und von dort nach kurzer Pause zurück
const ANLAUF = 12;      // Sekunden nach dem Start oder einer neuen Partie ohne Versuch nach oben: da laden noch Dinge nach
const clamp = (v, a, b) => v < a ? a : v > b ? b : v;

/** stufen = Anteile der Leinwandkante, absteigend */
export function createRegler(stufen) {
  let i = 0, oben = 0, unten = stufen.length - 1, takt = 16.7, anteil = .55;     // anteil = Teil der Kartenzeit, der mit den Bildpunkten wächst; wird bei jedem Wechsel nachgemessen
  let zeit = 0, n = 0, summe = 0, warte = 0, ruhe = 0, geduld = 8, probe = null, sperre = 0, pause = 0, eng = 0, knapp = 0, alt4 = [0, 0, 0], normal = 0, frei = 0, last = -1, leicht = 0; const pausen = stufen.map(() => 4);     // Sekunden bis zum nächsten Versuch je Stufe
  const lauf = new Float32Array(60), sorte = new Float32Array(60);
  const leer = () => { n = summe = knapp = 0; };
  const wechsel = (z, w) => { i = clamp(z, oben, unten); leer(); warte = w; ruhe = eng = 0; alt4.fill(0); };
  const r = {
    get stufe() { return i; }, get oben() { return oben; }, get wert() { return stufen[i]; }, get anteil() { return anteil; },
    /** neue Größe oder neue Partie: hoechstens = oberste erlaubte Stufe, start = Anfang, tiefstens = unterste. Die ersten Sekunden (Laden, Programme übersetzen) zählen nicht */
    start(anfang, hoechstens = 0, tiefstens = stufen.length - 1) { oben = hoechstens; unten = tiefstens; i = clamp(anfang, oben, unten); normal = Math.max(i, stufen.findLastIndex(s => s >= NORMAL)); leer(); warte = 2.5; frei = zeit + ANLAUF; ruhe = 0; geduld = 8; probe = null; sperre = 0; eng = 0; alt4.fill(0); last = -1; pausen.fill(4); },
    ruhig(s = 2.5) { frei = zeit + ANLAUF; leer(); warte = Math.max(warte, s); probe = null; },
    /** ms = Abstand zweier Bilder, gpu = Zeit der Karte für die schweren Bilder in ms (0 = unbekannt), uhr = Karte kann messen. true, wenn sich die Stufe geändert hat */
    melde(ms, gpu = 0, uhr = gpu > 0) {
      if (!(ms > 0) || ms > 250) { pause = 5; leer(); return false; }           // Fenster war verdeckt
      if (pause > 0) { pause--; return false; } const s = ms / 1000; zeit += s; if (warte > 0) { warte -= s; return false; }
      lauf[n++] = ms; summe += ms;
      // verspätet, und die Karte kann es gewesen sein: ein knapp verpasster Takt kostet einen ganzen; deutlich längere Hänger kommen von woanders
      if (gpu > 0 && ms > takt * Math.ceil(12.5 / takt) * 1.3 && ms < Math.ceil(gpu * 1.25 / takt) * takt * 1.2) knapp++;
      const fremd = knapp > n * .6 && gpu < takt * .95;                          // fast jedes Bild zu spät, obwohl die Karte in den Takt passt: der Prozessor bremst, weniger Auflösung hilft nicht
      const voll = takt * Math.ceil(12.5 / takt), eilt = !fremd && gpu > 0 && i < unten && (probe?.hinauf ? knapp >= 2 && n >= 8 && gpu > voll * MAX : n >= 8 && i < normal && (knapp >= 1 && gpu > voll * RAND || knapp >= 2 && gpu > voll * MAX)),
        haeuft = !fremd && !probe && i < normal && gpu > voll * FREI && zeit > sperre && knapp >= 4 && n >= 10;      // viele verspätete Bilder dicht hintereinander: nicht erst das ganze Fenster abwarten. Die Uhr sieht nur unser Bild, nicht was der Browser danach noch zeichnet
      if (n < 60 && !eilt && !haeuft && !(probe?.hinauf && knapp >= 3 && n >= 15 && !fremd)) return false;          // misslingt ein Versuch oder ist die Karte klar überlastet, endet das Fenster früher
      // ein Fenster aus 60 Bildern: einzelne Hänger zählen kaum, dauerndes Ruckeln schon
      if (n === 60) { sorte.set(lauf); sorte.sort(); takt = Math.max(4, Math.min(takt, sorte[12])); } const soll = takt * Math.ceil(12.5 / takt), mittel = summe / n, dauer = summe / 1000; let spaet = 0; for (let k = 0; k < n; k++) if (lauf[k] > soll * 1.3) spaet++; spaet /= n; const k = fremd ? 0 : knapp, je60 = haeuft && !eilt && n < 60 ? 60 / n : 1; leer();
      const alt = i;
      if (gpu > 0) mitUhr(gpu, k, dauer, fremd ? soll * 1.15 : soll, je60); else if (!uhr) ohneUhr(spaet, mittel, dauer);
      return i !== alt;
    },
  };
  const bei = (gpu, z) => gpu * (1 - anteil + anteil * (stufen[z] / stufen[i]) ** 2);
  /** Stufe z hat nicht gehalten: erst nach wachsender Pause wieder versuchen. Zurück zur normalen Stufe geht es immer nach spätestens 15 Sekunden */
  const scheitert = z => { pausen[z] = z >= normal ? Math.min(15, Math.max(8, pausen[z] * 1.5)) : Math.min(90, Math.max(15, pausen[z] * 2)); last = 0; };
  // soll ist etwas größer, wenn der Prozessor bremst: dann wartet die Karte ohnehin
  function mitUhr(gpu, knapp, dauer, soll, je60) {
    if (probe) { // was hat der letzte Wechsel gebracht?
      const p = probe; if (!p.n) { const k = (stufen[i] / stufen[p.von]) ** 2, a = (1 - gpu / p.gpu) / (1 - k); if (a > 0 && a < 1.3) anteil += (clamp(a, .25, .9) - anteil) * .3; }
      // Versuch nach oben, gut drei Sekunden lang: allein verspätete Bilder beenden ihn
      if (p.hinauf) { if ((p.knapp += knapp) >= 3 || knapp >= 2 && gpu > soll * MAX) { probe = null; scheitert(i); wechsel(p.von, .4); return; }
        p.n++; if ((p.dauer = (p.dauer || 0) + dauer) > 3) probe = null; else return; }
      // Senkung: Kommen genauso viele Bilder zu spät und ist die Karte nicht am Anschlag, war sie nicht der Grund. Dann zurück
      else { probe = null; if (knapp >= 2 && knapp >= p.rate * .8 && gpu < soll * (i <= normal ? FREI : MAX)) {      // bis zur normalen Stufe nur, wenn die Karte klar Luft hat: der Browser zeichnet nach der Uhr noch weiter
         sperre = zeit + 30; wechsel(p.von, .4); return; } }
    }
    // Wird die Szene nach einem Fehlschlag für 8 Sekunden deutlich leichter, gelten die alten Pausen nicht mehr
    if (last === 0) last = gpu; else if (last > 0 && !probe) { if (gpu >= last * .92) { leicht = 0; if (gpu > last) last += (gpu - last) * .3; } else if ((leicht += dauer) >= 8) { pausen.fill(4); last = -1; leicht = 0; } }
    const zwei = knapp + alt4[2], vier = zwei + alt4[0] + alt4[1]; alt4.shift(); alt4.push(knapp);
    const zuviel = i < normal ? knapp >= 1 && gpu > soll * RAND || knapp >= 2 && gpu > soll * MAX || vier >= 4 && gpu > soll * FREI && zeit > sperre : zwei >= 6 && gpu > soll * MAX || zwei >= 10 && gpu > soll * FREI && zeit > sperre;
    if (zuviel) { ruhe = 0; if (i < unten) { scheitert(i); probe = { von: i, gpu, rate: Math.max(knapp * je60, vier / 4), n: 0 }; wechsel(i + 1, .4); return; } }   // immer nur eine Stufe, dann neu messen
    ruhe += dauer; if (ruhe > 60 && pausen[i] > 4) pausen[i] = 4; if (i <= oben || zeit < frei) return;
    // Die Kartenzeit darf einen Versuch verzögern, aber nie verhindern. Beim Wechsel bekommt die Karte 0,8 Sekunden, um wieder hochzutakten
    if (ruhe > (bei(gpu, i - 1) < soll * LUFT ? (pausen[i - 1] <= 4 ? 2.5 : pausen[i - 1]) : Math.max(8, pausen[i - 1]))) { probe = { von: i, gpu, knapp: 0, hinauf: true, n: 0 }; wechsel(i - 1, .8); }
  }
  function ohneUhr(spaet, mittel, dauer) {
    if (probe) { const p = probe; probe = null;
      if (p.runter && mittel > p.mittel * .96) { sperre = zeit + 45; return wechsel(p.von, .4); }      // hat nichts gebracht: die Auflösung ist nicht die Bremse
      if (!p.runter && spaet > .2) { geduld = Math.min(120, geduld * 2); return wechsel(p.von, .4); } }
    if (spaet > .3) { ruhe = 0; if (zeit > sperre && i < unten) { probe = { von: i, mittel, runter: true }; wechsel(Math.min(i + 2, unten), .4); } return; }
    if (spaet > .05) { ruhe = 0; return; } ruhe += dauer; if (i > oben && ruhe > geduld) { probe = { von: i, mittel }; wechsel(i - 1, .4); }
  }
  return r;
}
