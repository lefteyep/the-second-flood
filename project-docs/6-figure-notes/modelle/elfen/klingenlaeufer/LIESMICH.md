# Silentwing-Klingenläufer (EL_BladeRunner)
Vorlage: bilder/v5/elfen/blaetter/ergebnis/ Blatt 4 (Klingenläufer) und Kopfblatt silentwing-a-koepfe-3.png.
- voll/EL_BladeRunner-voll.glb: rund 680.000 Dreiecke, Texturen 4096, für Porträt und Auftritt
- spiel/EL_BladeRunner.glb + .json: 79.510 / 45.999 / 20.000 / 8.000 Dreiecke und 3.000 nur für Schatten, jede Stufe mit fehlerMm; direkt nach game/assets/units/
- Zeile im Importer: BladeRunner=dict(height=1.90, lods=(46000, 20000, 8000, 3000), farbe=False, speed=1.0, run=3.54)
- Skelett: 37 Knochen wie der Krieger; ein Schwert an itemL, eins an itemR
- Angriff 1: rechts schräg von oben, Treffer bei 40 %, links setzt quer nach. Angriff 2: beide Klingen über Kreuz
- Im Spiel sind die Klingen 1,5-mal so breit wie im vollen Modell, damit man sie von oben sieht; Silber 14 % dunkler, weil es in der Sonne sonst weiß wird
- Skripte: ../krieger/skripte/ (klinge.py nutzt krieger.py; spiel.sh klinge BladeRunner kl.json; k.sh macht Vergleich und Kopfbild; tief.py findet Teile unter dem Boden)
## Bekannte Schwächen
Im Vergleichsbild hält er die Schwerter schräg nach vorn statt senkrecht, weil das Handgelenk im Blatt so nicht möglich ist. Der Mantelsaum hat vorn außen eine kleine Stufe. Leistung auf einer echten Grafikkarte nicht gemessen.

## Nachtrag 24.12.: Töne der Spielfassung
Haar, Silber, Schuppen, Birkenholz und Schaft haben eigene Töne, Glanz und dunklere Fugen (../krieger/skripte/toene.py), Form und Bewegungen unverändert. Einzelheiten: ../soldaten-stand-20-toene/LIESMICH.md

- Neuester Stand (24.12., nach der Gemini-Kritik): ../soldaten-stand-29-kritik/ , dort auch die Skripte
