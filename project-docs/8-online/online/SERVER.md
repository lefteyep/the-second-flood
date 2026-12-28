# Own match server for online play

Up to 12 players (4 corners, up to 3 each). Works next to the older claude.ai room mode (docs/NET.md), with the same interface for menus and HUD.

## Why this design
Warcraft III, Age of Empires and Beyond All Reason send only commands and let every computer calculate the same battle. That fits here: hundreds of soldiers would be far too much data, commands are about 1 KB per second per player.
What we changed compared with the older mode: a small server puts all commands in order (one step every 50 ms) and never waits for a slow player. It keeps the list of commands, so somebody who comes back replays it in fast motion.

| | Older mode (players among themselves) | Match server |
|---|---|---|
| Click to execution, 12 players, 60 ms from player to player | 320 ms (median) | 120 ms |
| Same, 30 to 400 ms, 2 % loss | 720 ms | 460 ms (each player only feels the own line: 280 ms for the fastest, 830 ms for the slowest) |
| Someone's computer crashes | everybody stands still, 12 s and more | nobody else notices, computer takes over after 10 s |
| Reload the page or come back later | not possible | possible until the end of the match |
| State differs from the others | player is replaced | state is rebuilt from the list, up to 2 times |

Simulated runs of both modes with this project's own test tools. They model lines slightly differently, so read the numbers as orders of magnitude.

## Same result on every computer
Checked with the complete rules and random commands (2026-12-24, repeat with `node tests/gleichheit/pruefe.mjs` after every rule change): 30 full matches, 605,369 steps, bit-identical in the engines of Chrome and Safari; 6 of them (116,999 steps) also in Firefox's engine. Not checked: phones and ARM processors.
**For everybody who changes the rules (`js/sim`):** only + - * / and Math.sqrt/floor/abs. No Math.random, Math.sin, Math.pow, no clock, nothing from the picture or the settings. A new command needs an entry in `js/net/codec.js`, otherwise it is refused online. The rare flood and buying a second hero must follow this too.

## Try it on one computer
```
npm install
node server/server.mjs 8080            # then open http://localhost:8080 in several windows
```
One window: online play, open a game, note the code. Others: `http://localhost:8080/?raum=CODE`. A light top-down view without 3D: `http://localhost:8080/dev/server.html`.
Friends in the same home network use the computer's address instead of localhost.

## Tests
```
sh tests/server/alle.sh                 # 18 scenarios with an artificial clock, about 35 s
node tests/server/browser.mjs 12        # 12 real Chrome windows, 60 ms line: reload, close, return, cut lines
node tests/server/spiel.mjs             # the real 3D game in two windows, about 3 minutes without a graphics card
```

## Parts
- `server/zentrale.mjs`: rooms and matches, no network code. `server/server.mjs`: Node version, also serves the game files. `server/cloudflare/`: the same as a Cloudflare Worker.
- `game/js/net/server.js`: `ServerLobby` and `ServerSession`, same shape as `Lobby` and `NetSession`.
- Small hooks in `main.js`, `net/transport.js`, `ui/lobby.js`, `ui2/raum.js`. Without a server nothing changes.
- `tools/ausgabe.mjs`: builds the folder for operation (`ausgabe/`) and `spielserver.mjs`, one file with everything.
- The game finds its server through `<meta name="fw-server">`, which the server writes into the page.

## Rules of a match
- Line gone: soldiers go on by themselves; after 10 s the computer plays; on return the player takes over again.
- Leaving on purpose: computer at once, return is possible. Giving up: final.
- Everybody gone: the battle waits 5 minutes, then it is closed.
- Loading: the start waits up to 90 s for slow computers, they join later.
- The place belongs to a secret key stored in the browser. A stranger with the room code cannot take a running place.
- Restarting the server ends running matches (they live in memory only). Players can then go on alone against the computer.

## Load
20 full matches with 240 players: 8 % of one processor core, 79 MB memory, 0.9 KB/s per player. The first visit downloads the game itself (up to 132 MB), that is the bigger part.

## Not done yet
Real internet lines between different places, matchmaking, rankings, pausing together, spectators. The server cannot recognise cheats that only read the picture; false commands for foreign units are ignored by the rules.
