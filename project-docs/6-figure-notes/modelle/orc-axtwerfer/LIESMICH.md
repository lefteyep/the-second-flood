# Orc-Axtwerfer, Fassung 0.8 (24.12.2026)
- `spiel/OR_AxeThrower.glb` + `.json`: 91.995 / 45.998 / 19.991 / 7.982 Dreiecke + 2.998 nur für den Schatten, `fehlerMm` 0 / 5,8 / 9,7 / 16,4 / 1000, 30 eigene Bewegungen, 9,6 MB. `spiel/leicht/`: ohne die oberste Stufe.
- Bewegungen: attack bis attack4 sind Würfe, bei `hit` (= `release`) startet die fliegende Axt an itemR; Nahschlag heißt `strike`. kopfhoch.py nicht anwenden.
- Voll: `stufen/OR_AxeThrower_voll_0.8_4096.glb`, 377.788 Dreiecke; Texturen in `texturen-4096/`.
- Neu: größere erhobene Axt, drei Ersatzäxte als Fächer, dunkler Saum, Armbinde in Teamfarbe, gebogener Lendenschurz.
- `spiel/fliegende-axt.json`: fliegende Axt aus seiner echten Handaxt, 1.490 Dreiecke, Farbe je Ecke (`skripte/neu/flugaxt.py`).
- Bilder: `bilder/0.8/`. Skripte: `skripte/neu/`. Nicht gemessen: Bildrate auf Paulos PC.

---
Ältere Fassung:
# Orc-Axtwerfer (von Hand gebaut, von ChatGPT übermalt), Stand 24.12.2026
- `roh/OR_AxeThrower_roh.glb`: 94.485 / 45.968 / 19.991 / 7.998 Dreiecke, Schattenform 2.998, `fehlerMm` auf jeder Stufe, Texturen 2048. `..._roh_leicht.glb`: ohne die oberste Stufe. Noch mit einfachen Platzhalter-Bewegungen aus dem Export (idle, walk, attack, attack2, cast, death, ready); eigene Bewegungen fehlen.
- `stufen/OR_AxeThrower_voll_4096.glb`: 367.014 Dreiecke, Texturen 4096, verlustfrei in `texturen-4096/`.
- Skelett: 30 Gelenke, gleiche Namen und Reihenfolge wie beim Orc-Krieger, aber andere Ruhehaltung; Gelenkpunkte in `skripte/game_werfer.py`. Die Bewegungsdaten des Kriegers passen deshalb nicht direkt.
- `bilder/orc-axtwerfer-im-spiel.jpg`: Fotos aus der privaten Spielkopie.
- Dateiname im Spiel: OR_AxeThrower.glb + .json. Noch nicht im Spiel.
- Nicht gemessen: Bildrate auf Paulos PC.

## 0.9 (2026-12-24, 23:40 UTC), nach der Kritik von Gemini
- Neue Spieldateien: `spiel-0.9/` (fein) und `spiel-0.9/leicht/`, gleiche Namen, gleiche Bewegungen. Die 0.8-Dateien in `spiel/` sind unverändert der Rückweg.
- Neu: Haare als schwere, nach hinten fallende Strähnen (maehne.py); Krieger kürzerer Bart, breite stumpfe Zähne; Berserker ein Hauer, offenes Maul, tiefer zerrissenes Tuch; Axtwerfer zerrissener Umhang mit langen Spitzen, matte Olivhaut, dunkles Eisen.
- Geprüft in quellstand-29 mit Licht- und Rand-Patch: vier Farben vorn und hinten, Kampf, 5 Minuten Partie, 0 Fehler. Bildzeit auf dem PC nicht gemessen.
- Bilder: `bilder/0.9/`. Skripte aller drei: `modelle/orc-berserker/skripte/0.9/`.
