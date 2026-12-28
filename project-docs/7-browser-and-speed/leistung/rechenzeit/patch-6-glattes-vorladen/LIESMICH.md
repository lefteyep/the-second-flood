# Patch 6: ruhigeres Menü beim Vorladen

Grundlage: `quellstand-13`. Einspielen im Ordner über `game/`: `patch -p1 < glatt.patch`. Fünf Dateien, davon neu `game/js/render/luft.js`. `sim/` ist unverändert.

## Was der Patch macht
1. **Shader in Stücken anstoßen** (`vorwaermen.js`): bisher alle in einem Zug, jetzt etwa 5 ms Arbeit, dann sind Eingaben und Bilder dran. Gewartet wird weiter erst, wenn alle angestoßen sind, der Treiber baut sie also immer noch nebeneinander.
2. **Zauberbild in Streifen** (`zauber/malerei.js`): `zauber.webp` kommt jetzt wie die anderen Bilder als ImageBitmap und läuft damit durch die Streifen aus Patch 5. Stufe „niedrig“ ist unverändert.
3. **Arena in Stücken bauen** (`arena-modul.js`): Rasen, Korn, Kasernenteile und die groben Schattennetze machen Pausen (`await luft()`). Die Schattennetze entstehen vor dem ersten Zeichnen statt mitten darin (`werferVorab`). Base64 wird ohne Rückruf je Byte entpackt.
4. **Erste Zeichengruppen kleiner**: 4, 8, 16, dann 24 Netze.

## Geprüft (Cloud, ohne Grafikkarte)
- Vier Spielszenen: alle Bildpunkte gleich, Prüfsumme der Regeln gleich.
- Zauberbild roh und gepackt, drei Stufen: alle Bildpunkte gleich.
- Start nach dem Vorladen, Start während des Vorladens mit anderem Volk, zweite Partie, `tests/net/run.mjs`, `tests/net/browser.mjs`, `tests/render/packen.mjs`: ohne Fehler.
- Mit `?roh` sind diese Blöcke auf dem Hauptfaden verschwunden oder kürzer: Arena 273 ms, Aufbau der Partie mit Shadern 235 ms, erste Zeichengruppe mit Schattennetzen 374 ms, Netzdaten 175 ms.

## Nicht geprüft
Die Wirkung auf dem PC. Das Packen verdeckt in der Cloud alles andere, und wie lange `shaderSource` unter Windows anhält, lässt sich hier nicht nachstellen.

Bleiben werden vermutlich: große ungepackte Bilder (Bodenspuren, Formen), die am Stück hochgehen, und 15 Shader, die erst beim ersten Zeichnen entstehen (6 für Schatten, 9 für die Nachbearbeitung).

## Der Hänger von 533 ms beim allerersten Start
In den Rohdaten zu Patch 5 beginnt der Zustand `game` bei 12552 ms, das Ladebild geht aber erst bei 13419 ms weg. Der Hänger liegt rund 0,5 s nach `game`, also sehr wahrscheinlich noch hinter dem Ladebild. Dort malt `bedienungZeigen()` die Bedienoberfläche absichtlich zum ersten Mal. Im Patch ist dazu nichts geändert. Ob das stimmt, zeigt Punkt 1 der Messung.

## Messauftrag für den PC
`luecken.js` und `../ladezeit/startzeit.js` vor allen anderen Skripten laden, Fenster sichtbar lassen. Am Ende `luecken()` und `startzeit()` aufrufen und beide Texte unverändert ablegen.
1. **Allererster Start** (frisches Profil), sofort klicken, 12 s spielen. Frage: Steht beim großen Hänger `"ladebild": "ja"` oder `"ging weg"`? Dann ist er im Spiel nicht zu sehen. Steht dort `"nein"`, muss ich noch einmal ran.
2. **Warm, sofort klicken.** Der Start darf nicht länger dauern als mit Patch 5 (8,1 s).
3. **Warm, im Menü warten**, bis `__fw.vorgeladen` auf `fertig` steht, dann klicken. Frage: Wie viele Lücken über 50 ms im Zustand `title, lädt vor`, und wie lang ist die längste? Vorher 12 Lücken, längste 300 ms; Vorladen 7,4 s.

Bei jeder Lücke nennt `luecken()` das Skript, das gerade lief. Ablage: `../ladezeit/pc/patch-6/`.
