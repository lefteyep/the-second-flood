# Maskenkrieger: Vorarbeit in 3D (24.12.2026)
Erster Entwurf nach krieger.png, etwa 10 Minuten Arbeit, erster Lauf: `erster-entwurf.jpg`. Übergeben an den Thread, der die Bronzehorn-Menschen baut. Dieser Ordner wird von hier aus nicht weiter geändert.
Start: `pip install bpy scikit-image`, dann `SPP=16 RS=.75 python3 schau.py aus.jpg q=.3` (77 s, ohne Grafikkarte). `views=v,l,h,o,k` wählt Ansichten, `only=head,orn` einzelne Teile.
| Datei | Inhalt |
| --- | --- |
| krieger.py | die Figur in Pixeln des Modellblatts (1 px = 2,43 mm, vorn Mitte 232, Seite 580, Boden 897), Höhe 2,0 m |
| bh.py | Stoffe für das ganze Volk: Webwolle mit Stufenmuster und Teammaske, Bronze, altes Leder, Horn, Haut, Bernstein, Zöpfe, Bronzehülsen, Stiefel (umgeformte Stiefel von Yrsa) |
| fell.py | Fell, Haar und Fransen: feste spitze Büschel (keine Durchsicht), alle teilen einen Streifen 2048 x 512 mit 16 Strähnenbildern. `dens` und `n` regeln die Dreiecke: 4.700 Büschel = 206.000 |
| schau.py | Vorschau. ek.py, rend.py, yrsa.py, mat/ sind unveränderte Kopien aus modelle/yrsa/skripte |

## Gut
Umriss, Umhang in zwei Lagen mit V-Spitze, Stufenmuster, Fellkragen, Schnalle, Schärpen, Stiefel.
## Noch falsch
- Maske: nach krieger.png gebaut, gilt ist **krieger-2b.png** (flacher geschnitzt, breite stumpfe Schnauze mit zwei runden Löchern, Stirnzeichen aus zwei Winkeln).
- An der Schulter schaut rotes Tuch durch das Fell: Der Umhang liegt dort über der Fellhaut (mantel in shells(), Abstand 12 px gegen 8 plus Falten).
- Der untere Umhang verdeckt Arme, Fellmanschetten und Armreifen. Er muss hinter den Armen beginnen (Winkel 1.02 in lower_surf größer).
- Fellbüschel zu dick und einzeln wie Würmer, Lücken zu dunkel: flacher, breiter, feiner, heller.
- Haarkamm schwebt über der Stirn, hintere Zöpfe stehen ab, Speer liegt waagerecht in der Faust (Ruhehaltung).
- Oberflächen erst fertig machen, wenn Paulo den Look bei Rauk gewählt hat.
## Fehlt
Skelettgewichte (p.bone und p.wf sind gesetzt), Backen, Spielstufen, Bewegungen. Idee: Körper backen wie Yrsa (yexport.py), Fell nicht backen, sondern mit eigenem Streifen unten an die Textur setzen.
