"""Gemalte, kachelbare Platten aus bilder/v3/material: als Farbe oder als Malspur (Licht und grosse Flecken herausgerechnet)"""
import cv2,numpy as np
M='/root/w/mat/'; _c={}
def lade(n,meter,ppm):
    k=(n,meter,ppm)
    if k not in _c: s=int(round(meter*ppm)); _c[k]=cv2.resize(cv2.imread(M+n+'.png'),(s,s),interpolation=cv2.INTER_AREA)[...,::-1].astype(np.float32)/255
    return _c[k]
def spur(n,meter,ppm,grob=.35,std=.10,ton=.7):
    """log-Abweichung; grob = Anteil der grossen Flecken, der bleibt"""
    l=np.log(np.clip(lade(n,meter,ppm),.02,1)); s=l.shape[0]; P=np.pad(l,((s//4,)*2,(s//4,)*2,(0,0)),'wrap'); g=cv2.GaussianBlur(P,(0,0),.30*ppm)[s//4:-(s//4),s//4:-(s//4)]; d=l-g+(g-g.mean((0,1)))*grob; m=d.mean(-1,keepdims=True); d=m+(d-m)*ton; d-=d.mean((0,1)); return np.clip(d*(std/d.mean(-1).std()),-.5,.45)
def leg(Z,X,Y,ppm,a=0.,ox=0.,oy=0.):
    """Platte an Weltpunkten abtasten, gekachelt"""
    s=Z.shape[0]; ca,sa=np.cos(a),np.sin(a); P=np.pad(Z,((2,3),(2,3),(0,0)),'wrap'); u=((X*ca+Y*sa)*ppm+ox)%s+2; v=((-X*sa+Y*ca)*ppm+oy)%s+2; return cv2.remap(P,u.astype(np.float32),v.astype(np.float32),cv2.INTER_LINEAR)
