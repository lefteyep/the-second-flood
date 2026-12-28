# Online play: start here (2026-12-24)
- `SERVER.md`: how it works, tests, rules for anybody who changes the battle rules.
- `server-options.md`: where it can run, with prices.
- `online.patch`: everything for the game source. Made for and tested on browser/quellstand-8.tar.gz:
  `patch -p1 < online.patch && npm install` (not `npm ci`, the package `ws` is new). Without a server the game behaves as before.
- `second-flood-online.zip`: ready to try. Unpack, start `start.bat`, open http://localhost:8080 in several windows. Needs Node.js. Built from quellstand-8 plus the patch. The start file has not been run on Windows yet.
- Before each release with changed rules: `node tests/gleichheit/pruefe.mjs` and `sh tests/server/alle.sh`.
- The older online mode over claude.ai rooms (docs/NET.md) stays in place.
