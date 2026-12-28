# The Second Flood

A browser battle game in the spirit of Footmen Wars: seven races, seven home maps, 21 heroes. This page tells you where everything is.
Current version: **0.9.1** (24 December 2026).

## I just want to play
1. Open [Releases, "Game 0.9.1"](../../releases/tag/game-0.9.1).
2. Download these files:
   - `second-flood-0.9.1-game-complete-part1of2.zip` and `...-part2of2.zip` (the finished game)
   - `second-flood-0.9.1-source-part1of3.zip`, `...-part2of3.zip` and `...-part3of3.zip` (they contain the small program that starts it)
3. Unpack all of them into the **same** folder.
4. Follow "Start the game" in the `README.md` that lies beside the downloads. You need [Node.js](https://nodejs.org) 22 and Chrome.

## Where is what
| I am looking for | It is here |
|---|---|
| The game's program code, figures, pictures and sounds | the folders on this page: `game/` (the game), `tools/` (building it), `tests/` |
| Rules, story, names, style and how-to guides | [`project-docs/`](project-docs), partly in German |
| Who made the free sounds, fonts and movements we use | [`project-docs/9-licences/`](project-docs/9-licences) |
| The finished game to download | release [Game 0.9.1](../../releases/tag/game-0.9.1) |
| Final paintings and 3D models of all races | release [Final art and models](../../releases/tag/final-art-and-models) |
| Drafts, maps, interface, sound, effects, measurements | release [Art and design work](../../releases/tag/art-and-design) |
| The 3D work files, sorted by race | release [Model work files](../../releases/tag/model-work-files) |
| Older versions of the game | release [Older versions](../../releases/tag/older-versions) |

In every release, `CONTENTS.md` lists what each download holds, and `CONTENTS-all-files.csv` lists every single file with its checksum. `.tar` files open on Windows 11 with a double click, or with [7-Zip](https://7-zip.org).

## For developers
- Rules: `game/js/sim/`, numbers: `game/data/`, picture: `game/js/render/`, notes: `docs/`.
- Try it from the source: `npm ci`, then `node tools/serve.mjs 8080`, then open `http://localhost:8080/?voelker=neu` in Chrome.
- Build the finished game (Node 22, Python 3 with Pillow, about 4 minutes): `FW_ALLE=1 sh tools/bauen.sh OUT`
- Building new music needs `audio-recordings-cc0.zip` from the Game 0.9.1 release, unpacked in this folder.
- The full change history is in this repository. The side branches are in the `second-flood-history.bundle` pieces in the same release.

## Rights
No licence is given for the game itself: being able to see it here does not allow others to reuse it. The third-party parts keep their own free licences (see `project-docs/9-licences/`).
