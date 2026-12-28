# Von der Skulptur zum Spielmodell (spiel.py)
Aufruf in ~/un (Umgebung v aktiv):
Ohne DETAIL nimmt spiel.py den feinsten vorhandenen Zwischenspeicher.
1. `DETAIL=1.8 python skripte/pruef.py <Name> ""` baut den Zwischenspeicher der Skulptur (cache/<Name>_1.8.pkl), falls er fehlt.
2. `python skripte/spiel.py <Name> fast liste` : ganzer Weg mit 1024er Texturen. `liste` zeigt die Dreiecke je Teil.
3. `python skripte/spiel.py <Name> fast haltung` : nur Bewegungen, etwa 10 s, ohne Warteschlange. Bild out/<Name>_haltung.png (Zeilenpaare idle, walk, attack, attack2, dann rechts cast, death, ready; von rechts und von schraeg vorn) und Zahlen: tiefster Punkt, Rutschen, Schleife. Damit moves_<Name>.py entwickeln.
4. `python skripte/spiel.py <Name>` : endgueltig mit 2048.
Weiter: `bilder` rendert _blatt/_spiel neu und schreibt .fig mit geaenderten Bewegungen neu, ohne zu backen. `vergleich` nur Skulptur neben Spielmodell (out/<Name>_spielvergleich.jpg; vorher mit pruef.py dreiviertel,hinten34 rendern). `ohnebild` laesst Bilder weg.
Ergebnis in ~/un/spiel/: <Name>.fig, <Name>.txt, T_<Name>_C/_O/_N.png, <Name>_blatt.png, <Name>_spiel.png. Umgebung: DETAIL (1.8), GROESSE, DREIECKE, FARBE ('#2B518F'), SLOTS.

## Was passiert
Gleiche Stuecke (Schuppen, Kettenglieder) werden einmal verkleinert und wieder gesetzt, flache Schuppen ohne Rueckseite und mit einer Textur-Insel. Tuch (aus `sheet`) wird als Mittelflaeche verkleinert und neu verdickt. Nieten und Kruemel unter 2,6 cm werden nur gebacken. Verdecktes faellt weg. Der Rest wird gemeinsam verkleinert: ueberall gleicher Fehler, wichtige Teile (Kopf, Haende, Waffe, Schulter) feiner.
Gebacken wird in einem Zug: jedes Teil steht allein auf einem eigenen Platz. Schatten zwischen den Teilen kommen vom leichten Netz in der gespreizten Haltung (`kit.spread`). C.A = Teamfarbe, dort ist die Farbe grau; O = Schatten, rau, metall, leuchten; N = Normalen (Y nach unten, wie kit.py).

Sehr viele kleine gleiche Stuecke (Kettengeflecht, Straehnen, Brauen) werden von selbst als Relief auf das Teil darunter gebacken; die Meldung nennt das Teil und den Abstand. Es braucht also einen Koerper darunter. Erzwingen: art='nurbild', verhindern: art='instanz'.
Ohne Angabe: 40.000 Dreiecke bis 2,35 m Hoehe, darueber 60.000. Ohne Beine und ohne Moves steht die Figur still (Gebaeude).

## moves_<Name>.py
Muster: moves_GraveGuard.py.
- `class Moves(Biped)` mit `rest` (stehen), `stance` (kampfbereit) und, wenn noetig, idle, walk, attack, attack2, cast, death, ready. t laeuft von 0 bis 1 einschliesslich. idle, walk, ready: Anfang gleich Ende. Treffer bei t = .45. `stride` = halber Schritt in Metern.
- `hold(p, 'R', Ort, Drehung, Ellbogenrichtung)`: Ort in Ruhelage-Massen am Brustkorb. Drehung ist gegenueber der Ruhelage: pitch(-37) hebt eine Klinge, die in Ruhe 37 Grad nach unten zeigt, in die Waagrechte. pitch(+) kippt nach vorn, bei haengenden Dingen nach hinten; yaw(+) nach links; roll(+) nach rechts.
- Fuesse immer ueber `fuss` mit `rollen(Grad)`: Drehpunkt ist Ballen oder Ferse. BALL und FERSE an die Sohle der Figur anpassen (vom Knoechel gemessen). In der Luft beginnt und endet der Schritt im Tempo des Bodens.
- JOINTS stehen in fig_<Name>.py (oder in moves_, das gewinnt). Fehlt moves_<Name>.py, gelten Moves/SPIEL aus fig_, sonst der einfache Biped.
- `SPIEL = dict(tris=40000, stufen=(.45,.20,.14), scale=.., teile={'teil': dict(...)})`. Helden, grosse Einheiten, Gebaeude: tris=60000. Je Teil: keep (mehr Dreiecke), dichte (mehr Textur), huelle (Meter, Backabstand), stueck (Dreiecke je gleichem Stueck), klein (Meter, darunter nur gebacken), art ('tuch', 'instanz', 'nurbild' = nur backen, 'normal'), einziehen (Meter, Futter sinkt unter Schuppen ein), ohneruecken=False (Schuppe behaelt Rueckseite), gewicht=Funktion(Punkte) -> {Knochen: Anteil}. Gespiegelte Teile "_R" erben die Angaben.
- Andere Koerper (Tiere, Geschuetze, Gebaeude): eigene Klasse mit __init__(rig), stride, frame(clip, t) -> Pose und spread() -> Pose; eigene Knochen und eigene gewicht-Funktionen.

## Fallen
- `sdfkit.mesh` liefert Netze mit den Vorderseiten nach innen. spiel.py dreht sie am Rauminhalt erkannt um. Dadurch sitzen helle Kanten hier auf den Kanten, im Pruefbild der Skulptur dagegen in den Vertiefungen.
- Umhaenge haengen in der Skulptur oft schon schraeg: Grundwinkel in den Bewegungen negativ setzen.
- "ohne Treffer" ueber 2 %: huelle des Teils groesser machen. Fremde Muster auf einem Teil: kleiner.
- Zu wenig Dreiecke fuer den Rest: `stueck` der Schuppen senken.
- Texturen und Netz gehoeren zusammen: nach `fast` immer noch den endgueltigen Lauf machen.

Leichte Stufen: Ringe, Schluessel und Binden (Loecher) kann Blenders Verkleinerer nicht weiter vereinfachen; frueher fehlten die Dreiecke dann den Tuechern. `stufe` merkt das (Tuecher unter 30 % ihres Anteils) und verkleinert beide Gruppen getrennt.
Dreiecke ohne Flaeche (aufeinanderliegende Punkte im Stoff) legen den Verkleinerer lahm; `schweissen` zieht sie vorher zusammen. Kontrolle: die Zahlen hinter "Stufen" muessen nahe 100/45/20/14 % des Ziels liegen.

## Malbefehle der gemalten Blaetter (bemalen.py, danach glut.py, danach browser/web.sh)
Ordner = Blaetter aus vergleich/handgemacht/uebermalen/, Dateinamen ohne "-neu".
Seit 24.12. nachmittags (nach Paulos Listen) gilt fuer vier Figuren: bemalen.py, dann eigenes Nachmalen, dann `tuchrein.py <Name>` (entfernt helle Scherben im Tuch), dann browser/web.sh, dann voll.
- Gaoler: Befehle im Kopf von bemalt_Gaoler.py; web.sh mit HE; voll.sh mit `FEST=augenglimmen=.02`. Kette geaendert? Bewegungen: `bewegungen/untote/skripte/kette_neu.py` rechnet nur die Kettengelenke neu.
- CryptColossus: Befehle im Kopf von bemalt_CryptColossus.py; danach `BLASS=230 python tuchrein.py CryptColossus`.
- RibArcher: Befehle im Kopf von bemalt_RibArcher.py; danach tuchrein.py.
- CoffinThrower: nur malen_CoffinThrower.py und tuchrein.py; web.sh mit `GEIST=<Pfad>/T_CoffinThrower_O.png` (durchscheinende Flammen, Spiel braucht ueberarbeitung-coffin-thrower/spiel-patch/geist.patch); Vergleichsbild mit paulo_geist.py. Durchscheinende Teile in fig_*.py mit `durch=True` kennzeichnen, sonst fehlen die festen Dreiecke dahinter.
- GraveGuard: bemalen.py ohne Zusatz.
Staende davor: ../alt-vor-feedback-1224/ .
