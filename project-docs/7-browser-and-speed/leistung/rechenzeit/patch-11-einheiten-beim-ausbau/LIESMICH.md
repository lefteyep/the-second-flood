# Patch 11, zweite Fassung: zuerst lesen

**Für 0.8.1 gilt `einheiten-2.patch`, Grundlage Stand 28.** Wer die erste Fassung schon eingespielt hat, nimmt nur `nachtrag.patch`. bildflaechen.patch bleibt draußen: Auf dem PC brachte er nichts und kostete rund 100 MB.

Neu gegenüber der ersten Fassung:
- Fehler behoben, der schon vor Patch 11 im Spiel war: Scheiterte das Laden einer Figur einmal, fragte das Spiel in dieser Partie nie wieder danach. Jetzt versucht es das nach 4, 8, 16 und mehr Sekunden erneut, höchstens 60 Sekunden auseinander, und nach acht weiteren Versuchen bei jeder neuen Einheit. Eine Datei, die 90 Sekunden hängt, gilt als gescheitert.
- Geprüft mit `messen/ausfall.mjs`: Dateien dreier Einheiten 40 Sekunden gesperrt. Vorher blieben die geliehenen Figuren bis zum Ende stehen, jetzt kommen alle drei von selbst nach (Stand 26 und 28).
- Der tote Aufruf von restLaden() im Vorladen ist weg.
- Bei gepackten Bildern bleibt ohne Fehler kein Auftrag hängen (`messen/haengt.mjs`). In der Cloud warten alle Figuren auf das langsame Packen der Bilder und erscheinen dann gemeinsam, nach bis zu 150 Sekunden.
- Zum Messen: `view.crowd.laedt` zeigt, was gerade lädt und wo es steht. `view.crowd.stats.leihe` nennt je Einheit, wie viele Sekunden eine geliehene Figur höchstens stand; leer heißt nie.

Lücke bei Sekunde 353, Verdacht: In einer nachgestellten Partie (Saat 7, Schwierigkeit normal, zweite Heldenaufstellung) tritt bei 352,5 der erste Berserker auf. Ob das eure Aufstellung ist, weiß ich nicht. `messen/erstmals.js` schreibt auf, welches Netz wann zum ersten Mal gezeichnet wird, und die Lücken dazu. Am Ende erstmals() aufrufen.

---

Ab hier die erste Fassung.

# Patch 11: Einheiten ab Kasernenstufe 2 erst beim Ausbau laden

Grundlage ist Stand 26 (quellstand-26-zwischen, enthält Patch 10). Beide Patches mit `patch -p1` im Ordner des Stands einspielen, in dieser Reihenfolge.

## 1. einheiten.patch: weniger Grafikspeicher
- Beim Start liegen nur noch 12 statt 28 Figuren auf der Grafikkarte (vier Völker): die Helden und die Einheiten der ersten beiden Stufen.
- Die Dateien der übrigen Figuren holt das Spiel nach dem Start nacheinander in den Arbeitsspeicher. Auf die Grafikkarte kommt eine Figur erst, wenn ein Spieler den Ausbau in höchstens 18 Sekunden bezahlen kann, und dann in den kleinen Stücken aus Patch 9.
- Bei einer neuen Partie gibt das Spiel die späten Figuren der vorigen wieder frei.
- `?nachladen=nein` lädt wie früher alles vor dem Spiel. `?nachladen=ja` gibt es nicht mehr, das ist jetzt immer so.
- Kein Modell und kein Bild wurde verkleinert.

## 2. bildflaechen.patch: Lücke um Sekunde 27 bis 29
- Verdacht, auf dem PC noch nicht bewiesen: Das Spiel startet mit kleineren Bildflächen und legt sie beim ersten Anstieg der Schärfe über zwei Stufen einmal neu an, rund 250 MB bei 4K. Das passt zu einer einmaligen Lücke ohne Rechenarbeit und ohne Upload. Im nachgestellten Regler kommt dieser Anstieg 18 bis 23 Sekunden nach dem Beginn seiner Zählung; ob das auf dem PC genau Sekunde 27 bis 29 ist, zeigt erst die Messung.
- Der Patch legt die Flächen von Anfang an in voller Größe an. Der Speicher nach dem Start steigt dadurch, der Höchstwert bleibt gleich, sobald die Schärfe die oberen Stufen erreicht. Auf schwachen Karten, die nie so hoch steigen, kostet er dauerhaft mehr Speicher.
- Die Lücken bei 342 und 368 Sekunden erklärt er nicht.

## Geprüft in der Cloud
- Vorlauf, je sechs Partien nur mit den Regeln: Zwischen Ladebeginn und erstem Auftritt lagen bei den alten Völkern mindestens 21,5 Sekunden (64 Auftritte), mit den drei neuen Völkern mindestens 17,5 (52 Auftritte). Bis Sekunde 480 wurden 5 bis 8 der 16 späten Einheiten geladen.
- Zweite Helden: mindestens 12,4 Sekunden Vorlauf, mit den neuen Völkern 7,2.
- Vier Szenen in 1920x1080 auf Stand 26, mit und ohne einheiten.patch: 0 Bildpunkte verschieden. Dafür wurden die späten Figuren erst nach dem Start geladen.
- Zwei echte, vorgespulte Partien im gebauten Spiel ohne Fehlermeldung: Stand 25 mit Patch 10 und 11 bis Sekunde 438, dort keine geliehene Figur. Stand 26 mit beiden Patches bis Sekunde 434, dort sprangen für GraveGhoul, ThornWeaver und den zweiten Helden Shaman kurz geliehene Figuren ein. In der Cloud ohne Grafikkarte dauert ein Laden 7 bis 28 Sekunden, auf dem PC waren es bei zweiten Helden 3 bis 4. Ob es auf dem PC immer reicht, zeigt erst die Messung.
- Zwei späte Figuren bringen neue Shader-Fassungen mit. Der Code baut sie nebenher und wartet darauf, bevor die Figur erscheint; ob das auf dem PC ohne Lücke geht, ist offen.

## Nicht geprüft
- Grafikspeicher und Bildzeit auf dem PC. bildflaechen.patch lief in der Cloud nur klein (480x270), nicht in 4K.
- Eine Person, die durch eine zerstörte Kaserne plötzlich Gold bekommt und sofort ausbaut, hat bis zur nächsten Welle höchstens 8 Sekunden. Auf dem PC dauerte das Laden eines Helden 3 bis 4 Sekunden. Reicht es doch nicht, springt kurz die geliehene Figur desselben Volks ein.
- Mehrere Partien hintereinander.

## Messauftrag
1. Stand 26 mit einheiten.patch: Speicher nach dem Start, bei 280 und 490 Sekunden, Lücken über 40 ms, geliehene Figuren (`view.crowd.recs`, Feld `leih`). Alte und neue Völker.
2. Dazu bildflaechen.patch: Ist die Lücke bei Sekunde 27 bis 29 weg? Bitte in beiden Läufen je Bild `view.arena.scale` mitschreiben. Springt der Wert genau in der Lücke, stimmt der Verdacht.
