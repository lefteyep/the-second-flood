"""Umrisse messen: mess.py <blatt> <c> <x0> <x1> <schritt> <y0> <y1> -> je Zeile die Läufe relativ zur Mitte c"""
import sys,numpy as np; a=sys.argv; sys.argv=['x']; from blatt import *
p,c,x0,x1,st,y0,y1=a[1],float(a[2]),*map(int,a[3:8]); B=Blatt(p,0,0,0,0,1.); M=~B.leer
for y in range(y0,y1,st):
    r=M[y,x0:x1].astype(int); d=np.diff(np.r_[0,r,0]); s=np.where(d==1)[0]; e=np.where(d==-1)[0]; print(y,' '.join(f'{u+x0-c:.0f}..{v+x0-c:.0f}' for u,v in zip(s,e) if v-u>2))
