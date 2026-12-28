# Silentwing: fünf Soldaten mit getrennten Tönen (24.12.2026)
Anlass: Spieltest von Stand 18, test/bilder/s18-elfen-weiss.jpg (Haar, Rüstung, Schild und Speer ein einziges Weiß).
- Einbau: alle EL_*.glb und .json nach game/assets/units/ kopieren. Kein Code nötig. Ersetzt die Dateien gleichen Namens in Stand 20.
- Geändert sind nur Farbe, Glanz, Metall und Fugentiefe in den Texturen. Netze, Stufen, Bewegungen und .json sind gleich geblieben.
- Töne: Haar blass und warm, matt mit dunklen Lücken; Silber kühl und glatt; Schulterplatten etwas wärmer; Schilde und Decken des Hirsches blasses Birkenholz; Schäfte, Bogen und Stab deutlich dunkleres Holz; Klingen hell
- Weidenwidder unverändert (../soldaten-stand-17/)
- Geprüft im Teststand 20: vorher-nachher.jpg (40 Soldaten, zwei Teamfarben), nah.jpg, weit.jpg. Keine ganze Partie und keine Bildrate gemessen, weil sich nur Texturen geändert haben.
- Werte ändern: ART in ../krieger/skripte/toene.py, dann ton_spiel.sh <Name>
