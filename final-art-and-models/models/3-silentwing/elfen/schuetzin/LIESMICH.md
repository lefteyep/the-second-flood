# Silentwing-Bogenschützin (EL_AntlerBow)
Vorlage: bilder/v5/elfen/blaetter/ergebnis/ 3-schuetze (Korrektur) und Kopfblatt silentwing-a-koepfe-3.png.
- voll/EL_AntlerBow-voll.glb: rund 737.500 Dreiecke, Texturen 4096, für Porträt und Auftritt
- spiel/EL_AntlerBow.glb + .json: 94.032 / 46.000 / 20.000 / 7.998 Dreiecke und 2.971 nur für Schatten, jede Stufe mit fehlerMm; direkt nach game/assets/units/
- Zeile im Importer: AntlerBow=dict(height=1.90, muzzle=[-.02, 1.58, .85], lods=(46000, 20000, 8000, 3000), farbe=False, speed=.87, run=3.65)
- Skelett: 41 Knochen; die ersten 24 fest, neu am Ende umhA, umhB (Umhang), sehne (Mitte der Bogensehne), pfeil (Schusspfeil, steckt im Köcher, wenn er nicht gebraucht wird)
- Angriff: Pfeil liegt in Bereitschaft auf der Sehne, Schuss bei 40 % der Bewegung, danach holt sie einen neuen Pfeil aus dem Köcher
- Skripte liegen bei der Kriegerfigur: ../krieger/skripte/ (schuetze.py nutzt krieger.py; gesicht.py setzt den ICT-Kopf; spiel.sh schuetze AntlerBow sch.json baut und fotografiert im Spiel; neb.py macht das beschriftete Vergleichsbild)
## Bekannte Schwächen
Wange hinten vor dem Ohr hat eine leichte Kante. Saum an der Seite folgt der Vorderansicht, weil Seiten- und Vorderansicht des Blatts nicht zusammenpassen. Leistung auf einer echten Grafikkarte nicht gemessen.

## Nachtrag 24.12.: Töne der Spielfassung
Haar, Silber, Schuppen, Birkenholz und Schaft haben eigene Töne, Glanz und dunklere Fugen (../krieger/skripte/toene.py), Form und Bewegungen unverändert. Einzelheiten: ../soldaten-stand-20-toene/LIESMICH.md
