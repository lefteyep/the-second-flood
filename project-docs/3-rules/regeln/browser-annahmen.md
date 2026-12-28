# Browser-Fassung: bewusste Abweichungen

Alles, was hier nicht steht, folgt den CSV-Dateien, `regeln-neu.md`, `klarstellungen.md` und, wo diese offen sind, `unreal-annahmen.md`. Werte stehen in `game/data/browser_tuning.json`, Vorgaben in `game/js/sim/sim.js`.

## Tempo und Spielende
- Kasernenleben 3800 bis 7300 je Stufe, mal 1 / 0,8 / 0,65 bei 1 / 2 / 3 je Team. Heilung 2 je Sekunde, keine Rüstung.
- Turm: 42 Schaden, zwei Ziele.
- Soldaten je Welle 4 / 3 / 2 bei 1 / 2 / 3 je Team. Drei Soldaten stehen zu Beginn, die erste Welle kommt nach 0,5 s.
- Belagerungsgerät alle 36 s; es lässt sich nicht wegstoßen.
- Endphase ab 14:00 (+35 % je Minute). Ab 18:00 brennen alle Kasernen (6 je Sekunde, jede Minute 6 mehr), außer beim Team, das die Mitte hält.
- Die Brücke beginnt genau um 3:00, 6:00, 9:00 zu drehen. Im Unreal-Kern liegen 188 s dazwischen.

## Gold
- Grundeinkommen 1,5 je Sekunde, Kopfgeld mal 1,15, gefallene Kaserne 900 für das Team.
- Zusätzlich Gold für Serien, beendete Serien und Beihilfe.
- Waffen und Rüstung verteuern sich je Stufe um 28 % und wirken je Stufe leicht stärker (Zuschlag 0,002 mal Stufe im Quadrat).
- Alle sechs Heldengegenstände: Bonus 50 % / 20 % / 0 bei 1 / 2 / 3 je Team.

## Helden
- Der Held wird zu Beginn von selbst gekauft. Ein toter Held lässt sich gegen Gold sofort zurückholen.
- Fähigkeiten werden von selbst gelernt, Reihenfolge Q, W, E. Stufenaufstieg heilt 15 %.
- Heilige Zuflucht ist eine Fläche: Schutz nur, solange der Soldat darin steht.
- Heilung und Auren wirken in Teams schwächer (0,8 bei 2, 0,65 bei 3 je Team).
- Verstärkungen gelten als gleich, wenn sie dieselbe Art haben. Sammelruf und Kriegsschrei teilen sich den Schadensbonus. Verschiedene Arten wirken zusammen.

## Ausgleich
- Je Held ein Stärkewert, je Volk und Teamgröße ein Faktor auf Leben und Schaden der Soldaten (`heroes.*.Power`, `raceBySize`). Sie wurden aus Spielen Computer gegen Computer bestimmt, nicht mit Menschen.

## Unreal gilt
- Ahnengeist: Läuft er ab, bekommt niemand Gold oder Erfahrung.
