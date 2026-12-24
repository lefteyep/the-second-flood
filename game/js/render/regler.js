// Wählt die innere Auflösung. Grundregel: herunter nur, wenn wirklich die Grafikkarte bremst; hinauf, sobald sie Luft hat,
// auch wenn das Spiel gerade aus einem anderen Grund (Prozessor, Laden) ruckelt.
// Mit Zeitmessung der Karte wird die passende Stufe ausgerechnet, ohne sie wird vorsichtig probiert und das Ergebnis geprüft.
// Anteile des Bildtakts, gerechnet mit den schweren Bildern (Schatten entstehen nur in jedem zweiten):
// darüber herunter, dorthin, bis dahin hinauf. Bei 60 Hz sind das 15,3 / 14,3 / 13,8 ms.
const MAX = .92, ZIEL = .86, LUFT = .83;
const clamp = (v, a, b) => v < a ? a : v > b ? b : v;

/** stufen = Anteile der Leinwandkante, absteigend */
export function createRegler(stufen) {
  let i = 0, oben = 0, takt = 16.7, anteil = .55;     // anteil = Teil der Kartenzeit, der mit den Bildpunkten wächst; wird bei jedem Wechsel nachgemessen
  let zeit = 0, n = 0, summe = 0, warte = 0, ruhe = 0, geduld = 8, probe = null, sperre = 0, pause = 0, auf = 2.5, zuletzt = -99; const lauf = new Float32Array(60), sorte = new Float32Array(60);
  const leer = () => { n = summe = 0; };
  const wechsel = (z, w) => { i = clamp(z, oben, stufen.length - 1); leer(); warte = w; ruhe = 0; };
  const r = {
    get stufe() { return i; }, get wert() { return stufen[i]; }, get anteil() { return anteil; },
    /** neue Größe oder neue Partie: hoechstens = oberste erlaubte Stufe, start = Anfang. Die ersten Sekunden (Laden, Programme übersetzen) zählen nicht */
    start(anfang, hoechstens = 0) { oben = hoechstens; i = clamp(anfang, oben, stufen.length - 1); leer(); warte = 2.5; ruhe = 0; geduld = 8; probe = null; sperre = 0; auf = 2.5; zuletzt = -99; },
    ruhig(s = 2.5) { leer(); warte = Math.max(warte, s); probe = null; },
    /** ms = Abstand zweier Bilder, gpu = Zeit der Karte für die schweren Bilder in ms (0 = unbekannt), uhr = Karte kann messen. true, wenn sich die Stufe geändert hat */
    melde(ms, gpu = 0, uhr = gpu > 0) {
      if (!(ms > 0) || ms > 250) { pause = 5; leer(); return false; }           // Fenster war verdeckt
      if (pause > 0) { pause--; return false; } const s = ms / 1000; zeit += s; if (warte > 0) { warte -= s; return false; }
      lauf[n++] = ms; summe += ms; if (n < 60) return false;
      // ein Fenster aus 60 Bildern: einzelne Hänger zählen kaum, dauerndes Ruckeln schon
      sorte.set(lauf); sorte.sort(); takt = Math.max(4, Math.min(takt, sorte[12])); const soll = takt * Math.ceil(12.5 / takt), mittel = summe / n, dauer = summe / 1000; let spaet = 0; for (const v of lauf) if (v > soll * 1.3) spaet++; spaet /= n; leer();
      const alt = i;
      if (gpu > 0) mitUhr(gpu, spaet, mittel, dauer, soll); else if (!uhr) ohneUhr(spaet, mittel, dauer);
      return i !== alt;
    },
  };
  const bei = (gpu, z) => gpu * (1 - anteil + anteil * (stufen[z] / stufen[i]) ** 2);
  function mitUhr(gpu, spaet, mittel, dauer, soll) {
    if (probe) { // was hat der letzte Wechsel wirklich gebracht?
      const k = (stufen[i] / stufen[probe.von]) ** 2, a = (1 - gpu / probe.gpu) / (1 - k); if (a > 0 && a < 1.3) anteil += (clamp(a, .25, .9) - anteil) * .4;
      const p = probe; probe = null; if (p.versuch && spaet > .12 && gpu > soll * ZIEL) { geduld = Math.min(120, geduld * 2); return wechsel(p.von, .5); }
    }
    // Karte bremst: Bilder kommen zu spät, sie rechnet zu lange, und der Abstand passt dazu. Ein knapp verpasster Takt kostet einen ganzen,
    // darum wird mit dem nächsten vollen Takt verglichen. Ist der Abstand deutlich länger, bremst etwas anderes
    auf = Math.max(2.5, auf - dauer * .1);              // Wartezeit nach oben: wächst beim Hin und Her, sinkt von selbst wieder
    const passt = mittel < Math.ceil((gpu + takt * .1) / takt) * takt * 1.2;
    if (spaet > .12 && gpu > soll * MAX && passt) { let z = i + 1; while (z < stufen.length - 1 && bei(gpu, z) > soll * ZIEL) z++; if (i < stufen.length - 1) { if (zeit - zuletzt < 20) auf = Math.min(20, auf * 2 + 1); probe = { von: i, gpu }; wechsel(z, .4); } return; }
    if (i <= oben) return; ruhe += dauer;
    if (bei(gpu, i - 1) < soll * LUFT) { if (ruhe > auf) { zuletzt = zeit; probe = { von: i, gpu }; wechsel(i - 1, .4); } }
    // Bei wenig Last taktet die Karte herunter und misst zu lange Zeiten. Läuft alles flüssig, darf sie es deshalb trotzdem versuchen
    else if (spaet > .03) ruhe = 0; else if (ruhe > geduld && bei(gpu, i - 1) < soll * .95) { probe = { von: i, gpu, versuch: true }; wechsel(i - 1, .4); }
  }
  function ohneUhr(spaet, mittel, dauer) {
    if (probe) { const p = probe; probe = null;
      if (p.runter && mittel > p.mittel * .96) { sperre = zeit + 45; return wechsel(p.von, .4); }      // hat nichts gebracht: die Auflösung ist nicht die Bremse
      if (!p.runter && spaet > .2) { geduld = Math.min(120, geduld * 2); return wechsel(p.von, .4); } }
    if (spaet > .3) { ruhe = 0; if (zeit > sperre && i < stufen.length - 1) { probe = { von: i, mittel, runter: true }; wechsel(Math.min(i + 2, stufen.length - 1), .4); } return; }
    if (spaet > .05) { ruhe = 0; return; } ruhe += dauer; if (i > oben && ruhe > geduld) { probe = { von: i, mittel }; wechsel(i - 1, .4); }
  }
  return r;
}
