# Teamfarbe in der Ferne

Nah bleibt das gemalte, gedämpfte Tuch. Mit dem Kameraabstand wird die Teamfarbe heller und kräftiger.
Gilt für alle Figuren mit Teammaske und braucht keine eigenen Texturen je Detailstufe.

Im Fragment-Teil des Figurenmaterials, direkt nach der Zeile, die die Teamfarbe einmischt
(`diffuseColor` ist lineares Licht, `uTeam` die Teamfarbe, `maske` der Wert der Teammaske):

```glsl
float fern = smoothstep(20., 60., length(vViewPosition));   // 20 m: noch gemalt, 60 m: volle Fernfarbe
float tm = smoothstep(.08, .6, maske);
float hell = dot(diffuseColor.rgb, vec3(.3333)) / max(1e-3, dot(uTeam, vec3(.3333)));
diffuseColor.rgb = mix(diffuseColor.rgb, uTeam * (.75 + 1.1 * hell), tm * fern * .85);
```

Geprüft in der Probe-Arena, Ansicht `weit` (66 m), mit Blau `#2f57b0`, Rot `#b0282c`, Grün `#3f9a3a`, Gelb `#d8a520`:
Bild `bilder/teamfarbe-fern.jpg` (oben ohne und mit, unten Grün und Gelb). Nicht geprüft: das Spiel selbst, mit Nebel und Instanzen.
Wenn das Spiel andere Abstände nutzt, nur 20 und 60 anpassen.
