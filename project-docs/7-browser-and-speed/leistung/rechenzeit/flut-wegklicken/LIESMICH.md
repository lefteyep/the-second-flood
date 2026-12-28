# Wegklicken der Flut: die Oberfläche wird trotz `ruht` neu gemalt

Geprüft am Messstand 084 (1829, enthält 0.8.3b), in der Cloud, 1920x1080, Spielschleife angehalten, je zweimal.
Gezählt sind Malstücke (RasterTask im Chrome-Protokoll) beim Entfernen der Klasse, also beim Klick:

| Klasse im Film | Malstücke beim Klick |
|---|---|
| `zu` (visibility, bis 0.8.2) | 33 bis 35 |
| `ruht` (0.8.3b) | 32 bis 33 |
| nur opacity .001, ohne pointer-events-Regel | 33 bis 35 |
| `ruht` und will-change: opacity dauernd | 18 |
| nur opacity .001 und will-change: opacity dauernd | 0 bis 1 |

Zwei Dinge lösen das Neumalen aus: der Wechsel von opacity ohne will-change und die Regel `.hud.ruht * { pointer-events: none }`.

## Änderung in css/ui.css
Alt:
    .hud.ruht { opacity: .001; } .hud.ruht * { pointer-events: none !important; }
Neu:
    .hud { will-change: opacity; } .hud.ruht { opacity: .001; }

Die Mausregel ist unnötig: `.film.flut` liegt über der Oberfläche und nimmt Klicks an (`#ui > *`). Geprüft an vier Stellen (Leiste, Laden, Karte, Menü).
Das Standbild danach ist gleich bis auf den bewegten Wasserstreifen unten.

## Nicht belegt
- Ob dieses Neumalen die 67 bis 1.683 ms ausmacht. In der Cloud dauert es insgesamt nur rund 15 ms. Das zeigt nur der PC.
- Was will-change dauernd an Speicher und Zeit kostet.

## Test am PC (ruhiges Spiel, ohne Flut), je dreimal, 40 s dazwischen
1. Klasse `ruht` setzen und entfernen.
2. Einmal in der Konsole: `const h=document.querySelector('.hud'); h.style.willChange='opacity'`, dann `h.style.opacity='.001'` und nach 40 s `h.style.opacity=''`.
- 1 hängt, 2 ist glatt: Die Änderung hilft.
- Beide sind glatt: Die Oberfläche ist es nicht, dann eher der Kamerasprung.
- Beide hängen: Das Neumalen allein erklärt es nicht.

Skripte: `hudmal2.mjs`, `hudmal3.mjs` (`node hudmal2.mjs <fertige Seite>`, Pfade oben im Skript anpassen).
