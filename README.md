# The Second Flood

A browser battle game in the spirit of Footmen Wars: seven races, seven home maps, 21 heroes. This page tells you where everything is.
Current version: **0.9.1** (24 December 2026).

## I just want to play
You need [Node.js](https://nodejs.org) (version 22) and Chrome.
1. Get the files with [GitHub Desktop](https://desktop.github.com): "File", "Clone repository", choose this one. It is about 6 GB to download and needs roughly 13 GB of free space, because it includes the full change history and all 3D models.
2. Open a terminal in the new folder and type `node tools/serve.mjs 8080`
3. Open **http://localhost:8080/?voelker=neu** in Chrome and click "Quick Match".

Opening `index.html` with a double click does not work.

## Where is what
| I am looking for | It is here |
|---|---|
| The game itself: code, figures, pictures and sounds | [`game/`](game) |
| Rules, story, names, style and how-to guides (partly in German) | [`project-docs/`](project-docs) |
| Final paintings of all races, menu, maps and emblems | [`final-art-and-models/art/`](final-art-and-models/art) |
| Final 3D models of all races, with their build scripts | [`final-art-and-models/models/`](final-art-and-models/models) |
| Free sounds, fonts and movements we use, and their licences | [`project-docs/9-licences/`](project-docs/9-licences) |
| Tools for building and testing the game | `tools/` and `tests/` |

Not here: older versions of the game as packages, drafts and 3D work files (about 45 GB). They are too big for a GitHub repository, whose limit is 10 GB.

## For developers
- Rules: `game/js/sim/`, numbers: `game/data/`, picture: `game/js/render/`, notes: `docs/`.
- Try it from the source: `npm ci`, then `node tools/serve.mjs 8080`, then open `http://localhost:8080/?voelker=neu` in Chrome.
- Build the finished game (Node 22, Python 3 with Pillow, about 4 minutes): `FW_ALLE=1 sh tools/bauen.sh OUT`
- Only the code, without waiting for everything: `git clone --depth 1 --filter=blob:none --sparse URL`, then `git sparse-checkout set game tools tests docs`.
- Building new music also needs free orchestra recordings (CC0) that are not in here; `tools/audio/fetch_samples.sh` fetches them.
- The change history up to 0.9.1 is in this repository. Its side branches are not.

## Rights
No licence is given for the game itself: being able to see it here does not allow others to reuse it. The third-party parts keep their own free licences (see `project-docs/9-licences/`).
