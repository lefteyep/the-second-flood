# kerzen.patch (Stand 28, `patch -p1` im Hauptordner des Spiels)
Laesst das Leuchten von Selkas Kerzen und Augenhoehlen flackern: `uGlut` = (Zeit, Staerke) je Figur, Tabelle `FLACKERN` in crowd.js (HE_Mourner .55). Kein zusaetzliches Licht, kein zusaetzlicher Shader, andere Helden haben Staerke 0 und sehen gleich aus.
Ohne den Patch laeuft die neue Kampfdatei genauso, das Leuchten steht dann still. Bilder: skripte/selka-spiel.mjs (nur gezeichnete Schritte bewegen die Zeit).
Bewegungsdatei: bewegungen/untote/fertig/Mourner.* ist seit 24.12. mit skripte/arm_offen.py geoeffnet (Eintrag armOffen), der alte Stand liegt in selka-kopf/alt/vor-kerzen/bewegung/.
