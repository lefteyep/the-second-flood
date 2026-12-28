# Dünenfang: Bewegungen für Hyäne, Wolf und Bär

24 Bewegungen je Tier, rund 45 Sekunden, 30 Bilder je Sekunde, auf den 35 Knochen aus modelle/duenenfang/PLAN-3D.md. Alles selbst berechnet, keine fremde Quelle. Film auf der Testpuppe: bilder/dunefang-moves.mp4. Die Puppe ist nur ein Werkzeug, kein Entwurf.

| Name | was | Hinweis |
|---|---|---|
| walk, trot | Schritt, Trab | das Spiel wählt walk-Varianten zufällig, darum heißt der Trab nicht walk2; das Spiel nutzt ihn noch nicht |
| run, run2 | Galopp (Bär: schwerer Lauf) | Tempo steht als `speed` in der .json |
| idle, idle2, idle3 | stehen, Fährte riechen, Fell schütteln | |
| ready, ready2, ready3 | Kampfhaltung, lauern, schnappen | |
| attack | Biss und Reißen | |
| attack2 | Rammen mit dem Knochenkragen; Bär: Prankenhieb im Aufrichten | |
| attack3 | Biss nach unten und Wegziehen | |
| attack4 | Sprung; Bär: aufrichten und niederkrachen | |
| cast, victory, victory2 | kurzes Heulen, langes Heulen, Fressen | |
| hit1, hit2, hithard, block1, block2 | Treffer, schwerer Treffer, Wegducken | |
| death, death2 | fällt auf die Seite; bricht im Lauf zusammen | `land` = Aufprall |

## Neue Maße
Alle Maße stehen nur in skripte/masse.py. Dort ändern, dann `python3 beast.py` (alle) oder `python3 beast.py hyena`. Die Ausgabe meldet je Bewegung, ob ein Bein zu kurz ist und wie tief etwas im Boden steckt. Pfade in den .sh/.mjs zeigen auf /root/anim/tier. motion.py liegt hier im selben Ordner.

## In eine fertige Figur setzen
`BANK=<hier>/skripte/out/hyena.json node skripte/einbau.mjs <Quellordner> <Figur.glb> <Ziel.glb>`; height und muzzle einmal in die .json eintragen.

## Geprüft auf der Testpuppe
- Kein Bein zu kurz (höchstens 0,2 cm am Boden, 0,5 cm in der Luft); in Schritt, Trab, Galopp und Kampf stehen Pfoten bei Hyäne und Wolf höchstens 2 cm im Boden.
- Beim Bären sind die Pfoten der Puppe 3 cm dicker als die Fußhöhe im Skelett (toesF/toesH). Beim echten Körper muss die Sohle auf Höhe 0 liegen.
- Tote liegen bis 13 cm tief mit Schulterstacheln oder Oberarm im Boden, damit der Rumpf aufliegt.
- Noch nicht im Spiel getestet, weil es keine Körper gibt.
