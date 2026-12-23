import sys; from music import *
import music
for n in sys.argv[1:]: s = getattr(music, n)(); print(n); s.report()
