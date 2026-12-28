# Skripte

Python 3 mit numpy, scipy, Pillow, opencv-python. Für `gesicht/` zusätzlich mediapipe und Blender als `bpy`.

| Datei | Zweck | Läuft allein? |
| --- | --- | --- |
| `umriss.py` | Figuren in Spielgröße, schwarz und farbig, Überdeckung je Paar | ja, heute getestet |
| `uebermalen/messen.py` | hat das Bildmodell Teile verschoben? | ja, heute getestet |
| `uebermalen/auftrag-vorlage.txt` | wörtlicher Auftrag für das Übermalen | Materialliste anpassen |
| `uebermalen/flach.py`, `gemalt.py` | flache Ansichten rendern, Farbe zurücklegen | **nein**, hängen an unserem Figurenbaukasten. Als Rechenvorlage lesen. |
| `malspur.py` | Malspuren aus einem Bild zu nahtloser Fläche | ja, heute getestet. Stellen `F` für das eigene Bild setzen |
| `gesicht/` | Kopf nach Portrait, Reihenfolge in `../koepfe.md` | nach Anpassung. `lm.py` wurde für dieses Paket umgebaut und danach nicht erneut ausgeführt |
| `gesicht/geo.py`, `hl.py`, `skin.py`, `hair.py`, `eyes.py` | Feinform, Hilfen, Haut, Haar, Augen | als Vorlage, auf unsere Figur eingestellt |
| `licht/look.js` | Lichtwerte und Zauberlichter für three.js | als Baustein |
