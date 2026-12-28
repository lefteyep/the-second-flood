# Reihenfolge der Dreiecke: weniger Punkte für die Grafikkarte, gleiche Form

Neun Figuren (sechs Silentwing-Einheiten, Huntress, Warden, Captain) lagen mit ungünstig geordneten Dreiecken in der Datei. Die Karte rechnet dadurch viele Punkte mehrfach. `reihenfolge.mjs` ordnet nur die Dreiecke um; Punkte, Bilder, Bewegungen und `fehlerMm` bleiben. In den neuen Völkern ist es HE_Iva (39 % im Quelltext).

| Figur | weniger gerechnete Punkte |
|---|---|
| Silentwing-Soldaten (AntlerBow, BarkGuard, BladeRunner, ThornWeaver) | 32 bis 35 % |
| Warden, Huntress, StagRider | 21 bis 27 % |
| RootRam, Captain | 12 bis 16 % |

Gezählt mit einer nachgestellten Karte, die sich 16 Punkte merkt. **Wie viel Zeit das auf der RX 5700 XT spart, ist nicht gemessen**, erwartet wird wenig je Bild und nur, wenn viele Silentwing im Bild sind.

## Anwenden
- Gepackte Seite 0.8.2, mit oder ohne Paket 082b: Inhalt von `seite/` darüberlegen.
- Sonst als letzter Schritt nach dem Bauen: `node tools/reihenfolge.mjs <dist>/assets/units <neuer Ordner>`, dann die geschriebenen Dateien zurückkopieren. So wird keine neuere Figur von jemand anderem überschrieben. Braucht das Paket `meshoptimizer`, sonst `MESHOPT=<pfad zu index.js>`.

## Geprüft (Cloud)
- Das Werkzeug vergleicht für jedes Netz alle Dreiecke vorher und nachher und bricht bei einem Unterschied ab.
- Vier Szenen mit dem ungepackten Bau auf den Bildpunkt gleich, gleiche Prüfsummen der Regeln.
- Gepackte Seite 0.8.2 mit 082b, mit und ohne diese neun Dateien: dieselben vier Szenen auf den Bildpunkt gleich. Die Dateien sind dort zusammen 0,14 MB größer.
