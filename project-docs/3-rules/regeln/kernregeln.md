# Kernregeln (Grundlage; wo regeln-neu.md etwas anderes sagt, gilt regeln-neu.md)

**Stand v0.3:** Vier Völker (Menschen, Orcs, Elfen, Untote) und geänderte Werte stehen in regeln-neu.md. Wo die beiden Dateien sich widersprechen, gilt regeln-neu.md. Die alten Tabellen liegen in alt-v0.2/.
Arbeitstitel offen. Grundlage: Footmen Wars / Footmen Frenzy. Dieses Dokument ist die Quelle für den Unreal-Bau.

## Der Kern in fünf Sätzen
1. Vier Teams in den vier Ecken, bis zu drei Spieler pro Team. Computergegner füllen freie Plätze.
2. Jeder Spieler hat eine Kaserne, die von allein Soldaten schickt, und genau einen Helden.
3. Alle treffen sich in der Mitte. Kills bringen Gold und Erfahrung.
4. Gold geht in Kasernenstufen, Waffen, Rüstung, Volksfähigkeit oder Gegenstände für den Helden.
5. Wer alle Kasernen der anderen Teams zerstört, gewinnt.

## Vor dem Spiel
Volk wählen (Menschen, Orcs, Elfen oder Untote), Helden wählen, Karte und Teamgröße wählen. Teamfarbe und Volk sind getrennt: Farbe zeigt das Team, Form zeigt das Volk.

## Arena (Einheit: Meter)
- Quadrat 160 x 160. Kasernen in den Ecken, etwa 95 m Weg bis zur Mitte (rund 24 Sekunden Marsch).
- Mitte: Hügel mit Markt und Manaquelle. Eine Schlucht trennt ihn von den Ecken.
- Seitenstraßen verbinden benachbarte Ecken immer. So ist nie jemand eingesperrt.
- Drehbrücke: Kreuz mit vier Armen auf der Mittelinsel. Stellung A zeigt in die vier Ecken, Stellung B auf die vier Seitenstraßen. Sie dreht alle 180 s um 45 Grad, 10 s Vorwarnung, 8 s Drehung. Wer daraufsteht, fährt mit. Niemand fällt. Beide Stellungen sind für alle Teams gleich. Abschaltbar.

## Ablauf
- Start: 2000 Gold, Held kostet 1900 (wie im Original).
- Welle alle 8 s pro Kaserne: ein Grundsoldat plus ein Soldat der höchsten Stufe (Stufe 0: zwei Grundsoldaten).
- Obergrenze pro Spieler: 24 bei Dreierteams, 32 bei Zweierteams, 40 allein. Höchstens 288 Soldaten in der Arena.
- Kasernen sind die ersten 5 Minuten unverwundbar.
- Fällt die eigene Kaserne, bleibt der Held im Spiel. Das Team ist raus, wenn alle seine Kasernen gefallen sind.

## Steuerung
Klassisch wie Warcraft 3: Rahmen ziehen, Rechtsklick, A + Klick für Angriffsbewegung, Q W E R für Fähigkeiten, F2 alle Truppen.

- Belagerung: ab Stufe 5 kommt alle 48 s zusätzlich eine Belagerungseinheit.
- Ab Minute 20 heilen Kasernen nicht mehr, und Angriffe auf sie werden jede Minute 10 Prozent stärker. So endet jedes Spiel.
- Die Mitte gehört dem Team mit mindestens 55 Prozent der Truppen dort (mindestens 4). Das bringt jedem im Team 2,5 Gold pro Sekunde extra.

## Zuerst bauen (Reihenfolge)
1. Eine Arena, Menschen gegen Orcs, Stufen 0 bis 2, je ein Held (Yrsa, Gorrak), vier Teams mit Computerspielern.
2. Mitte, Kasernenausbau, Waffen und Rüstung, Sieg und Niederlage.
3. Drehbrücke, Stufen 3 bis 5, übrige Helden.

## Dateien (Längen in Metern, für Unreal x100)
units.csv, heroes.csv, abilities.csv, upgrades.csv, damage_table.csv, match.json
