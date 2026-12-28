# Silentwing-Weberin (EL_ThornWeaver)
Vorlage: bilder/v5/elfen/blaetter/ergebnis/ Blatt 5 (Wirkerin) und Kopfblatt silentwing-a-koepfe-4.png (linke Hälfte).
- voll/EL_ThornWeaver-voll.glb: 1.086.232 Dreiecke, Texturen 4096, für Porträt und Auftritt
- spiel/EL_ThornWeaver.glb + .json: 106.762 / 46.000 / 20.000 / 8.000 Dreiecke und 3.000 nur für Schatten, jede Stufe mit fehlerMm; direkt nach game/assets/units/
- Zeile im Importer: ThornWeaver=dict(height=1.89, muzzle=[-.05, 1.59, 1.12], lods=(46000, 20000, 8000, 3000), farbe=False, speed=.80, run=3.54). Die Höhe zählt bis zur Stabspitze in Ruhe; der Körper ist so groß wie die Bogenschützin. muzzle ist der Kristall im Moment des Schusses (40 %).
- Skelett: 40 Knochen: 37 wie der Krieger, dazu aerL, aerR (hängende Ärmel) und bahnU (Schuppenbahn unter dem Knie)
- Angriff 1: Stab stößt nach vorn. Angriff 2: Schwung quer. Zauber: Stab hoch, freie Hand offen
- In der Spielfassung sind die Schulterplatten 20 bis 40 % dunkler (ton), weil sie sonst in der Sonne weiß werden; Kristall leuchtet
- Skripte: ../krieger/skripte/ (weberin.py nutzt krieger.py; spiel.sh weberin ThornWeaver wb.json; w.sh macht Vergleich und Kopfbild; pose_w.sh die Bewegungen)
## Bekannte Schwächen
Die Falten unten am Mantel sind flacher als im Blatt. Der Schlitz hinten ist zusätzlich, damit sie laufen kann. Leistung auf einer echten Grafikkarte nicht gemessen.

## Nachtrag 24.12.: Töne der Spielfassung
Haar, Silber, Schuppen, Birkenholz und Schaft haben eigene Töne, Glanz und dunklere Fugen (../krieger/skripte/toene.py), Form und Bewegungen unverändert. Einzelheiten: ../soldaten-stand-20-toene/LIESMICH.md

- Neuester Stand (24.12., nach der Gemini-Kritik): ../soldaten-stand-29-kritik/ , dort auch die Skripte
