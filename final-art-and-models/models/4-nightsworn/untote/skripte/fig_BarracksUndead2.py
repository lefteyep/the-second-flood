"""Kaserne der Untoten, Stufe 2: Gruft mit Glockenturm und Kolonnade. Bauteile in haus_untot.py."""
from haus_untot import *
H=8.2
FORMAT=(1350, 1100)
fig=Fig('BarracksUndead2')
bau(fig,2)
def parts(only=None): return teile(fig,only)
JOINTS=gelenke(2)
CLOSE=nah(H)
