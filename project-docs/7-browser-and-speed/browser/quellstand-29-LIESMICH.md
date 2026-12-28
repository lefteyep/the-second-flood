# State 29 = development line after 0.8.3 (branch neu-sieben, commit fd8475d), 24 Dec 2026
Unpack teil1, teil2-figuren and teil3-szenenfiguren into the same empty folder. tools/audio is left out (unchanged since state 28).
## In
- Everything that is live in 0.8.3 (page version 1798137241-5a94), including wet stone interface and the flood addition.
- After that: jump camera in hero entrances, violet Nightsworn loading and tier pictures, readable interface (four buttons beside the map), Bram Holdfast with his own pictures.
- game/js/lager.js: loads the files of the three new races from a second page. Only active when a build carries a FW_LAGER list (tools/lager.mjs); otherwise nothing changes. Code that shows pictures of units, heroes or races has to use bildUrl() from ui/dom.js.
- DF_WarMastodon, DF_JawHyena, HE_Rauk: corrected colours, see sieben-voelker/LIESMICH.md.
- tools/voelkerschau.mjs shows all figures of the new races in their corners. tools/bauen.sh builds (FW_ALLE=1 with all seven races).
## Not in
- paket-082b and the stronger light: they are being timed in messstand-084. Home maps stay behind their switch.
## Stand-ins
- Bram (HE_Anchor) uses the shield soldier, SU_Zeltochse uses BH_Ox.
## Checked in the cloud
- 44 rule tests, whole match with the three new races, equal results in Chrome's and Safari's engine. Not checked: PC.
## Addendum 1 (commit dd0818a)
Unpack quellstand-29-nachtrag-1.tar.gz over the unpacked state 29. In it: camp ox carries the tent, new Coffin Thrower fire, new battle remains, rules package 24. The third heroes are off; set "dritteHelden": true and "neueVoelker": true in game/data/browser_tuning.json to work on them.
## Addendum 2 (after addendum 1)
quellstand-29-nachtrag-2.tar.gz: Bram, Haldor, Batur and Varga with their own figures and entrance models, no stand-ins for heroes left, cards and icons of the third heroes, Bram's anchor throw. The third heroes are still switched off.
