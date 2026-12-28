from xbow import *; import xmotion as X_
dn = st(low=.20, lean=38, cy=-26, hy=-20, head=(-8, 30, 0), L=(.33, .10, 2), R_=(-.33, -.20, -48), hip=(.02, .02)); bo = st(low=.08, lean=9, cy=-28, hy=-26, head=(-10, 20, 4), L=(.33, .17, 4), R_=(-.33, -.20, -48))
FL_ = W('stirrup', (.40, .02, .03), 0, 78, 0, 0, True); LD = W('grip', (.34, .20, -.34), 28, -14, -10, .4)
HP = W('butt', (.10, .10, -.50), 12, -12, 0, 0)
for nm, p, s in (('SHOT', AIM, SHOT), ('REST', LOW, REST_), ('CARRY', E1, CARRY), ('PORT', E1, PORT), ('SHLD', E2, SHLD), ('FLOOR', dn, FL_), ('LOAD', bo, LD), ('HIP', bo, HP)):
    r = []
    for a in np.arange(-200, 1, 20):
        for z in (-1.2, -.6, 0, .6):
            e = nrm(V(np.cos(np.radians(a)), np.sin(np.radians(a)), z)); s2 = {**s, 'eR': e}; q = hold(p, 2); solve27(q, track(q, (0, s2)), [STK], loop=True, weight=0.); r.append((X_.INFO['R'][1] + .6 * max(0, X_.INFO['R'][2] - 50), *[round(float(x)) for x in X_.INFO['R'][1:]], int(a), z))
    r.sort(); print(nm, [x[1:] for x in r[:7]])
