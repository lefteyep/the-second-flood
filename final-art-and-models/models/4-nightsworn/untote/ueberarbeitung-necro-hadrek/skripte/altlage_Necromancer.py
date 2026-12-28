"""Wo lagen verschobene Teile in der alten Fassung (fig_NecromancerAlt3.py), ueber die die Blaetter gemalt wurden?"""
import numpy as np
def rot(ay): b=np.radians(ay);c,s=np.cos(b),np.sin(b);return np.array([[c,0,s],[0,1,0],[-s,0,c]],np.float32)
NEU,ALT=np.array((.392,0,1.660),np.float32),np.array((.405,0,1.672),np.float32);HR=rot(8)
GN,GA=np.array((.244,0,1.548),np.float32),np.array((.262,0,1.560),np.float32);GR=rot(31)@rot(24).T
def lage(teil,P,N):
    if teil in('kopf','zaehne','rachen','augenfeuer'): return (P-NEU)@HR+ALT,N@HR
    if teil=='halsberge': return (P-GN)@GR+GA,N@GR
    return P,N
