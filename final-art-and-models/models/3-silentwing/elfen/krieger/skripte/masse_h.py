"""Maße des Hirschs (aus der Seitenansicht des Blatts) für die Vierbeiner-Bewegung"""
import sys, os
sys.path.append(os.path.expanduser('~/w/hir')); import masse, tmotion
m = .0038; q = lambda x, y: ((320-x)*m, (848-y)*m)
masse.SPECIES['stag'] = dict(hips=q(500, 452), spine=q(385, 445), chest=q(228, 470), neck1=q(185, 430), neck2=q(148, 360), head=q(122, 312), nose=q(30, 375), blade=q(232, 440), arm=q(218, 606), fore=q(224, 720), paw=q(225, 806), toesF=q(214, 834), thigh=q(490, 500), shin=q(468, 596), hock=q(533, 668), toesH=q(527, 828), wf=.116, wh=.152, tail=q(524, 456), swing=13, girth=.30, rump=.27, skull=.11, taillen=.45, limb=.05, neckr=.2, ear=.12)
if 'stag' not in tmotion.HOOFED: tmotion.HOOFED = tuple(tmotion.HOOFED)+('stag',)
m2 = .0063; q2 = lambda x, y: ((480-x)*m2, (655-y)*m2)
masse.SPECIES['ram'] = dict(hips=q2(610, 262), spine=q2(480, 275), chest=q2(345, 290), neck1=q2(255, 262), neck2=q2(185, 240), head=q2(122, 232), nose=q2(92, 445), blade=q2(350, 250), arm=q2(385, 392), fore=q2(368, 486), paw=q2(357, 592), toesF=q2(340, 640), thigh=q2(625, 300), shin=q2(612, 402), hock=q2(712, 468), toesH=q2(676, 640), wf=.56, wh=.46, tail=q2(700, 262), swing=12, girth=.70, rump=.62, skull=.36, taillen=.8, limb=.14, neckr=.5, ear=.1)
if 'ram' not in tmotion.HOOFED: tmotion.HOOFED = tuple(tmotion.HOOFED)+('ram',)
def tier(): return tmotion.Beast('stag')
def drehpunkte(art='stag'): b = tmotion.Beast(art); return {n: b.H[tmotion.I(n)].copy() for n in masse.NAMES}
