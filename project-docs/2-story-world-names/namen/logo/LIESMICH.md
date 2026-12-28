# Logo The Second Flood (24.12.2026)
Nach game/assets/ui2/marke/ kopieren: die .webp- und icon-Dateien. Liste aller Stellen mit dem alten Namen: ../umbenennen.md

| Datei | Wofür |
| --- | --- |
| logo-gross.webp (1536x792, durchsichtig) | Startbild. .png daneben ist das Original ohne Verlust |
| logo-laden.webp (1000x516, durchsichtig) | Ladebild, 52rem breit über "Die Heere sammeln sich". Ist ein Volkswappen da, wird es zu voll: dann logo-klein.webp, etwa 9rem hoch |
| logo-klein.webp (860x238, durchsichtig) | Kopfzeilen und alles unter etwa 40rem Breite |
| icon-32.png, icon-192.png, icon-512.png | Browser-Tab und App-Symbol |
| zeichen.png (1024) | Sonnenuhr allein, durchsichtig |
| titel.jpg (1920x1080) | neues Startbild, ersetzt bilder/titel.jpg |

## Startbild: Logo nach oben
Unten über den Knöpfen verdeckt das Logo die Gesichter. Geprüft bei 1920x1080 mit dem Spiel-CSS:
`.titelblock h1 { position: fixed; left: 0; right: 0; top: 2.5rem; } .titelblock h1 img { width: 78rem; }`
Nicht geprüft: schmale Fenster, Handy, 4K (dort wird das Logo etwa auf das 1,02-fache gezogen).

Proben: probe-startbild.jpg, probe-ladebild.jpg, probe-klein-und-tab.png. Das sind nachgebaute Seiten mit dem Spiel-CSS, nicht das laufende Spiel.
Quellen und Freistell-Skript: quelle/ (Bilder mit ChatGPT gemalt, Schrift im kleinen Logo: Cinzel, Lizenz liegt bei). Das große Logo ist für dunkle und mittlere Hintergründe gemacht; auf fast weißem Grund sieht man dunkle Ränder an der Gischt.
