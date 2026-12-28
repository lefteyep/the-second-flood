# untwist.py: arms that don't wring
`python3 untwist.py BANK.json fig_NAME.json [OUT.json]`, about 10 seconds a figure. Without OUT it only measures.
The upper arm no longer turns round its own axis against the chest, the forearm shares the turn between elbow and hand. Shoulder, elbow, wrist, hand and weapon stay exactly where they are; only arm and forearm data change. It searches the calmest course through each clip, so nothing flips when an arm goes straight up, and loops still close.
Upper arms, most common / largest turn in degrees: Footman 105/126 left, 102/179 right before, 9/24 and 9/90 after. Picture: `footman-before-after.jpg` (left before, right after).
Already run on: Footman, orc warrior, Yrsa, Executioner, skull hyena, knight, Rauk, hyena warrior, Ghoul, Necromancer, Grave Guard, Hadrek. The data before is in `vorher/` beside each bank. The animals don't need it.
