# Patch 18: Schattennetze in kleinen Stücken (für die Version nach 0.8.4)

`patch -p1 < schattennetze.patch`, passt auf messstand-084-c (084-b plus Patch 16). Eine Datei: `game/js/render/arena/arena-modul.js`, Funktion `legeZusammen`.
Behebt den Rest von 130 bis 150 ms bei 14,2 s im Menü (werferVorab > legeZusammen > toArray): bisher eine Pause je Bauteil, jetzt etwa alle 8.000 Punkte.

Geprüft: `node gleich.mjs <alte Datei> <neue Datei>` mit erdachten Bauteilen: Netze bytegleich, längstes Stück 72 gegen 12 ms in der Cloud, Rechenzeit insgesamt 152 gegen 234 ms. Partiestart: gleich viele Netze, Punkte und Shader, das Arenabild zeigt keinen Unterschied über 16 von 255 (Abweichungen nur in der Oberfläche, wie zwischen zwei gleichen Läufen). Auf dem PC nicht gemessen.

## Offen: 115 bis 155 ms bei 6,3 s (ladeHoch)
Das Hochladen läuft schon in Streifen von 8 MB mit Pausen dazwischen. Warum es trotzdem hängt, ist unbekannt. `hochspur.js` sagt es: vor dem Laden der Seite einspielen, nach etwa 16 s im Menü `hochspur()` in der Konsole. Es listet je Lücke über 50 ms die Grafikaufrufe, ihre Dauer und die langen Aufgaben.
Ein langer Einzelaufruf hieße: der Aufruf wartet auf die Grafikkarte. Viele kurze hießen: zu viele Streifen vor dem nächsten Bild.
