# How several people work on this project at the same time

Game: Footmen-style battle (Warcraft-like, own designs) in Unreal Engine 5.9. Four teams, 1-3 players each, barracks spawn
soldiers by themselves, one hero per player, a hill in the middle, a cross-shaped bridge that turns now and then.
Quality bar: the pictures in `Referenz/` (look at them, `02-spielansicht-nah.jpg` first) and `Referenz/qualitaetscheck.md`.
The owner wants extremely high quality, never childish, never generic, and a polished, fun game.

Rules
- Only change the files you own (named in your task). Never revert, move or delete other files. No worktrees, no branches.
- Several people save C++ files in the same folder. Save only code that compiles as a whole. If a build fails in a file
  you do not own, wait two minutes and try again; do not repair it.
- All Unreal work goes through `bash Tools/ue.sh build | py <script> | shot <name> <scene> [options]` (read its head). It queues.
- Look at your own pictures with the Read tool and compare them with the reference before you say something is good. Iterate.
- No Python on the PC: use Blender's (`"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --python x.py`, has numpy,
  openvdb, PIL may be missing) or node. Blender renders and bakes on the graphics card (Cycles, HIP).
- No downloads, no paid services, no installs, nothing published. No Blizzard names, models, sounds or textures.
- Drive C: has little free space. Keep generated files small, scratch files in your scratchpad folder, delete your own leftovers.
- Commands should finish in about a minute; split long ones. The PC has 6 cores shared by everyone.
- Text shown to players is German with real umlauts. Code and comments are English, short and plain.
- Do not commit; report at the end which files you changed, what you checked and what is still weak. Be honest.

Test options: -FootmenScene=menu|lobby|match|host|join, -FootmenShot=s -FootmenQuit=s (seconds), -FootmenSkip=s (match time to
simulate first), -FootmenAuto (computer plays the own seat), -FootmenSize=1..3 players per team, -FootmenRace=0|1,
-FootmenCenter (camera on the hill), -FootmenZoom=metres.
