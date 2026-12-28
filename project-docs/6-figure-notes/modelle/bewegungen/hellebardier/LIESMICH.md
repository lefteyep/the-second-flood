# Hellebardier der Menschen: Bewegungen (24.12.2026)

`hellebardier.json/.bin`: 31 Clips, 1896 Bilder, 30 je Sekunde, 24 Gelenke des Fußsoldaten in seiner Ruhehaltung. Einbau wie beim Fußsoldaten (fusssoldat/skripte/write.mjs). Oberarme sind entdreht.
Nur auf einem Prüfkörper angesehen (`pruefkoerper.glb`, Bilder `hellebardier.jpg`, `schlaege.jpg`), noch nicht auf dem fertigen Körper und nicht im laufenden Spiel.

Clips: idle (steht, Schaft neben ihm am Boden), idle2 (beide Hände am Schaft, schaut die Reihe entlang), idle3 (prüft die Schneide), ready, ready2, ready3 (Spitze auf den Gegner), walk (Hellebarde über der Schulter), walk2 (Vorrücken in Bereitschaft), run (quer vor dem Körper), run2 (Sturm mit Spitze voraus), attack (langer Stich), attack2 (Hieb von oben), attack3 (weiter Schnitt von rechts nach links), attack4 (Schnitt zurück nach rechts), attack5 (Stich nach oben, gegen Reiter), attack6 (Stoß mit dem Schaftfuß, dann schräger Hieb), hit1, hit2, hithard, block1, block2, death, death2, death3, victory, victory2, awe, panic, brace, swept, swept2.
Laufgeschwindigkeit der Clips: walk 1,4, walk2 1,35, run und run2 4,4, panic 5,6 m/s. `hit` steht in der JSON.

## Was der Körper braucht (Ruhehaltung, Meter, Z oben, Blick +X)
- Schaftlinie: durch itemR (-0,035 / -0,487 / 1,000), Richtung zur Klinge (0,619 / -0,200 / -0,759). Fuß 0,80 dahinter, Axtblatt 1,00 bis 1,12 davor, Spitze 1,35.
- **Schneide der Axt** zeigt nach (-0,447 / 0,705 / -0,550), der Haken entgegengesetzt. Zeigt sie im Modell andersherum, Klinge um 180 Grad um den Schaft drehen, sonst schlägt er mit dem Haken.
- **Die Hellebarde gehört ganz an itemR, die rechte Hand ganz an handR.** Der Schaft gleitet und dreht sich in der Faust (beim Stehen fasst er 0,41 m höher). Nichts von der Hand darf an itemR hängen. Der Schaft muss auf ganzer Länge rund und gleich dick sein.
- Linke Faust geschlossen um die gespiegelte Linie: durch itemL (-0,035 / 0,487 / 1,000), Richtung (0,619 / 0,200 / -0,759), Daumen zu dieser Richtung hin. Sie liegt dann in den Clips auf der Mitte des Schafts (nachgemessen: unter 1 cm).
- Langer Rock: skirtF und skirtB tragen die Bahnen; die Seiten am besten zum Teil an thighL und thighR, sonst stoßen die Knie beim Laufen vorn durch.

Geprüft: Schleifen haben gleiches erstes und letztes Bild; bei jedem Hieb führt die Schneide; nichts sinkt in den Boden (außer swept, im Wasser); kein Gelenk dreht mehr als 55 Grad in einem Bild.
Neu rechnen: `FIG=halb python3 halb.py` (skripte/), danach werkzeug/untwist.py; prüfen mit chkhalb.py.

Später am 24.12.2026: `death3` (Sturz auf die linke Seite) geändert, die Beine liegen gestreckter, damit das Knie nicht mehr durch den Rock kommt. Bild am fertigen Körper: `../runenwache/seitensturz.jpg`, obere Reihe.
