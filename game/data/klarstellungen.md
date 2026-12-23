# Klarstellungen zu den Regeln v0.3
**Stand:** 23.12.2026, 20:30 Uhr. Gilt zusammen mit regeln-neu.md für Unreal und Browser. Abgeglichen mit unreal-annahmen.md: Was im Spielkern läuft und gemessen ist, wird hier zur Regel. Die Browser-Version ist noch nicht abgeglichen.

## A. Vier Entscheidungen (hier ändert sich etwas)
**1. Zuwachs für vier Fähigkeiten, die bisher nichts gewannen.** Startwerte, bitte vor der Übernahme messen: Bis dahin bleiben die vier Zeilen in abilities.csv unverändert. Danach steht dort Amount1 / AmountPerLevel: Sammelruf 10 / 2, Kriegsschrei 15 / 2, Heilige Zuflucht 4 / 0,5, Trugbild 30 / 5 (Schaden in Prozent, zwei Doppelgänger fest).

| Fähigkeit | Stufe 1 | je weiterer Stufe | höchste Stufe |
| --- | --- | --- | --- |
| Sammelruf | +20 % Tempo, +10 % Schaden, 6 s | +2 % Schaden | +20 % Tempo, +18 % Schaden |
| Kriegsschrei | Verbündete +15 %, Gegner -10 % Schaden, 6 s | +2 % und -2 % | +23 % und -18 % |
| Heilige Zuflucht | 4 s unverwundbar | +0,5 s | 5 s |
| Trugbild | 2 Doppelgänger mit 30 % Schaden, 10 s | +5 % Schaden | 50 % Schaden |

**2. Breite von Linien.** `Radius` heißt künftig bei allen Linien: halbe Breite, also der Abstand nach jeder Seite. Die heutigen Maße im Spiel bleiben: Falkensturm 6 m breit (Radius 3), Erdspalter 3 m breit (Radius 1,5). In abilities.csv steht Erdspalter seit 20:35 Uhr auf 1,5 (vorher 3). Wer den Radius bei Linien bisher halbiert hat, muss das ausbauen.

**3. Ausweichen und Kasernen.** Elfensoldaten dürfen Schüssen des Kasernenturms ausweichen, so steht es auch in regeln-neu.md. Eine zerstörte Kaserne gibt keine Erfahrung, nur die 600 Gold für das Team. Wer eine Kaserne fällt, liegt ohnehin vorn.

**4. Brücke.** „Alle 180 s“ heißt von Drehbeginn zu Drehbeginn: 3:00, 6:00, 9:00 und so weiter. So können sich Spieler die Zeiten merken. Die Ruhezeit dazwischen ist damit 172 s statt 180 s, die Warnung kommt 10 s vorher.

**Zusätzlich, Ahnengeist:** Läuft die Zeit eines weiterkämpfenden Soldaten ab, bekommt das Team Gold und Erfahrung, das ihn gefällt hat. Heute bekommt es niemand. Damit würde Urmok den Gegnern nebenbei Einkommen wegnehmen.

## B. Vom Spielkern übernommen (keine Änderung)
**Stufen:** Q, W und E bis Stufe 5, ab Heldenstufe 1, 3, 5, 7, 9. R bis Stufe 3, ab Heldenstufe 6, 12, 18. Ein Punkt zu Beginn und einer je Aufstieg, zusammen 18.

**Schadensarten:** Normale Angriffe aller Helden Normal, alle Fähigkeiten Magic, Kasernenturm Pierce. Dornen: Art des Angreifers, Anteil vom Schaden vor Abzug der Rüstung.

**Helden:** Grundrüstung 0. Erholung 4 Leben pro Sekunde, nahe der eigenen Kaserne (16 m) 5 % pro Sekunde. Mana 2 + 1,2 % pro Sekunde, an der Kaserne zusätzlich 5 %. Normaler Angriff +8 % des Startwerts je Heldenstufe.

**Erfahrung:** Ein Soldat gibt 45 % des XP-Werts aus units.csv, voll für jeden lebenden Helden des Siegerteams im Umkreis von 25 m. Ein Held gibt 60 + 10 x Stufe, voll für das ganze Siegerteam. Geteilt wird nie. `xpForLevel` ist die Gesamtmenge für den Aufstieg von L auf L+1.

**Feste Werte der Fähigkeiten:** Es gilt Abschnitt e) in unreal-annahmen.md.

**Schlucht:** Sprünge fliegen hinüber und enden auf festem Boden. Weggestoßene stoppen am Rand. Kettenwurf zieht hinüber. Niemand fällt.

**Brücke:** Start in Stellung A, Arme zu den vier Ecken.

## C. Einzelfragen
- **Wiederkehr:** Grabwächter 18 % + 5 % je gekaufter Stufe. Alle anderen untoten Soldaten 5 % je gekaufter Stufe, vorher nichts.
- **Rüstung kaufen** erhöht das Leben neuer Soldaten, nicht den Rüstungswert. In der Oberfläche „Leben“ anzeigen.
- **Mottenmal** wirkt nur auf Helden.
- **Stufe 5:** Die normale Welle besteht aus einem Grundsoldaten und einem Soldaten der Stufe 4. Die Belagerungseinheit kommt alle 48 s zusätzlich.
- **Kasernen:** drei Aussehen für sechs Stufen. Klein für 0 und 1, mittel für 2 und 3, groß für 4 und 5.
- **Gleichzeitiges Ausscheiden:** Es gewinnt das Team mit mehr Kills, danach das mit mehr verdientem Gold.
- **Stapeln:** Das betrifft nur Verstärkungen und Schwächungen: Von derselben Art zählt die stärkere. Sammelruf und Kriegsschrei teilen sich einen Schadensbonus, auch dort zählt nur der stärkere; das Tempo von Sammelruf wirkt trotzdem. Schadenszauber wirken immer alle, auch zwei gleiche.
- **WaveCount** in units.csv wird nicht benutzt. Die Welle steht in match.json.
