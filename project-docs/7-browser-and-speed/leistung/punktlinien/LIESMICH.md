# Schwarze Punktlinien an Lichtstreifen und Pfeilen
Grundlage: browser/quellstand-7 (0.6). Einbauen: `patch -p1 < punktlinien.patch` (vfx/core.js, buildings.js). Verträgt sich mit zauber/zauber.patch, Reihenfolge egal.

**Ursache:** Mit 4x-Kantenglättung liest die Karte Werte am Rand einer Fläche etwas außerhalb davon. `pow(1. - y, …)` bekommt dort eine negative Basis und liefert auf der Karte „keine Zahl“ (NaN), also Schwarz. Es liegt nicht an der Texturpackung, der Streifen-Shader liest gar keine Textur.
**Lösung:** An einer Stelle für alle Effekte (`Pool`): Basis von pow nie unter 0, Farbe nie unter 0. Dazu Feuer und Kreis in buildings.js. Neue Shader außerhalb von `Pool` müssen selbst `max(…, 0.)` setzen.
**Geprüft:** 6860 Randpunkte lagen im Test jenseits der Fläche. Der Software-Zeichner hier liefert dafür keine NaN, deshalb wurde das Verhalten der Karte im Test nachgestellt: vorher 6860 ungültige Punkte und dieselben Punktlinien wie auf dem PC, nachher 0 (vorher-nachher.png). Nicht geprüft: auf der echten Grafikkarte.
