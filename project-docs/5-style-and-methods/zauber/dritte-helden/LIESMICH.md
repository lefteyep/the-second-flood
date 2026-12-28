# Spell effects of Haldor, Batur and Varga (24 Dec 2026)

Base: state 29 with addendum 1 and 2. Install in the unpacked folder: `patch -p1 < dritte-helden-29.patch`
The switches `neueVoelker` and `dritteHelden` are not touched. js/sim is not touched. No new picture files.
The stronger light (lichtkraft/lichtkraft.patch) was tried on top of it as a dry run: it applies, with shifted lines.

## What each file does
- `game/js/render/vfx/dritte.js` (new): all rows of the three heroes. The numbers to turn stand at the top in `WERTE`.
- `game/js/render/vfx/stuecke.js` (new): models of peg, net, camp side and spear, made in code.
- `projectiles.js`: four more pools with the shader of the other projectiles, made at the start and so prewarmed. `stelle({t, dauer, zeig})` sets a piece anew in every picture.
- `natur.js`: `teich()` = standing water, in the existing water shader. No additional shader.
- `voelker.js`, `combat.js`, `vfx.js`: a few lines to connect it.

## Important: the herds were almost see-through in state 29
`natur.js` had an older opacity in it (`mix(.26, .80, ...)`), so the musk oxen of Nara, Tarek and the camp could hardly be seen. The patch puts back the value from voelker-zauber-15 (`mix(.84, 1., ...)`).

## To change
- Another hero design: only that hero's rows in `dritte.js`.
- `WERTE.speer.zeigen = false`: only streak and splashes, if Varga's own movement shows the thrust. Her figure carries a spear too, so two can be seen for a moment.
- Net and peg stay as long as the rule holds the target (1.2 s, prey 2 s, peg 1.5 s). If the rule changes, change `WERTE` as well.
- New event shown: `bereit` (Varga's R ready again), swirl of dust around her. It has not been seen in a test match.

## Cost (cloud, six spells on one spot: water, waves, camp, herd, net, stabs)
| level | see-through area in screens | particles | draw calls |
|---|---|---|---|
| high | 3.8 | 864 | 14 |
| medium | 3.7 | 648 | 14 |
| low | 2.8 | 177 | 13 |

Measured with `VOLK=dritte node tools/zauberkosten.mjs high`, on state 29 with addendum 1. Real time on the PC: not measured.

## Checked
- All 58 rule tests pass (state 29 with addendum 2 and this patch), js/sim identical.
- Every Q, W and R seen in battle with the real figures, Haldor Q at flood and ebb and R at both. Exception: Batur's peg was only clearly seen with the stand-in figure, in the shot with his own figure soldiers cover it.
- Low and medium only counted, not looked at.

`werkzeug/neu.mjs` takes the battle pictures (`Qf` = flood, `Qe` = ebb).
Sound: Haldor R sends 1 empty event and 3 waves, Varga W 1 (jump) + 1 (landing), Varga R 1 empty + up to 5 stabs.
