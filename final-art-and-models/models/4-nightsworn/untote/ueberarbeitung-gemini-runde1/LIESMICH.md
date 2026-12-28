# Nightsworn nach der Gemini-Kritik, Runde 1 (24. Dezember, 23:30 UTC)
Vier Figuren: Crypt Colossus, Rib Archer, Grave Guard, Grave Ghoul. Bild: vorher-nachher.jpg (Spielkamera nah, gleiches Licht).
Paulo am 24. Dezember, 23:29 UTC, im Projektchat: "all good , just finish it and let me play". Die Dateien gehen so ins Spiel. alt/ ist der Stand von 0.8.4 zum Zurueckgehen.
- neu/: Kampfdateien (.glb und .json gehoeren zusammen), Bewegungen eingebaut. voll/: volle Modelle dazu, 348.341 bis 375.421 Dreiecke. alt/: bisherige Kampfdateien.
- bewegungen/: aufgerichtete Fassungen von Colossus, Guard, Ghoul (skripte/aufrichten.py, rechnet die fertige Datei um). Rib Archer unveraendert.
- skripte/: geaenderte Bauskripte. bemalt_grab.py ist neu (Guard und Ghoul).
Neuer Bau: spiel.py, bemalen.py, NEU=1 bemalt_<...>.py, tuchrein.py (BLASS=230 beim Colossus), dann web.sh mit BEW=<Bewegungsordner>.
Guard: bemalen.py mit VERSATZ1=.030,.030,0 (Schild sitzt 4 cm naeher am Arm als auf den gemalten Blaettern) und OHNE=schaedel,kiefer,kerzenwachs,hals,tuchzipfel.
Vergleichsbild Colossus: paulo.py mit SPALTEN=13-490,494-812,818-1290.
Bewusst nicht uebernommen: Schaedel des Colossus nach vorn, groessere Steinboegen, helle Augenpunkte. Paulo wollte es am 24. Dezember andersherum.
Geprueft: Quellstand 0.8.3b in der Cloud, Stand, Ruhebewegung und Schlaege im Bild; der Tod ist ab Bild 9 zahlengleich mit vorher. Nicht geprueft: Windows.
