"""Landmarks of Varga's painted head (sheet pixels) against the head sculpt: bends the sculpt to the painting and lays the painting on as colour."""
import numpy as np
from scipy.interpolate import RBFInterpolator
R=lambda p,y,r:(680.-p,y,754.-r)
# Rauk head pixel -> side view of the sheet (x,row), half width in the front view (None: keep)
SIDE=[(R(505,0,226),(581,157.5),0),(R(558.2,19,208.2),(615.7,142.),15.3),(R(511,0,238),(585,164),0),(R(538,10,240),(596.5,164),8.5),(R(574,22,243),(620,163),15),(R(549,0,284),(606,187),0),(R(590,14,276),(630,176.5),12),(R(548,7,202),(604,138.5),6),(R(573,29,192),(621,133),18),(R(598,0,160),(622,121.5),0),(R(622,0,160),(645,114),0),(R(512,0,214),(584.5,154.8),0),(R(531,0,206),(592.5,151.5),0),(R(550,0,197),(603,143.5),0),(R(575,0,178),(611,131),0),(R(596,38,215),(640,150),30),(R(560,13,274),(613,180),8.5),(R(600,31,250),(634,170),17),(R(530,10,224),(592,157),7.8)]
FRONT=[((211,136.4),R(558.2,-19,208.2)),((241.3,135.8),R(558.2,19,208.2)),((225.4,156),R(505,0,226)),((225.4,163.4),R(511,0,238)),((210.5,156),R(574,-22,243)),((240.7,156),R(574,22,243)),((225.4,186.7),R(549,0,284)),((225.4,95),R(598,0,160)),((221.8,132),R(548,-7,202)),((229,132),R(548,7,202)),((206,128),R(573,-29,192)),((246,128),R(573,29,192)),((191,140),R(610,-46,214)),((268,140),R(610,46,214)),((202,166),R(600,-32,250)),((250,166),R(600,32,250)),((215,100),R(590,-20,166)),((236,100),R(590,20,166))]
def bend(r2v):
    A=[];B=[]
    for a,(sx,row),y in SIDE:
        for s in((1,-1) if a[1] else (1,)):
            q=r2v(np.array([[a[0],a[1]*s,a[2]]]))[0]; A.append(q); B.append([790-sx,s*y if a[1] else 0,443-row])
    A=np.array(A);B=np.array(B); D=B-A
    for x in(690,730,770): 
        for y in(-30,0,30):
            for r in(130,170,210): A=np.r_[A,[[790-x,y,443-r]]]; D=np.r_[D,[[0,0,0]]]
    f=RBFInterpolator(A,D,kernel='thin_plate_spline',smoothing=8,degree=1); return f,A,D
def maps(r2v):
    a=r2v(np.array([[*q] for _,q in FRONT])); t=np.array([p for p,_ in FRONT],float); f=RBFInterpolator(a[:,1:],t,smoothing=6)
    b=[];u=[]
    for q,(sx,row),y in SIDE: b.append(r2v(np.array([q]))[0]); u.append((sx,row))
    for x,r in((700,125),(700,190),(660,185),(680,120)): b.append(np.array([790-x,0,443-r])); u.append((x,r))
    b=np.array(b); s=RBFInterpolator(b[:,[0,2]],np.array(u,float),smoothing=6); return f,s
