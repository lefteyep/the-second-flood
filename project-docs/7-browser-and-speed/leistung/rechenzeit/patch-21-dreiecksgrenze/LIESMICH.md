# Patch 21: weniger Schärfe heißt nicht mehr Dreiecke
`dreiecksgrenze.patch`, `patch -p1`, NACH Patch 20. Vergleich: `?ohnedreieckdeckel`.

Senkt der Regler die Schärfe, durften die Figuren bisher feiner werden, weil die Grenze an der inneren Bildhöhe hing. Jetzt richtet sie sich nach der höchsten erlaubten Stufe. Bei normaler Schärfe ändert sich nichts.

Gezählt bei 4K, 110 Figuren, Stufe 0,66: 3,16 Mio. Dreiecke ohne, 2,12 Mio. mit Grenze. Bildvergleich: links-frueher-rechts-neu-schaerfe-066.jpg. 4 % der Bildpunkte weichen um mehr als 16 von 255 ab (feine Kanten), nebeneinander sehe ich keinen Unterschied.
Nicht gemessen: Zeitgewinn auf dem PC.
