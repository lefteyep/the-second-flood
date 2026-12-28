# Paket 082b: wie Paket 082, dazu schnellere Schärfe und kurzes Auspacken

Ersetzt `paket-082` ganz: Der Patch gilt gegen 0.8.2 **ohne** Paket 082. Neu darin sind die drei Teile unten und `gpuspur.mjs`.

Grundlage: **0.8.2** (Quelltext `0d285c3`, gepackte Seite `fw-0.8.2-gepackt.tar`).

## Fertiger Bau für den PC
Gepackte Seite 0.8.2 in einen neuen Ordner kopieren, dann den Inhalt von `seite/` darüberlegen (`game.js` und neun kleine Bilder). 463 Dateien, 262 MB, passt auf die Spielseite. `game.js` entsteht aus dem Quelltext mit `tools/dist.mjs`; ohne den Patch kommt bitgenau die `game.js` von 0.8.2 heraus.

Für den Quelltext: im Hauptordner `patch -p1 < paket-082b.patch`, dann `seite/assets/arena/*_k.webp` nach `game/assets/arena/`.

## Was drin ist, und wie man es abschaltet
| Teil | Adresse | im Spiel |
|---|---|---|
| Arena, Stufe 3 | `?schnell=aus`, `?schnell=-sicht` usw. | mit `?schnell=messen`: `__schnell.schalte('sicht', false)` |
| Schatten und Raumlicht (licht-2) | `?sparlicht=aus` oder Liste | `__fw.view.arena.raw.schattenStand().spar.verteilt = false` (`zellen` nur über die Adresse) |
| Gelenknummern (Patch 13, steckt schon in 0.8.2) | `?ohnegelenke` | nur beim Laden |
| **Neu: Figuren freigeben** | `?ohneraeumen` | nur beim Laden |

**Figuren freigeben** (`crowd.raeume`, `kannNochKommen` in `vorausschau.js`): Eine Kaserne schickt nur die unterste und ihre jetzige Stufe. Die Stufen dazwischen, Völker ohne Kaserne und der nicht gewählte zweite Held kommen nie wieder. Steht oder liegt 25 s lang keine solche Figur mehr, geht sie von der Karte, höchstens eine je Sekunde. Dazu gehen feine Netzstufen, die 25 s niemand gezeichnet hat (meist nach dem Heranzoomen). Braucht das Spiel sie wieder, kommen sie wie jede späte Figur zurück.

**Neu in 082b**
- **Schärfe gibt früher nach** (`regler.js`): Ist es schon nach acht Bildern klar zu knapp, wartet der Regler nicht mehr volle 60 Bilder ab. Im Nachspiel der PC-Reihe 12 statt 37 späte Bilder, im Großkampf 42 statt 150. Preis: im Mittel etwa 0,01 weniger Schärfe, in einer Testreihe 0,78 statt 0,85. Die Reihe mit 15 % schwererer Last bleibt gleich (91 statt 88).
- **Zweiter Held, Auspacken** (`gltf.js`): three.js rechnete beim Laden die Gelenkgewichte aller Punkte in einem Stück nach, 45 bis 70 ms in der Cloud, das passt zu den 63 ms auf dem PC. Jetzt dieselben Bytes in etwa einem Fünftel der Zeit (315 Netze, 15 Mio. Punkte verglichen: `tests/render/gewichte.mjs`).
- **Figuren anlegen** (`crowd.js`): keine Ersatznetze mehr bauen, die nie gebraucht werden, und keine Hüllkugel aus allen Punkten rechnen.
- Ohne Schalter; Vergleich geht gegen Paket 082.
- **Stand 18:02 UTC, behebt einen Fehler aus Paket 082 und dem ersten 082b:** `sicht` blendete Arenateile außerhalb des Bildes auch beim Vorwärmen aus. Rasen, Laternen, Korn, Glut und Ankersteine bauten ihre Shader dann erst mitten im Spiel. Jetzt ist beim Vorwärmen alles sichtbar. Paket 082 bitte nicht mehr benutzen.
- Dazu wird der kleine Shader zum Hochladen später Schattennetze schon beim Laden gebaut (fehlte auch in 0.8.2).
- `pruefen/neuzust.mjs <dist> [bis Sekunde]` zählt in der Cloud, was der Treiber nach dem Laden zum ersten Mal sieht (Shader, Mischung, Ziel, Punktformat). Erstes 082b: 7 bis Sekunde 33, 0.8.2: 1, dieser Stand: 0 bis Sekunde 34. Pfade im Kopf der Datei anpassen.

## Geprüft (Cloud, ohne Grafikkarte)
- Vier Szenen gegen 0.8.2 ohne Paket: Mittel höchstens 0,06 von 255, 0,001 % der Bildpunkte über 8, gleiche Prüfsummen der Regeln.
- (Stand 082) Ganze Partie, 1 je Ecke, vorgespult bis Sekunde 1478: 27 Figurenarten auf dem Höchststand, 12 am Ende (22 bei Sekunde 871, 13 bei 954). Keine kam zurück, keine Fehler.
- 082b gegen 082: vier Szenen auf den Bildpunkt gleich, Prüfsummen gleich.
- Zwei Partien nacheinander auf derselben Seite (082b, gepackt): keine Fehler; in der zweiten (bis Sekunde 154) keine geliehenen Figuren. Am Ende der ersten, stark vorgespulten waren noch 27 geliehen, weil das Laden in der Cloud nicht nachkommt; auf dem PC bitte mit ansehen.
- `lichtkraft/lichtkraft-nach-sparen.patch` lässt sich ohne Konflikt darüberlegen (nur trocken probiert).
- `sparmessung.js` läuft durch. Zeiten daraus gelten nur auf dem PC.

**Nicht geprüft:** Zeiten und Speicher auf dem PC, neue Völker, Heimatkarten mit dem gemeinsamen Bau, die Flut, 3 je Ecke mit dem Freigeben.

## Auf dem PC, in dieser Reihenfolge
1. **Ganze Partie**, alte Völker, 4K Hoch, mit `fahrtenschreiber.js`: Speicher am Start, bei 280 s, am Ende und nach schnellem Zoomen (30 s danach noch einmal, dann sollten die feinen Netze weg sein). Ziel: unter 2.000 MB. Vergleich 0.8.2: 1.784, 2.056, 2.136.
   Dabei hinsehen: Flimmert beim Schwenken ein Schatten, läuft eine senkrechte Linie durch die Schatten (`verteilt` kopiert eine halbe Tiefenkarte, unter Windows ungeprüft)? Springt beim schnellen Schwenken und Zoomen am Bildrand etwas nach, auch während der Flut?
2. **Zeiten**: Seite mit `?schnell=messen`, Partie bis Sekunde 140 bis 200, `sparmessung.js` in die Seite, nichts anfassen, etwa acht Minuten. Ergebnis `sparmessung.text`. Die Zeile „gar nichts“ muss nahe 0 liegen. Das ersetzt `arena/stufe-3/messen.js` und `licht-2/messen/licht-messen.js`.
3. Wenn Zeit ist: `zauberprobe.js` gleich nach dem Start, vorher `window.zauberWahl = { umgekehrt: true }`. Stockt wieder der erste Zauber, obwohl es ein anderer Held ist, liegt es nicht am Helden.
4. **Was in den Lücken passiert** (erster Zusammenstoß um 26 bis 36 s, und eine fallende Kaserne): Chrome mit eigenem Profil und `--remote-debugging-port=9222` starten, Partie laufen lassen, dann `node gpuspur.mjs 9222 26 36 zusammenstoss.json` (Node 22, keine Pakete). Es wartet auf die Sekunde, zeichnet auf und druckt je Lücke über 35 ms, was Seite und Grafikprozess lange taten. Bitte `.txt` und `.json` nach `ergebnis/`. Die Aufzeichnung kostet selbst Zeit, also nicht zusammen mit 1 oder 2. In der Cloud läuft es; unter Windows nicht probiert.
5. **Woraus die Kosten der Figuren bestehen**: im vollen Kampf `figurmessung.js` in die Seite, nichts anfassen, etwa fünf Minuten. Ergebnis `figurmessung.text`. „gar nichts“ muss nahe 0 liegen. Die Figuren sehen dabei zeitweise falsch aus, das ist Absicht. Braucht das Paket nicht. Läuft in der Cloud durch, die Zeiten dort sagen nichts.

Bringt ein Schalter nichts oder schadet, sagt es mir, dann nehme ich ihn heraus.
