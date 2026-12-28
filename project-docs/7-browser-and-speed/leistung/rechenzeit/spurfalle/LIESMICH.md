# Falle für seltene Pausen
Die Pausen um 100 bis 250 ms kommen jede Partie an anderer Stelle (165,9 s, 174,6 s, 154,9 s, 731,5 s), eine Spur über feste Sekunden verfehlt sie. `spurfalle.mjs` zeichnet darum durchgehend in einen Ringpuffer auf und behält nur die Zeit um eine Pause.
1. Chrome mit `--remote-debugging-port=9222`, Partie starten.
2. `node spurfalle.mjs 9222 20 80 falle` (ab Sekunde 20, Pausen ab 80 ms, höchstens 4).
3. Je Pause entstehen `falle-N.txt` (was lange lief, je Prozess) und `falle-N.json` (für chrome://tracing). Die Falle endet mit der Partie.
In der Cloud mit einer Testseite geprüft: zwei eingebaute Pausen (183 und 120 ms) beide gefangen. Das Mitschreiben kostet selbst Zeit, Bildzeiten aus dieser Partie also nicht werten. Steht in der Ausgabe „Pause nicht im Puffer“, ist der Ring zu klein (traceBufferSizeInKb).
Nur im Renderer lang: Seite oder Speicherbereinigung. Nur im GPU-Prozess lang: Zeichnen oder Treiber. Nirgends etwas lang: Windows oder ein anderes Programm.
