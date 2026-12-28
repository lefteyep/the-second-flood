# python3 einbau_kaserne3.py <arena-modul.js>   lädt zusätzlich die Bilder elfu3 (Nightsworn-Kaserne Stufe 3)
import sys
p=sys.argv[1]; s=open(p).read()
if "'elfu3'" in s: raise SystemExit('schon eingebaut')
a="['elfu1', 'elfu2']"
if s.count(a)!=1: raise SystemExit(f'{s.count(a)} Treffer statt 1: {a}')
open(p,'w').write(s.replace(a,"['elfu1', 'elfu2', 'elfu3']")); print('eingebaut')
