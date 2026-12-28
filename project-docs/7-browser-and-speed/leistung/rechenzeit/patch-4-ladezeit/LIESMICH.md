# Patch 4: schneller starten (für 0.7)
Einbau in dieser Reihenfolge, Grundlage `browser/quellstand-8-zwischen.tar.gz`:
1. `node leistung/texturen/einbauen.mjs <wurzel>` (danach nicht noch einmal, es kennt die neue kompakt.js nicht)
2. im Wurzelordner `patch -p1 < ladezeit.patch`

Neue Datei `game/js/render/bilder.js`. `sim/` und `net/` bleiben unberührt.

## Ausgangslage (PC, 0.6.1, je ein Lauf, `../ladezeit/pc/`)
Start 17,0 s mit leerem Profil, 13,0 s beim zweiten Mal, 9,6 s ohne Packen. Auf dem Hauptfaden: Bilder entpacken und hochladen 4,7 s, Warten auf readPixels 1,9 s, beim ersten Mal 1,4 s für den ersten Shader (wohl der Pack-Shader) und weitere 1,4 s für übrige.

## Was der Patch macht
1. **Bilder nebenher entpacken** (bilder.js, gltf.js): `createImageBitmap` auf mehreren Rechenfäden statt `<img>`, das erst beim Hochladen und nacheinander entpackt. Höchstens 8 große Bilder der Arena zugleich im Speicher.
2. **Packen ohne Warten** (kompakt.js): Das Ergebnis bleibt in einem Puffer auf der Karte und geht von dort ins gepackte Bild. `kompakt()` gibt das Bild sofort zurück, gefüllt ist es nach `await gepackt()`. Der Pack-Shader wird gleich beim Anlegen der Karte nebenher gebaut. Packformeln und Prüfungen sind die des Texturen-Bausteins.
3. **Vorladen im Menü** (main.js): 0,35 s nach dem Titelbild entsteht dahinter die Schlacht, die gleich gestartet wird, mit denselben Ecken und Helden, einschließlich Shader. Der Start wartet nur auf den Rest. Wählt der Spieler anders, bleiben Bilder und Figuren erhalten, neu gebaut wird die Arena. Aus bei Datensparmodus, verdecktem Fenster und `?ohnevorladen`.
4. **Arenabilder bleiben** für die nächste Partie auf der Karte; nicht mehr gebrauchte werden freigegeben.
5. Vorwärmen: große Bilder einzeln hochladen, zwischen den Zeichengruppen nicht mehr auf das nächste Schirmbild warten.

## Geprüft (Cloud, ohne Grafikkarte)
- Vier Spielszenen mit `?roh` (0,3 / 45 / 186 / 420 s): alle Bildpunkte gleich, Prüfsumme der Regeln gleich.
- Neun Bilder gepackt, alt gegen neu, fünf Stufen: gleich, nur bei `arm_n` (820 hoch) weichen die kleinsten Stufen ab, im Mittel unter 0,01 von 255.
- Karte, die absichtlich falsch packt: alle Bilder erscheinen ungepackt und richtig herum.
- 90 s Partie: 0 Shader nach dem Start, längstes Bild 13,7 ms Prozessor. Netztests ohne Fehler.
- Zeit auf dem Hauptfaden für Bilder (`?roh`): 6,5 auf 1,9 s. Start nach fertigem Vorladen: 3,4 statt 37 s, davon der Hauptfaden 0,2 s belegt.

## Nicht geprüft
- Alles auf einer echten Karte. Meine Rechnung aus den PC-Zahlen: rund 9 bis 10 s kalt und rund 6 s warm bei sofortigem Klick, 1 bis 2 s nach fertigem Vorladen. Das ist eine Schätzung.
- Ruckeln im Menü während des Vorladens. In der Cloud mit Packen Pausen bis 5 s, weil dort der Prozessor die Karte spielt; ohne Packen meist unter 0,3 s.
- Die neue Oberfläche der Volkswahl (`?ui=neu`) nur mit einem Wechsel des Volks.

## Messauftrag für den PC
`startzeit.js` wie in `../ladezeit/MESSEN.md` laden. Je Lauf eine neue Seite, 4K, hoch, Menschen, 3 je Team:
1. **kalt, sofort**: leeres Profil, `?ohnevorladen`, direkt starten
2. **warm, sofort**: gleiches Profil, Browser neu gestartet, `?ohnevorladen`
3. **warm, mit Vorladen**: ohne Zusatz, warten bis `__fw.vorgeladen === 'fertig'` (Dauer notieren), dann über die Oberfläche starten, ohne die Auswahl zu ändern
4. **warm, früher Klick**: ohne Zusatz, 3 s nach dem Titelbild starten
Bitte bei 3 auch notieren, ob das Menü sichtbar hakt (längste Aufgabe des Hauptfadens und größter Bildabstand), und in den ersten 12 s der Partie die Bilder über 50 ms. In der Konsole darf nicht „Karte packt falsch“ stehen.
