# Auftrag: Symbole als echtes 3D-Relief
Spiel: Footmen-Wars-Nachfolger, AAA-Anspruch, "episch und mythisch, aber sehr clean und minimalistisch", inspiriert von Dota 2, nichts von Valve/Blizzard kopieren.
Look: Jedes Symbol ist ein geschmiedetes Relief (Metall, Knochen, Stein) auf dunklem Stein, von EINER farbigen Magiequelle beleuchtet. Erwachsen, edel, kein Cartoon, kein Clipart.

Werkzeug: `/root/ui/src/forge.py` (nicht aendern, importieren mit sys.path.insert(0,'/root/ui/src')). Du zeichnest SVG-Formen, forge macht daraus ein Hoehenfeld und rendert es in Blender Cycles. Lies forge.py und das Beispiel ic_ref.py (Ergebnis out_ref.png + out_ref_glow.png, Glow liegt als zweite Ebene darueber).
- `relief(out,W,H,layers,scale,seed,samples,sun,exposure,lights,amb)`; Layer: svg, mat (basalt slate void gold palegold steel iron copper bone bark verdigris ruby glow), prof (chisel round ridge flat), w=Fasenbreite, z=Hoehe (negativ = eingraviert), wear 0..1, grain, color (ueberschreibt Farbe), base=True fuer die Grundplatte. glow braucht color, power (1 bis 5).
- `lights=[(x,y,hoehe,'#hex',staerke 3..15)]` farbige Punktlichter. Damit entsteht die Stimmung: eine Farbe des Zaubers von unten oder hinten, eine schwache warme Gegenfarbe.
- Koennen: prof='ridge' mit grossem w fuer Klingen, Fluegel, Federn; prof='round' mit grossem w fuer Koerper, Horn, Faust; void-Ebenen mit negativem z fuer Gravur und Trennlinien; mehrere Ebenen uebereinander fuer Tiefe. Geschwungene Beziers statt Kreise und Rechtecke. SVG-Elemente duerfen transform und fill-rule haben, Striche: stroke="#fff" fill="none".

Vorgaben je Symbol
- viewBox 128 x 128, Grundplatte fuellt das ganze Quadrat (base=True, sehr dunkler, entsaettigter Farbton des Zaubers, grain<=.25), KEIN Rahmen, KEIN Text.
- EIN grosses Motiv, 75 bis 90 % der Flaeche, sofort lesbar bei 76 Pixeln UND bei 48 Pixeln. Hoher Hell-Dunkel-Kontrast: Motiv hell, Grund fast schwarz. Hoechstens 2 Metalle/Materialien + 1 Leuchtfarbe. Diagonale oder Dynamik statt starrer Symmetrie, wo es zum Zauber passt.
- Leuchten sparsam und geformt (Klingenkante, Riss, Blitz, Rune), keine Punkte-Augen, keine flachen Balken.
Arbeitsweise: erst Entwurf mit scale=2, samples=16 (wenige Sekunden), Vorschau bei 512, 76 und 48 px nebeneinander bauen und mit Read ANSEHEN, ehrlich kritisieren, verbessern. Mindestens 3 Runden je Symbol. Endfassung scale=4, samples=48. Setze die Umgebungsvariable FORGE_THREADS=1 (viele Agenten teilen sich 4 Kerne). Rendere mehrere Symbole in einem Python-Aufruf nacheinander.
Ablage: Skript nach /root/ui/work/<dein-name>.py, Ergebnisse nach /root/ui/icons/<Name>.png und <Name>_glow.png (forge legt beide an). Nur in diese Ordner schreiben, nichts nach /mnt, nichts ins Internet, keine weiteren Agenten starten.
Antwort: eine Zeile je Symbol, was es zeigt, plus was dir noch nicht gefaellt.
