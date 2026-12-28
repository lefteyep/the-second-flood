# Regelung der Auflösung, Stand 5b: ruhiger Start

**Einbau:** nur `game/js/render/regler.js` ersetzen. Erst nach der Messung von 0.6.1 mit Stand 5, kein Eilfall.

**Einziger Unterschied zu Stand 5:** Nach dem Start, einer neuen Partie oder einer Größenänderung gibt es 12 Sekunden lang keinen Versuch nach oben.
Bei 4K auf "Hoch" beginnt das Spiel schon jetzt auf 0,76. Stand 5 konnte aber nach etwa 5 Sekunden steigen, während noch Dinge nachladen. Beim ersten Aufstieg über 0,84 werden außerdem einmal alle Bildpuffer neu angelegt.
Senken bei verspäteten Bildern geht auch in dieser Zeit.

Ob die 18 späten Bilder der ersten 10 Sekunden daher kommen, ist nicht bewiesen. Kommen sie auch mit 5b, liegt es am Laden und nicht an der Auflösung.

**Geprüft (nachgestellt):** `node regler.test.mjs`, alle Fälle in Ordnung. Von drei weiteren Zufallsfolgen lag eine im Fall "10 s Großkampf, +40 %" mit 1,66 % knapp über der Testgrenze von 1,5 % (Stand 5: bis 1,48 %).
Im Spiel ohne echte Karte: Start 0,76, Untergrenze 0,66.
