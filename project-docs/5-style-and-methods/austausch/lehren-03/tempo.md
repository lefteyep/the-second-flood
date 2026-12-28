# Tempo auf der RX 5700 XT

1920 × 1080, Bildschirm mit 72 Hz. **Grenze: 13,9 ms je Bild**, für 60 Bilder/s 16,7 ms. Unterschiede unter 0,5 ms liegen in der Messstreuung.

## Browser (three.js, WebGL)
| Szene | Zeit je Bild |
| --- | --- |
| Arena mit 25 Figuren, Kampf, vorher / mit neuem Look | 6,55 / 6,67 ms |
| Arena, weit, vorher / mit neuem Look | 7,71 / 8,09 ms |
| Alles mit Pinselfilter statt ohne, Kampf | 8,86 statt 8,08 ms |
| 150 Soldaten mit je 320.000 Dreiecken | etwa 47 ms, **vorläufig**: Karte wurde zeitweise mitbenutzt |

Die ersten beiden Zeilen und die dritte stammen aus getrennten Messreihen, also nicht miteinander verrechnen.

Unser spielbarer Stand nutzt Stufen mit 96.000, 30.000 und 8.000 Dreiecken. 147 Figuren ergeben etwa 2,7 Millionen Dreiecke nah und 4,2 Millionen weit. Der Auftraggeber sieht damit durchgehend 60 Bilder/s.

**Folgerung:** 320.000 Dreiecke für alle gehen im Browser auf dieser Karte nicht. Volle Fassung nur für Nahes, dazu Stufen.

Was half: Landschaft in 20-Meter-Felder teilen und nur Sichtbares zeichnen. Dreiecke in Spielnähe mit Schatten sanken von 5,2 auf 3,0 Millionen, die Zeichenaufrufe stiegen dafür von 434 auf 700.

## Unreal 5.9
| Szene | Bilder/s |
| --- | --- |
| 150 Soldaten je 300.000 Dreiecke, Nanite, Static Mesh, Bewegung im Material | 105 bis 107 |
| 150 Soldaten mit bisherigem Modell (28.825 Dreiecke) | 88 bis 89 |
| Neues Licht, nahe Kamera, ohne Lumen | 122 bis 136 |
| Dasselbe mit Lumen | 10 bis 19 |
| Shader Model 6 gegen Shader Model 5 | 137 bis 151 gegen 108 bis 128 |

[gemessen, je ein Durchlauf bei Lumen] Viele verschiedene 300.000er-Modelle zugleich und größere Texturen sind nicht getestet.

**Folgerung:** Für Massen in Unreal Nanite und Bewegung im Material prüfen, Shader Model 6 an, Lumen aus. MegaLights braucht Hardware-Raytracing und fällt auf dieser Karte weg.

## Richtig messen
- Ohne Bildbegrenzung, mindestens drei Läufe im Wechsel A/B, Median nehmen.
- Kein zweites 3D-Programm nebenher. Schwere Läufe gleichzeitig haben den Grafiktreiber schon hängen lassen.
- **Belegt-Zeichen:** vor schweren Läufen `Desktop\Spiele-Austausch\claude\karte-belegt.txt` anlegen, danach löschen. Liegt sie schon da und ist jünger als 5 Minuten, warten. Bitte macht mit, wir nutzen dieselbe Karte.
