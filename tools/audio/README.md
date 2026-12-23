# Ton bauen
`sh fetch_samples.sh` (CC0-Aufnahmen nach .cache) · `python sfx.py [Namensanfang ...]` (Geräusche, manifest.json) · `python music.py [menu battle final victory defeat]` (Musik)
Prüfen: `python analyse.py sfx|music [Namen]`, `python clash.py` (Noten), `node probe.mjs 150 20 name` (echte Mischung im Browser). Anhören: `game/dev/audio.html`.
Neuer Held: Funktion mit `@snd('HE_Name_Q_cast')` / `_hit` in sfx.py ergänzen. Fehlt sie, wählt `js/audio/sounds.js` einen passenden Klang nach Text der Fähigkeit.
