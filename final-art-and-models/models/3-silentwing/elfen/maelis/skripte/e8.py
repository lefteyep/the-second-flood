import re
s=open('maelis.py').read()
i=s.index("; F2 = 5.0*(np.abs"); j=s.index("; P = P+N*((F1+F2)*K)")
s=s[:i]+"; z = z+9*fbm(P*A(1, 1, .5), 5, 3, 77); F2 = (4.2*(1-np.abs(np.sin(z*.062+.5*np.sin(q*7+1))))**3+2.4*(1-np.abs(np.sin(z*.105+1.1*np.sin(q*5)+v*2)))**4-.7)*sst(.08, .3, v)*sst(1., .80, v)*sst(.0, .12, low)"+s[j:]
s=s.replace("HAIR = hexc('#b2aea7')","HAIR = hexc('#b4a890')")
open('maelis.py','w').write(s)
t=open('sheetview.py').read(); t=t.replace("np.array([0, -1.25, 1.2])","np.array([0, -4., 1.2])")
t=t.replace("X = Image.new('RGB', (sum(","rend.shot('/tmp/v_9.jpg', 0, 1.18, 2.5, 1, (int(R*.14), R), tgt=(0, -4.)); rend.shot('/tmp/v_8.jpg', 0, 2.03, .85, 1, (int(R*.30), R), tgt=(0, -4.)); T += [Image.open('/tmp/v_9.jpg').copy(), Image.open('/tmp/v_8.jpg').copy()]\nX = Image.new('RGB', (sum(")
t=t.replace("crop((70, 60, 1820, 724))","crop((70, 0, 2160, 724))"); open('sheetview.py','w').write(t)
