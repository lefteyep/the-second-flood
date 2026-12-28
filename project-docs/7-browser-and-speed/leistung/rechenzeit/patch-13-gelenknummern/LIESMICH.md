# Patch 13: kein zweiter Shaderbau beim ersten Auftritt

> **Überholt.** Der Patch in diesem Ordner bricht Heldenauftritte mit vollem Modell ab (GLBufferAttribute). Die berichtigte Fassung steckt in 0.8.2 und in `../paket-082/`. Diese Datei nicht mehr einspielen.

Grundlage: Stand 28 mit `einheiten-2.patch` (patch-11). Im Ordner über `game/`: `patch -p1 < gelenknummern.patch`

**Grund.** Alle Figurendateien führen die Gelenknummern (`skinIndex`) als ganze Zahlen (4 mal Uint8, nicht normalisiert). ANGLE übersetzt den Vertexteil unter Direct3D 11 beim Anlegen für Kommazahlen; ganze Zahlen ergeben eine andere Kennung (`D3DVertexExecutable::getSignature`, ProgramExecutableD3D.cpp) und damit eine zweite Übersetzung beim ersten echten Zeichnen, am Stück. Das trifft jede neue Shader-Fassung, zum Beispiel die erste Figur mit Leuchtbild (GraveGhoul).

**Änderung.** Die Karte bekommt dieselben Bytes als Bruchteile von 255, der Shader rechnet zurück. Kein zusätzlicher Speicher, die Daten für den Prozessor bleiben unverändert.

**Geprüft (Cloud).** Vier Bilder derselben Partie (0, 45, 186, 420 s; 640 x 360) sind Punkt für Punkt gleich, die Prüfsummen der Regeln auch. Keine Fehler.
**Offen.** Dass der Hänger von etwa 50 ms am PC dadurch verschwindet, ist noch nicht gemessen. Messen mit `../patch-11-einheiten-beim-ausbau/messen/erstmals.js`: Bild, in dem GraveGhoul zum ersten Mal gezeichnet wird, vorher und nachher. Den Start bitte mit aufschreiben, er könnte etwas kürzer werden.

Verträgt sich mit dem Vorwärmen der Fassungen aus dem Browser-Faden: das leere Netz muss dann ebenfalls `gelenke(skinIndex)` benutzen.
