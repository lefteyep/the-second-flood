import lauf as L; from omotion import *; import omotion as O
def t(po):
    p=hold(po,3); solve(p); return O.GREIF['miss'],O.TW['L'],O.TW['R']
for nm,mk in dict(block=lambda d,a,h:L.W1(hip=(-.02,0,-.13),cy=2,cp=8,hR=h,eR=(-.2,-1,-.2),ax=((.12,.96,.24),(.9,-.1,.3)),gr=(1,d,a)),brace=lambda d,a,h:L.P0(hip=(0,0,-.16),hp=8,cp=18,hR=(h[0]+.1,.2,-.34),eR=(-.3,-1,.1),ax=((.10,.10,-.99),(.99,0,.1)),gr=(1,d,a))).items():
    r=[]
    for h in((.66,-.18,-.16),(.80,-.1,-.2),(.7,-.3,-.3)):
        for d in(-.45,-.34,.35,.5,.65,.8):
            for a in range(-180,180,45): m,l,rr=t(mk(d,a,h)); r.append((m*300+max(l-60,0)+max(rr-60,0)*.5,h,d,a,round(m,2),round(l),round(rr)))
    print(nm); [print(x) for x in sorted(r)[:5]]
