# Heimatkarten: eine Karte je Volk (24.12.2026)
**Status: Entwurf. Vier Karten gezeigt, Antwort zu Maßstab und erster Karte steht aus; drei neue beim Maler.** Paulo hat Salztreppe und Gefrorene Flotte abgelehnt und "a concept based on the races/tribes, 1 map for each" bestellt, episch, gedacht wie von einem Creative Director (24.12.2026). Paulo rechnete mit vier Völkern: Menschen, Orcs, Elfen, Untote sind ausgearbeitet, die vier neuen nur Kurzideen, bis Paulo diese Völker bestätigt. Zahlen sind ungetestete Startwerte.

## Regeln für jede Karte
1. **Ein riesiges Ding.** Der Boden, auf dem gekämpft wird, ist selbst das Wunder.
2. **Ein großer Moment**, alle 4 Minuten, 12 s vorher angekündigt. Er greift in die Spielfläche hinein, denn die Spielkamera (50 Grad) sieht den Horizont nicht. Die Totale sieht man im Anflug zu Beginn und im Schlussbild.
3. **Es erzählt die Wunde des Volks** (welt/story.md).
4. **Kein Heimvorteil.** Der Moment trifft alle gleich, wer ihn liest, gewinnt daraus.
5. **Jede ertrinkt anders** (seltene große Flut, eigener Thread). Regel und Zeitpunkt der Flut bleiben überall gleich, nur das Bild ändert sich.
Unverändert: vier Ecken, bis zu drei Kasernen, Mitte mit Gold und Mana, ruhiger mittelheller Boden, Teamfarben frei. Die Sonnenuhr bleibt als neunte Karte.

| Karte | Das Ding | Der Moment | Flut |
| --- | --- | --- | --- |
| Steelcrown (Menschen): The Wings of Falkenmark | Falke aus Stahlfedern, groß wie ein Berg, Kampf auf dem Rücken | Schwingen öffnen sich, zwei Außenstraßen für 60 s, dann stellen sich die Federn auf | Welle bricht durch das Wolkenmeer, der Falke hebt ab |
| Greentusk (Orcs): The Anvil of Noon | Amboss groß wie eine Stadt über Schlacke | Hammer fällt, Schatten warnt; danach Sterneisen für das erste Team in der Mitte: glühende Waffen 30 s | Meer trifft Glut, Dampfwand |
| Silentwing (Elfen): The Sleepless Stag | weißer Hirsch, groß wie ein Berg, sein Geweih ist der Wald; Kampf auf dem Hof der Evening Court zu seinen Füßen (heller Stein, weißes Holz, Weidenblätter, unregelmäßiger Umriss) | er schließt die Augen, es wird 20 s Nacht: im Dunkeln unsichtbar, in den zwei Mondlichtkegeln 1,25-fache Reichweite gegen dich | er steht auf und trägt die letzten Bäume im Geweih durch das Wasser |
| Nightsworn (Untote): The Twelfth Bell | runder Deckel eines Riesengrabs an vier Ketten in einem Grabschacht; dahinter der Erste König, gekrönter Schädel und Rippen groß wie ein Dom, die Mitternachtsglocke hängt an der Stelle seines Herzens | zwölfter Schlag: sein Blick fällt auf das Feld, alle seit der letzten Glocke dort Gefallenen stehen wieder auf und kämpfen 30 s für das Team, das die Mitte hält | Särge schwimmen als Lichterflotte |
| Bronzehorn (Karawane): The Walking Mountain | Rücken eines Moschusochsen, groß wie ein Berg, Zeltstädte in den Ecken | er strauchelt, die Fläche kippt 10 s zu einer Ecke, alles rutscht bergab | er schwimmt, bis das Wasser über den Rücken geht |
| Tideshell (Meervolk): The Harbour of the Tide King | trockener Hafenring, das Meer steht draußen höher; uralte Riesenkrabbe mit einer Stadt auf dem Panzer | sie reißt ein Tor in die Mauer, ein Strom schießt 12 s von Ecke zu Ecke und nimmt Einheiten mit | der ganze Ring gibt nach |
| Dünenfang: The Howling Jaw | Unterkiefer eines berggroßen Wolfsschädels in goldener Wüste | der Schädel heult, Reißzähne schließen die Mitte 15 s zum Käfig | Wasser stürzt durch die Augenhöhlen |

**Neu, 24.12.2026 (Paulo):** nirgends Räder oder Zahnräder, kein Handzeichen (Handabdrücke). Die drei neuen Karten folgen Paulos ausgesuchten Bildern (bilder/v4/*/paulo-vorlagen), ohne deren Räder. Die Eidlosen entfallen, es sind sieben Völker. Auch die riesige Totenhand der Glockenkarte ist gestrichen (Paulo: nirgends Handzeichen); 4-untote-glocke.png gilt nicht mehr, Neubestellung in auftrag/4-untote-glocke-c/. Episch, mythisch und dunkel, nicht eklig.

**Elfen, 24.12.2026:** Paulo hat „Evening Court“ gewählt. Die Eulenkarte (3-elfen-eule.png, in alt/) entfällt, ihre Nachtregel bleibt und gilt für den Hirsch. Malauftrag: auftrag/3-elfen-hirsch/.

## Offen
- Paulo 24.12.2026: keine Motten, stattdessen eine Eule.
- Nacht und Unsichtbarkeit brauchen neue Spielregeln, Computergegner müssen jeden Moment verstehen. Erst als Regel im Browserspiel messen (../probe/patch.py und lab.mjs zeigen den Weg).
- Vorschlag erste Karte: Amboss. Ein bewegtes Großteil, einfache Regel, Orcs sind am weitesten beim Neuentwurf.
- Falkenschwingen: Wer am Ende noch auf der Straße steht, wird abgeworfen. Prüfen, ob das fair wirkt.

## Nachtregel der Elfenkarte (mit dem Regel-Thread abgestimmt, nichts gemessen)
- Alle 4 Minuten 20 s Nacht. Im Dunkeln nur aus 7 bis 8 m sichtbar und angreifbar, im Kegel mit 1,25-facher Reichweite. Flächenzauber treffen auch Ungesehene. Kegel liegen sich gegenüber und drehen eine halbe Runde, jede Ecke ist gleich lang hell.
- Im Spiel muss es außerhalb der Kegel deutlich dunkler sein als im Gemälde, sonst versteht man die Regel nicht (heller Rand an den Figuren bleibt).
- Sichtprüfung sees(team, t) in sim.js: acquire, nearestEnemy, towers, tryCast, 'attack'-Befehl und laufendes Ziel in think, Zurückschlagen, Klickbefehl. In ai.js: hero(), teamThink, homeStrength, strength, reachCost, 'attack'-Gruppenwahl; nachts gelten dort die Werte von kurz vorher.
- Grundlage: regeln/browser-patch/regeln.patch und drei-regeln.patch; der Flut-Thread ändert sim.js ebenfalls.
- Messen: Siege je Volk mit und ohne Nacht. Gefahr: Elfen leben von Schützen und könnten auf der eigenen Karte verlieren.

## Flut je Karte (Auskunft des Flut-Threads, 24.12.2026)
- Einstellbar über arena.flutstil, Felder in STIL in game/js/render/flut/glsl.js: Wellenhöhe, stehender Wasserstand, tiefe, trübe und Schaumfarbe, Himmel, Vögel, Trümmerfarben.
- Nicht gebaut: andere Richtung (Welle kommt immer von Norden) und von unten steigendes Wasser. Gebraucht würde das bei Menschen (durch die Wolken), Untoten (Schacht füllt sich) und Dünenfang (durch die Augenhöhlen). Erst anfragen, wenn die Karte gebaut wird.

Bauplan, Reihenfolge und Kosten je Moment: bauplan.md. Neue Fassung der Dünenfang-Karte (goldgelb, richtige Waffen) und des Hafenbodens (Perle statt Fächer): auftrag/7-duenenfang-kiefer-c, auftrag/6-meervolk-hafen-c.
