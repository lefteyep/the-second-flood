# Köpfe

**Stand:** Die Methode trifft die Gesichtsform sehr gut. Der fertige Kopf wurde trotzdem als nicht gut genug beurteilt und wird überarbeitet. Nehmt sie als Grundform, nicht als fertiges Ergebnis. Bild: `bilder/05-kopf-portrait-und-modell.jpg`.

## Grundlage
[ICT-FaceKit](https://github.com/ICT-VGL/ICT-FaceKit) (MIT-Lizenz): Kopf aus echten Scans mit Augen, Wimpernstreifen, UVs, 100 Formreglern und Mimik. Das war deutlich näher am Portrait als ein Gesicht aus Formeln. [gesehen]

## Ablauf mit `skripte/gesicht/`
Alle Skripte in **einem** Arbeitsordner starten, dort entstehen die Zwischendateien.
1. ICT-FaceKit nach `~/dl/ict` klonen. MediaPipe-Modell „face_landmarker“ als `~/dl/fl.task` ablegen.
2. `load_ict.py`: liest Grundkopf, Formen und Mimik in `ict.npz`.
3. `neutral.py`: rendert den Grundkopf (Blender als `bpy`). `corr.py`: findet darauf dieselben 478 Gesichtspunkte und merkt sich ihre Lage auf dem Netz (`corr.npz`).
4. `lm.py name portrait.png x0 y0 x1 y1 3`: findet die Punkte im Portrait. Kontrollbild ansehen!
5. `fit.py`: löst Kopfdrehung, Form und Mimik zusammen. Wangen- und Kinnrand zählen weniger, weil sie bei gedrehtem Kopf wandern.
6. `fit2.py`: verschiebt die Haut weich, bis die Punkte genau sitzen, teils gespiegelt für Symmetrie. Danach Nachformen von Hand mit `push`.
7. `project.py`: legt die Portraitfarbe auf die sichtbaren Hautpunkte.

`fit.py` und `fit2.py` enthalten Name, Bildgröße, Brennweite und Handkorrekturen **unserer** Figur. Für Iva neu einstellen, vor allem die `push`-Liste.

Ergebnis bei uns: etwa 2 px mittlerer Fehler bei 1500 px Bildgröße. [gemessen]

## Was für einen glaubwürdigen Kopf noch dazugehört
- **Haut:** Farbzonen (Stirn gelblicher, Wangen und Nase rötlicher, Kinn kühler), Poren nach Gesichtszone, ungleichmäßiger Glanz. Eine gleichmäßige Haut wirkt wie Wachs.
- **Licht aus dem Portrait herausrechnen**, sonst ist die Schattenseite eingebrannt.
- **Haar:** erst große Strähnenformen, dann Karten, zuletzt wenige feine Einzelhaare. Haaransatz mit kurzen, dünnen Haaren auflösen.
- **Augen:** Lidschatten auf dem Augapfel, feuchte Lidkante, ein kleiner Glanzpunkt. Augäpfel nur als Ganzes bewegen, nie mit der Haut verziehen.
- **Haarkarten brauchen Kantenglättung** (MSAA), sonst fransen sie aus. [gesehen]

## Stufen
| Kopfhöhe im Bild | Dreiecke bei uns |
| --- | --- |
| über 340 px | 552.000 |
| 90 bis 340 px | 107.000 |
| unter 90 px | 51.000 |

Im Spiel reicht für einen Helden meist die ferne Stufe. Für viele Figuren ist auch sie zu schwer. Ein Soldat mit Helm braucht das alles nicht.
