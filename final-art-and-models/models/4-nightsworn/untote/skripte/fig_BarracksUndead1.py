"""Kaserne der Untoten, Stufe 1: Gruft mit offener Sargdeckeltuer. Bauteile in haus_untot.py."""
from haus_untot import *
H=6.2
FORMAT=(1500, 1050)
fig=Fig('BarracksUndead1')
bau(fig,1)
def parts(only=None): return teile(fig,only)
JOINTS=gelenke(1)
CLOSE=nah(H)
