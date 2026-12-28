# Calmer floor for the main arena, version 2 (24.12.2026, 08:41 UTC)
**Version 2 is lighter:** light blue-grey as in the painting, so crossbowmen and knights stand out. Same view on state 19, free floor: brightness 86 before, 118 now (painting about 95 to 125), contrast of the stones 5.2 before, 6.9 now, which is the same share of the brightness. Weaker relief, softer joints, a gentler colour shift. Picture: bilder/heller.jpg. The script also lifts builds that already hold version 1 (states 18 and 19). The numbers further down belong to version 1.

Install after everything else in the arena: `python3 einbauen.py <build folder>` (tested on quellstand-17-zwischen; running it twice is safe).
It replaces disc_c, arm_c, disc_p, arm_p (.webp, same size as before) and changes five places in arena-modul.js.

- Floor pictures: soot, brown patches and pale scratches gone, joints softened, darker. Hour strokes stay, now amber as in the painting. New pale ring of stones just inside the edge.
- Cool on the left, warm on the right: a multiplication by world position, on disc, bridges and edge stones. It fades out before the corners.
- Puddles on disc and bridges: fewer, dark sky instead of white clouds. Basin and corner water unchanged.
- Edge stones lighter.

Measured in the same view, free floor: brightness 99 to 84 (left), 100 to 88 (right); contrast of the stones 6.8 to 4.4 (right). Checked by eye at heights 13.5, 20 and 32 and on the north-east bridge.

Cost: no new picture, no new mesh, no extra picture lookup, one short calculation per floor pixel. NOT timed on the PC yet.
Limit: at the normal camera height (13.5) the edge, chains and waterfalls only come into view near the edge. More would need another camera or a smaller disc.
Pictures are made by boden_malen.py from the old ones (8 s). Always start from the ORIGINAL pictures (quellstand-16 or 17), not from its own output.
