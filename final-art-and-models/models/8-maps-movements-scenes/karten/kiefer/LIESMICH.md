# The Howling Jaw (Dunefang), gemalte Fassung
Stand 24.12.2026. Regel und Bild zusammen; eine eigene graue Fassung gibt es nicht, weil die erste 3D-Fassung schon in echten Stoffen entstand. Zum Messen lassen sich alle Teile einzeln abschalten. Vorlage: ../heimat/7-duenenfang-kiefer-d.png. Bilder: bilder/uebersicht.jpg, bilder/spielkamera.jpg.

## Einbau (im Hauptordner des Spiels, nach Amboss, Hafen, Hirsch, Glocke; regelpaket-14 muss enthalten sein)
1. `neu/` über das Spiel kopieren (sim/kiefer.js, render/arena/kiefer.js, kieferform.js, ui/karte-kiefer.js). Das Bild holt Muster aus hafen.js und das Aufräumen der Arena aus hof.js (Hirsch).
2. `python3 einbau_regel.py`, `python3 einbau_bild.py`, `python3 einbau_karte.py`. Jedes prüft alle Stellen und schreibt nichts, wenn eine nicht passt.
3. Aufruf: `index.html?karte=kiefer`. Fest an: `match.kiefer.an: true` in data/browser_tuning.json. Ohne beides bleibt das Spiel bitgleich.

Geprüft: quellstand-15-zwischen mit regelpaket-14 und quellstand-17-zwischen, jeweils alle fünf Karten nacheinander: jedes Skript eingebaut, tests/sim 43 von 43, Prüfsumme ohne Karte nach 14.000 Takten auf beiden gleich dem Stand 15 ohne diese Karte. Auch auf quellstand-18-zwischen: alle Skripte eingebaut, im Bild bis über den zweiten Biss gespielt, keine Shaderfehler.

## Regel (js/sim/kiefer.js)
Offener Wüstenboden ohne Schlucht und Brücke. 18 feste Zähne sind Hindernisse (ZAEHNE, für alle Ecken gleich), das Wegenetz kennt sie über BODEN.steine in shared/map.js. Nach 150 s, dann alle 150 s heult der Schädel, 8 s später fahren rund um die Quelle (Radius 17 m) die Fangzähne hoch und bleiben 15 s oben:
- Niemand geht hinein oder heraus. Pfeile, Zauber, Sprünge und Teleports gehen darüber, Nahkämpfer schlagen nicht hindurch.
- Beute im Maul bringt doppeltes Gold.
- Danach geht das Team mit der meisten Beute im Maul 25 s auf die Jagd: alle seine Einheiten 1,25-facher Schaden, 1,15-faches Tempo. Bei Gleichstand niemand.
- Computerheere, die deutlich schwächer sind als das stärkste (unter 30 %), gehen in der Warnung rechtzeitig hinaus. Einheiten mit Befehl eines Menschen tun, was befohlen ist.
- Bei der großen Flut öffnet sich das Maul und wartet.

Computergegner, 3 je Team, vier alte Völker, quellstand-15 mit regelpaket-14, Streuung je Volk 3 bis 6 Punkte:
| Fassung | Partien | Dauer | erste Kaserne | Elfen | Menschen | Orcs | Untote |
|---|---|---|---|---|---|---|---|
| Sonnenuhr (gleiche Startwerte) | 144 | 17,0 min | 8,7 | 34 | 33 | 17 | 15 |
| offener Boden ohne Zähne und Biss | 72 | 19,6 | 9,0 | 21 | 24 | 39 | 17 |
| Zähne dicht (Lücke 2,5 m), ohne Biss | 72 | 20,9 | 10,0 | 13 | 31 | 33 | 24 |
| Zähne dicht, mit Biss und Jagd | 192 | 20,5 | 10,1 | 20 | 24 | 40 | 16 |
| **Zähne weit, mit Biss und Jagd (gilt)** | 144 | **19,4** | **8,9** | **19** | **26** | **37** | **19** |

Ecken in der geltenden Fassung 19 bis 31 %. Die längere Dauer kommt vom offenen Boden, nicht vom Biss. Die Orcs sind hier zu stark; Schalter für raceByMap ist `kiefer`. Die drei neuen Völker sind nicht gemessen, auch die Dunefang selbst nicht.
Falle beim Messen: tools/sim/lab.mjs teilt gespeicherte Wege zwischen allen Fassungen eines Plans. Bei verändertem Boden braucht der Speicher einen eigenen Schlüssel je Boden, sonst sind die Zahlen falsch.

## Bild (js/render/arena/kiefer.js)
Das Feld liegt im Unterkiefer eines Riesenwolfs: Der Knochen läuft bündig im Sand, darauf stehen die Zähne. Der Oberschädel liegt im Norden in einer Düne und ragt über den Feldrand, so weit draußen, dass er nie eine Einheit verdeckt. Alles ist Knochen in der Landschaft, kein Zeichen und kein Wappen.
- Aus der 50-Grad-Kamera sieht man in der Mitte Kiefer, Zähne und Fangring, beim Schwenk nach Norden den Schädel. Die Kamerafahrt zu Beginn zeigt den Schädel ganz (2,4 s länger, wie bei Hirsch und Glocke).
- Warnung: dunkler Ring mit goldenen Linien, der sich von Norden auf beiden Seiten füllt, zitternde Zahnspitzen, brennende Augen. Biss: Zähne, Staub, Licht in den Fugen.
- Fangzähne: 8,3 m lang und schmal, scharfe Haken nach innen, Risse, dunkle Wurzel, 22 Größen. Kürzere, dickere Zähne lasen sich aus der Spielkamera wie Eier. Im Norden zeigt ein Haken zur Mitte genau auf die Kamera und wird verkürzt; dort drehen sie darum zur Mittelachse (`haken`).
- Zähne im Ring ungleich groß: vorn zwei lange Eckzähne mit kleinen dazwischen. Runde, gleich große Schneidezähne am Schädel lasen sich zuerst wie Zehen; beim Ändern in skripte/form.py spitz und schmal lassen.
- Schatten: Die Arena baut ihre groben Schattennetze nach dem eigenen `visible` jedes Teils, nicht nach dem der Gruppe. Teile in ausgeblendeten Gruppen warfen darum Schatten ohne Körper; kiefer.js blendet sie einzeln aus.
- Netze: Schädel 62.000 Dreiecke, Zähne 2.200 bis 2.600, alles in kieferform.js (1,2 MB), erzeugt von skripte/form.py und netz.py. Gezählt ohne Grafikkarte, Mitte aus 48 m bei geschlossenen Zähnen: 61 Zeichenaufrufe und 1,56 Mio. Dreiecke, ohne diese Karte 54 und 1,00 Mio.
- Teile zum Abschalten: schaedel, zaehne, faenge, duenen, sandfall, staub, tuch.
- Ereignisse: `{type:'kiefer', state:'heulen', in}` (8 s vorher), `'zu'` (dauer), `'auf'` (team = Jäger oder -1).

## Offen
- Zeit bei 4K auf Paulos PC: messen/kiefer-messen.js.
- Ton: Heulen, Zuschnappen, Versinken, Wind und rieselnder Sand.
- Ausgleich der Völker auf dieser Karte.
