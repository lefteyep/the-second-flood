cd ~/g4; export ZIEL=.05 SPP=40
(python3 -W ignore rend.py 1 bild out/f1.png; python3 -W ignore rend.py 2 bild out/f2.png; python3 -W ignore rend.py ruine bild out/fr.png) >/dev/null 2>&1 & python3 -W ignore rend.py 3 bild,bvorn,bseite,bhinten out/f3.png >/dev/null 2>&1; wait; python3 vergleich.py
