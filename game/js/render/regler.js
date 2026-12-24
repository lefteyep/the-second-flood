// Wählt die innere Auflösung. Flüssig geht vor scharf: herunter, sobald die Grafikkarte einzelne Bilder verpasst oder kaum noch Luft hat;
// hinauf, sobald sie Luft hat, auch wenn das Spiel gerade aus einem anderen Grund (Prozessor, Laden) ruckelt.
// Immer eine Stufe auf einmal. Nach oben wird regelmäßig probiert; ob die Stufe hält, zeigt erst der Versuch. Nach einem Fehlschlag wächst die Pause.
// Anteile des Bildtakts, gerechnet mit den schweren Bildern (Schatten entstehen nur in jedem zweiten). Bei 60 Hz: 15,3 / 14,5 / 13,8 / 13 ms.
// MAX: zwei verspätete Bilder je Fenster genügen zum Sinken. ZIEL: dauerhaft darüber wird gesenkt, auch ohne Verspätung.
// LUFT: darunter schneller hinauf. FREI: darunter ist die Karte an Verspätungen nicht schuld.
const MAX = .92, ZIEL = .87, LUFT = .83, FREI = .78;
const clamp = (v, a, b) => v < a ? a : v > b ? b : v;

/** stufen = Anteile der Leinwandkante, absteigend */
export function createRegler(stufen) {
  let i = 0, oben = 0, unten = stufen.length - 1, takt = 16.7, anteil = .55;     // anteil = Teil der Kartenzeit, der mit den Bildpunkten wächst; wird bei jedem Wechsel nachgemessen
  let zeit = 0, n = 0, summe = 0, warte = 0, ruhe = 0, geduld = 8, probe = null, sperre = 0, pause = 0, eng = 0, knapp = 0, alt4 = [0, 0, 0], last = -1, leicht = 0; const pausen = stufen.map(() => 4);     // Sekunden bis zum nächsten Versuch je Stufe
  const lauf = new Float32Array(60), sorte = new Float32Array(60);
  const leer = () => { n = summe = knapp = 0; };
  const wechsel = (z, w) => { i = clamp(z, oben, unten); leer(); warte = w; ruhe = eng = 0; alt4.fill(0); };
  const r = {
    get stufe() { return i; }, get oben() { return oben; }, get wert() { return stufen[i]; }, get anteil() { return anteil; },
    /** neue Größe oder neue Partie: hoechstens = oberste erlaubte Stufe, start = Anfang, tiefstens = unterste. Die ersten Sekunden (Laden, Programme übersetzen) zählen nicht */
    start(anfang, hoechstens = 0, tiefstens = stufen.length - 1) { oben = hoechstens; unten = tiefstens; i = clamp(anfang, oben, unten); leer(); warte = 2.5; ruhe = 0; geduld = 8; probe = null; sperre = 0; eng = 0; alt4.fill(0); last = -1; pausen.fill(4); },
    ruhig(s = 2.5) { leer(); warte = Math.max(warte, s); probe = null; },
    /** ms = Abstand zweier Bilder, gpu = Zeit der Karte für die schweren Bilder in ms (0 = unbekannt), uhr = Karte kann messen. true, wenn sich die Stufe geändert hat */
    melde(ms, gpu = 0, uhr = gpu > 0) {
      if (!(ms > 0) || ms > 250) { pause = 5; leer(); return false; }           // Fenster war verdeckt
      if (pause > 0) { pause--; return false; } const s = ms / 1000; zeit += s; if (warte > 0) { warte -= s; return false; }
      lauf[n++] = ms; summe += ms;
      // verspätet, und die Karte kann es gewesen sein: ein knapp verpasster Takt kostet einen ganzen; deutlich längere Hänger kommen von woanders
      if (gpu > 0 && ms > takt * Math.ceil(12.5 / takt) * 1.3 && ms < Math.ceil(gpu * 1.25 / takt) * takt * 1.2) knapp++;
      const fremd = knapp > n * .6 && gpu < takt * .95;                          // fast jedes Bild zu spät, obwohl die Karte in den Takt passt: der Prozessor bremst, weniger Auflösung hilft nicht
      if (n < 60 && !(probe?.hinauf && knapp >= 3 && n >= 15 && !fremd)) return false;          // misslingt ein Versuch, endet das Fenster früher
      // ein Fenster aus 60 Bildern: einzelne Hänger zählen kaum, dauerndes Ruckeln schon
      if (n === 60) { sorte.set(lauf); sorte.sort(); takt = Math.max(4, Math.min(takt, sorte[12])); } const soll = takt * Math.ceil(12.5 / takt), mittel = summe / n, dauer = summe / 1000; let spaet = 0; for (let k = 0; k < n; k++) if (lauf[k] > soll * 1.3) spaet++; spaet /= n; const k = fremd ? 0 : knapp; leer();
      const alt = i;
      if (gpu > 0) mitUhr(gpu, k, dauer, fremd ? soll * 1.15 : soll); else if (!uhr) ohneUhr(spaet, mittel, dauer);
      return i !== alt;
    },
  };
  const bei = (gpu, z) => gpu * (1 - anteil + anteil * (stufen[z] / stufen[i]) ** 2);
  /** Stufe z hat nicht gehalten: erst nach wachsender Pause wieder versuchen */
  const scheitert = z => { pausen[z] = Math.min(90, Math.max(15, pausen[z] * 2)); last = 0; };
  // soll ist etwas größer, wenn der Prozessor bremst: dann wartet die Karte ohnehin
  function mitUhr(gpu, knapp, dauer, soll) {
    if (probe) { // was hat der letzte Wechsel gebracht?
      const p = probe; if (!p.n) { const k = (stufen[i] / stufen[p.von]) ** 2, a = (1 - gpu / p.gpu) / (1 - k); if (a > 0 && a < 1.3) anteil += (clamp(a, .25, .9) - anteil) * .3; }
      if (!p.hinauf) probe = null;
      // Versuch nach oben, gut drei Sekunden lang: verspätete Bilder oder eine Karte über dem Ziel beenden ihn. Unter dieser Last taktet sie hoch, ihre Zeit stimmt dann
      else if ((p.knapp += knapp) >= 3 && gpu > soll * FREI || gpu > soll * ZIEL) { probe = null; scheitert(i); wechsel(p.von, .4); return; }
      else { p.n++; if ((p.dauer = (p.dauer || 0) + dauer) > 3) probe = null; else return; }
    }
    // Wird die Szene nach einem Fehlschlag für 8 Sekunden deutlich leichter, gelten die alten Pausen nicht mehr
    if (last === 0) last = gpu; else if (last > 0 && !probe) { if (gpu >= last * .92) { leicht = 0; if (gpu > last) last += (gpu - last) * .3; } else if ((leicht += dauer) >= 8) { pausen.fill(4); last = -1; leicht = 0; } }
    const vier = knapp + alt4[0] + alt4[1] + alt4[2]; alt4.shift(); alt4.push(knapp); eng = gpu > soll * ZIEL ? eng + 1 : 0;
    if (knapp >= 2 && gpu > soll * MAX || vier >= 4 && gpu > soll * FREI || eng >= 3) {
      ruhe = 0; if (i < unten) { scheitert(i); probe = { von: i, gpu, n: 0 }; wechsel(i + 1, .4); } return; }   // immer nur eine Stufe, dann neu messen
    ruhe += dauer; if (ruhe > 60 && pausen[i] > 4) pausen[i] = 4; if (i <= oben) return;
    // Hat die Karte wenig zu tun, senkt sie ihren Takt und misst dieselbe Arbeit länger. Ihre Zeit darf einen Versuch deshalb verzögern, aber nie verhindern
    if (ruhe > (bei(gpu, i - 1) < soll * LUFT ? (pausen[i - 1] <= 4 ? 2.5 : pausen[i - 1]) : Math.max(12, pausen[i - 1]))) { probe = { von: i, gpu, knapp: 0, hinauf: true, n: 0 }; wechsel(i - 1, .4); }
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
