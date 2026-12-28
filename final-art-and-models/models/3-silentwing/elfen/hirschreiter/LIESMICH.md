# Silentwing-Hirschreiter (EL_StagRider)
Vorlage: bilder/v5/elfen/blaetter/ergebnis/ Blatt 6 (Hirschreiter) und Kopfblatt silentwing-a-koepfe-4.png. Blatt ohne gemalte Zügel: ../krieger/skripte/daten/hirsch/6-sauber.png
- voll/EL_StagRider-voll.glb: 2.319.068 Dreiecke, Texturen 4096, alle 8 Bewegungen, für Porträt und Auftritt
- spiel/EL_StagRider.glb + .json: 117.174 / 45.383 / 19.774 / 7.734 Dreiecke und 2.866 nur für Schatten, jede Stufe mit fehlerMm; direkt nach game/assets/units/
- Zeile im Importer: StagRider=dict(height=3.14, lods=(46000, 20000, 8000, 3000), farbe=False, speed=1.45, run=6.2). Höhe bis zur Lanzenspitze.
- Skelett: 44 Knochen, Hirsch und Reiter in einem Netz, höchstens 3 Knochen je Punkt
- Bewegungen: idle, walk (1,45 m/s), run (Galopp, 6,2 m/s), attack (Lanzenstoß), attack2 (Geweihstoß), ready, death (Sturz auf die rechte Seite mit Reiter). cast (Aufbäumen) steckt nur im vollen Modell, weil der Importer cast nur bei Helden übernimmt.
## Beim Einbau beachten
- Der Trefferruck im Figurenshader dreht alles über 36 % der Höhe, beim Hirsch also den ganzen Rumpf: für Reittiere abschalten.
- Der Regel-Thread bleibt bei einem Kreis je Einheit (Regelpaket 17: Radius 1,16 m).
- Eine Bewegung namens "trot" spielt das Spiel nie, darum nur walk und run.
## Skripte (../krieger/skripte/)
hirsch.py (Form; "grob" = Spielfassung, dort sind Fell, Geweih und Birkenplatten dunkler, sonst brennen sie in der Sonne weiß aus), reitbewegung.py, masse_h.py, tierbew.py, Motor in hirsch-motor/ (gehört nach ~/w/hir), bew.py (nur Bewegungen neu), hb.sh (Bau und Vergleich), spiel.sh hirsch StagRider nein, Bilder im Spiel mit hr1.json und hr2.json
## Bekannte Schwächen
Weniger Geweihenden als im Blatt, Haar glatter und heller, Schulterplatten etwas größer. Beim Sturz liegt der Umhang bis 10 cm im Boden. Leistung auf einer echten Grafikkarte nicht gemessen.

## Nachtrag 24.12.: Töne der Spielfassung
Haar, Silber, Schuppen, Birkenholz und Schaft haben eigene Töne, Glanz und dunklere Fugen (../krieger/skripte/toene.py), Form und Bewegungen unverändert. Einzelheiten: ../soldaten-stand-20-toene/LIESMICH.md
