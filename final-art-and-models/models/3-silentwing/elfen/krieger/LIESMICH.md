# Silentwing-Krieger (EL_BarkGuard)
Vorlage: bilder/v5/elfen/blaetter/ergebnis/silentwing-a-1-krieger.png, Kopf silentwing-a-koepfe.png.
- voll/EL_BarkGuard-voll.glb: 1.082.408 Dreiecke, Texturen 4096, für Porträt und Auftritt
- spiel/EL_BarkGuard.glb + .json: 91.397 / 46.000 / 20.000 / 8.000 Dreiecke und 3.000 nur für Schatten, jede Stufe mit fehlerMm, Texturen 2048; direkt nach game/assets/units/
- Zeile im Importer (skripte/import_figs.py, dazu skripte/kit-glb.py als kit/glb.py): BarkGuard=dict(height=2.02, lods=(46000, 20000, 8000, 3000), farbe=False, speed=.9, run=3.65)
- Farbe: Paulo wählte am 24.12. helles Silber und helles Haar für alle Silentwing-Soldaten; "dunkel" als Argument von krieger.py baut die andere Fassung
- Hände: skripte/hand.py beugt eine freie Handform (WebXR generic-hand, MIT, Lizenz in skripte/daten/) um einen Schaft; griff(neig, radius) liefert Punkte, Flächen, Farbstufe, Handgelenk
- Skelett: 37 Knochen, die ersten 24 in der festen Reihenfolge; Bewegungen idle, walk, run, attack (Stoß), attack2 (Hieb), cast, death, ready
- Teamfarbe: grünes Tuch (Alpha der Farbtextur), Stickerei bleibt silbern
## Bauen
skripte/los.sh baut das volle Modell und legt es neben das Blatt (etwa 40 s), skripte/spiel.sh baut die Spielstufen und fotografiert sie im Spiel (etwa 2 min). Pfade in den Skripten anpassen.
krieger.py: Teile als Gitter nach den Bildpunkten des Blatts. blatt.py: Farbe aus Vorder-, Seiten- und Rückansicht, Relief und Normalen aus der Malerei.
## Bekannte Schwächen
Wo das Blatt nichts zeigt (Innenseite der Arme und Beine, unter den Schultern), ist die Farbe geschätzt. Leistung auf einer echten Grafikkarte nicht gemessen.

## Nachtrag 24.12.: Töne der Spielfassung
Haar, Silber, Schuppen, Birkenholz und Schaft haben eigene Töne, Glanz und dunklere Fugen (../krieger/skripte/toene.py), Form und Bewegungen unverändert. Einzelheiten: ../soldaten-stand-20-toene/LIESMICH.md
