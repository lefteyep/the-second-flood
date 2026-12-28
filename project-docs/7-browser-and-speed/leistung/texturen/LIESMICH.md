# Texturen und Grafikspeicher
Grundlage: `browser/quellstand-7.tar.gz` (veröffentlichte 0.6), passt auch auf `7-zwischen` und `8-zwischen` (0.6.1, dort nur der Einbau geprüft). Speicher und die Bildpaare nah/spiel/weit sind auf `7-zwischen` entstanden. Nur Anzeige, `sim/` bleibt unberührt.

## Ergebnis
3840x2160, hoch, zwölf Plätze, Menschen und Orcs, vier Helden, jede Zuteilung an WebGL gezählt (Einzelheiten: `bestandsliste.md`):

| | gesamt | davon Bilder |
| --- | --- | --- |
| nichts gepackt | 2.004 MB | 1.603 MB |
| mit diesem Baustein | 859 MB | 459 MB |

- Gezählt ist, was das Spiel anfordert. Was Browser und Treiber zusätzlich belegen, steht nicht darin. Auf dem PC ist der Wert darum höher.
- Der größte Teil der Ersparnis kommt aus `kompakt.js` von 0.6 (843 MB). Dieser Baustein verbessert die Bildqualität beim Packen, nimmt die Effektbilder dazu und gibt alte Figuren frei.
- Nichts wurde verkleinert.

## Einbauen
`node einbauen.mjs <wurzel>`. Ändert kleine Stellen in arena-modul.js, crowd.js, view.js, vfx.js, wucht.js, main.js, ersetzt kompakt.js und zwei Bilder (`arm_c`, `arm_n`). Findet es eine Stelle nicht genau einmal oder liegt dort eine unbekannte kompakt.js, schreibt es nichts. Die zwei Arm-Bilder ersetzt es nur, wenn noch die alten Maße (1638, 819) da sind; neu gebackene bleiben. Nach Polygonen, Armee und Zauber laufen lassen, weil deren Patches dieselben Zeilen in crowd.js, wucht.js und vfx.js berühren und danach nicht mehr passen. Nach „Vorwärmen“ (rechenzeit, Patch 1) passt es. Mit Schatten, Regelung und Arena Stufe 1 geht jede Reihenfolge. Alles zusammen ohne „Vorwärmen“ und ohne „Nachbearbeitung“ lief in 1280x720 ohne Fehler. Zweimal laufen lassen schadet nicht. Nach `arena-holen.sh` noch einmal laufen lassen.

## Was es macht
1. **Normalen als BC5** statt BC7: gleicher Speicher, mittlerer Winkelfehler ein Drittel bis gut die Hälfte kleiner (Tabelle unten). three rechnet den dritten Kanal selbst.
2. **BC7 mit zweitem Modus** (5 neben 6): dünne dunkle Linien im Laub, Teammasken, Rauheit/Metall. Fehler beim Laub 44 %, bei Rauheit/Metall 24 %, bei der Farbe des Fußsoldaten 16 % kleiner als in 0.6.
3. **Effektbilder:** particles, wucht und zauber gepackt. decals und shapes bleiben absichtlich ungepackt (31 MB), dort sah man Stufen im weichen Schein. Zusammen rund 52 MB, Budget 60. Sie werden beim Laden hochgeladen, nicht erst beim ersten Zauber.
4. **crowd.behalte(namen):** Figuren, die in der nächsten Partie fehlen, werden beim Start freigegeben. Menschen, Orcs, Menschen hintereinander: Speicher kehrt auf den ersten Wert zurück.
5. **Ausfall der Grafikkarte:** gepackte Bilder liegen nur auf der Karte. Setzt der Treiber sie zurück, kommt eine Meldung und die nächste Partie startet mit neuer Leinwand. Geprüft mit einem künstlichen Ausfall.
6. **Sicherheitsprüfung aus 0.6 übernommen und erweitert:** Je Farbart wird einmal eine Stelle des Originals mit dem gepackten Bild verglichen. Packt die Karte falsch, wird abgeschaltet: bei BC5 nur dieses Verfahren (Normalen gehen dann als BC7), bei BC7 alles. Werte stehen in `speicher.proben` (kompakt.js), Grenze 6. Mit absichtlich verfälschten Daten geprüft.

## Warum nicht KTX2
- Der Entpacker (Basis) braucht `unsafe-eval`, das die Seite verbietet. Er startet dort nicht.
- Dateien etwa zehnmal so groß: Fußsoldat 12,4 MB statt 1,1 MB.
- Bildfehler gegen das Original (RGB, 0 bis 255; Normalen in Grad), KTX2 mit UASTC in Standardeinstellung:

| Bild | 0.6 | jetzt | KTX2 |
| --- | --- | --- | --- |
| Fußsoldat Farbe | 1,0 | 0,9 | 1,1 |
| Fußsoldat Rauheit/Metall | 2,5 | 1,9 | 1,7 |
| Fußsoldat Normalen | 0,58° | 0,38° | 0,41° |
| Scheibe Normalen | 0,95° | 0,47° | 0,79° |
| Orc-Ecke Normalen | 1,69° | 0,69° | 1,30° |
| Laub | 2,6 | 1,5 | 1,5 |

## Regeln für neue Bilder
- Breite und Höhe müssen durch 4 teilbar sein, sonst bleibt das Bild ungepackt. Unter 512 wird nicht gepackt.
- Normalen im Namen mit `_n` enden lassen.
- Normalen, die nach innen zeigen (Blau unter 128), sind Backfehler und werden an den Rand gedreht. Betroffen: stein_n 3,3 %, elf3_n 2,1 %, fels_n 2,0 %, EL_RootRam 11 %; einzelne Punkte auch bei anderen Figuren.
- Neue Effektbilder: nach dem Laden `t = kompaktIn(wurzel, t)`.

## Bilder
`bilder/`: nah, spiel, weit, je vorher und nachher, 3840x2160, innere Auflösung 1,0, gleiche Partie. "Vorher" ist 0.6 ganz ohne Packen (`?roh`). Die Ausschnitte zeigen vorher, nachher und den vierfach verstärkten Unterschied. Zu sehen ist kein Unterschied an Boden und Figuren; Funken und Staub sitzen anders, weil sie zufällig fliegen. Mittlere Abweichung unter 2 von 255. In der weiten Ansicht zeigt das Unterschiedsbild dünne Linien auf den Brückenarmen, mit bloßem Auge nicht zu sehen.

`zauber-1`, `zauber-2`: Aschesturm, Himmelszorn und Tanz der tausend Schnitte gleichzeitig, auf `quellstand-7` mit Zauber-Paket. Mittlere Abweichung 1,3 bis 1,4 von 255, über 8 Stufen bei 0,7 % der Bildpunkte. Das Unterschiedsbild zeigt feines Korn in Blitzadern und roten Hieben und eine dünne Linie an der Laterne; nebeneinander sieht man keine Stufen. Elfen- und Untoten-Zauber haben kein Bildpaar.

## Nicht geprüft
- Zeit und Ladezeit auf einer echten Grafikkarte. Hier rechnet der Prozessor, dort dauert das Laden mit Packen rund viermal so lang (95 statt 22 s, zwei Läufe gleichzeitig).
- Elfen und Untote im Spiel, Karten ohne BC5/BC7 (dort bleiben die Bilder ungepackt), Online-Partie.

## Werkzeuge
`skripte/`: `messen.mjs` (Speicher zählen), `partien.mjs` (mehrere Partien, `ausfall`), `bilder.mjs` (Bildpaare), `zauberpaar.mjs` (Bildpaar mit drei großen Zaubern), `bank.mjs` (Bildfehler je Bild; Pfade oben anpassen). Zum Vergleichen im Spiel: `?roh` in der Adresse schaltet das Packen ab.
