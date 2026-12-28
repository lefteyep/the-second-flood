# Regelung der Auflösung, Stand 3

**Einbau:** nur `game/js/render/regler.js` durch die Datei `regler.js` aus diesem Ordner ersetzen. Sonst ändert sich nichts.
Sie hat dieselben Aufrufe wie Stand 2 und ist für Patch 1 Stand 2 und für Patch 1 + 2 gedacht. Im Spiel geprüft ist sie zusammen mit Patch 1 + 2.

**Anlass:** Auf dem PC fiel Stand 1 nach einer kurzen Spitze in einem Zug von 0,84 auf 0,60 und blieb dort.
Vermutung: Die Karte taktet bei wenig Last herunter, und dieselbe Arbeit sieht dann teurer aus, als sie ist.

**Neu:**
- Hinunter immer nur eine Stufe, dann wird neu gemessen. Dafür braucht es zwei schlechte Fenster von je 60 Bildern hintereinander, oder eines mit über 40 % verspäteten Bildern.
- Hinauf gibt es regelmäßig einen Versuch von einer Stufe. Er dauert gut drei Sekunden und wird nur nach verspäteten Bildern beurteilt, nicht nach der Kartenzeit.
- Scheitert ein Versuch, verdoppelt sich die Pause für genau diese Stufe (15 bis 90 s). Bleibt die Szene rund 8 Sekunden deutlich leichter, gelten wieder kurze Pausen.
- Ausnahme: Ohne Zeitmessung der Karte gilt die alte Regelung, die auch zwei Stufen auf einmal sinken kann. Auf dem PC ist die Zeitmessung vorhanden.

**Geprüft (nachgestellt, ohne echte Karte):** `node regler.test.mjs`, 18 von 18 Fällen in Ordnung. Der Fall vom PC (Spitze bei 52 s) sinkt bis 0,76 und endet bei 1,00.
Bei stark schwankender Last wechselt die Stufe im Test 17-mal bei 57 Bildern/s. Für die Versuche wurden die erlaubten Wechsel im Test gegenüber Stand 2 angehoben.

**Auf dem PC zu messen:** derselbe Lauf wie bei Stand 1 (4K, Hoch, 3 Minuten). Bitte über die Zeit mitschreiben: `scale`, Kartenzeit `ms` und `hoch`, Takt der Karte, verspätete Bilder.
Entscheidend: Steigt die Stufe nach der Spitze wieder, und sieht man die Versuche?
