# Crest, strands, cheaper spray and surface
Patch against flut.patch as of 24.12.2026 01:51 UTC (on quellstand-8-zwischen): after flut.patch, run `patch -p1 < kamm-und-gischt.patch`. Changes glsl.js, wasser.js, gischt.js and one word in index.js. Rules, times and sounds untouched.

1. Surface (createFlaeche): two draws of one mesh. Deep water (t >= .55) opaque, renderOrder -18; only the shallow edge stays see-through. The wave is drawn first (-19). Seconds 66 and 71: 17 to 18 % less time per picture, picture the same (mean difference 0.002 of 255).
2. Spray (createGischt): each puff is a 12-sided shape cut to what it shows at its age (table made once at load, about 0.35 s without a graphics card, 365 KB). Second 61: 10.0 instead of 19.8 calculated spray layers per pixel, 5.7 of them visible. Picture the same (mean difference 0.009, largest 8 of 255).
3. Crest (createWelle, FORM): fewer lumps on the crest, foam in streaks along the flow instead of white all over, no torn holes.
4. New: createStraehnen, child of the wave. Two sheets of water leave the lip and fall freely; the pattern hangs on the moment of leaving, so it stretches and tears by itself.

## Open
- Whole picture during seconds 58 to 62: no difference measurable without a graphics card (4.8 to 5.9 s per picture, spread as large as the difference). The strands and the 13 instead of 4 corners per puff cost something, the spray saves something. Needs a timing on the RX 5700 XT, old against new, at seconds 59.5 and 61.5.
- Only stills were looked at, no film.
- Half resolution for the spray was not built: it needs a pass of its own with depth, so only if the timing asks for it.
