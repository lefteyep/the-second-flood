**Überholt durch `../paket-082b/`. Dieser Stand hat einen Fehler beim Vorwärmen, bitte nicht benutzen.**

# Paket 082: Arena, Schatten, Patch 13 und Speicher in einem Bau

Grundlage: **0.8.2** (Quelltext `0d285c3`, gepackte Seite `fw-0.8.2-gepackt.tar`).

## Fertiger Bau für den PC
Gepackte Seite 0.8.2 in einen neuen Ordner kopieren, dann den Inhalt von `seite/` darüberlegen (`game.js` und neun kleine Bilder). 463 Dateien, 262 MB, passt auf die Spielseite. `game.js` entsteht aus dem Quelltext mit `tools/dist.mjs`; ohne den Patch kommt bitgenau die `game.js` von 0.8.2 heraus.

Für den Quelltext: im Hauptordner `patch -p1 < paket-082.patch`, dann `seite/assets/arena/*_k.webp` nach `game/assets/arena/`.

## Was drin ist, und wie man es abschaltet
| Teil | Adresse | im Spiel |
|---|---|---|
| Arena, Stufe 3 | `?schnell=aus`, `?schnell=-sicht` usw. | mit `?schnell=messen`: `__schnell.schalte('sicht', false)` |
| Schatten und Raumlicht (licht-2) | `?sparlicht=aus` oder Liste | `__fw.view.arena.raw.schattenStand().spar.verteilt = false` (`zellen` nur über die Adresse) |
| Gelenknummern (Patch 13, steckt schon in 0.8.2) | `?ohnegelenke` | nur beim Laden |
| **Neu: Figuren freigeben** | `?ohneraeumen` | nur beim Laden |

**Figuren freigeben** (`crowd.raeume`, `kannNochKommen` in `vorausschau.js`): Eine Kaserne schickt nur die unterste und ihre jetzige Stufe. Die Stufen dazwischen, Völker ohne Kaserne und der nicht gewählte zweite Held kommen nie wieder. Steht oder liegt 25 s lang keine solche Figur mehr, geht sie von der Karte, höchstens eine je Sekunde. Dazu gehen feine Netzstufen, die 25 s niemand gezeichnet hat (meist nach dem Heranzoomen). Braucht das Spiel sie wieder, kommen sie wie jede späte Figur zurück.

## Geprüft (Cloud, ohne Grafikkarte)
- Vier Szenen gegen 0.8.2 ohne Paket: Mittel höchstens 0,06 von 255, 0,001 % der Bildpunkte über 8, gleiche Prüfsummen der Regeln.
- Ganze Partie, 1 je Ecke, vorgespult bis Sekunde 1478: 27 Figurenarten auf dem Höchststand, 12 am Ende (22 bei Sekunde 871, 13 bei 954). Keine kam zurück, keine Fehler.
- Zweite Partie auf derselben Seite, auch mit der gepackten Fassung: keine Fehler, keine geliehenen Figuren.
- `sparmessung.js` läuft durch. Zeiten daraus gelten nur auf dem PC.

**Nicht geprüft:** Zeiten und Speicher auf dem PC, neue Völker, Heimatkarten mit dem gemeinsamen Bau, die Flut, 3 je Ecke mit dem Freigeben.

## Auf dem PC, in dieser Reihenfolge
1. **Ganze Partie**, alte Völker, 4K Hoch, mit `fahrtenschreiber.js`: Speicher am Start, bei 280 s, am Ende und nach schnellem Zoomen (30 s danach noch einmal, dann sollten die feinen Netze weg sein). Ziel: unter 2.000 MB. Vergleich 0.8.2: 1.784, 2.056, 2.136.
   Dabei hinsehen: Flimmert beim Schwenken ein Schatten, läuft eine senkrechte Linie durch die Schatten (`verteilt` kopiert eine halbe Tiefenkarte, unter Windows ungeprüft)? Springt beim schnellen Schwenken und Zoomen am Bildrand etwas nach, auch während der Flut?
2. **Zeiten**: Seite mit `?schnell=messen`, Partie bis Sekunde 140 bis 200, `sparmessung.js` in die Seite, nichts anfassen, etwa acht Minuten. Ergebnis `sparmessung.text`. Die Zeile „gar nichts“ muss nahe 0 liegen. Das ersetzt `arena/stufe-3/messen.js` und `licht-2/messen/licht-messen.js`.
3. Wenn Zeit ist: `zauberprobe.js` gleich nach dem Start, vorher `window.zauberWahl = { umgekehrt: true }`. Stockt wieder der erste Zauber, obwohl es ein anderer Held ist, liegt es nicht am Helden.

Bringt ein Schalter nichts oder schadet, sagt es mir, dann nehme ich ihn heraus.
