# Neubau einer Untoten-Figur genau nach dem neuen Modellblatt (24.12.2026)
Der Besitzer des Spiels hat die alten Figuren abgelehnt ("doesn't look undead", "too friendly", "too fragile"). Das neue gemalte Blatt liegt in ~/un/blatt/<Name>.png (1672 x 941: vorn, Seite nach links blickend = linke Seite der Figur, hinten, rechts klein die Spielkamera aus 50 Grad). Es ist VERBINDLICH: Form, Proportion, Pose, Zahl und Lage der grossen Teile. Ziel: AAA-Skulptur; danach wird sie flach beleuchtet, uebermalt und die Farbe zurueckprojiziert. Darum zaehlt die FORM, Farbe nur ungefaehr.
Musterloesung: fig_GraveGuard.py (jedes Teil nach Bildpunkten vermessen: Massstab Punkte je Meter, Mitte je Ansicht, Bodenlinie). Baukasten: LIESMICH.md, sdfkit.py, untot.py, studio.py lesen, NICHT aendern (eigene Hilfen in deine Datei).
## Weg
1. Blatt mit Read ansehen, einzelne Bereiche mit PIL vergroessert ausschneiden (/tmp/<Name>_*.png). Massstab festlegen (Hoehe unten im Auftrag), Mitte x je Ansicht, Bodenlinie y. Messpunkte notieren: Scheitel, Kinn, Schultern, Ellbogen, Handgelenk, Huefte, Knie, Knoechel, Waffenenden in vorn UND Seite.
2. Alte Datei nach fig_<Name>Alt2.py kopieren, fig_<Name>.py neu schreiben (Brauchbares uebernehmen). Name in Fig() bleibt <Name>. Cache des Namens (cache/<Name>_*.pkl) wird bei FRISCH=1 neu gebaut; geloeschte Teile bleiben sonst als Geister im Cache.
3. Ansichten in CLOSE wie blattv/blatts/blatth der Musterloesung, dann Blatt und eigene Ansicht uebereinander stellen (blattvgl.py als Vorlage, eigene Datei nach /tmp) und Teil fuer Teil angleichen: erst Umriss und Proportion, dann grosse Formen, dann Einzelheiten. Mindestens fuenf Vergleiche, ehrlich urteilen, auch Spielansicht aus 50 Grad.
## Regeln
- Tot auf den ersten Blick. Echte Schaedelform mit tiefen Hoehlen, einzelne Zaehne, Risse, Naehte. Knochen mit Gelenkkoepfen, nicht Rohre.
- Nichts schwebt, nichts steckt durch. Ketten, Siegel, Guertel liegen auf der gemessenen Oberflaeche an (rockflaeche.py zeigt wie). Kettenenden haengen an Oesen.
- Tuch: drape() (eigene Stoffrechnung, body_col), zerfetzte Raender mit fetzen(); Falten gross und schwer, nicht wellblechartig. Violettes Tuch: Material `purpur` mit team=1 aus fig_GraveGuard (MATS kopieren). Nur violettes Tuch ist Teamfarbe.
- Schuppen: shingle mit NEGATIVEM Neigungswinkel (-10), sonst stehen sie falsch herum.
- Knochennamen wie LIESMICH (Gelenke JOINTS an den echten Gelenkmitten), Umhang an capeA/capeB, Rock skirtF/skirtB, Waffen itemL/itemR. Kiefer an 'jaw' nur wenn er beweglich ist.
- Einzelne Teile je Material und Knochen getrennt, sinnvoll benannt. DETAIL=1 soll 3 bis 8 Mio. Dreiecke geben.
- Nichts von Blizzard oder Valve nachbauen.
## Rechner
4 Kerne, 15 GB fuer alle: arbeite mit DETAIL=2.2 BILD=.6, nur geaenderte Teile nennen, immer nur EIN eigener Lauf, die Warteschlange in pruef.py nicht umgehen. Kein spiel.py (Backen macht der Auftraggeber). Einzelne Befehle moeglichst unter einer Minute, nie Warteschleifen.
## Ende
Letzter Lauf DETAIL=1.8 mit den drei Blattansichten + dreiviertel + spiel. Rueckmeldung kurz: Pfad des Vergleichsbilds, was noch abweicht, was du bewusst anders gemacht hast. Nichts nach /mnt schreiben.
## Nachtrag 24.12. 02:50 UTC (gilt vor dem Text oben)
- Feste Knochennamen (skelett.py): root hips spine chest neck head jaw capeA capeB skirtF skirtB armL/R foreL/R handL/R itemL/R thighL/R shinL/R footL/R, dazu toesL/toesR, clawL/clawR, lamp, book, chain1 chain2 chain3. Keine anderen Knochen.
- Unterkiefer immer als eigenes Teil am Knochen jaw. Halswirbel an neck.
- Koerper mit Fleisch: grosse, klare Muskelformen, nicht Schlaeuche; Adern und Falten sparsam und unregelmaessig; Wunden mit Tiefe (Rand, dunkles Fleisch, Knochen), sparsam.
- Verboten im ganzen Spiel: Raeder, Zahnraeder, Scheiben mit Speichen oder Strahlen, Handabdruecke als Zeichen, Motten.
- Gute neue Beispiele fuer Schaedel: _oben, _zahn, _unterkiefer in fig_GraveGuard.py; schaedel_cm in fig_GraveKing.py. Bezahlt macht sich: vor jedem Rendern Masse pruefen, dann Umriss mit dem Blatt uebereinanderlegen.
- Vor dem ersten Lauf alten Zwischenspeicher der Figur nach /tmp verschieben (cache/<Name>_*.pkl), damit keine alten Teile bleiben. Endstand als cache/<Name>_1.8.pkl.
- Arbeitsspeicher ist knapp (15 GB fuer alle): nie zwei eigene Laeufe zugleich; stirbt ein Lauf, einfach neu starten.
