# Silentwing-Weidenwidder (EL_RootRam)
Vorlage: bilder/v5/elfen/blaetter/ergebnis/silentwing-a-7-weidenwidder.png
- voll/EL_RootRam-voll.glb: 1.525.528 Dreiecke, Texturen 4096, alle 7 Bewegungen
- spiel/EL_RootRam.glb + .json: 90.110 / 45.999 / 19.997 / 7.948 Dreiecke und 2.996 nur für Schatten, jede Stufe mit fehlerMm (stufen.mjs); direkt nach game/assets/units/
- Zeile im Importer: RootRam=dict(height=3.37, lods=(46000, 20000, 8000, 3000), farbe=False, speed=1.7, run=3.6, sec=dict(idle=4.0, attack=1.5, death=1.5))
- Maße: 3,37 m hoch, 4,7 m lang (Maul bis Schweif), Rumpf 1,5 m breit, Hörner 2,6 m. Kreis im Regelpaket 17: Radius 2,09 m (vorher 1,7), laut Regel-Thread 8 Partien ohne Stau.
- Skelett: 31 Knochen, höchstens 3 je Punkt; Bart, Decke und Schweif pendeln nach
- Bewegungen: idle, walk (1,7 m/s), run (Trab, 3,6 m/s), attack (steigt und stößt mit der Stirn zu, Treffer bei 0,4), attack2 (Hornhieb), ready, death (Sturz auf die rechte Seite, auf dem echten Netz abgesetzt)
- Trefferruck muss aus sein: RootRam steht schon in ../soldaten-stand-17/ruck-vierbeiner.patch
## Geprüft in einer Kopie von Stand 16
Einzelbilder nah und fern neben Hirschreiter, Ochsenreiter und Orc-Belagerungstier; eine ganze Partie, in der die Elfen von Anfang an auf Stufe 5 standen, damit die Widder mitkämpfen (bis zu 5 zugleich): zu Ende gespielt, keine Fehlermeldung aus dem Spiel. Leistung auf einer echten Grafikkarte nicht gemessen.
## Skripte (../krieger/skripte/)
widder.py (Form; "grob" = Spielfassung mit dunkleren Tönen, sonst brennt helles Holz in der Sonne weiß aus), widderbewegung.py, masse_h.py, wi.sh, posew.sh, nebw.sh (Vergleich), sw.sh (Spielfassung ganz), wi1 bis wi4.json (Bilder), partie3.mjs (Partie mit Widdern)
## Bekannte Schwächen
Beide Vorderbeine stehen in der Bauhaltung gleich, im Gemälde schreitet er. Die Blätter sind größer und gleichmäßiger als im Gemälde, der hintere Zipfel der Decke mit Borte fehlt (dort liegen Blätter), ein Flechtstrang am Hinterbein kann beim Gehen durch die Decke stoßen.

- Neuester Stand (24.12., nach der Gemini-Kritik): ../soldaten-stand-29-kritik/ , dort auch die Skripte
