"""Kaserne der Untoten, Stufe 3: Totenkathedrale mit Grabsilberdach. Bauteile in haus_untot.py."""
from haus_untot import *
H=9.8
FORMAT=(1250, 1150)
fig=Fig('BarracksUndead3')
bau(fig,3)
def parts(only=None): return teile(fig,only)
JOINTS=gelenke(3)
CLOSE=nah(H)
