# Netzteil: game/js/net/ (interface for the UI and the lead)

Four modules, no DOM output of their own. All `text` fields are finished German sentences, show them as they are.
Everything that comes from other players (names, chat) is cleaned (length, control characters) but still untrusted: **textContent only**.

```js
import { LocalSession } from './js/net/session.js';
import { connectNet }   from './js/net/transport.js';
import { Lobby }        from './js/net/lobby.js';
import { versionOf }    from './js/net/util.js';       // versionOf(data, 'build') hashes rules + build: players with different values cannot meet
// NetSession comes from lobby.createSession(sim)
```

## 1. Session (solo and online, same interface)
```js
const s = new LocalSession({ sim, localSlot, speed: 1 });
s.update(dtMs)        // call once per animation frame
s.alpha               // 0..1 between the previous and the current tick
s.takeEvents()        // all sim events since the last call (array, may be empty). Once per frame, hand the SAME array to view, audio and HUD
s.submit(cmd)         // {t:'move',ids,x,z} ... as in CONTRACT.md. `p` is filled in. -> true if accepted, false (malformed, match over, paused spectator)
s.onFeedback(fn)      // fn({t,ids,x,z,target,key,item, delayMs}) SYNCHRONOUSLY inside submit(): order marker, unit voice, button press.
                      // Online the order itself runs `delayMs` later. Draw feedback from here, never from sim events. Returns unsubscribe.
s.pause(true|false)   // solo only; online it does nothing and returns false. s.paused
s.setSpeed(1|1.5|2)   // solo only. s.speed
s.continueAlone()     // online, only when s.ended.reason is 'connection' or 'removed': go on against the computer. -> bool
s.surrender()         // online: the computer takes over your army, the match goes on for the others, s.ended is set. Solo: only s.ended
s.leave()             // clean up, always call it when leaving the match (also after the end)
s.onStatus(fn)        // fn(status) when something the player should see changes. Returns unsubscribe
s.online              // false | true
s.ended               // null | { reason:'over'|'surrender'|'removed'|'desync'|'connection'|'left', text }  -> stop input, show result
s.status              // object, read any time (below)
```
`status` (LocalSession has the same keys with neutral values):
```
{ ping: ms|0,                      // average round trip to the other players
  inputDelay: ms,                  // current mean time from click to execution
  waitingFor: ['Name', ...],       // match stands still because of these players, from 0.7 s on -> centred banner
  waitingText: ''|'Warten auf Mira …',
  waitingSince: s,                 // seconds the match has been standing still
  dropIn: s|null,                  // seconds until the computer takes over, null = no countdown yet
  connected: bool,                 // own connection
  desync: null|{tick, text},
  loading: [{name, slot, progress 0..1, ready}]|null,   // before the first tick
  players: [{slot, name, ping, state:'ok'|'waiting'|'away'|'ai'|'left', isMe}],
  notices: [{id, text, kind:'info'|'warn', at}],  // last 5 ("Mira hat aufgegeben. Der Computer übernimmt.") -> toast by id
  chat: [{id, slot, name, text, isMe}] }          // in-match messages, last 20; send with s.chat(text)
```
Online matches start by themselves when everybody has called `session.setReady()` (after loading). Until then `sim.tickCount` is 0 and `status.loading` is filled.
A hidden tab keeps playing (worker timer). After coming back `takeEvents()` holds at most the last 2 s of events, so nothing explodes at once.

## 2. Connecting
```js
const transport = await connectNet();  // NEVER await this before showing the menu: on claude.ai a refusal can take 60 s
// null = online play is not available here -> button disabled, text: "Online-Spiel ist hier nicht verfügbar. Gegen den Computer geht immer."
```
Modes: on claude.ai the `room` capability; `?net=local` (or `connectNet({mode:'local'})`) uses BroadcastChannel between tabs of one browser, with
optional `&lag=120&jitter=40&loss=0.05`. The published artifact must declare `capabilities: { room: {} }`.
Who can play together: people signed in to Claude who can open the page as members or invited guests. Visitors of a purely public link cannot connect.

## 3. Lobby
```js
const lobby = new Lobby({ transport, version: versionOf(data), catalog: { Human:['HE_Captain',...], Orc:[...] }, nickname });
lobby.onChange(fn)      // fn(lobby.state), at most ~10x per second. Returns unsubscribe
lobby.onStart(fn)       // fn(match) -> load assets, build the sim, see below
```
Actions (async ones never reject; result `{ok:true}` or `{ok:false, code, text}`; text also appears in state.error):
```
lobby.setNickname('Mira')                 // 1..16 characters, stored by the UI if wanted
await lobby.create({ teamSize:1|2|3, bridge:true, ai:'none'|'easy'|'normal'|'hard' })
await lobby.join('K7MPQ')                 // code from the list or typed, case does not matter
await lobby.leave()                       // back to the list
lobby.setSlot(slot) / lobby.setTeam(team) // ask for a free place
lobby.setRace('Orc') / lobby.setHero('HE_Shaman')     // changing the race picks its first hero
lobby.setReady(true)
lobby.sendChat('Text')                    // up to 120 characters
// host only
lobby.setSettings({ teamSize, bridge, ai })           // makes everybody "not ready"
lobby.setSlotAI(slot, 'none'|'easy'|'normal'|'hard'|null)   // one free place, null = same as settings.ai
lobby.kick(slot)
lobby.start() / lobby.cancelStart()       // 3 s countdown; start() says why if it cannot
lobby.close()                             // leaving multiplayer altogether
```
`lobby.state` (new object on every change, do not modify):
```
{ connected, nickname,
  games: [{ code, host, players, max, teamSize, bridge, running, joinable }],
  room: null | {
    code, isHost, phase: 'open'|'countdown'|'starting', countdown: 3|2|1|null,
    settings: { teamSize, bridge, ai },
    slots: [{ slot, team, index, kind:'human'|'ai'|'open', name, race, hero, ready, isMe, isHost, away, ai }],   // teamSize*4 entries; open = stays empty
    me: { slot, race, hero, ready },
    canStart, blockedText: ''|'Mira ist noch nicht bereit.',
    loading: null | [{ name, slot, progress 0..1, isMe }],   // in phase 'starting'
    chat: [{ id, name, slot, text, isMe }] },
  error: null | { code, text, at } }      // last error, e.g. 'running' "Dieses Spiel läuft schon. ..."
```
If the host leaves, the next player in joining order becomes host by himself; settings and places stay.

## 4. From lobby to match
```js
lobby.onStart(async match => {
  // match = { id, seed, teamSize, bridge, localSlot, players:[{slot, race, hero, name, ai:null|'easy'|...}] }
  await loadEverything(f => lobby.setLoading(f));            // others see the progress
  const sim = createSim({ data, seed: match.seed, teamSize: match.teamSize, bridge: match.bridge, players: match.players });
  const session = lobby.createSession(sim);                  // NetSession, call once; keep the match.players order
  session.setReady();
});
// after the match: session.leave(); lobby returns to the list by itself
```

## 5. What the sim must offer (js/sim)
- `sim.tick(commands)`, `sim.hash()`, `sim.players`, `sim.events`, `sim.over`; ids or targets a player does not own are ignored by the sim.
- `{t:'ai'}` exists already in js/sim/sim.js. Command `{p, t:'ai', level:'normal'}`: from this tick on the slot is played by the computer (player left or gave up).

## 6. How the online match works (for the maintainer)
- Deterministic lockstep. Every client sends only its commands for turn T, all clients run T when they have the commands of all humans.
- Turn length: 100 ms up to 4 humans, 150 ms up to 8, 200 ms above (fewer players = faster response, many = fewer messages). Same for all, derived from the start data.
- Carrier: one presence field `f` per player = absolute state: number of executed ticks, sliding window of the last frames (everything somebody
  may not have executed yet), arrival margins, hashes, votes. Nothing depends on an intermediate presence value.
- The input delay is each player's own decision: he sees from the margins the others report how early his frames arrive and moves his delay.
- Commands are quantised (positions 1/25 m, ids sorted) and every client executes the decoded text, its own included.
- Player gone: everybody who misses his frames freezes and votes with the last turn he has; the lowest living slot decides turn K = highest vote,
  followers accept the decision only if they voted themselves; missing frames are relayed; from turn K+1 the slot gets the `ai` command.
- Hashes every 5 s. Minority out: that player is replaced by the computer. No majority (two humans): the match ends with a message.

## 7. Tests
`node tests/net/run.mjs [filter]` (mock sim, artificial clock) · `node tests/net/real.mjs <humans> <minutes> [absturz]` (real sim) · `node tests/net/latency.mjs` ·
`node tests/net/browser.mjs` (real Chrome tabs) · by hand: `game/dev/net.html?net=local&lag=120&jitter=40&loss=0.03` in two tabs.
