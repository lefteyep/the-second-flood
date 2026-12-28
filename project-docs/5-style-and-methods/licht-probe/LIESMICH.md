# Lichtprobe: Licht, Farbe, Dunst und Zauber wie im Artwork

Grundlage: `browser/quellstand.tar.gz` vom 23.12.2026, 20:42 UTC. Am Spiel selbst wurde nichts geändert.

- `bilder/`: Artwork, bisheriges und neues Bild untereinander; Zauber und echtes Spielbild im Vergleich.
- Live-Vergleich mit Umschalter und Bildrate: (private link removed)
- `unreal-licht.md`: Startwerte für Unreal, dort noch ungetestet.
- `browser/`: geänderte Dateien und `licht.patch` für die Browser-Version.

## Übernehmen in die Browser-Version

Im Ordner mit `game/`: `patch -p1 < licht.patch`. Alternativ die Dateien aus `browser/game/js/` einzeln übernehmen, falls dort inzwischen weitergebaut wurde.

- `js/render/look.js` (neu): alle Werte an einer Stelle (`LOOK`), Sonnenrichtung, Wolkenlicht, Verwaltung der bis zu 8 Zauberlichter.
- `post.js`: Dunst mit Sonnen- und Zauberlicht, Schattierung in Ecken, lokaler Kontrast, Farbstimmung, Bildrand.
- `materials.js`, `world/materials.js`, `buildings.js`: Zauberlicht und Wolkenschatten auf allem, ruhigerer Boden.
- `vfx.js`, `vfx/abilities.js`: Zauber leuchten, Erdspalter überarbeitet.
- `view.js`: Kamera 52 Grad, kleinster Abstand 16. Startabstand ist noch 29; empfohlen sind 20 bis 22.
- `overlay.js`: dünne Heldenringe, kräftigere Kontaktschatten.
- `game/dev/licht.html`: die gestellte Probeszene. Sie braucht `HE_Captain` und `HE_Warlord` (glb und json) in `assets/units/`. Diese Helden waren nur Testfiguren und liegen hier nicht bei.

**Falle:** Jedes neue `MeshStandardMaterial` braucht `Object.assign(s.uniforms, lookU)` in `onBeforeCompile` (oder `applyLight`). Ohne das verschwindet das Objekt mit der Meldung „Two textures of different types use the same sampler location“.

## Geprüft und nicht geprüft

- Geprüft: Bilder in hoher Qualität; Erdspalter auch in niedriger und mittlerer; echtes Spielbild mit Kasernen ohne Grafikfehler.
- Nicht geprüft: Bildrate auf einer echten Grafikkarte, Menü und Heldenporträts mit neuem Licht, Online-Spiel.
- Bekannt: Elfen-Modelle zeigen im alten und neuen Licht kleine schwarze und weiße Fehlpunkte, vermutlich defekte Normalen im Web-Export.
