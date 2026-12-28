# Gemeinsame Bildsprache (24.12.2026)
Paulo: Alle Bilder sollen aussehen wie von einem Art Director für eine Produktion. **Farben bleiben je Volk eigen, gleich sind Tonwerte, Pinsel, Objektiv und Material.** Gilt für Völkerbilder, Helden, Karten, Titelbild und alle neuen Aufträge.

| Punkt | Regel |
| --- | --- |
| Tiefen | Nie reines Schwarz. Tiefster Ton kühles Kohleblau, Lab L 5 bis 8, leicht zu Blau verschoben |
| Verlauf | Helligkeit L bei 5 / 25 / 50 / 75 / 95 % der Fläche: etwa 10 / 20 / 32 / 47 / 77. **Maßstab sind die kräftigen Bilder (König der Nightsworn, Wolf), nie die flauen.** Kein Dunst über der Hauptfigur |
| Lichter | Nie reines Weiß. Hellster Ton cremig, L höchstens 96, nur an Gesicht, Metallkante oder magischem Licht |
| Sättigung | Eine Volksfarbe trägt, der Rest gedämpft. Buntheit (Lab) der kräftigsten 5 % um 38, nie über 64 |
| Objektiv | 60 mm Porträt, Kamera auf Brusthöhe. Leichte Untersicht ist erlaubt, der Blick bleibt gerade |
| Kopflinie | Höchster Punkt von Haar, Helm, Krone oder Ohren 13 % unter der Oberkante (erlaubt 12 bis 15) |
| Ausschnitt | Eigene, gefährliche Haltung bleibt; Anführer in der Mitte, bis zum Knie. Horizont auf Hüfthöhe (55 %) |
| Gefolge | Zwei Soldaten links, halb so groß, Köpfe auf Brusthöhe des Anführers, weicher im Dunst. Zwei verschiedene Personen mit anderer Kopfneigung und anderem Blick, nie Kopien (Paulo). Waffe oder Stab berührt nichts im Hintergrund. Rechts Bauwerk oder Tier, nicht höher als das Kinn |
| Unteres Fünftel | Dunkel und ruhig, dort steht der Name |
| Licht | Hauptlicht weich von links oben vorn, ein dünnes Randlicht von rechts hinten: 3 Pixel bei 1254 Pixel Bildbreite, nie weiß |
| Pinsel | Kurze sichtbare Ölstriche, kein sichtbares Leinwandmuster, überall gleich: Haut, Fell, Stoff, Metall, Himmel. Feines nur an Gesicht, Händen, Waffe |
| Metall | Immer getragen: stumpfe Fläche, kleine Kratzer, schmale helle Kante. Kein Spiegelglanz, egal ob Stahl, Eisen, Bronze, Gold oder Silber |
| Dunst | Weiche breite Lagen, keine Funken, Punkte oder Partikel |
| Magisches Licht | Genau eines je Volk, kleiner warmweißer Kern, weicher Hof von 4 % der Bildbreite |
| Gemeinsames Zeichen | Der Letzte Berg: einzelner dunkler Gipfel, oben gespalten, blasses senkrechtes Licht aus dem Spalt. Winzig (5 % der Bildhöhe), in der Ferne |

Magisches Licht je Volk: Steelcrown Runenlinie im Schwertknauf (blassblau) · Greentusk Glut in einem Riss des Ambosses · Silentwing Knospe des Stabs · Nightsworn Kerze hinter den Rippen · Tideshell eine Perle an der Gürtelschließe · Bronzehorn ein Bernstein an der Kette · Dunefang Glut im Steinriss des Hammers.

## So wird es gemacht (bewährt am 24.12.)
1. Vorhandenes Bild mit bilder/v6/menue/einheit/rahmen.py verkleinert auf die Kopflinie setzen. Nur den leeren Rand und wenige benannte Stellen malen lassen: **ein** Vorlagenbild, kurzer Text, Muster auftrag/*-c.txt. Innen bleibt alles bis auf 1 Pixel stehen.
2. Kleine Fehler mit dem Original überdecken und angleichen: nachbessern.py (nutzt angleichen.py).
3. In Farbe und Schwarzweiß neben die anderen stellen, siehe vorher-nachher.jpg.
Nicht so: das ganze Bild neu malen lassen oder nach grauen Figuren aufbauen (alt-zu-flach/). Das kostete Haltung, Tiefe und Farbe.
Verbote aus stilregeln.md und STAND.md gelten weiter.
