# Bauplan der sieben Heimatkarten (24.12.2026)
**Nichts gebaut, keine Zahl unten ist auf einer Grafikkarte gemessen.** Gebaut wird erst, wenn Paulo Maßstab und erste Karte bestätigt.

## Woher die Schätzung kommt
- Gemessen (RX 5700 XT, 3840x2160, innere Auflösung 0,76, Fassung 0.5): Zeichnen 12,4 ms ruhig, 14,5 ms mit drei großen Zaubern, davon Arena 6,0 ms. Grenze für 60 Bilder: 16,7 ms.
- Gezählt: jeder Bildpunkt der Arena wurde rund 3 mal undurchsichtig und 0,7 mal durchsichtig gerechnet, nach leistung/arena nur noch rund 1,3 mal. Was das an Zeit bringt, ist offen.
- Daraus gerechnet: eine bildfüllende volle Schicht höchstens etwa 1,6 ms. Eine einfache durchsichtige Schicht (Staub, Dunst) setze ich mit einem Viertel an, 0,4 ms. Das ist eine Annahme.
- **Folge:** Mit Zaubern bleiben rund 2 ms. Jeder große Moment bekommt höchstens **1 ms**. Während des Moments halbiert das Spiel andere Funken und Staub.

## Reihenfolge
| | Karte | Was schon da ist | Was neu ist | Moment bei 4K, geschätzt |
| --- | --- | --- | --- | --- |
| 1 | Amboss (Greentusk, Orcs) | Scheibe, vier Arme, Schlucht, Orc-Ecken, Glutrisse, Ketten | Boden aus Eisen, Schlacke statt Wasser, Hammer, Regel „raus aus dem Schatten“ | 0,3 bis 0,6 ms: Schatten wird im Boden gerechnet, Hammer verdeckt nur, teuer ist allein der Funkenstoß |
| 2 | Zwölfte Glocke (Nightsworn, Untote) | Scheibe als Deckel, Arme, Schlucht als Schacht, Ketten, Untoten-Ecken, Nebel | Wände mit gemalten Kerzen, wandernder Lichtkegel des Königsblicks, Regel für das Aufstehen der Gefallenen (Wiederkehr der Untoten als Vorlage), Schädel, Rippen und Glocke nur für Anflug und Schluss | 0,2 bis 0,4 ms geschätzt: ein Lichtkegel im Bodenstoff, Staub; dazu die zusätzlichen Soldaten (Obergrenze nötig) |
| 3 | Schlafloser Hirsch (Silentwing, Elfen) | Nachtregel wie geplant | offener Boden (Hof aus hellem Stein), neue Elfen-Ecken nach Evening Court, Hirsch nur für Anflug und Schluss, zwei Mondlichtkegel, Sichtregel | 0,2 bis 0,5 ms: Kegel als Rechnung im Boden und an den Figuren, keine echten Lichter mit Schatten |
| 4 | Heulender Kiefer (Dünenfang) | Quelle in der Mitte, Laufwege um Hindernisse | Wüste, Zähne, Schädel für den Anflug, Dünenfang-Ecken, Sperre im Wegraster | 0,4 bis 0,7 ms: zehn Zähne mit Schatten, viel Sand |
| 5 | Wandernder Berg (Karawane) | Rutschen ähnelt Schieben und Ziehen aus simulation/neue-voelker | Bohlenboden, Zeltstädte, Ochse für den Anflug, Rutschregel, Kamerakippung | 0,2 bis 0,5 ms: nur Kamera und Staub. Beim Kippen kommt mehr Ferne ins Bild, das prüfen |
| 6 | Hafen (Meervolk) | Wasser und Mitreißen aus flut/ als Vorlage, Flutmuster aus karten.js | Glasurboden, Mauerring, Krabbe, Strom über das Feld | 0,6 bis 1,0 ms: Strom auf etwa einem Viertel des Bildes plus Gischt, der teuerste Moment |
| 7 | Schwingen (Steelcrown, Menschen) | Menschen-Ecken, Wolken | zwei begehbare Außenstraßen, die auf- und zugehen, Stahlfederboden, Falke, Absturz | 0,4 bis 0,8 ms |

Warum so: 1 und 2 behalten den Grundriss der Sonnenuhr, also bleiben Wege, Computergegner und Balance fast gleich. 3 bis 6 brauchen einmal die offene Fläche ohne Schlucht (Karte wählbar, `walkable`, Wegraster und Mitte je Karte); die erste davon bezahlt den Umbau für alle. 5 und 6 warten auch auf die Figuren ihrer Völker. 7 zuletzt, weil als einzige zusätzliche Wege entstehen.

Auf 1 und 2 dreht die Brücke nicht. Der große Moment ersetzt sie.

## Für alle Karten
- Das riesige Ding ist im Spiel fast nie im Bild (Kamera 50 Grad). Es braucht nur ein Modell für Anflug und Schluss und die Teile, die ins Feld greifen (Hammer, Klaue, Zähne).
- Es darf die Sicht nicht versperren: Hammer und Zähne ab Kopfhöhe der Kamera ausblenden, Teile aus dem Feld gehören dem Spieler, nicht der Kulisse.
- Neue Bodenfläche ersetzt die alte, sie kommt nicht dazu. Grenze der Arena bleibt 6 ms, ruhig und im Moment höchstens 7 ms.
- Schatten: Hammer, Arm und Zähne gelten als bewegt, sonst entsteht der feste Schatten jedes Bild neu (dann 3,9 statt 1,8 Mio Dreiecke).
- Stoffe des Moments beim Laden einmal wirklich zeichnen, sonst stockt das Spiel beim ersten Mal.
- Computergegner lernen je Karte: raus aus dem Schatten, Gruppe teilen, nachts angreifen, nicht bergauf laufen, Strom meiden.

## Zu messen, bevor Paulo etwas fest bekommt
1. Karte 1 grau, ohne Malerei: Arena und Moment einzeln bei 4K, `view.arena.scale` mitlesen.
2. 42 Partien Computer gegen Computer mit und ohne Moment (Weg: ../probe/): Länge, erste Kaserne, Siege je Volk und Ecke.

## Vorgaben für den Bau
- Hafen: Mitte ohne Muschelfächer. Seine Rippen sehen aus wie ein halbes Rad. Stattdessen eine große Perle in Wellen aus Perlmutt.
- Dünenfang: Tuch goldgelb, nicht orange. Rauk mit rostigem Doppelhammer, Schädelhyäne mit Kettenmorgenstern.
- Nirgends Räder, Speichen, Handzeichen, Motten.
