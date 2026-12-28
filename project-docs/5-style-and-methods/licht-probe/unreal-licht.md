# Licht und Effekte in Unreal

Diese Werte übertragen das neue Licht der Browser-Probeszene auf Unreal Engine 5.9 und die RX 5700 XT. In Unreal ist noch nichts davon getestet: Es sind umgerechnete Startwerte, die am Bild gegen das Artwork `02-spielansicht-nah.jpg` nachgestellt werden müssen.

## Reihenfolge nach Wirkung

1. Kamera näher und flacher stellen.
2. Sonne tief von hinten links, warm, mit kühlem Himmelslicht.
3. Zauber als echte Lichter.
4. Boden dunkler und ruhiger machen.
5. Farbstimmung und dunkler, kühler Bildrand.
6. Dunst und Wolkenschatten.

Nach jedem Schritt ein Bild aus derselben Kamera machen und neben das Artwork legen. So ist sofort sichtbar, was hilft.

## Was die RX 5700 XT kann

| Technik | Empfehlung | Grund |
| --- | --- | --- |
| Lumen mit Hardware-Raytracing | aus | Die Karte hat keine Raytracing-Einheiten. |
| Lumen auf Stufe „Medium“ (Lumen Lite) | ausprobieren und Bildrate messen | Laut [Epic](https://dev.epicgames.com/documentation/en-us/unreal-engine/lumen-performance-guide-for-unreal-engine) für 60 Bilder auf mittleren PCs gedacht. Einschalten mit `sg.GlobalIlluminationQuality 1` und `sg.ReflectionQuality 1`. Es galt in 5.8 noch als [Beta](https://tomlooman.com/unreal-engine-5-8-performance-highlights/). |
| Ersatz ohne Lumen | Sky Light, dazu Screen Space AO und Distance Field AO | Epic nennt diese beiden als [Ersatz](https://dev.epicgames.com/documentation/en-us/unreal-engine/lumen-performance-guide-for-unreal-engine), wo Lumen Lite nicht läuft. |
| MegaLights | aus | Es [setzt Hardware-Raytracing voraus](https://dev.epicgames.com/documentation/unreal-engine/megalights-in-unreal-engine). |
| Virtual Shadow Maps | mit Nanite testen, sonst Shadow Maps | Epic empfiehlt sie [für neue Projekte mit Nanite](https://dev.epicgames.com/documentation/unreal-engine/shadowing-in-unreal-engine). Bei vielen bewegten Figuren die Kosten messen. |

Der Look hängt nicht an Lumen. Auch die Browser-Szene hat keine echte Lichtberechnung über mehrere Flächen, nur Sonne, Himmelslicht und Zauberlichter.

## Kamera

| Einstellung | Wert |
| --- | --- |
| Neigung (Pitch) | −52°, ganz nah −47° |
| Abstand | 17 m für das Artwork-Bild, Start im Spiel 20 bis 22 m, höchstens 48 m |
| Field of View (waagrecht, 16:9) | 63° |

Bei 17 m ist ein Soldat etwa 12 % und ein Held etwa 17 % der Bildhöhe groß. Das Artwork liegt bei rund 13 % und 21 %.

## Sonne und Himmel

| Einstellung | Startwert |
| --- | --- |
| Directional Light, Pitch | −38° |
| Directional Light, Yaw | Blickrichtung der Kamera + 122°, das Licht kommt also von hinten links |
| Light Color (linear) | R 1,00 · G 0,79 · B 0,55 |
| Intensity | so, dass Schattenflächen etwa ein Fünftel der Sonnenflächen hell sind |
| Source Angle | 0,6 bis 1,0 für leicht weiche Ränder |
| Contact Shadow Length | 10 bis 15 cm, „In World Space Units“ einschalten |
| Sky Light, Farbe (linear) | R 0,42 · G 0,56 · B 0,92, Movable |
| Sky Light, untere Hälfte | dunkles Braun: R 0,36 · G 0,25 · B 0,16 mal 0,5 |
| Schattenweite (Dynamic Shadow Distance, nur Shadow Maps) | 90 m, 3 Stufen, Schärfe nahe der Kamera |

Contact Shadows schärfen nur die Berührungsstellen und ersetzen keine echten Schatten. Unter jede Figur gehört zusätzlich ein weicher dunkler Fleck als Decal, etwa so breit wie der Schulterbereich.

**Wolkenschatten:** Eine Light Function an der Sonne mit weichem Rauschen, Kachelgröße 62 m, langsam wandernd. Dunkle Stellen behalten 60 bis 65 % der Sonne. Mehr macht Figuren und Teamfarben schlecht lesbar. Die Sonne nutzt den schnellen [Light-Function-Atlas nicht](https://dev.epicgames.com/documentation/unreal-engine/using-light-functions-in-unreal-engine), daher die Kosten messen.

## Dunst

| Einstellung | Startwert |
| --- | --- |
| Exponential Height Fog, Höhe | Arenaboden |
| Fog Density | 0,03 bis 0,06 |
| Fog Height Falloff | 1 bis 2, der Dunst bleibt etwa 3 m hoch |
| Farbe (linear) | R 0,105 · G 0,125 · B 0,155 |
| Volumetric Fog | nur auf „High“ und höher, Scattering Distribution 0,3, View Distance 60 m |

Die Schlucht darf dichter und blauer sein, der Kampfplatz braucht nur einen Hauch. Volumetrischer Nebel ist auf den Stufen Low und Medium [ausgeschaltet](https://dev.epicgames.com/documentation/en-us/unreal-engine/volumetric-fog-in-unreal-engine), das Bild muss also auch ohne ihn stimmen.

## Nachbearbeitung

| Einstellung im Post Process Volume | Startwert |
| --- | --- |
| Metering Mode | Manual, damit Zauber das Bild nicht abdunkeln |
| Local Exposure, Highlight und Shadow Contrast | je 0,8 ([üblich sind 0,6 bis 1](https://dev.epicgames.com/documentation/en-us/unreal-engine/auto-exposure-in-unreal-engine?lang=en-US)) |
| Bloom | 0,5, nur sehr helle Stellen |
| Global Contrast | 1,1 |
| Global Saturation | 1,1 |
| Shadows Gain | R 0,97 · G 0,98 · B 1,05 |
| Midtones und Highlights Gain | R 1,03 · G 1,00 · B 0,94 |
| Vignette | 0,45 |
| Ambient Occlusion | Radius 60 cm, Intensity 0,7 |
| Motion Blur, Chromatic Aberration, Grain | aus |

Den kühlen Rand liefert ein kleines Post-Process-Material: Ab etwa der halben Bildbreite zur Ecke hin 40 % dunkler und leicht blau (R 0,80 · G 0,97 · B 1,22), dazu weniger Sättigung. Das Oliv der Orc-Haut und das Preußischblau der Menschen besser direkt in den Texturen setzen, nicht im Farbfilter.

## Zauber

Jeder große Zauber bekommt ein Point Light, das sofort aufleuchtet und weich ausklingt.

| Zauber | Lichtfarbe | Radius | Dauer |
| --- | --- | --- | --- |
| Erdspalter | Orange | 6 m am Einschlag, dazu kleinere mit 5 m entlang des Risses | 1,5 s |
| Blitz | Blauweiß | 7 m | 0,4 s, flackernd |
| Frost | Eisblau | 6 m | 1,5 s |
| Glutboden | Rotorange | 6 m | solange er brennt |
| Schutz und Heilung | warmes Gold | 5 m | 1 s |

- Höchstens 8 Zauberlichter gleichzeitig, ohne Schattenwurf. Die ältesten fallen zuerst weg.
- Das Licht 1 bis 1,5 m über den Boden setzen, damit es Figuren und Boden trifft.
- Bei kurzen Lichtern „Volumetric Scattering Intensity“ auf 0 setzen. Schnelle Lichter ziehen im volumetrischen Nebel [Spuren](https://dev.epicgames.com/documentation/en-us/unreal-engine/volumetric-fog-in-unreal-engine). Den Schein im Dunst ersetzt ein weiches, additives Sprite.
- Aufbau in Niagara: heller Kern, viele kleine Funken, dunkle Bruchstücke, glühende Risse als Decal, wenig Staub. Staub deckt Figuren zu.
- Flächen- und Heldenringe dünn und hell, nie als gefüllte Scheibe. Heldenring: Strichbreite etwa 2 % des Durchmessers.

## Material

- **Boden:** etwa ein Drittel dunkler, Fugen und Kontrast zurücknehmen, große weiche Schmutzflecken im Abstand von 30 bis 50 m, einzelne feuchte Stellen mit Rauheit 0,4.
- **Metall:** Rauheit 0,30 bis 0,45, Metallic 1. Erst das Gegenlicht erzeugt die hellen Kanten. Ein schwaches warmes Fresnel-Licht hilft Figuren, die im Schatten stehen.
- **Figuren:** unten dunkler als oben (Füße rund 50 %), insgesamt etwa 20 % heller als der Boden. So lösen sie sich vom Untergrund.
- **Teamfarbe:** kräftig auf Stoff und Schild lassen. Bei warmem Licht wirkt Rot stärker und Blau schwächer.

## Abnahme

- [ ] Soldat mindestens 11 % und Held mindestens 16 % der Bildhöhe in der nahen Kamera
- [ ] Alle vier Teamfarben auch im Wolkenschatten sofort erkennbar
- [ ] Hellste Stelle im Bild ist der Kampf, nicht der Boden am Rand
- [ ] Zauber beleuchten Figuren und Boden sichtbar
- [ ] Bildrate mit 200 Figuren und drei großen Zaubern gemessen
