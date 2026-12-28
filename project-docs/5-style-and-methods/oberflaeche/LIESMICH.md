# Footmen: gemeinsame Oberfläche (23.12.2026, Entwurf, Paulos Freigabe steht noch aus)
Für Unreal und Browser gleich. Maßstab sind die drei Bilder in ansichten/ (1920 x 1080). `browser/index.html` ist die bedienbare Vorlage; Werte darin sind Beispielwerte. Bei Zahlen gilt regeln/.

## Idee
Alles ist EIN Material: dunkler, behauener Stein mit einer dünnen Goldlinie. Keine Kästen aus flacher Farbe, keine weiteren Rahmen. Leuchten nur bei Magie, Teamfarben nur auf Ring und Karte.
Weniger zeigen: Wer etwas nicht im Kampf braucht, findet es beim Zeigen mit der Maus. Heldenname, Rüstung, Schaden, Tempo, Bildrate, Chat und Abschussliste stehen NICHT dauerhaft im Bild.

## Ordner
- browser/: fertige Seite, CSS, Skript, kleine Bilder (webp). teile/ und symbole/ direkt übernehmbar.
- unreal/teile/: dieselben Teile als PNG mit Transparenz, 2-fach bis 6-fach größer als die Maße unten. unreal/symbole/: 512er Symbole, Wappen 1024. `_glow` ist das Leuchten als eigene Ebene, normal darüberlegen (nicht additiv); bei KAUF_ auf den Kreis beschneiden. unreal/schrift/: TTF.
- quelle/: Skripte, mit denen alles gerendert wird (forge.py, Blender 5.3 als Python-Modul bpy, dazu numpy, scipy, opencv, resvg_py; Pfade zeigen auf /root/ui).
Hinweis: SVG und CSS-Effekte (Ringsegmente, Ladeuhr, Balken) sind Code, keine Bilder. In Unreal als Material bauen: Kreisausschnitt über Winkel, Balken über Verlauf.

## Schrift
Überschriften, Namen, Meldungen: Marcellus. Alles andere, auch Zahlen: Faculty Glyphic. Beide freie Lizenz (OFL, liegt bei). Der Schriftzug „Footmen“ ist ein Bild (teile/schriftzug), weil der Name noch offen ist. Kleinster Text 14 (Stufenzahl), Preise 17, Text 18 bis 20, Gold 31.

## Farben
Text #EFE8D8, leise #B3ADA0, Goldtext #F0CF8A, Grund #0B0D10. Leben #7FAE4E nach #3F6A26. Mana #5F9AD6 nach #254F86.
Teams: Blau #3F7BE0, Rot #D8383D, Grün #3FAE5A, Gelb #E3B53A.
Licht in der Volkswahl: Menschen #2F5F9E, Orcs #A8401A, Elfen #9A5A22, Untote #5D5A78.

## Spielansicht: Lage (Pixel bei 1920 x 1080)
| Teil | Verankerung | Größe | Inhalt |
| --- | --- | --- | --- |
| runenring | oben Mitte, y 8 | 184 x 184 | siehe unten |
| Meldung | oben Mitte, y 212 | frei | eine Zeile plus eine Zeile Folge, 6 s, nie mehr als eine |
| karte | unten links, bündig | 270 x 270 | Kartenbild 256 x 256 unten links, Ecke oben rechts abgeschrägt |
| hero | unten Mitte, bündig | 600 x 216 | siehe unten |
| kasse | unten rechts, bündig | 350 x 170 | Truppen links, Gold rechts, 5 Käufe |
**Runenring** (Mittelpunkt 92/92): Außenrinne Radius 66 bis 77,5. Jede Ecke des Rings gehört zur gleichen Ecke der Karte. Je Kaserne ein Segment (72 Grad geteilt durch Zahl der Kasernen, 3,2 Grad Lücke). Leben füllt das Segment von innen nach außen, zerstört = leer. Innenrinne Radius 54,8 bis 58,2: hellblauer Zeiger wächst bis zur nächsten Brückendrehung, in den 10 s Vorwarnung pulsiert er. Brücke aus = Rinne leer. Scheibe in der Mitte schimmert in der Farbe des Teams, das die Mitte hält. Uhrzeit darin.
**Altar** (hero): Bild 118 x 131 bei 241/30, Spitzbogen als Maske. Stufe im Stein oben, 42 x 42 bei 279/0. Fähigkeiten 72 x 72, y 93, x 58 (Q), 140 (W), 388 (E), 470 (R). Rahmen: platz (Q, W), platz_matt (E, wirkt immer, keine Taste), platz_ultimativ (R, 19 höher). Leben 498 x 17 bei 51/174 mit Zahl, Mana 496 x 8 bei 52/196 ohne Zahl.
**Kasse:** Münzen 54 x 54, x 31 + 62 je Münze, y 75, Preis darunter. Reihenfolge: Kasernenstufe, Waffen, Rüstung, Volksfähigkeit, Heldengegenstand. Tasten 1 bis 5. Ein Klick kauft sofort, kein Laden-Fenster.

## Zustände
- Fähigkeit wartet: Bild entsättigt, dunkler Kreisausschnitt, Restzeit groß. Wird sie bereit: ein kurzer weißer Rahmen (0,5 s).
- Zu wenig Mana: Bild blau und dunkel. Noch nicht gelernt: entsättigt, ohne Taste.
- Kauf zu teuer: Münze grau, Goldbogen um die Münze zeigt, wie viel schon gespart ist. Bezahlbar: volle Farbe, goldener Rand. Voll ausgebaut: „voll“ statt Preis.
- Held tot: Bild grau, Restzeit groß darüber, Lebensbalken leer.
- Kaserne vor Minute 5: Segment mit schmaler goldener Außenlinie (unverwundbar).
- Zeigen mit der Maus: teile/tafel, 9-teilig (Rand 64 von 480 Pixeln, sichtbar 22), höchstens 340 breit: Name, ein Satz, eine Goldzeile.

## Volkswahl
Vier Nischen je 480 breit (teile/nische), Wand auf 42 % Helligkeit. Die gewählte wird hell, bekommt Licht in der Volksfarbe, Wappen 5 % größer, 0,45 s weich. Erst dann erscheinen die drei Helden (88 rund) und der Name. Ein Knopf: „In die Schlacht“.

## Hauptmenü
Titelbild, Schriftzug oben im Himmel (links 510, oben 70, Breite 900, dahinter weich abgedunkelt), zwei Knöpfe (360 x 76: knopf mit Goldrand = Hauptweg, knopf_ruhig), zwei Textzeilen. Mehr nicht.

## Lesbarkeit
Einstellung „Größe der Oberfläche“ 80 bis 130 % vorsehen. Auf breiteren Schirmen bleiben Karte und Kasse in den Ecken, Ring und Altar in der Mitte; nichts strecken.

## Noch offen
Alle 12 Helden haben Bild und Fähigkeitssymbole. Die Heldenbilder der Elfen und Untoten (browser/bilder/) sind vorläufig, schärfere Fassungen folgen unter denselben Namen. Die Menschen zeigen den neuen Entwurf (Stahlfedern), die Orcs noch den alten Malstil.
