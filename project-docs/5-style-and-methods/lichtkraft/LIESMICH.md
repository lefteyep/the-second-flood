# Lichtkraft: bewegtes Licht, HDR-Leuchten, glühende Luft, Pfützen mit Spiegelung

Patch für den Quelltext 0.8.2 (`browser/version-0.8.2/quelltext-082-0d285c3.tar.gz`), alles auf WebGL 2. Im Ordner über `game/`: `patch -p1 < lichtkraft.patch`. Geht dort ohne Konflikt auf. Der nasse Stein aus 0.8.3 ändert andere Dateien.

## Was sich ändert
| Teil | Datei | Schalter |
| --- | --- | --- |
| Lichtkarte von oben: bis 64 Lichter (Zauber, Geschosse, Feuer der Arena, brennende Kasernen) statt 8 | render/lichtkraft/karte.js, umwelt/index.js, umwelt/stoffe.js, vfx.js, vfx/projectiles.js, view.js | karte |
| Figuren werfen Schatten im Licht der 4 stärksten Lichter | lichtkraft/karte.js | schatten |
| Kleine Lichthöfe in der Luft | lichtkraft/karte.js, bild/bild.js | luft |
| Leuchten in fünf Größen vor dem Abschneiden, weiche Schulter ab 80 % Helligkeit | bild/bild.js | glanz |
| Größere Pfützen, die das vorige Bild und Wolken spiegeln | lichtkraft/nass.js, arena/arena-modul.js | nass |
| Bei großen Blitzen kurz bis zu 10 % dunkler | umwelt/index.js | auge |

`?ohnelichtkraft` schaltet alles ab, `?ohnelichtkraft=luft,nass` nur einzelne Teile. Mittel: 32 Lichter, 2 mit Schatten. Niedrig: 12 Lichter, keine Schatten.

## Stärke: eine Zahl
`STAERKE = { value: 1 }` in `render/lichtkraft/schalter.js`. 1 = wie auf den Bildern, 0,6 = ruhiger. Zum Ausprobieren ohne neuen Bau: `?lichtstaerke=0.6`. Die Zahl gilt für bewegtes Licht, Feuer, Lichthöfe und Leuchten; Pfützen und weiche Schulter bleiben. Bei 1 ist das Bild unverändert (Feuerzauber, kein Unterschied). Vergleich: `bilder/staerke-alt-0.6-1.jpg` (oben altes Licht, Mitte 0,6, unten 1).

Vorwärmen: Die beiden Shader der Lichtkarte (Lampen, Lichthof) entstehen seit 18:00 UTC hinter dem Ladebild statt beim ersten Bild der Partie. `browser/messstand-084/lichtkarte-vorwaermen.patch` steckt in beiden Patches und darf nicht noch einmal darüber.

Mit paket-082b vom 18:02 UTC geprüft (pruefen/neuzust.mjs, bis Sekunde 24, drei bis vier Heldenzauber): Das Licht bringt im Spiel nichts Neues mehr für den Treiber. Es bleiben zwei Zustände bei Sekunde 0,2 und 0,35, die es auch mit ?ohnelichtkraft gibt.

## Nach der Messung auf dem PC geändert (24.12., 19:35 UTC)
Messung: `ergebnis-pc/`.
- Weiß in der Sonne leuchtet nicht mehr. Es war so hell wie Feuer (0,8 bis 2). Jetzt entscheidet die Farbe: Sattes (Feuer, Lava, Gold, Zauber) leuchtet ab 0,55, Blasses erst ab 1,15 (`mHell` in bild/bild.js). Blasse Flächen laufen über 0,80 weich gegen 1,15 (`DECKEL` in umwelt/stoffe.js), das bringt auch die Zeichnung der Rüstung zurück. Selbstleuchtendes ist ausgenommen. Bild: `bilder/weiss-alt-vorher-jetzt.jpg`.
- Eis beleuchtet den Boden, solange es steht (`eislicht` in vfx.js), vorher blitzte es nur beim Einschlag. Blaue und blasse Zauber sind bis 1,6-mal heller (`kalt` in vfx.js). Bilder: `bilder/eis-vorher.jpg`, `eis-jetzt.jpg` (nicht dieselbe Sekunde).
- Alle acht Karten einmal gestartet, keine Shader- oder Grafikfehler. Zeit auf dem PC mit dieser Änderung nicht gemessen, sie kostet wenige Rechenschritte je Bildpunkt.

## Tuch am Feuer (24.12., 20:45 UTC)
`tuch-am-feuer.patch` kommt auf den Stand 19:37; die beiden großen Patches enthalten es schon. Gelbes und blasses Tuch dicht am Zauberlicht brannte aus. Nur für Figuren: Zauberlicht auf dem Stoff wird bei großer Helligkeit gedämpft, sattes Tuch läuft ab 0,58 weich zu (`TUCH` in umwelt/stoffe.js). Metall, Selbstleuchtendes, Boden und Bauten unverändert. Bild (gleicher Augenblick: ohne Feuer, vorher, jetzt): `bilder/tuch-am-feuer-ohne-vorher-jetzt.jpg`.

## Licht in den Heldenauftritten (24.12., 21:35 UTC)
`auftritt/auftritt-licht.patch` (md5 1507877d4708ade9e030751c44afa7f4), auf den Stand mit neuem Licht; geht mit und ohne hdr.patch auf. Bilder: `auftritt/varga-batur-haldor.jpg`, `auftritt/before-after.jpg` (erste Fassung, etwas heller).
- Ursache: Die Auftritte liehen sich zwei Zauberlampen als Führungs- und Kantenlicht. Seit das Zauberlicht aus der Lichtkarte kommt, gibt es diese Lampen nicht mehr (`vfx.ohneLampen`), die Szenen liefen ohne ihr Licht.
- Jetzt rechnet der Stoff der Figuren beide Lichter selbst (`BUEHNE` in render/figurenlicht.js), dazu kaltes Himmelslicht auf Fell, Bart und Schultern und schärferen Glanz auf Metall. Die Schattenseite bekommt wenig kühles Licht, damit dunkles Fell, Bart und Taue nicht im Schatten verschwinden. Helle Haut und helles Fell bekommen von allem weniger.
- Außerhalb der Szenen steht `uBa` auf 0, der Zweig wird übersprungen, das ruhige Figurenlicht bleibt. Keine neue Lampe, keine neue Textur.
- Geprüft: Varga, Batur, Haldor in messstand-sieben-1 (gleiche Änderung im gebauten Spiel); Rauk, Tamrin im Quellstand; Tarek, Orvell, Iva, Hadrek mit der ersten Fassung. Normale Schlacht mit vier Völkern ohne Shader- oder Grafikfehler. Geht nach ruhige-raender.patch auf. Nicht geprüft: Bram, Windows, Zeit auf der Karte.

## Echtes HDR als Einstellung (24.12.)
`hdr/hdr.patch` (md5 0502744c5805a7c299b78062a82d5bbb), nach dem neuen Licht samt Tuch. Nicht für 0.8.4 gedacht, erst messen.
- Über der Spielleinwand liegt eine zweite, kleine WebGPU-Leinwand (ein Viertel je Kante, rgba16float, erweitert). Sie trägt nur das Licht über Weiß. Das normale Bild bleibt, wie es ist.
- Zeile in den Einstellungen nur, wenn der Browser einen HDR-Bildschirm meldet; am Anfang aus. Konsole: `await __hdr(true)`, `await __hdr(false)`. Stärke `?hdrkraft=1.5`, Größe `?hdrteil=2` bis `8`.
- Zwei Fallen in Chrome: Farbe mit Deckkraft 0 verschwindet auf HDR, mit 1/256 geht es; `mix-blend-mode: plus-lighter` schneidet bei Weiß ab.
- Speicher, gerechnet: etwa 12 bis 17 MB bei 4K, dazu eine mögliche eigene Kopie von Chrome. Gemessen ist das nicht.
- Geprüft mit nachgestelltem HDR in Chrome (Cloud). Nicht geprüft: echter HDR-Bildschirm, Windows, gepackte Fassung, Bildvergleich Punkt für Punkt mit HDR aus.

Messen auf dem PC (`hdr/hdr-messen.js`, etwa 70 Sekunden, 4K, Hoch, Fenster vorn):
1. Windows, Einstellungen, System, Bildschirm: „HDR verwenden“ einschalten (vorher fragen, ob das am PC gerade geht), Chrome neu starten.
2. Partie starten. Steht in den Einstellungen die Zeile HDR? Wenn nicht, das melden, der Rest entfällt.
3. Mitten im Kampf den Inhalt von `hdr-messen.js` in die Konsole, warten, `HDRMESSUNG` ablesen.
4. Speicher: Chrome-Task-Manager, Spalte Grafikspeicher (GPU-Prozess), je einmal nach `await __hdr(false)` und `await __hdr(true)`, jeweils 10 Sekunden warten.
5. Mit dem Auge: Feuerzauber mit HDR an und aus. Bildschirmfotos schneiden bei Weiß ab und zeigen den Unterschied nicht.

## Geprüft (Cloud, ohne Grafikkarte)
Alle acht Karten ohne Shader- und Grafikfehler, höchstens 13 Texturen je Material (vorher 11), Mittel und Niedrig auf der Amboss-Karte, Regeltests ohne Fehler. Das gepackte Spiel startet unter den Seitenregeln (FW_CSP=1) ohne Meldung. An den Regeln des Spiels wurde nichts geändert. Auf Windows noch nicht gestartet, Zeit auf der Grafikkarte noch nicht gemessen.

## Zusammen mit der nächsten Version (geprüft 24.12., 16:26 UTC)
| Reihenfolge auf 0.8.2 | Datei von hier |
| --- | --- |
| nasser-stein-mit-korrektur.patch, wasser-nachtrag.patch | `lichtkraft.patch`, geht ohne Konflikt auf |
| dieselben zwei, dann paket-082b.patch (Stand 18:02 UTC) | `lichtkraft-nach-sparen.patch` statt `lichtkraft.patch` |

Alles vier zusammen gestartet (die Flut noch mit dem Vorgänger sparen-082.patch, mit paket-082b.patch noch einmal der Feuerzauber, keine Flut): Feuerzauber und eine Flut (?flut=60) auf der Sonnenuhr, hoch, keine Shader- oder Grafikfehler, höchstens 12 Texturen je Material. Die Welle sieht mit und ohne neues Licht gleich aus (bilder/flut-vorher-oben-nachher-unten.jpg). Die Flutbilder zeigen noch den Stand vor der Korrektur am Brunnen. Nicht geprüft: die anderen Karten und das gepackte Spiel mit allen vier zusammen, das Ablaufen der Flut.

Korrektur um 16:20 UTC: Der Brunnen und die Teilchen hatten das Zauberlicht verloren, weil sie die alte kurze Lichterliste lesen. Sie wird jetzt wieder gefüllt. Ältere Kopien des Patches ersetzen.

Die Feuerlampen der Arena (PointLight) fallen mit der Lichtkarte weg. Der Sparteil für Punktlichter in lichtsparen.js wirkt dann dort nicht mehr, schadet aber nicht.

## Messen auf dem PC: licht-messen.js
4K, Grafik Hoch, Fenster vorn, sonst nichts auf der Karte.
1. Seite laden. Vor dem Start in die Konsole, damit jedes Mal dieselbe Aufstellung kommt: `{let s=7,da=false;Math.random=()=>{if(!da&&new Error().stack.includes('roster')){da=true;s=7}s=(s*1664525+1013904223)>>>0;return s/4294967296}}` (in der gepackten Fassung heißt `roster` anders; dann im Ergebnis prüfen, ob Einheiten und Ort übereinstimmen).
2. `__fwStart({auto:true,seed:7,race:'Human',hero:'HE_Captain',teamSize:3,difficulty:'normal',races:['Human','Orc','Elf','Undead'].flatMap(v=>[v,v,v])}).then(()=>1)`
3. Inhalt von `licht-messen.js` hineingeben, warten bis `lichtmess.fertig`, dann `lichtmess.text`.
4. Reihenfolge der Seiten: `?ohnelichtkraft`, ohne Zusatz, `?ohnelichtkraft`, ohne Zusatz. Wenn Zeit ist: `=schatten`, `=luft`, `=nass`, `=glanz` je einmal.

Gemessen wird ein angehaltenes Bild mit 0, 8 und 24 Zauberlichtern. Ziel: im Mittel höchstens 0,5 ms mehr als vorher. Das Skript lief in der Cloud mit nachgestellter Uhr bis zum Ende durch.

## Helle Stoffe in der Sonne (blass/, 24.12.)
- `blass/blass.patch` (patch -p1) auf den Stand mit auftritt-licht, ruhige-raender und hdr. Drei Dateien: materials.js, lichtkraft/schalter.js, figurenlicht.js.
- Ursache der weißen Knochen, Stahl- und Federflächen: helle Bemalung wurde auf einen festen Wert abgeschnitten, danach zweimal hart begrenzt. Jetzt eine lange weiche Kurve. Teamfarben und Leuchtendes bleiben. Die warme Sonnenkante war hier nicht die Ursache (etwa 1 %).
- Ausschalten zum Vergleichen: `?ohnelichtkraft=blass`. Gilt ab dem Laden, kein neuer Shader im Spiel.
- Dabei: im Auftrittslicht (figurenlicht.js) `pow( max( 1.0 - bN, 0.0 ), 2.5 )`, sonst sind auf manchen Karten schwarze Punkte möglich (vorsorglich, nicht beobachtet).
- Geprüft in der Cloud: alle sieben Völker, eine Schlacht mit 114 Einheiten, Auftritt Batur, ohne Fehler, 147 Shader vor und nach der Schlacht. Zeit auf der Grafikkarte nicht gemessen.
- Bilder: `blass/before-after.jpg`

## Nach der Veröffentlichung
- HDR auf einem echten HDR-Bildschirm prüfen (`hdr/hdr-messen.js`). Bis dahin in den Einstellungen aus lassen.
- In TUCH (umwelt/stoffe.js) steht `metalness` (Wert des Materials, bei Figuren 1) statt `metalnessFactor`; der Teil für kräftige Tuchfarben wirkt deshalb nicht. Das heutige Bild ist so abgestimmt, also nur mit neuem Bildvergleich ändern.
