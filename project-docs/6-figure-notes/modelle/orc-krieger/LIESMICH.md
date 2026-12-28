# Orc-Krieger, Fassung 0.8 (24.12.2026)
- `spiel/OR_Warrior.glb` + `.json`: 91.932 / 45.853 / 19.880 / 7.976 Dreiecke + 2.999 nur für den Schatten, `fehlerMm` 0 / 7,1 / 12,2 / 20,6 / 1000, 31 Bewegungen, 10,4 MB. `spiel/leicht/`: ohne die oberste Stufe. Gleiche Dateinamen, reiner Dateitausch.
- Zurück auf 0.7: `spiel/alt/version-0.7/` (auch `leicht/`).
- Voll: `stufen/OR_Warrior_voll_0.8_4096.glb`, 369.644 Dreiecke; Texturen in `texturen-4096/` (0.7 in `texturen-4096/alt/`).
- Neu: Kopf nach bilder/v3/koepfe-orc-krieger.png, Amboss mit Eisenbändern und Ketten, Schulterplatten, Teamfarbe auf dem Schild, flaches gerissenes Tuch mit gewebten Bändern über der linken Schulter (weicht vom Blatt ab), neue Posen.
- Geprüft in quellstand-13: 67 Krieger, keine Fehler. Nicht gemessen: Bildrate auf Paulos PC.
- Bilder: `bilder/0.8/`. Skripte: `skripte/neu/` (neukopf3 Kopf, ruestung Eisen und Schild, umhang2 Tuch, game_orc Ausgabe, probe.sh Stufen und Bewegungen).

---
Ältere Fassung 0.7:
# Orc-Krieger (von Hand gebaut, Blender in der Cloud, von ChatGPT übermalt)
Stand 24.12.2026, dritte Fassung: neuer bemalter Kopf, dunkler Amboss mit Horn, dunklere Mähne, Axt auch in der fernsten Stufe. Kein radähnliches Zeichen, kein Helm.
Vorlage: bilder/v3/orcs-krieger-v4-modellblatt.png, Kampfhaltung: orcs-krieger-v4-kampfhaltung.png.
- `spiel/OR_Warrior.glb` + `.json`: feiner Satz, 92.294 / 45.972 / 19.988 / 7.992 Dreiecke, 9,1 MB. `spiel/leicht/` mit gleichen Dateinamen: ohne die oberste Stufe, 6,1 MB. 31 Bewegungen, Texturen 2048 WebP. Welcher ins Spiel kommt, entscheidet die Messung auf Paulos PC.
- Jede Stufe trägt `fehlerMm` (0 / 5,5 / 11 / 19,9), dazu eine letzte Form mit 2.996 Dreiecken nur für den Schatten (`fehlerMm` 1000, `nurSchatten`).
- `spiel/schattenstufe-9.patch`: auf browser/quellstand-9-zwischen, crowd.js nimmt diese Form für den Schatten (nicht in der Einstellung Ultra). Ohne den Patch laufen beide Sätze auch. `spiel/alt/schattenstufe-quellstand-8.patch`: ältere Fassung.
- `spiel/orc-krieger.patch`: Schalter `?orc=alt` in crowd.js und helleres Gelb in materials.js. In quellstand-9-zwischen schon enthalten. `spiel/alt/OR_Warrior_alt.*`: bisheriger Krieger, gehört daneben in game/assets/units/.
- `stufen/OR_Warrior_stufen_8.glb`: 92.294 / 61.779 / 46.140 / 29.159 / 19.882 / 12.816 / 8.342 / 2.785. `OR_Warrior_voll_360k_4096.glb`: 360.836 Dreiecke, Texturen 4096, verlustfrei auch in `texturen-4096/`.
- KTX2 entfällt, das Spiel packt beim Laden selbst (leistung/texturen/LIESMICH.md).
- `bilder/`: Fotos aus der privaten Spielkopie, `orc-krieger-im-spiel-3.jpg` ist die neue Übersicht, -2 und ohne Zahl sind ältere Fassungen.
- `teile-fein.tar.gz`: geformte Teile, eingefrorener Stand der Bemalung.
- Nicht gemessen: Bildrate mit vielen neuen Orcs auf Paulos PC.
## Ablauf
`orc.py` formt (1 px = 3,1 mm, V=1.1, Umhang V=1.45) -> `flat_orc.py`/`flat_orc2.py` vier Blätter -> malen lassen -> `malt.py` (maler.py) legt die Farbe zurück -> `game_orc.py` Netz, Texturen, 30 Gelenke, Stufen -> `feinschliff.py` (läuft in game_orc.py mit) stimmt Haut, Hauer, Eisen, Amboss und Umhang ab -> `orcglb.py` GLB -> `runde.sh` Bewegungen, private Spielkopie, Fotos.
- `werfer.py`: Axtwerfer (zweiter Entwurf), eigenes Gesicht, Eisengabel, Wurfäxte. Bilder in modelle/orc-axtwerfer/.

- `kopfhoch.py bank/orc.json 32 .10 .05`: Kopie der Bewegungsdaten mit angehobenem Kopf; `einbau.sh` baut sie ein (ORCBANK setzt den Pfad). Neue Bewegungen immer erst hier durchschicken.
- `orcpose.html` / `orcpose.mjs`: beliebige Bewegung zu beliebiger Zeit von allen Seiten.

- `haarton.py`: nach dem Export, dunkelt Mähne und Fell in den Texturen und beruhigt die hellen Flecken an Brauen und Ohren.
- `orcglb.py`: Stufe 7 lässt nur kleine Teile weg (die Axt fehlte vorher), Stufe 8 baut mit `schatten.mjs` die Schattenform.
- `runde2.sh`: GLB, Bewegungen, private Spielkopie, Fotos für einen Satz.
- `stufen.mjs` / `setbau.sh`: bauen alle leichteren Stufen direkt aus der feinsten (meshoptimizer, Permissive). Bei 8.000 Dreiecken liegt die Form im Mittel 7 mm neben der feinsten Stufe, mit der alten Vereinfachung waren es 26 mm. Die Dateien in `stufen/` haben noch die alten Stufen.

## 0.9 (2026-12-24, 23:40 UTC), nach der Kritik von Gemini
- Neue Spieldateien: `spiel-0.9/` (fein) und `spiel-0.9/leicht/`, gleiche Namen, gleiche Bewegungen. Die 0.8-Dateien in `spiel/` sind unverändert der Rückweg.
- Neu: Haare als schwere, nach hinten fallende Strähnen (maehne.py); Krieger kürzerer Bart, breite stumpfe Zähne; Berserker ein Hauer, offenes Maul, tiefer zerrissenes Tuch; Axtwerfer zerrissener Umhang mit langen Spitzen, matte Olivhaut, dunkles Eisen.
- Geprüft in quellstand-29 mit Licht- und Rand-Patch: vier Farben vorn und hinten, Kampf, 5 Minuten Partie, 0 Fehler. Bildzeit auf dem PC nicht gemessen.
- Bilder: `bilder/0.9/`. Skripte aller drei: `modelle/orc-berserker/skripte/0.9/`.
