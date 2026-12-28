# Fallen

## Blender
- **Netz nach dem Vereinfachen hängt im Edit Mode:** ungültige Flächen. Vorher `mesh.validate()`.
- **Schwarze und weiße Punkte auf der Figur:** umgedrehte Normalen nach dem Vereinfachen. Flächenrichtung prüfen, Normalen vom Hochmodell übernehmen.
- **`primitive_uv_sphere_add` mit sehr vielen Segmenten hängt.** Punkte selbst rechnen und mit `foreach_set` eintragen.
- **Neue Lampe in 5.3 leuchtet nicht:** Der Knotenbaum ist nicht verbunden. Knoten verbinden oder ohne Knoten arbeiten.
- **Zwei Texturen mit 4096 zugleich backen** sprengte 15 GB Arbeitsspeicher. Nacheinander.
- **Backen:** Abstand zwischen Hoch- und Spielmodell zu klein gibt Löcher, zu groß verzerrte Kanten. Teile, die sich durchdringen, getrennt backen.
- **Haut unter Rüstung** leicht einsinken lassen, Metall und Knochen nie. Sonst verschwinden Knie- und Ellbogenkappen.

## Bilder mit Python
- **Textur wird schwarz:** Pillow verrechnet beim Verkleinern von RGBA die Farbe mit Alpha. Liegt dort eine Maske, verschwindet Farbe. Farbe und Maske getrennt verkleinern.

## three.js
- **Objekt verschwindet, Meldung „Two textures of different types use the same sampler location“:** Ein Material bekam die gemeinsamen Werte nicht. In `onBeforeCompile` immer `Object.assign(s.uniforms, lookU)`.
- **Ruckeln beim ersten Zauber:** Neue Lichter lassen alle Materialien neu übersetzen. Lichter am Anfang fest anlegen und nur die Stärke ändern.
- **Texturen aus .glb fehlen bei strengen Sicherheitsregeln:** Sie laden über `fetch(blob:)`. Örtlich mit denselben Regeln testen oder Texturen selbst laden.
- **Dunst und Tonkurve doppelt:** nur eine Stelle macht Tonkurve und Farbraum.

## Unreal
- **Streifen im Gesicht:** Bei Iva auch mit voller Geometrie vorhanden, also nicht die Vereinfachung. Erst mit einer einzigen Eckpunktfarbe prüfen, dann Normalen und Tangenten.
- **Schnelle Lichter ziehen Spuren im volumetrischen Nebel.** Streuung dieser Lichter auf 0, dafür ein weiches Sprite.
- **Nebel fehlt auf niedrigen Stufen.** Das Bild muss ohne ihn stimmen.

## Regeln und Computergegner
- **Ecken unfair:** Ein Laufziel lag eine halbe Zelle daneben. Eine Ecke gewann 12 % statt 25 %. [gemessen, 600 Spiele] Beim Messen alle Teams durch alle Ecken drehen, sonst hält man es für ein Volk-Problem.
- **Sechs KI-Verbesserungen zusammen gewannen seltener als vorher.** [gemessen] Jede einzeln gegen den alten Stand spielen lassen, dann erst verbinden.
- **Zufall:** Bei 800 Spielen mit drei Spielern je Team schwankt eine Siegquote typisch um 0,8 Punkte. Unterschiede unter 2 Punkten bedeuten nichts.
- **Gemischte Teams verdecken Schwächen.** Auch mit Teams aus nur einem Volk messen.
- Computerspiele zeigen Gleichgewicht, nicht Spaß.

## Zusammenarbeit mehrerer KI-Threads
- Erst **ein** Probestück fertig und in Spielgröße abnehmen, dann Serie.
- Eine gültige Vorlage je Figur, alte Fassungen in einen Ordner `alt`.
- In jeder Übergabe trennen: geprüft, nicht geprüft, fehlt noch.
- Wer baut, urteilt zu milde. Ein zweiter Blick legt Spielbild und Artwork nebeneinander.
